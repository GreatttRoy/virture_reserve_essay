"""Generate the approved abstract/introduction batch and sentence audit.

Run from any directory; compile from 1104MDPI_template_ACS with latexmk.
No chapter beyond Introduction is translated or added here.
"""
from pathlib import Path
import collections
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[3]
DEST = ROOT / "1104MDPI_template_ACS"
BASE = DEST / "translation"


def load(path):
    return json.loads(path.read_text())


def dump(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def latex(text):
    return "".join({"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$",
                    "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}",
                    "^": r"\textasciicircum{}", "–": "--", "—": "---"}.get(c, c) for c in text)


def citations(text):
    return re.findall(r"\[([0-9,\s]+)\]", text)


def tex_sentence(text):
    def cite(match):
        return "~\\cite{" + ",".join(f"ref{int(x):02}" for x in match.group(1).split(",")) + "}"
    return re.sub(r"\s*\[([0-9,\s]+)\]", cite, latex(text)).replace("et al.", "et~al.")


ARTICLES = [
    (1, "Methodologies to Determine Operating Reserves Due to Increased Wind Power", "IEEE Trans. Sustain. Energy", "2012", "3", "713--723"),
    (2, "A Review of Models for Energy System Flexibility Requirements and Potentials Using the New FLEXBLOX Taxonomy", "Renew. Sustain. Energy Rev.", "2023", "184", "113570"),
    (3, "Opening of Ancillary Service Markets to Distributed Energy Resources: A Review", "Energies", "2023", "16", "2814"),
    (4, "Delivering Ancillary Services with Data Centres", "Sustain. Comput. Inform. Syst.", "2013", "3", "172--182"),
    (5, "Frequency Regulation Service Provision in Data Center with Computational Flexibility", "Appl. Energy", "2019", "251", "113304"),
    (6, "Assessments of Data Centers for Provision of Frequency Regulation", "Appl. Energy", "2020", "277", "115621"),
    (7, "Flexible Data Centers Reduce Power System Costs but Can Increase Emissions", "iScience", "2026", "29", "116497"),
    (8, "Carbon Management of Multi-Datacenter Based on Spatio-Temporal Task Migration", "IEEE Trans. Cloud Comput.", "2023", "11", "1078--1090"),
    (9, "Using Geographic Load Shifting to Reduce Carbon Emissions", "Electr. Power Syst. Res.", "2022", "212", "108586"),
    (10, "Spatio-Temporal Load Migration Potential of Data Centers: Evaluation and Application", "Front. Energy Res.", "2023", "11", "1289275"),
    (11, "Energy and Network Aware Workload Management for Geographically Distributed Data Centers", "IEEE Trans. Sustain. Comput.", "2022", "7", "400--413"),
    (12, "Coordinated Optimal Scheduling of Integrated Energy System for Data Center Based on Computing Load Shifting", "Energy", "2023", "267", "126585"),
    (13, "Intra-Day Optimal Power Flow Considering Flexible Workload Scheduling of IDCs", "Energy Rep.", "2023", "9", "1149--1159"),
    (14, "Evaluating the Dispatchable Capacity of Cross-Regional Data Center Clusters Toward Power System Operation", "IEEE Trans. Smart Grid", "2026", "17", "1180--1193"),
    (15, "Internet Data Centers Participating in Electricity Network Transition Considering Carbon-Oriented Demand Response", "Appl. Energy", "2023", "329", "120305"),
    (17, "Data Center and Load Aggregator Coordination towards Electricity Demand Response", "Sustain. Comput. Inform. Syst.", "2024", "42", "100957"),
    (18, "Distributed Economic Dispatch in Power Networks Incorporating Data Center Flexibility", "IEEE Trans. Sustain. Comput.", "2025", "10", "768--783"),
    (19, "Gaussian Process-Based Bilevel Optimization with Critical Load Restoration for System Resilience Improvement through Data Centers-to-Grid Scheme", "Sustain. Energy Grids Netw.", "2023", "34", "101007"),
    (21, "Optimal Bidding Strategy for Virtual Power Plant Participating in Combined Electricity and Ancillary Services Market Considering Dynamic Demand Response Price and Integrated Consumption Satisfaction", "Energy", "2023", "284", "128592"),
    (22, "Optimal Self-Scheduling for a Multi-Energy Virtual Power Plant Providing Energy and Reserve Services under a Holistic Market Framework", "Energy", "2023", "278", "127903"),
    (23, "Robust Bidding Strategy for Multi-Energy Virtual Power Plant in Peak-Regulation Ancillary Service Market Considering Uncertainties", "Int. J. Electr. Power Energy Syst.", "2023", "151", "109101"),
    (24, "Incentivizing the Spatiotemporal Flexibility of Data Centers Toward Power System Coordination", "IEEE Trans. Netw. Sci. Eng.", "2023", "10", "1766--1778"),
]
CONFERENCES = [
    (16, "Conductor: A Collaboration Framework for Multi-Data-Center Demand Response", "2024", "Proceedings of the 2024 IEEE 15th International Green and Sustainable Computing Conference (IGSC)", "Austin, TX, USA", "2--3 November 2024", "22--28"),
    (20, "Strategic Data Center Load Shifting: Implications for Market Efficiency and Transmission Value", "2026", "Proceedings of the 2026 IEEE Power & Energy Society General Meeting (PESGM)", "Montreal, QC, Canada", "19--23 July 2026", "1--5"),
]


def bibliography(paragraphs):
    refs = {int(re.match(r"\[(\d+)\]", p["text"]).group(1)): p for p in paragraphs if p["role"] == "reference"}
    entries, manifest = {}, []
    for number, title, journal, year, volume, pages in ARTICLES:
        text = refs[number]["text"]
        assert title in text and journal in text and year in text and pages.replace("--", "–") in text
        authors = re.sub(r"^\[\d+\]\s*", "", text[:text.index(title)]).strip().replace("; ", " and ")
        authors = re.sub(r"(?<=[A-Z])\.(?=[A-Z])", ". ", authors)
        doi = re.search(r"https://doi.org/([^\s]+)", text).group(1).rstrip(".")
        fields = {"author": authors, "title": "{" + title + "}", "journal": journal,
                  "year": year, "volume": volume, "pages": pages, "doi": doi}
        entries[number] = ("article", fields)
    for number, title, year, booktitle, address, date, pages in CONFERENCES:
        text = refs[number]["text"]
        assert title in text and year in text and booktitle in text and address in text
        assert date.replace("--", "–") in text and pages.replace("--", "–") in text
        authors = re.sub(r"^\[\d+\]\s*", "", text[:text.index(title)]).strip().replace("; ", " and ")
        authors = re.sub(r"(?<=[A-Z])\.(?=[A-Z])", ". ", authors)
        doi = re.search(r"https://doi.org/([^\s]+)", text).group(1).rstrip(".")
        entries[number] = ("inproceedings", {"author": authors, "title": "{" + title + "}", "year": year,
                                            "booktitle": booktitle.removeprefix("Proceedings of the "), "address": address, "note": date,
                                            "pages": pages, "doi": doi})
    lines = ["% Source: specified 1104 Word manuscript only; entries 1--24 used in batch 01.",
             "% Do not replace these keys with entries from older manuscripts.", ""]
    for number in sorted(entries):
        kind, fields = entries[number]
        lines.append(f"@{kind}{{ref{number:02},")
        for field, value in fields.items():
            # Protect title capitalization with braces, but escape literal TeX specials.
            value = value.replace("&", r"\&").replace("%", r"\%")
            lines.append(f"  {field} = {{{value}}},")
        lines += ["}", ""]
        manifest.append({"source_number": number, "source_locator": refs[number]["id"], "key": f"ref{number:02}",
                         "original_entry": refs[number]["text"], "fields": fields,
                         "verification": "checked_against_specified_word_only_not_externally_verified"})
    (DEST / "references.bib").write_text("\n".join(lines), encoding="utf-8")
    dump(BASE / "source/batch_01_reference_map.json", manifest)


def main():
    progress_path = BASE / "progress.json"
    if progress_path.exists():
        progress = load(progress_path)
        if any(b["chapter"] >= 2 and b["status"] != "not_started" for b in progress.get("batches", [])):
            raise RuntimeError("Later chapters are active; use their batch builder instead of overwriting the approved first batch and its bibliography.")
    approval = load(BASE / "terminology_approval.json")
    assert approval["status"] == "approved"
    original = load(BASE / "source/paragraphs.json")
    ledger = load(BASE / "alignment/sentences.json")
    translations = load(BASE / "alignment/batch_01_translations.json")
    batch = [s for s in ledger if s["chapter"] in {"front", "1"}]
    assert set(translations) == {s["id"] for s in batch}
    originals = {p["id"]: p for p in original}
    for s in batch:
        target = translations[s["id"]]
        assert citations(target) == citations(s["zh_original"]), s["id"]
        # Numerals in first-batch prose have no units needing conversion.
        assert re.findall(r"\d+(?:\.\d+)?", target) == re.findall(r"\d+(?:\.\d+)?", s["zh_original"]) or s["role"] == "heading", s["id"]
        assert not re.search(r"[\u4e00-\u9fff]", target)
        s["en"] = target
        s["status"] = "translated_awaiting_user_review"
    dump(BASE / "alignment/sentences.json", ledger)
    dump(BASE / "alignment/batch_01.json", batch)
    grouped = collections.defaultdict(list)
    for sentence in batch:
        grouped[sentence["source_locator"]].append(sentence)
    abstract = ["% Batch 01: five source sentences; one target sentence per source ID.", r"\abstract{%"]
    for s in batch:
        if s["chapter"] == "front" and s["role"] == "prose":
            abstract += [f"% {s['id']}", tex_sentence(s["en"])]
    abstract += ["}", ""]
    (DEST / "sections/00_abstract.tex").write_text("\n".join(abstract))
    chapter = ["% Batch 01: Introduction only. Each source sentence has a stable ID.", ""]
    for pid, sentences in grouped.items():
        source = originals[pid]
        if source["chapter"] != "1":
            continue
        if source["role"] == "heading":
            level = source["outline_level"]
            command = ["section", "subsection", "subsubsection"][level]
            chapter += [f"% {sentences[0]['id']}", "\\" + command + "{" + latex(sentences[0]["en"]) + "}"]
            if level == 0:
                chapter += [r"\label{sec:introduction}"]
        else:
            for s in sentences:
                chapter += [f"% {s['id']}", tex_sentence(s["en"])]
        chapter.append("")
    (DEST / "sections/01_introduction.tex").write_text("\n".join(chapter))
    frontmatter_path = BASE / "frontmatter.json"
    frontmatter_note = "题名、关键词已按用户随后提供的英文填入模板，见 frontmatter.json；作者信息未提供。" if frontmatter_path.exists() else "题名、关键词及作者信息在指定Word中缺失，未补写。"
    md = ["# 摘要与第1章逐句中英对照", "", "> 51句正文逐句对应，另含8个标题；原中文保持指定Word原样。英文采用用户确认术语。", "",
          frontmatter_note + "后续章节未开始翻译。", ""]
    for s in batch:
        md += [f"## {s['id']}", "", f"中文：{s['zh_original']}", "", f"英文：{s['en']}", ""]
    (BASE / "alignment/摘要与第1章逐句对照.md").write_text("\n".join(md))
    bibliography(original)
    # This batch has no mathematical symbols, numerical parameter tables, or figures.
    registry_path = DEST / "appendices/registry.json"
    registry = load(registry_path)
    registry["reviewed_batches"] = {"batch_01": {"chapters": ["front", "1"], "math_symbols": 0,
                                               "numeric_parameter_tables": 0, "status": "no_entries_required"}}
    dump(registry_path, registry)
    # Validate originals after generating all text outputs.
    for path, expected in load(BASE / "source/protected_hashes.json").items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest() == expected, path
    print(f"Generated {len(batch)} aligned units, including 51 prose sentences and 8 headings; 24 bibliography entries.")


if __name__ == "__main__":
    main()
