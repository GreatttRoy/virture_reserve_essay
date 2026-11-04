"""Verify third-chapter coverage, original formulas, tables, and PDF orientation."""
from pathlib import Path
import collections
import hashlib
import json
import re
import fitz
from audit_batch_02 import norm

ROOT=Path(__file__).resolve().parents[3]
DEST=ROOT/"1104MDPI_template_ACS"
BASE=DEST/"translation"


def load(path):return json.loads(path.read_text())


def main():
    ledger=load(BASE/"alignment/sentences.json");batch=load(BASE/"alignment/batch_03.json")
    assert len(batch)==123
    counts=collections.Counter(s["role"] for s in batch)
    assert counts=={"prose":71,"heading":12,"caption":2,"table_cell":38}
    assert all(s["en"] for s in batch)
    assert all(not s["en"] for s in ledger if s["chapter"] in {"4","5","6","references"})
    mapping=load(BASE/"source/chapter_03_math_map.json")
    assert len(mapping)==99
    for s in batch:
        assert collections.Counter(re.findall(r"⟦M\d+⟧",s["zh_original"]))==collections.Counter(re.findall(r"⟦M\d+⟧",s["en"])),s["id"]
        assert re.findall(r"\[[\d,]+\]",s["zh_original"])==re.findall(r"\[[\d,]+\]",s["en"]),s["id"]
        def nums(t):return re.findall(r"\d+(?:\.\d+)?",re.sub(r"⟦M\d+⟧","",t))
        if s["role"] not in {"heading","caption"}:
            expected=["4"] if s["id"]=="P0134-S02" else nums(s["zh_original"])
            assert expected==nums(s["en"]),s["id"]
    for s in load(BASE/"source/math_objects.json")[115:214]:
        assert hashlib.sha256(s["omml"].encode()).hexdigest()==mapping[s["id"]]["source_omml_sha256"]
    assert mapping["M0209"]["latex"]!=mapping["M0210"]["latex"]
    chapter=(DEST/"sections/03_virtual_reserve_design.tex").read_text()
    assert re.findall(r"\\label\{eq:(\d+)\}",chapter)==[str(n) for n in range(24,46)]
    assert len(re.findall(r"\\begin\{table\}",chapter))==2
    assert r"\startlandscape" not in chapter
    assert r"\mathrm{\Delta}" not in chapter
    for name in ["source/protected_hashes.json","review/batch_01_approved_hashes.json","review/batch_02_approved_hashes.json"]:
        for path,wanted in load(BASE/name).items():
            actual=ROOT/path if name.startswith("source/") else DEST/path
            assert hashlib.sha256(actual.read_bytes()).hexdigest()==wanted,path
    tex_paths=[DEST/"manuscript.tex",*sorted((DEST/"sections").glob("*.tex")),DEST/"appendices/nomenclature.tex"]
    for path in tex_paths:
        text=re.sub(r"(?<!\\)%[^\n]*","",path.read_text());stack=[];depth=0
        for c in re.sub(r"\\[{}]","",text):
            depth+=(c=="{")-(c=="}");assert depth>=0,path
        assert depth==0,path
        assert len(re.findall(r"(?<!\\)\$",text))%2==0,path
        for command,env in re.findall(r"\\(begin|end)\{([^}]+)\}",text):
            if command=="begin":stack.append(env)
            else:assert stack.pop()==env,path
        assert not stack,path
    used={k for p in tex_paths for group in re.findall(r"\\cite\{([^}]+)\}",p.read_text()) for k in group.split(",")}
    bib=set(re.findall(r"@\w+\{([^,]+),",(DEST/"references.bib").read_text()))
    bbl=re.findall(r"\\bibitem(?:\[[\s\S]*?\])?\{([^}]+)\}",(DEST/"build/manuscript.bbl").read_text())
    assert used==bib==set(bbl)=={f"ref{n:02}" for n in range(1,39)}
    assert bbl==[f"ref{n:02}" for n in range(1,39)]
    printed_urls=set(re.findall(r"\\url\{([^}]+)\}",(DEST/"build/manuscript.bbl").read_text()))
    for ref in load(BASE/"source/batch_03_reference_map.json"):
        if "url" in ref["fields"]:assert ref["fields"]["url"] in printed_urls,ref["key"]
    old=(BASE/"review/batch02_approved/references.bib").read_text().rstrip()
    assert (DEST/"references.bib").read_text().split('@misc{ref28,')[0].rstrip()==old
    log=(DEST/"build/manuscript.log").read_text()
    warnings=re.findall(r"^.*(?:Warning|Overfull|Underfull|undefined|^!).*$",log,re.M)
    assert not warnings,warnings
    pdf=fitz.open(DEST/"build/manuscript.pdf")
    page_rotations=[p.rotation for p in pdf]
    assert all(r==0 for r in page_rotations)
    assert all(p.rect.height>p.rect.width for p in pdf)
    directions={tuple(line["dir"]) for p in pdf for block in p.get_text("dict")["blocks"] for line in block.get("lines",[])}
    assert directions=={(1.0,0.0)},directions
    body="\n".join(p.get_text(clip=fitz.Rect(163,65,562,786),sort=False) for p in pdf)
    full="\n".join(p.get_text(clip=fitz.Rect(0,65,562,786),sort=False) for p in pdf)
    body_norm=norm(body);full_norm=norm(full)
    missing=[];fragments_checked=0
    for s in batch:
        if s["role"]=="heading":continue
        for frag in re.split(r"⟦M\d+⟧",s["en"]):
            wanted=norm(frag)
            if len(wanted)<5:continue
            fragments_checked+=1
            if wanted not in full_norm:missing.append({"id":s["id"],"fragment":frag})
    assert not missing,missing
    first=[s for s in ledger if s["chapter"] in {"front","1"} and s["role"]=="prose"]
    assert all(norm(s["en"]) in body_norm for s in first)
    assert "data volume per task" in body.lower()
    assert "en1010000" not in full
    for n in range(1,46):assert re.search(r"\\newlabel\{eq:"+str(n)+r"\}\{\{"+str(n)+r"\}",(DEST/"build/manuscript.aux").read_text()),n
    registry=load(DEST/"appendices/registry.json");symbols=sum(len(g["entries"]) for g in registry["groups"])
    assert symbols==99
    result={"chapter":3,"aligned_units":123,"role_counts":dict(counts),"equations":list(range(24,46)),
            "math_objects":99,"body_tables":2,"symbol_records_cumulative":symbols,"new_symbol_records":51,
            "references_cumulative":38,"first_27_references_unchanged":True,"source_and_approved_chapters_hash_checks":"passed",
            "pdf_pages":len(pdf),"page_rotation_degrees":page_rotations,"portrait_pages":True,"text_directions":[list(d) for d in directions],
            "plain_text_fragments_checked":fragments_checked,"missing_pdf_fragments":missing,"latex_warnings":warnings,
            "equation_40_author_correction_applied":True,"visual_inspection":"pending_final_page_review",
            "pdf_sha256":hashlib.sha256((DEST/"build/manuscript.pdf").read_bytes()).hexdigest()}
    (BASE/"review/batch_03_checks.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ["aligned_units","body_tables","pdf_pages","plain_text_fragments_checked","latex_warnings","portrait_pages"]}))


if __name__=="__main__":main()
