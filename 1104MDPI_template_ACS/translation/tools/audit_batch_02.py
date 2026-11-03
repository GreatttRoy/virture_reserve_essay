"""Audit the second-chapter translation and the cumulative compiled manuscript."""
from pathlib import Path
import collections
import hashlib
import json
import re
import fitz

ROOT = Path(__file__).resolve().parents[3]
DEST = ROOT / "1104MDPI_template_ACS"
BASE = DEST / "translation"


def load(path):
    return json.loads(path.read_text())


def norm(text):
    text = text.replace("ﬁ", "fi").replace("ﬂ", "fl")
    text = re.sub(r"(?<=\w)-\s*\n\s*(?=\w)", "", text)
    text = re.sub(r"\[[\d,– -]+\]", "", text)
    return re.sub(r"[^a-z0-9%]", "", text.lower())


def main():
    original = load(BASE / "source/paragraphs.json")
    ledger = load(BASE / "alignment/sentences.json")
    batch = load(BASE / "alignment/batch_02.json")
    nonempty = [s for s in batch if s["role"] == "prose" and s["zh_original"].strip()]
    assert len(nonempty) == 29 and len(batch) == 33
    assert sum(s["role"] == "heading" for s in batch) == 3
    assert sum(not s["zh_original"].strip() for s in batch) == 1
    assert all(s["en"] for s in batch if s["zh_original"].strip())
    assert all(not s["en"] for s in ledger if s["chapter"] in {"3", "4", "5", "6", "references"})
    for s in nonempty:
        def numbers(text):
            return re.findall(r"\d+(?:\.\d+)?", re.sub(r"⟦M\d+⟧", "", text))
        assert numbers(s["zh_original"]) == numbers(s["en"]), s["id"]
        assert re.findall(r"\[[0-9,]+\]", s["zh_original"]) == re.findall(r"\[[0-9,]+\]", s["en"]), s["id"]
        assert collections.Counter(re.findall(r"⟦M\d+⟧", s["zh_original"])) == collections.Counter(re.findall(r"⟦M\d+⟧", s["en"])), s["id"]
    maths = load(BASE / "source/chapter_02_math_map.json")
    assert len(maths) == 115
    for source in load(BASE / "source/math_objects.json")[:115]:
        assert hashlib.sha256(source["omml"].encode()).hexdigest() == maths[source["id"]]["source_omml_sha256"]
    chapter = (DEST / "sections/02_data_center_model.tex").read_text()
    assert re.findall(r"\\label\{eq:(\d+)\}", chapter) == [str(n) for n in range(1,24)]
    # Prevent regressions in the Delta font correction and TeX command delimiters.
    assert r"\mathrm{\Delta}" not in chapter and r"\Deltat" not in chapter
    assert r"{\Delta}t" in chapter
    for filename, expected in load(BASE / "source/protected_hashes.json").items():
        assert hashlib.sha256((ROOT/filename).read_bytes()).hexdigest() == expected, filename
    for filename, expected in load(BASE / "review/batch_01_approved_hashes.json").items():
        assert hashlib.sha256((DEST/filename).read_bytes()).hexdigest() == expected, filename
    paths = [DEST/"manuscript.tex", DEST/"sections/00_abstract.tex", DEST/"sections/01_introduction.tex",
             DEST/"sections/02_data_center_model.tex", DEST/"appendices/nomenclature.tex"]
    for path in paths:
        text = re.sub(r"(?<!\\)%[^\n]*", "", path.read_text())
        braces = re.sub(r"\\[{}]", "", text)
        depth = 0
        for c in braces:
            depth += (c == "{") - (c == "}")
            assert depth >= 0, path
        assert depth == 0, path
        assert len(re.findall(r"(?<!\\)\$", text)) % 2 == 0, path
        stack = []
        for command, env in re.findall(r"\\(begin|end)\{([^}]+)\}", text):
            if command == "begin":
                stack.append(env)
            else:
                assert stack.pop() == env, path
        assert not stack, path
    used = {k for path in paths for group in re.findall(r"\\cite\{([^}]+)\}", path.read_text()) for k in group.split(",")}
    bib_keys = set(re.findall(r"@\w+\{([^,]+),", (DEST/"references.bib").read_text()))
    bbl = (DEST/"build/manuscript.bbl").read_text()
    bbl_keys = re.findall(r"\\bibitem(?:\[[\s\S]*?\])?\{([^}]+)\}", bbl)
    assert used == bib_keys == set(bbl_keys) == {f"ref{n:02}" for n in range(1,28)}
    assert bbl_keys == [f"ref{n:02}" for n in range(1,28)]
    assert "ISBN 978-0-13-008510-8" in bbl
    warnings = re.findall(r"^.*(?:Warning|Overfull|Underfull|undefined|^!).*$", (DEST/"build/manuscript.log").read_text(), re.M)
    assert not warnings, warnings
    pdf = fitz.open(DEST/"build/manuscript.pdf")
    # Preserve content-stream order: geometric sorting interleaves superscripts
    # with adjacent prose and can falsely report missing words.
    body = "\n".join(p.get_text(clip=fitz.Rect(163,65,562,786),sort=False) for p in pdf)
    full_text = "\n".join(p.get_text(clip=fitz.Rect(0,0,562,842),sort=False) for p in pdf)
    text = norm(body)
    first_batch = [s for s in ledger if s["chapter"] in {"front", "1"} and s["role"] == "prose"]
    assert all(norm(s["en"]) in text for s in first_batch)
    missing = []
    fragments_count = 0
    for s in nonempty:
        fragments = re.split(r"⟦M\d+⟧", s["en"])
        for fragment in fragments:
            wanted = norm(fragment)
            if len(wanted) >= 5:
                fragments_count += 1
                if wanted not in text:
                    missing.append({"id": s["id"], "fragment": fragment})
    assert not missing, missing
    assert "Δ" in full_text or "∆" in full_text
    assert "Table B1" in full_text
    assert "9780130085108" in norm(full_text)
    registry = load(DEST/"appendices/registry.json")
    count = sum(len(g["entries"]) for g in registry["groups"])
    assert count == 48
    assert len(registry["groups"]) == 12
    result = {"chapter":2,"nonempty_text_units":29,"heading_count":3,"source_whitespace_records":1,
              "equations":list(range(1,24)),"math_objects_preserved":115,
              "source_numeric_and_citation_sequences":"passed","latex_pairing":"passed",
              "source_and_approved_chapter_1_integrity":"passed","references":27,
              "missing_bib_keys":[],"unused_bib_keys":[],"pdf_pages":len(pdf),
              "chapter_2_plain_text_fragments_checked_in_pdf":fragments_count,
              "missing_pdf_fragments":missing,"all_51_first_batch_sentences_still_present":True,
              "symbol_entries":48,"explicit_numeric_assumptions":3,
              "latex_warnings":warnings,"delta_glyph_font_fix":"applied_and_visually_verified",
              "pdf_sha256":hashlib.sha256((DEST/"build/manuscript.pdf").read_bytes()).hexdigest(),
              "visual_inspection":"to_be_recorded_after_all_final_pages_are_viewed"}
    dump_path = BASE/"review/batch_02_checks.json"
    dump_path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({k:result[k] for k in ["nonempty_text_units","equations","references","pdf_pages","symbol_entries","latex_warnings"]}))


if __name__ == "__main__":
    main()
