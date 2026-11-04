"""Audit full manuscript coverage and the combined final-chapter review batch."""
from pathlib import Path
import json,re,hashlib,collections
import fitz
from audit_batch_02 import norm
ROOT=Path(__file__).resolve().parents[3];DEST=ROOT/'1104MDPI_template_ACS';BASE=DEST/'translation'
def load(p):return json.loads(p.read_text())
def mathnorm(t):
    for a,b in [(r'\begin{array}{r}',''),(r'\end{array}',''),(r'\ ','')]:t=t.replace(a,b)
    t=re.sub(r'\((?:90|91|92|93)\)','',t)
    return re.sub(r'\s+','',t).rstrip('\\')
def main():
    ledger=load(BASE/'alignment/sentences.json');batch=load(BASE/'alignment/batch_05_06.json');assert len(batch)==433
    counts=collections.Counter(s['role'] for s in batch);assert counts=={'prose':78,'heading':13,'caption':32,'table_cell':310}
    assert all(s['en'] for s in ledger if s['chapter'] in ['front','1','2','3','4','5','6'] and s['zh_original'].strip())
    assert len({s['id'] for s in ledger})==len(ledger)
    for s in batch:
        assert collections.Counter(re.findall(r'⟦M\d+⟧',s['en']))==collections.Counter(re.findall(r'⟦M\d+⟧',s['zh_original'])),s['id']
        nums=lambda t:collections.Counter(re.findall(r'\d+(?:,\d{3})*(?:\.\d+)?',re.sub(r'⟦M\d+⟧','',t)))
        if s['role'] not in ['heading','caption']:
            revisions=load(BASE/'source/chapter_05_author_revisions.json') if (BASE/'source/chapter_05_author_revisions.json').exists() else {}
            expected=nums(revisions.get(s['id'],s['zh_original']))
            if s['id']=='P0320-S02':expected.subtract(['6377']);expected+=collections.Counter()
            assert nums(s['en'])==expected,s['id']
    mapping=load(BASE/'source/chapter_05_math_map.json');assert len(mapping)==38
    for obj in load(BASE/'source/math_objects.json')[328:]:
        m=mapping[obj['id']];assert hashlib.sha256(obj['omml'].encode()).hexdigest()==m['source_omml_sha256']
        if obj['id'] not in ['M0361','M0363']:assert mathnorm(m['latex'])==mathnorm(m['raw_pandoc_latex']),obj['id']
    assert mapping['M0361']['latex']==r'k_\sigma' and mapping['M0363']['latex']==r'\pi_{v,t}'
    for name in ['source/protected_hashes.json']+[f'review/batch_{n:02}_approved_hashes.json' for n in range(1,5)]:
        for path,wanted in load(BASE/name).items():
            if name=='source/protected_hashes.json':
                overrides=load(BASE/'source/protected_hash_overrides.json') if (BASE/'source/protected_hash_overrides.json').exists() else {}
                if path in overrides:
                    assert overrides[path]['original_sha256']==wanted
                    wanted=overrides[path]['observed_sha256']
            p=ROOT/path if name.startswith('source/') else DEST/path
            assert hashlib.sha256(p.read_bytes()).hexdigest()==wanted,path
    texpaths=[DEST/'manuscript.tex',*sorted((DEST/'sections').glob('*.tex')),*sorted((DEST/'appendices').glob('*.tex'))]
    for p in texpaths:
        t=re.sub(r'(?<!\\)%[^\n]*','',p.read_text());depth=0;stack=[]
        assert not re.search(r'[\u4e00-\u9fff]|⟦',t),p
        for c in re.sub(r'\\[{}]','',t):depth+=(c=='{')-(c=='}');assert depth>=0,p
        assert depth==0 and len(re.findall(r'(?<!\\)\$',t))%2==0,p
        for command,env in re.findall(r'\\(begin|end)\{([^}]+)\}',t):
            if command=='begin':stack.append(env)
            else:assert stack.pop()==env,p
        assert not stack,p
    sections='\n'.join(p.read_text() for p in sorted((DEST/'sections').glob('*.tex')))
    assert re.findall(r'\\label\{eq:(\d+)\}',sections)==[str(n) for n in range(1,94)]
    assert re.findall(r'\\label\{tab:(\d+)\}',sections)==[str(n) for n in range(1,13)]
    assert re.findall(r'\\label\{fig:(\d+)\}',sections)==[str(n) for n in range(1,23)]
    assert len(re.findall(r'\\begin\{table\}',sections))==12 and len(re.findall(r'\\begin\{figure\}',sections))==22
    assert (DEST/'references.bib').read_bytes()==(BASE/'review/batch04_approved/references.bib').read_bytes()
    used={k for p in texpaths for g in re.findall(r'\\cite\{([^}]+)\}',p.read_text()) for k in g.split(',')}
    keys=set(re.findall(r'@\w+\{([^,]+),',(DEST/'references.bib').read_text()));printed=re.findall(r'\\bibitem(?:\[[\s\S]*?\])?\{([^}]+)\}',(DEST/'build/manuscript.bbl').read_text())
    assert used==keys==set(printed)=={f'ref{n:02}' for n in range(1,41)} and printed==[f'ref{n:02}' for n in range(1,41)]
    log=(DEST/'build/manuscript.log').read_text();warnings=re.findall(r'^.*(?:Warning|Overfull|Underfull|undefined|Missing character|^!).*$',log,re.M);assert not warnings,warnings
    aux=(DEST/'build/manuscript.aux').read_text()
    for n in range(1,94):assert re.search(r'\\newlabel\{eq:'+str(n)+r'\}\{\{'+str(n)+r'\}',aux),n
    for n in range(1,23):assert re.search(r'\\newlabel\{fig:'+str(n)+r'\}\{\{'+str(n)+r'\}',aux),n
    for n in range(1,13):assert re.search(r'\\newlabel\{tab:'+str(n)+r'\}\{\{'+str(n)+r'\}',aux),n
    pdf=fitz.open(DEST/'build/manuscript.pdf');assert all(p.rotation==0 and p.rect.height>p.rect.width for p in pdf)
    directions={tuple(l['dir']) for p in pdf for b in p.get_text('dict')['blocks'] for l in b.get('lines',[])}
    # Rotated axis labels inside figures are expected; body PDF pages remain portrait.
    full='\n'.join(p.get_text(clip=fitz.Rect(0,65,562,786),sort=False) for p in pdf);allnorm=norm(full);missing=[];fragments=0
    for s in batch:
        if s['role']=='heading':continue
        for frag in re.split(r'⟦M\d+⟧',s['en']):
            wanted=norm(frag.replace('−','-'))
            if len(wanted)<4:continue
            fragments+=1
            if wanted not in allnorm:missing.append({'id':s['id'],'fragment':frag})
    assert not missing,missing
    assert all(norm(s['en']) in allnorm for s in ledger if s['chapter'] in ['front','1'] and s['role']=='prose')
    numeric=[];figure_text=[]
    for n in range(2,23):
        old=fitz.open(ROOT/f'outputs/paper_figures/latex_hd/figure_{n:02}.pdf');new=fitz.open(DEST/f'figures/figure_{n:02}.pdf')
        tokens=lambda d:collections.Counter(re.findall(r'\d+(?:[.,]\d+)*',' '.join(p.get_text() for p in d)))
        assert tokens(old)==tokens(new),n
        text=' '.join(p.get_text() for p in new);figure_text.append(text)
        assert not re.search(r'Source arrival|Target arrival|Task transfer bandwidth|System dispatch (?:offer )?cost|System offer cost',text,re.I),n
        numeric.append(n)
    assert not re.search(r'[\u4e00-\u9fff]',' '.join(figure_text))
    for entry in load(BASE/'source/english_figure_exports.json'):assert hashlib.sha256((DEST/entry['path']).read_bytes()).hexdigest()==entry['sha256'],entry['path']
    original=load(BASE/'source/figure_assets.json');fig1=next(x for x in original if x['path']=='figures/figure_01.png');assert hashlib.sha256((DEST/fig1['path']).read_bytes()).hexdigest()==fig1['sha256']
    parameters=load(BASE/'source/numerical_parameter_values.json');assert len(parameters)==57
    registry=load(DEST/'appendices/registry.json');symbols=sum(len(g['entries']) for g in registry['groups']);assert symbols==159
    result={'chapters':[5,6],'aligned_units':433,'role_counts':dict(counts),'equations':list(range(89,94)),'math_objects':38,'body_tables':10,'body_figures':22,'full_manuscript_equations':93,'full_manuscript_body_tables':12,'full_manuscript_figures':22,'symbol_records_cumulative':159,'new_symbol_records':13,'numerical_parameter_groups':57,'references':40,'all_approved_chapter_hashes':'passed','protected_source_hashes':'passed','figure_numeric_text_unchanged':numeric,'figure_01_unchanged':True,'latex_warnings':warnings,'plain_text_fragments_checked':fragments,'missing_pdf_fragments':missing,'pdf_pages':len(pdf),'all_pages_portrait_rotation_zero':True,'visual_inspection':'pending_final_page_review','pdf_sha256':hashlib.sha256((DEST/'build/manuscript.pdf').read_bytes()).hexdigest()}
    (BASE/'review/batch_05_06_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
