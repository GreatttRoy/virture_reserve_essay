"""Audit fourth-chapter alignment, formula fidelity, references, and compiled PDF."""
from pathlib import Path
import collections
import hashlib
import json
import re
import fitz
from audit_batch_02 import norm
ROOT=Path(__file__).resolve().parents[3];DEST=ROOT/'1104MDPI_template_ACS';BASE=DEST/'translation'
def load(p):return json.loads(p.read_text())
def canonical_math(t):
    for a,b in [(r'\begin{aligned}',''),(r'\end{aligned}',''),(r'\\',''),('&',''),(r'\mathrm{\Delta}',r'{\Delta}'),('Α',r'\mathrm{A}'),('，',','),('、',','),('和',r'\text{and}'),(r'\quad',''),(r'\ ','')]:t=t.replace(a,b)
    return re.sub(r'\s+','',t).rstrip('\\')

def main():
    ledger=load(BASE/'alignment/sentences.json');batch=load(BASE/'alignment/batch_04.json');counts=collections.Counter(x['role'] for x in batch)
    assert len(batch)==43 and counts=={'prose':39,'heading':4}
    assert len({s['id'] for s in ledger})==len(ledger)
    assert all(not x['en'] for x in ledger if x['chapter'] in {'5','6','references'})
    mapping=load(BASE/'source/chapter_04_math_map.json');assert len(mapping)==114
    for s in batch:
        assert s['en']
        assert collections.Counter(re.findall(r'⟦M\d+⟧',s['zh_original']))==collections.Counter(re.findall(r'⟦M\d+⟧',s['en'])),s['id']
        assert re.findall(r'\[[\d,]+\]',s['zh_original'])==re.findall(r'\[[\d,]+\]',s['en']),s['id']
        nums=lambda t:re.findall(r'\d+(?:\.\d+)?',re.sub(r'⟦[MA]\d+⟧','',t))
        if s['role']!='heading' and s['id']!='P0196-S01':assert nums(s['en'])==nums(s['zh_original']),s['id']
        if s['id']=='P0196-S01':assert nums(s['en'])==['72']
    for obj in load(BASE/'source/math_objects.json')[214:328]:
        m=mapping[obj['id']];assert hashlib.sha256(obj['omml'].encode()).hexdigest()==m['source_omml_sha256']
        if obj['id'] not in {'M0315','M0326','M0236','M0265','M0267','M0295','M0266','M0271','M0275','M0277','M0285','M0288','M0289','M0297','M0299','M0304','M0306','M0309','M0319'}:assert canonical_math(m['latex'])==canonical_math(m['raw_pandoc_latex']),(obj['id'],canonical_math(m['latex']),canonical_math(m['raw_pandoc_latex']))
    # Verify each author-authorized formula/notation correction survives regeneration.
    assert r'r_{ga}^{-} \geq' in mapping['M0266']['latex']
    assert all(r',\quad\forall' in mapping[mid]['latex'] for mid in ['M0236','M0265','M0266','M0267','M0295'])
    assert r'P_{g}^{w} = P_{g}' in mapping['M0271']['latex']
    assert all(x in mapping['M0275']['latex'] for x in [r'P_{f}^{\min}',r'P_{f}^{\max}',r'\sum_{g \in \mathcal{G}}',r'\forall f'])
    assert all(r'\forall g' in mapping[mid]['latex'] for mid in ['M0285','M0289'])
    assert mapping['M0288']['latex'].count(r'{\widetilde{w}}_{g}')==2
    assert 'p_{g}' not in mapping['M0297']['latex']
    assert 'A_{f,g}' in mapping['M0299']['latex'] and 'y_{f,g -}' in mapping['M0304']['latex']
    assert r'P_{f}^{\max}' in mapping['M0306']['latex'] and r'P_{f}^{\min}' in mapping['M0309']['latex']
    assert r'-y^{-}' in mapping['M0319']['latex']
    assert r'y_{f,g -} \leq 0' in mapping['M0308']['latex']
    assert r'\lambda_{R}' in mapping['M0324']['latex'] and r'\lambda_{R}' in mapping['M0328']['latex']
    for name in ['source/protected_hashes.json','review/batch_01_approved_hashes.json','review/batch_02_approved_hashes.json','review/batch_03_approved_hashes.json']:
        for path,wanted in load(BASE/name).items():
            p=ROOT/path if name.startswith('source/') else DEST/path
            assert hashlib.sha256(p.read_bytes()).hexdigest()==wanted,path
    chapter=(DEST/'sections/04_joint_optimization.tex').read_text()
    assert re.findall(r'\\label\{eq:(\d+)\}',chapter)==[str(n) for n in range(46,89)]
    assert r'\begin{table}' not in chapter and r'\begin{figure}' not in chapter
    assert not re.search(r'[\u4e00-\u9fff]',chapter)
    tex=[DEST/'manuscript.tex',*sorted((DEST/'sections').glob('*.tex')),DEST/'appendices/nomenclature.tex']
    for p in tex:
        t=re.sub(r'(?<!\\)%[^\n]*','',p.read_text());depth=0;stack=[]
        for c in re.sub(r'\\[{}]','',t):
            depth+=(c=='{')-(c=='}');assert depth>=0,p
        assert depth==0 and len(re.findall(r'(?<!\\)\$',t))%2==0,p
        for command,env in re.findall(r'\\(begin|end)\{([^}]+)\}',t):
            if command=='begin':stack.append(env)
            else:assert stack.pop()==env,p
        assert not stack,p
    bib=(DEST/'references.bib').read_text();old=(BASE/'review/batch03_approved/references.bib').read_text().rstrip()
    assert bib.split('@article{ref39,')[0].rstrip()==old
    used={k for p in tex for g in re.findall(r'\\cite\{([^}]+)\}',p.read_text()) for k in g.split(',')}
    keys=set(re.findall(r'@\w+\{([^,]+),',bib));bbl=(DEST/'build/manuscript.bbl').read_text()
    printed=re.findall(r'\\bibitem(?:\[[\s\S]*?\])?\{([^}]+)\}',bbl)
    assert used==keys==set(printed)=={f'ref{n:02}' for n in range(1,41)}
    assert printed==[f'ref{n:02}' for n in range(1,41)]
    log=(DEST/'build/manuscript.log').read_text();warnings=re.findall(r'^.*(?:Warning|Overfull|Underfull|undefined|^!).*$',log,re.M)
    assert not warnings,warnings
    aux=(DEST/'build/manuscript.aux').read_text()
    for n in range(1,89):assert re.search(r'\\newlabel\{eq:'+str(n)+r'\}\{\{'+str(n)+r'\}',aux),n
    pdf=fitz.open(DEST/'build/manuscript.pdf');assert all(p.rotation==0 and p.rect.height>p.rect.width for p in pdf)
    directions={tuple(line['dir']) for p in pdf for block in p.get_text('dict')['blocks'] for line in block.get('lines',[])};assert directions=={(1.,0.)}
    full='\n'.join(p.get_text(clip=fitz.Rect(0,65,562,786),sort=False) for p in pdf);normalized=norm(full)
    missing=[];fragments=0
    for s in batch:
        if s['role']=='heading':continue
        for part in re.split(r'⟦[MA]\d+⟧',s['en']):
            if len(norm(part))<5:continue
            fragments+=1
            if norm(part) not in normalized:missing.append({'id':s['id'],'fragment':part})
    assert not missing,missing
    assert all(norm(s['en']) in normalized for s in ledger if s['chapter'] in {'front','1'} and s['role']=='prose')
    registry=load(DEST/'appendices/registry.json');symbols=sum(len(g['entries']) for g in registry['groups']);assert symbols==146
    result={'chapter':4,'aligned_units':43,'role_counts':dict(counts),'equations':list(range(46,89)),'math_objects':114,'formula_content_fidelity':'Original math objects retained; author-authorized overrides recorded in the math map','body_tables':0,'body_figures':0,'symbol_records_cumulative':symbols,'new_symbol_records':47,'references_cumulative':40,'first_38_references_unchanged':True,'source_and_approved_chapters_hash_checks':'passed','pdf_pages':len(pdf),'page_rotation_degrees':[p.rotation for p in pdf],'portrait_pages':True,'text_directions':[list(d) for d in directions],'plain_text_fragments_checked':fragments,'missing_pdf_fragments':missing,'latex_warnings':warnings,'visual_inspection':'pending_final_page_review','pdf_sha256':hashlib.sha256((DEST/'build/manuscript.pdf').read_bytes()).hexdigest()}
    (BASE/'review/batch_04_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
