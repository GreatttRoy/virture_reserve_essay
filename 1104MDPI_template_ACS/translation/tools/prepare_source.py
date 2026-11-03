"""Read-only OOXML inventory for the approved 1104 translation workflow.

Run from any directory. This writes preparation records, never translations.
Math text is only a search aid; original OMML is authoritative for conversion.
"""
from pathlib import Path
import hashlib
import json
import re
import shutil
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[3]
DEST = ROOT / "1104MDPI_template_ACS"
SOURCE = ROOT / "refs/【1104】energies 论文_中文初稿_图表公式编号修订版.docx"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
NS = {"w": W, "m": M}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def search_text(el):
    return "".join(n.text or "" for n in el.iter() if n.tag in {f"{{{W}}}t", f"{{{M}}}t"})


def main():
    protected = [SOURCE, DEST / "template.tex", DEST / "template.pdf", ROOT / "论文图片.ipynb"]
    protected += sorted((DEST / "Definitions").glob("*"))
    baseline_path = DEST / "translation/source/protected_hashes.json"
    hashes = {str(p.relative_to(ROOT)): sha(p) for p in protected if p.is_file()}
    if baseline_path.exists():
        assert json.loads(baseline_path.read_text()) == hashes, "Protected sources changed; review before re-extracting"
    else:
        dump(baseline_path, hashes)
    with zipfile.ZipFile(SOURCE) as archive:
        xml = archive.read("word/document.xml")
        tree = ET.fromstring(xml)
        body = tree.find("w:body", NS)
        (DEST / "translation/source/document.xml").write_bytes(xml)
        styles = ET.fromstring(archive.read("word/styles.xml"))
        style_map = {}
        for style in styles.findall("w:style", NS):
            outline = style.find("w:pPr/w:outlineLvl", NS)
            if outline is not None:
                style_map[style.get(f"{{{W}}}styleId")] = int(outline.get(f"{{{W}}}val"))
        rel_path = "word/_rels/document.xml.rels"
        if rel_path in archive.namelist():
            (DEST / "translation/source/document.xml.rels").write_bytes(archive.read(rel_path))

    paragraphs, tables, maths, ledger = [], [], [], []
    chapter, section, pindex = "front", "摘要", 0

    def paragraph(el, locator, role=None):
        nonlocal chapter, section
        text = search_text(el)
        style = el.find("w:pPr/w:pStyle", NS)
        style = style.get(f"{{{W}}}val") if style is not None else ""
        outline = style_map.get(style)
        if role is None:
            if outline is not None and outline <= 2:
                role = "heading"
                section = text
                if text == "参考文献":
                    chapter = "references"
                elif re.match(r"^[1-6]\s", text):
                    chapter = text[0]
                elif text == "仿真验证":
                    chapter = "5"
            elif re.match(r"^[图表]\s*\d+\s+\S", text):
                role = "caption"
            elif not text.strip():
                role = "image_anchor" if el.find(".//w:drawing", NS) is not None else "empty"
            elif chapter == "references":
                role = "reference"
            elif (el.find("m:oMathPara", NS) is not None or
                  (style == "181" and el.find(".//m:oMath", NS) is not None) or
                  (el.find(".//m:oMath", NS) is not None and
                   re.search(r"\(\d+\)\s*$", text) and
                   not re.search(r"[\u4e00-\u9fff]", "".join(n.text or "" for n in el.findall(".//w:t", NS))))):
                role = "display_equation"
            else:
                role = "prose"
        math_ids = []

        def tokens(node):
            if node.tag == f"{{{M}}}oMath":
                mid = f"M{len(maths) + 1:04}"
                math_ids.append(mid)
                maths.append({"id": mid, "locator": locator, "chapter": chapter,
                              "text_for_search_only": search_text(node),
                              "omml": ET.tostring(node, encoding="unicode")})
                return f"⟦{mid}⟧"
            if node.tag == f"{{{W}}}t":
                return node.text or ""
            if node.tag in {f"{{{W}}}tab", f"{{{W}}}br"}:
                return "\t" if node.tag.endswith("tab") else "\n"
            return "".join(tokens(c) for c in node)

        tokenized = tokens(el)
        rec = {"id": locator, "chapter": chapter, "section": section, "style": style,
               "outline_level": outline, "role": role, "text": text,
               "text_with_math_placeholders": tokenized, "math_ids": math_ids}
        paragraphs.append(rec)
        if text.strip() and role not in {"display_equation", "reference"}:
            # Keep semicolons, decimal points, abbreviations, and math indivisible.
            pieces = re.findall(r"[^。！？]+[。！？]?", tokenized) if role in {"prose", "table_cell"} else [tokenized]
            assert "".join(pieces) == tokenized
            for j, piece in enumerate(pieces, 1):
                ledger.append({"id": f"{locator}-S{j:02}", "source_locator": locator,
                               "chapter": chapter, "section": section, "role": role,
                               "zh_original": piece, "en": "", "status": "awaiting_terminology_approval"})
        return rec

    for block in body:
        if block.tag == f"{{{W}}}p":
            pindex += 1
            paragraph(block, f"P{pindex:04}")
        elif block.tag == f"{{{W}}}tbl":
            tid = f"T{len(tables) + 1:02}"
            rows = []
            for ri, row in enumerate(block.findall("w:tr", NS), 1):
                cells = []
                for ci, cell in enumerate(row.findall("w:tc", NS), 1):
                    cell_ps = []
                    for pi, p in enumerate(cell.findall("w:p", NS), 1):
                        cell_ps.append(paragraph(p, f"{tid}-R{ri:02}C{ci:02}-P{pi:02}", "table_cell"))
                    cells.append({"column": ci, "paragraph_ids": [p["id"] for p in cell_ps],
                                  "text": "\n".join(p["text"] for p in cell_ps),
                                  "cell_properties_xml": ET.tostring(cell.find("w:tcPr", NS), encoding="unicode")
                                  if cell.find("w:tcPr", NS) is not None else None})
                rows.append(cells)
            tables.append({"id": tid, "chapter": chapter, "section": section,
                           "rows": rows, "ooxml": ET.tostring(block, encoding="unicode")})

    dump(DEST / "translation/source/paragraphs.json", paragraphs)
    dump(DEST / "translation/source/tables.json", tables)
    dump(DEST / "translation/source/math_objects.json", maths)
    ledger_path = DEST / "translation/alignment/sentences.json"
    # Re-extraction must never erase later human/translation work.
    if ledger_path.exists():
        existing = json.loads(ledger_path.read_text())
        if all(not x["en"] and x["status"] == "awaiting_terminology_approval" for x in existing):
            dump(ledger_path, ledger)
        else:
            assert [{k: v for k, v in x.items() if k not in {"en", "status"}} for x in existing] == [
                {k: v for k, v in x.items() if k not in {"en", "status"}} for x in ledger]
    else:
        dump(ledger_path, ledger)
    md = ["# 中文原文索引", "", "> 自动提取供定位；数学文本仅用于检索，公式结构以 document.xml 和 math_objects.json 中的 OMML 为准。", ""]
    md += [f"**{p['id']} · 第{p['chapter']}章 · {p['role']}**\n\n{p['text']}\n" for p in paragraphs if p["text"].strip()]
    (DEST / "translation/source/中文原文索引.md").write_text("\n".join(md), encoding="utf-8")
    fig_source = ROOT / "outputs/paper_figures/latex_hd"
    figure_assets = []
    for asset in sorted(fig_source.iterdir()):
        if asset.suffix in {".pdf", ".png"}:
            target = DEST / "figures" / asset.name
            if target.exists():
                assert sha(target) == sha(asset), f"Existing figure differs: {target}; do not overwrite a revised asset"
            else:
                shutil.copy2(asset, target)
            figure_assets.append({"path": str(target.relative_to(DEST)),
                                  "original": str(asset.relative_to(ROOT)), "sha256": sha(asset),
                                  "terminology_review": "pending"})
    dump(DEST / "translation/source/figure_assets.json", figure_assets)
    assert hashes == {str(p.relative_to(ROOT)): sha(p) for p in protected if p.is_file()}
    summary = {"source": str(SOURCE.relative_to(ROOT)), "source_sha256": sha(SOURCE),
               "body_paragraphs": pindex, "table_count": len(tables), "math_object_count": len(maths),
               "display_equation_paragraphs": sum(p["role"] == "display_equation" for p in paragraphs),
               "alignment_units": len(ledger), "figure_assets_copied": len(figure_assets),
               "source_unchanged": True, "translation_started": False}
    dump(DEST / "translation/source/inventory.json", summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
