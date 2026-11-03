"""Translate only the approved second chapter and extend the nomenclature.

Math is read from Pandoc's conversion of the original OOXML, retaining the raw
conversion and original OMML alongside typographic normalization records.
"""
from pathlib import Path
import collections
import hashlib
import json
import re
from build_batch_01 import latex, tex_sentence

ROOT = Path(__file__).resolve().parents[3]
DEST = ROOT / "1104MDPI_template_ACS"
BASE = DEST / "translation"


def load(path):
    return json.loads(path.read_text())


def dump(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def math_map():
    converted = []
    def walk(node):
        if isinstance(node, dict):
            if node.get("t") == "Math":
                converted.append(node["c"][1])
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)
    walk(load(BASE / "source/pandoc_source.json"))
    original = load(BASE / "source/math_objects.json")
    assert len(converted) == len(original) == 366
    assert converted[:5] == ["i", "j", "i", "u", "U_{i}"]
    mapping = {}
    for source, raw in zip(original[:115], converted[:115]):
        text = raw.strip()
        changes = []
        if re.search(r"\\\s*$", text):
            text = re.sub(r"\\\s*$", "", text).rstrip()
            changes.append("Removed trailing escaped space from inline math")
        if r"\mathcal{\in E}" in text:
            text = text.replace(r"\mathcal{\in E}", r"\in\mathcal{E}")
            changes.append("Math font scope normalized: membership sign outside calligraphic E; same symbol and relation")
        if "，" in text:
            text = text.replace("，", r",\quad ")
            changes.append("Chinese comma replaced by English math punctuation and spacing")
        if r"\mathrm{\Delta}" in text:
            text = text.replace(r"\mathrm{\Delta}", r"{\Delta}")
            changes.append("Removed redundant mathrm wrapper around Delta to avoid a missing glyph in the MDPI font setup")
        if text.startswith(r"\begin{array}{r}") and text.endswith(r"\end{array}"):
            text = text[len(r"\begin{array}{r}"):-len(r"\end{array}")].strip()
            changes.append("Removed single-row array wrapper only")
        if source["id"] == "M0109":
            old = r"\max_{\begin{array}{r}" + "\n" + r"u \rightarrow v,t \\" + "\n" + r"u,v:(u,v) \in \mathcal{E}_{m}" + "\n" + r"\end{array}}"
            assert old in text
            text = text.replace(old, r"\max_{\substack{y_{u\rightarrow v,t}\\(u,v)\in\mathcal{E}_m}}", 1)
            changes.append("User-authorized correction: specify migration rate y as the maximization variable while retaining the consortium path condition")
        if source["id"] == "M0113":
            assert text == r"q_{v,t}"
            text = r"y_{u\rightarrow v,t}"
            changes.append("User-authorized correction: replace q with the migration-rate symbol in the explanation after Eq. 23")
        assert not re.search(r"[\u4e00-\u9fff]", text)
        mapping[source["id"]] = {"latex": text, "raw_pandoc_latex": raw,
                                  "source_locator": source["locator"],
                                  "source_omml_sha256": hashlib.sha256(source["omml"].encode()).hexdigest(),
                                  "typographic_changes": changes}
    dump(BASE / "source/chapter_02_math_map.json", mapping)
    return mapping


def render(text, mapping):
    text = tex_sentence(text)
    # Every parenthesized number in this chapter's prose is an equation reference.
    text = re.sub(r"\((\d+)\)", lambda m: r"\eqref{eq:" + m[1] + "}", text)
    return re.sub(r"⟦(M\d+)⟧", lambda m: "$" + mapping[m[1]]["latex"] + "$", text)


def extend_references():
    originals = {int(re.match(r"\[(\d+)\]", p["text"])[1]): p for p in load(BASE / "source/paragraphs.json")
                 if p["role"] == "reference"}
    specs = [
        (25, "book", {"author": "Palais, J. C.", "title": "{Fiber Optic Communications}", "edition": "5th",
                       "publisher": "Pearson/Prentice Hall", "address": "Upper Saddle River, NJ, USA", "year": "2005",
                       "isbn": "978-0-13-008510-8", "note": "ISBN 978-0-13-008510-8"}),
        (26, "article", {"author": "Chen, M. and Gao, C. and Shahidehpour, M. and Li, Z.",
                          "title": "{Incentive-Compatible Demand Response for Spatially Coupled Internet Data Centers in Electricity Markets}",
                          "journal": "IEEE Trans. Smart Grid", "year": "2021", "volume": "12", "pages": "3056--3069",
                          "doi": "10.1109/TSG.2021.3053433"}),
        (27, "article", {"author": "Chen, M. and others",
                          "title": "{Aggregated Model of Data Network for the Provision of Demand Response in Generation and Transmission Expansion Planning}",
                          "journal": "IEEE Trans. Smart Grid", "year": "2021", "volume": "12", "pages": "512--523",
                          "doi": "10.1109/TSG.2020.3015475"}),
    ]
    path = DEST / "references.bib"
    base = path.read_text()
    base = re.sub(r"^@(?:book|article)\{ref(?:25|26|27),\n.*?^}\n\s*", "", base, flags=re.M|re.S).rstrip()
    entries, manifest = [], []
    for number, kind, fields in specs:
        original = originals[number]
        assert fields["title"].strip("{}") in original["text"]
        assert fields["year"] in original["text"]
        if "doi" in fields:
            assert fields["doi"] in original["text"]
            assert fields["pages"].replace("--", "–") in original["text"]
        entry = [f"@{kind}{{ref{number:02},"]
        entry += [f"  {key} = {{{value}}}," for key,value in fields.items()]
        entry += ["}", ""]
        entries.append("\n".join(entry))
        manifest.append({"key": f"ref{number:02}", "source_locator": original["id"],
                         "original_entry": original["text"], "fields": fields,
                         "verification": "checked_against_specified_word_only_not_externally_verified"})
    path.write_text(base + "\n\n" + "\n".join(entries))
    dump(BASE / "source/batch_02_reference_map.json", manifest)


def nomenclature():
    entries = []
    for line in (DEST / "appendices/chapter_02_symbols.txt").read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        primary, secondary, symbol, definition, unit, locator, occurrence, note = line.split("|")
        entries.append({"primary": primary, "secondary": secondary, "symbol_latex": symbol,
                        "definition_en": definition, "unit": unit, "first_source_locator": locator,
                        "first_occurrence": occurrence, "chapter": "2", "notes": note})
    registry = load(DEST / "appendices/registry.json")
    for group in registry["groups"]:
        prior = [e for e in group["entries"] if e.get("chapter") != "2"]
        group["entries"] = prior + [e for e in entries if e["primary"] == group["primary"] and e["secondary"] == group["secondary"]]
    registry["status"] = "chapter_2_entries_prepared_for_user_review"
    registry.setdefault("reviewed_batches", {})["batch_02"] = {"chapter": "2", "symbol_entries": len(entries),
                                                              "status": "awaiting_user_review"}
    dump(DEST / "appendices/registry.json", registry)
    names = {"集合与索引": "Sets and Indices", "参数": "Parameters", "变量": "Variables",
             "数据中心": "Data Centers", "电网与备用": "Power Grid and Reserve",
             "市场交易与成本": "Market Transactions and Costs", "不确定性与求解算法": "Uncertainty and Solution Algorithms"}
    out = ["% Symbol definitions newly compiled from the approved source, through Chapter 2.",
           r"\appendixtitles{yes}", r"\appendixstart", r"\appendix",
           r"\section{Nomenclature}", r"\label{app:nomenclature}",
           "The unit 1 denotes a dimensionless index or set; Length and Time denote dimensions where a consistent calculation unit is not specified in Section 2.", ""]
    for primary in registry["primary_groups"]:
        out += [r"\subsection{" + names[primary] + "}", ""]
        for secondary in registry["secondary_groups"]:
            subset = [e for e in entries if e["primary"] == primary and e["secondary"] == secondary]
            if not subset:
                continue
            out += [r"\subsubsection{" + names[secondary] + "}"]
            for offset in range(0, len(subset), 9):
                chunk = subset[offset:offset+9]
                caption = f"{names[primary]} for {names[secondary].lower()}"
                if offset:
                    caption += " (continued)"
                out += [r"\begin{table}[H]", r"\small", r"\caption{" + caption + ".}",
                        r"\begin{adjustwidth}{-\extralength}{0cm}",
                        r"\begin{tabularx}{\fulllength}{@{}p{0.21\fulllength}Xp{0.16\fulllength}p{0.105\fulllength}@{}}",
                        r"\toprule", r"\textbf{Symbol} & \textbf{Definition} & \textbf{Unit} & \textbf{First use}\\", r"\midrule"]
                for e in chunk:
                    out.append("$" + e["symbol_latex"] + "$ & " + e["definition_en"] + " & " + e["unit"] + " & " + e["first_occurrence"] + r"\\")
                out += [r"\bottomrule", r"\end{tabularx}", r"\end{adjustwidth}", r"\end{table}", ""]
    out += [r"\section{Numerical Parameter Values}", r"\label{app:parameter-values}",
            r"\setcounter{table}{0}", r"\renewcommand{\thetable}{B\arabic{table}}",
            r"\subsection{Data Centers}", r"\begin{table}[H]", r"\small",
            r"\caption{Numerical assumptions explicitly stated in Section 2.}",
            r"\begin{adjustwidth}{-\extralength}{0cm}",
            r"\begin{tabularx}{\fulllength}{@{}p{0.30\fulllength}p{0.13\fulllength}Xp{0.105\fulllength}@{}}",
            r"\toprule", r"\textbf{Quantity} & \textbf{Value} & \textbf{Context} & \textbf{Source}\\", r"\midrule",
            r"Data volume per task & 1 GB & Parallel task data transmission and execution. & Sec.~2.1\\",
            r"Optical-fiber propagation speed factor & 0.69 & Multiplier of the speed of light in Equation~(6). & Sec.~2.1\\",
            r"Approximate refractive index & 1.45 & Used to estimate the propagation speed factor. & Sec.~2.1\\",
            r"\bottomrule", r"\end{tabularx}", r"\end{adjustwidth}", r"\end{table}", ""]
    (DEST / "appendices/nomenclature.tex").write_text("\n".join(out))
    return len(entries)


def main():
    assert load(BASE / "terminology_approval.json")["status"] == "approved"
    mapping = math_map()
    ledger = load(BASE / "alignment/sentences.json")
    translated = load(BASE / "alignment/batch_02_translations.json")
    selected = [s for s in ledger if s["chapter"] == "2"]
    assert set(translated) == {s["id"] for s in selected}
    for s in selected:
        target = translated[s["id"]]
        assert collections.Counter(re.findall(r"⟦M\d+⟧", s["zh_original"])) == collections.Counter(re.findall(r"⟦M\d+⟧", target)), s["id"]
        def numbers(text):
            return re.findall(r"\d+(?:\.\d+)?", re.sub(r"⟦M\d+⟧", "", text))
        if s["role"] != "heading":
            assert numbers(s["zh_original"]) == numbers(target), s["id"]
        s["en"] = target
        s["status"] = "translated_awaiting_user_review" if s["zh_original"].strip() else "source_whitespace_not_a_sentence"
    # Record first-batch acceptance without changing any accepted English text.
    for s in ledger:
        if s["chapter"] in {"front", "1"}:
            s["status"] = "approved_by_user"
    dump(BASE / "alignment/sentences.json", ledger)
    dump(BASE / "alignment/batch_02.json", selected)
    by_paragraph = collections.defaultdict(list)
    for s in selected:
        by_paragraph[s["source_locator"]].append(s)
    paragraphs = [p for p in load(BASE / "source/paragraphs.json") if p["chapter"] == "2"]
    out = ["% Chapter 2 only. English follows the source sentence by sentence.", ""]
    report = ["# 第2章逐句中英对照与公式映射", "", "> 29个非空文字单元、3个标题、23个公式。P0054-S02仅含空格，不计为原文句子。", "",
              "中文保持原稿；式(23)决策变量、式后释义和D的定义按用户指示修订，其余疑点保留。数学占位符的原始OMML与LaTeX转换见 source/chapter_02_math_map.json。", ""]
    for p in paragraphs:
        if p["role"] == "empty":
            continue
        if p["role"] == "display_equation":
            number = int(re.search(r"\((\d+)\)\s*$", p["text"])[1])
            mid, = p["math_ids"]
            out += [f"% {p['id']} / {mid}", r"\begin{equation}", r"\label{eq:" + str(number) + "}",
                    mapping[mid]["latex"], r"\end{equation}", ""]
            report += [f"## {p['id']} · 公式({number}) · {mid}", "", "```latex", mapping[mid]["latex"], "```", ""]
        elif p["role"] == "heading":
            s, = by_paragraph[p["id"]]
            cmd = ["section", "subsection", "subsubsection"][p["outline_level"]]
            out += [f"% {s['id']}", "\\" + cmd + "{" + latex(s["en"]) + "}"]
            if p["outline_level"] == 0:
                out += [r"\label{sec:data-center-model}"]
            out.append("")
            report += [f"## {s['id']}", "", "中文：" + s["zh_original"], "", "英文：" + s["en"], ""]
        else:
            for s in by_paragraph[p["id"]]:
                if not s["zh_original"].strip():
                    continue
                out += [f"% {s['id']}", render(s["en"], mapping)]
                zh = re.sub(r"⟦(M\d+)⟧", lambda m: "$"+(r"q_{v,t}" if m[1] == "M0113" else mapping[m[1]]["latex"])+"$", s["zh_original"])
                en = re.sub(r"⟦(M\d+)⟧", lambda m: "$"+mapping[m[1]]["latex"]+"$", s["en"])
                report += [f"## {s['id']}", "", "中文：" + zh, "", "英文：" + en, ""]
            out.append("")
    (DEST / "sections/02_data_center_model.tex").write_text("\n".join(out))
    (BASE / "alignment/第2章逐句对照.md").write_text("\n".join(report))
    extend_references()
    count = nomenclature()
    for filename, expected in load(BASE / "source/protected_hashes.json").items():
        assert hashlib.sha256((ROOT/filename).read_bytes()).hexdigest() == expected, filename
    for filename, expected in load(BASE / "review/batch_01_approved_hashes.json").items():
        assert hashlib.sha256((DEST/filename).read_bytes()).hexdigest() == expected, filename
    print(f"Generated Chapter 2: 29 nonempty text units, 3 headings, 23 equations, 115 math objects; {count} symbol entries.")


if __name__ == "__main__":
    main()
