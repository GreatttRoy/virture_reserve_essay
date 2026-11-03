"""Check first-batch coverage, references, source integrity, and compiled output."""
from pathlib import Path
import collections
import hashlib
import json
import re
import fitz

ROOT = Path(__file__).resolve().parents[3]
DEST = ROOT / "1104MDPI_template_ACS"
BASE = DEST / "translation"


def read(path):
    return json.loads(path.read_text())


def pdf_norm(text):
    text = text.replace("ﬁ", "fi").replace("ﬂ", "fl")
    text = re.sub(r"(?<=\w)-\s*\n\s*(?=\w)", "", text)
    text = re.sub(r"\[[\d,– -]+\]", "", text)
    return re.sub(r"[^a-z0-9%]", "", text.lower())


def main():
    ledger = read(BASE / "alignment/sentences.json")
    batch = read(BASE / "alignment/batch_01.json")
    expected = [s for s in ledger if s["chapter"] in {"front", "1"}]
    assert [s["id"] for s in batch] == [s["id"] for s in expected]
    prose = [s for s in batch if s["role"] == "prose"]
    assert len(prose) == 51 and len(batch) == 59
    assert all(s["en"] for s in batch)
    assert all(not s["en"] for s in ledger if s["chapter"] not in {"front", "1"})
    numeric = []
    for s in prose:
        assert re.findall(r"\d+(?:\.\d+)?", s["zh_original"]) == re.findall(r"\d+(?:\.\d+)?", s["en"]), s["id"]
        numeric += re.findall(r"\d+(?:\.\d+)?%", s["en"])
    tex_paths = [DEST / "manuscript.tex", DEST / "sections/00_abstract.tex", DEST / "sections/01_introduction.tex"]
    for path in tex_paths:
        text = re.sub(r"(?<!\\)%[^\n]*", "", path.read_text())
        braces = re.sub(r"\\[{}]", "", text)
        depth = 0
        for c in braces:
            depth += (c == "{") - (c == "}")
            assert depth >= 0, path
        assert depth == 0, path
        stack = []
        for command, env in re.findall(r"\\(begin|end)\{([^}]+)\}", text):
            if command == "begin":
                stack.append(env)
            else:
                assert stack.pop() == env, path
        assert not stack, path
        assert text.count("$") == 0  # This batch has no mathematical expressions.
    tex = "\n".join(p.read_text() for p in tex_paths)
    used = {k for group in re.findall(r"\\cite\{([^}]+)\}", tex) for k in group.split(",")}
    bib_keys = set(re.findall(r"@\w+\{([^,]+),", (DEST / "references.bib").read_text()))
    bbl_keys = re.findall(r"\\bibitem(?:\[[\s\S]*?\])?\{([^}]+)\}", (DEST / "build/manuscript.bbl").read_text())
    assert used == bib_keys == set(bbl_keys) == {f"ref{n:02}" for n in range(1,25)}
    assert bbl_keys == [f"ref{n:02}" for n in range(1,25)]
    for path, expected_hash in read(BASE / "source/protected_hashes.json").items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == expected_hash, path
    # Check all exact user-controlled phrases in their corresponding source sentences.
    term_rules = {"联合报价": "joint bidding", "新能源": "renewable energy",
                  "可再生能源": "renewable energy", "任务转移": "task migration",
                  "备用成本": "reserve offer cost", "联合出清成本": "joint clearing cost"}
    term_checks = []
    for s in prose:
        for zh, en in term_rules.items():
            if zh in s["zh_original"]:
                lower = s["en"].lower()
                match = en in lower
                grammatical_form = (zh == "任务转移" and re.search(r"\bmigrat(?:e|es|ed|ing)\b", lower)
                                    and re.search(r"\btasks?\b", lower))
                assert match or grammatical_form, (s["id"], en)
                term_checks.append({"id": s["id"], "zh": zh, "expected": en, "passed": True,
                                    "match": "preferred_phrase" if match else "grammatical_verb_form"})
    document = fitz.open(DEST / "build/manuscript.pdf")
    # Discard line-number and publication-note columns before checking text coverage.
    body_text = "\n".join(p.get_text(clip=fitz.Rect(163,65,562,786), sort=True) for p in document)
    rendered = pdf_norm(body_text)
    missing = [s["id"] for s in prose if pdf_norm(s["en"]) not in rendered]
    assert not missing, missing
    full_text = "\n".join(p.get_text() for p in document)
    assert "en1010000" not in full_text
    assert "Proceedings of the Proceedings" not in full_text
    log = (DEST / "build/manuscript.log").read_text()
    warnings = re.findall(r"^.*(?:Warning|Overfull|Underfull|undefined).*$", log, re.M)
    assert not warnings, warnings
    abstract = " ".join(s["en"] for s in prose if s["chapter"] == "front")
    results = {"batch": "01", "source_sentence_count": 51, "translated_sentence_count": 51,
               "heading_count": 8, "missing_translations": [], "extra_translations": [],
               "abstract_word_count_regex": len(re.findall(r"\b[\w-]+\b", abstract)),
               "exact_numeric_preservation": True, "percentages": numeric,
               "citation_keys": sorted(used), "missing_bib_keys": [], "unused_bib_keys": [],
               "bbl_number_order_matches_original": True, "latex_environment_braces_checks": "passed",
               "source_integrity": "passed", "user_controlled_term_checks": term_checks,
               "later_chapters_untranslated": True, "pdf_page_count": len(document),
               "all_51_sentences_present_in_pdf": True, "latex_warnings": warnings,
               "template_example_doi_suppressed": True,
               "visual_inspection": "recorded_separately_in_batch_review_report",
               "pdf_sha256": hashlib.sha256((DEST / "build/manuscript.pdf").read_bytes()).hexdigest()}
    (BASE / "review/batch_01_checks.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({k:results[k] for k in ["source_sentence_count", "translated_sentence_count", "heading_count",
                                            "pdf_page_count", "all_51_sentences_present_in_pdf", "latex_warnings"]}))


if __name__ == "__main__":
    main()
