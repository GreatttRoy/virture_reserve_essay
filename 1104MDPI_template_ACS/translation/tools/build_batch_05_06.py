"""Build the approved combined Chapters 5 and 6 review batch."""
from pathlib import Path
import collections,hashlib,json,re
from build_batch_01 import latex,tex_sentence
ROOT=Path(__file__).resolve().parents[3];DEST=ROOT/'1104MDPI_template_ACS';BASE=DEST/'translation'
def load(p):return json.loads(p.read_text())
def dump(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')

def math_map():
    converted=[]
    def walk(n):
        if isinstance(n,dict):
            if n.get('t')=='Math':converted.append(n['c'][1])
            for v in n.values():walk(v)
        elif isinstance(n,list):
            for v in n:walk(v)
    walk(load(BASE/'source/pandoc_source.json'));src=load(BASE/'source/math_objects.json');assert len(src)==len(converted)==366
    result={}
    for obj,raw in zip(src[328:],converted[328:]):
        t=raw.strip();changes=[]
        if obj['id'] in {'M0342','M0343','M0344','M0345'}:
            t=t.replace(r'\begin{array}{r}','').replace(r'\end{array}','').strip()
            t=re.sub(r'\s*\((?:90|91|92|93)\)\s*$','',t).strip()
            changes.append('Remove embedded original equation number and one-row array; use automatic equation numbering')
        if re.search(r'(?:\\\s*)+$',t):t=re.sub(r'(?:\\\s*)+$','',t).rstrip();changes.append('Remove trailing escaped spaces')
        if obj['id']=='M0361':t=r'k_\sigma';changes.append('User confirmed Table 10 heading k_sigma instead of sigma_u; numeric value unchanged')
        if obj['id']=='M0363':t=r'\pi_{v,t}';changes.append('User confirmed Table 11 receiving-side energy price pi_v,t')
        result[obj['id']]={'latex':t,'raw_pandoc_latex':raw,'source_locator':obj['locator'],'source_omml_sha256':hashlib.sha256(obj['omml'].encode()).hexdigest(),'typographic_changes':changes}
    dump(BASE/'source/chapter_05_math_map.json',result);return result

def inline(mid,m,english=True):return '$'+(m[mid]['latex'] if english else m[mid]['raw_pandoc_latex'])+'$'
def render(t,m):
    t=t.replace('（','(').replace('）',')').replace('〔','[').replace('〕',']')
    t=tex_sentence(t).replace('−',r'\ensuremath{-}').replace('α',r'$\alpha$').replace('β',r'$\beta$').replace('’',"'")
    t=re.sub(r'Equations? \((\d+)\)',lambda a:('Equations' if a[0].startswith('Equations') else 'Equation')+r'~\eqref{eq:'+a[1]+'}',t)
    t=re.sub(r'\((\d{2})\)',lambda a:r'\eqref{eq:'+a[1]+'}',t)
    t=re.sub(r'\b(Figures?|Tables?) (\d+)\b',lambda a:a[1]+r'~\ref{'+('fig:' if a[1].startswith('Figure') else 'tab:')+a[2]+'}',t)
    return re.sub(r'⟦(M\d+)⟧',lambda a:inline(a[1],m),t)

def table(n,caption,tables,by,m):
    source=tables[f'T{n:02}'];rows=source['rows'];cols=len(rows[0])
    out=[r'\begin{table}[H]',r'\small',r'\caption{'+latex(caption)+r'.\label{tab:'+str(n)+'}}',r'\begin{adjustwidth}{-\extralength}{0cm}',r'\setlength{\tabcolsep}{3pt}',r'\renewcommand{\arraystretch}{1.12}']
    def tabpart(part,ncols,repeat_headers=()):
        weights={3:[.08,.08,.14,.37,.33],4:[.13,.12]+[.75/7]*7,5:[.08,.15,.13]+[.64/5]*5,6:[.16]+[.84/7]*7,7:[.08,.24,.19,.16,.15,.18],8:[.23]+[.77/5]*5,9:[.19,.18,.13,.22,.15,.13],10:[.09,.19,.16,.19,.14,.1,.13],11:[.2,.19,.15,.2,.16,.1],12:([.16]+[.84/6]*6 if ncols==7 else [.22,.26,.26,.26])}[n]
        # Relative X widths sum to the number of columns, allowing automatic wrapping.
        col='@{}'+''.join(r'>{\raggedright\arraybackslash}p{\dimexpr '+f'{w:.6f}'+r'\fulllength-'+f'{w*6*(ncols-1):.6f}'+r'pt\relax}' for w in weights[:-1])+r'>{\raggedright\arraybackslash}X@{}'
        lines=[r'\begin{tabularx}{\fulllength}{'+col+'}',r'\toprule']
        for ri,row in enumerate(part):
            head=ri==0 or ri in repeat_headers;cells=[]
            for cell in row[:ncols]:
                parts=[s for pid in cell['paragraph_ids'] for s in by[pid]]
                value=' '.join(render(s['en'],m) for s in parts)
                if head:value=value.replace(' / ',r'\newline / ')
                cells.append(r'\textbf{'+value+'}' if head else value)
            lines.append(' & '.join(cells)+r'\\')
            if head:lines.append(r'\midrule')
        return lines+[r'\bottomrule',r'\end{tabularx}']
    if n==12:out+=tabpart(rows[:4],7)+[r'\par\medskip\noindent']+tabpart(rows[4:],4)
    else:out+=tabpart(rows,cols,repeat_headers=(2,) if n==6 else ())
    out += [r'\end{adjustwidth}']
    if n==12:out += [r'\noindent{\small All costs are in CNY.}']
    out += [r'\end{table}',''];return out

def figure(n,caption):
    ext='pdf' if (DEST/f'figures/figure_{n:02}.pdf').exists() else 'png'
    width=r'0.64\fulllength' if n==1 else r'\fulllength'
    height=r'0.90\textheight' if n==6 else (r'0.82\textheight' if n==22 else r'0.64\textheight')
    return [r'\begin{figure}[H]',r'\begin{adjustwidth}{-\extralength}{0cm}',r'\centering',r'\includegraphics[width='+width+r',height='+height+r',keepaspectratio]{figures/figure_'+f'{n:02}'+'.'+ext+'}',r'\end{adjustwidth}',r'\caption{'+latex(caption)+r'.\label{fig:'+str(n)+'}}',r'\end{figure}','']

def main():
    m=math_map();ledger=load(BASE/'alignment/sentences.json');target=load(BASE/'alignment/batch_05_06_translations.json');batch=[s for s in ledger if s['chapter'] in ['5','6']]
    assert len(batch)==433 and set(target)=={s['id'] for s in batch}
    for s in batch:
        en=target[s['id']]
        assert collections.Counter(re.findall(r'⟦M\d+⟧',en))==collections.Counter(re.findall(r'⟦M\d+⟧',s['zh_original'])),s['id']
        nums=lambda x:collections.Counter(re.findall(r'\d+(?:,\d{3})*(?:\.\d+)?',re.sub(r'⟦M\d+⟧','',x)))
        if s['role'] not in ['heading','caption']:
            revisions=load(BASE/'source/chapter_05_author_revisions.json') if (BASE/'source/chapter_05_author_revisions.json').exists() else {}
            expected=nums(revisions.get(s['id'],s['zh_original']))
            if s['id']=='P0320-S02':expected.subtract(['6377']);expected+=collections.Counter()
            assert nums(en)==expected,(s['id'],nums(en),expected)
        s['en']=en;s['status']='translated_awaiting_user_review'
    for s in ledger:
        if s['chapter'] in ['front','1','2','3','4'] and s['en']:s['status']='approved_by_user'
    dump(BASE/'alignment/sentences.json',ledger);dump(BASE/'alignment/batch_05_06.json',batch)
    by=collections.defaultdict(list)
    for s in batch:by[s['source_locator']].append(s)
    tables={t['id']:t for t in load(BASE/'source/tables.json')}
    for ch,path in [('5','05_case_study.tex'),('6','06_conclusions.tex')]:
        out=[f'% Chapter {ch}: sentence-aligned translation from the designated Word manuscript.','']
        review=[f'# 第{ch}章逐句中英对照','','原始中文与数学结构保留；用户授权的表头及文字修订见本批校核报告。','']
        for p in [s for s in load(BASE/'source/paragraphs.json') if s['chapter']==ch and s['id'].startswith('P')]:
            role=p['role']
            if role in ['empty','image_anchor']:continue
            if role=='display_equation':
                n=int(re.search(r'\((\d+)\)\s*$',p['text'])[1]);mid,=p['math_ids']
                out += [f"% {p['id']} / {mid}",r'\begin{equation}',r'\label{eq:'+str(n)+'}',m[mid]['latex'],r'\end{equation}','']
                review += [f"## {p['id']} · 公式({n})",'','英文LaTeX：','```latex',m[mid]['latex'],'```','','原始转换：','```latex',m[mid]['raw_pandoc_latex'],'```',''];continue
            if role=='heading':
                s,=by[p['id']];cmd=['section','subsection','subsubsection'][p['outline_level']]
                out += [f"% {s['id']}",'\\'+cmd+'{'+latex(s['en'])+'}','']
                if p['id']=='P0327':
                    note=load(BASE/'source/chapter_05_author_additions.json')[0]
                    out += ['% U0501: author-supplied paragraph.',render(note['en'],m),'']
            elif role=='caption':
                s,=by[p['id']];n=int(re.search(r'[图表]\s*(\d+)',p['text'])[1]);out += figure(n,s['en']) if p['text'].startswith('图') else table(n,s['en'],tables,by,m)
            else:
                for s in by[p['id']]:out += [f"% {s['id']}",render(s['en'],m)]
                out.append('')
            for s in by[p['id']]:
                zh=re.sub(r'⟦(M\d+)⟧',lambda a:inline(a[1],m,False),s['zh_original']);en=re.sub(r'⟦(M\d+)⟧',lambda a:inline(a[1],m),s['en'])
                review += [f"## {s['id']}",'','中文：'+zh,'','英文：'+en,'']
                revisions=load(BASE/'source/chapter_05_author_revisions.json') if (BASE/'source/chapter_05_author_revisions.json').exists() else {}
                if s['id'] in revisions:review += ['用户修订中文：'+revisions[s['id']],'']
                if s['id']=='P0320-S02':review += ['用户修订：英文正文按要求删除原句中“约6377个”，原始中文保留供追溯。','']
                if s['id']=='P0327-S01':
                    note=load(BASE/'source/chapter_05_author_additions.json')[0]
                    review += ['## U0501 · 用户新增段落','','中文：'+note['zh'],'','英文：'+note['en'],'']
            if role=='caption' and p['text'].startswith('表'):
                for s in [s for s in batch if s['source_locator'].startswith(f'T{n:02}-')]:
                    zh=re.sub(r'⟦(M\d+)⟧',lambda a:inline(a[1],m,False),s['zh_original']);en=re.sub(r'⟦(M\d+)⟧',lambda a:inline(a[1],m),s['en'])
                    review += [f"## {s['id']}",'','中文：'+zh,'','英文：'+en,'']
                if s['id']=='P0320-S02':review += ['用户修订：英文正文按要求删除原句中“约6377个”，原始中文保留供追溯。','']
        (DEST/'sections'/path).write_text('\n'.join(out));(BASE/f'alignment/第{ch}章逐句对照.md').write_text('\n'.join(review))
    added,total=symbols();parameter_values(tables,target,m)
    for name in ['source/protected_hashes.json']+[f'review/batch_{n:02}_approved_hashes.json' for n in range(1,5)]:
        for path,wanted in load(BASE/name).items():
            if name=='source/protected_hashes.json':
                overrides=load(BASE/'source/protected_hash_overrides.json') if (BASE/'source/protected_hash_overrides.json').exists() else {}
                if path in overrides:
                    assert overrides[path]['original_sha256']==wanted
                    wanted=overrides[path]['observed_sha256']
            actual=ROOT/path if name.startswith('source/') else DEST/path
            assert hashlib.sha256(actual.read_bytes()).hexdigest()==wanted,path
    print(f'Chapters 5 and 6: {len(batch)} aligned units, 5 equations, 10 body tables, 22 figures; {added} new symbols, {total} cumulative.')


def symbols():
    registry=load(DEST/"appendices/registry.json")
    added=[]
    for line in (DEST/"appendices/chapter_05_symbols.txt").read_text().splitlines():
        if not line or line.startswith("#"):continue
        primary,secondary,symbol,definition,unit,locator,occurrence,note=line.split("|")
        added.append({"primary":primary,"secondary":secondary,"symbol_latex":symbol,"definition_en":definition,"unit":unit,
                      "first_source_locator":locator,"first_occurrence":occurrence,"chapter":"5","notes":note})
    for g in registry["groups"]:
        g["entries"]=[e for e in g["entries"] if e["chapter"]!="5"]+[e for e in added if e["primary"]==g["primary"] and e["secondary"]==g["secondary"]]
    registry["status"]="through_chapters_5_6_prepared_for_review"
    registry["reviewed_batches"]["batch_04"]["status"]="approved_by_user"
    registry["reviewed_batches"]["batch_05_06"]={"chapter":"5","symbol_entries":len(added),"status":"awaiting_user_review"}
    dump(DEST/"appendices/registry.json",registry)
    names={"集合与索引":"Sets and Indices","参数":"Parameters","变量":"Variables","数据中心":"Data Centers",
           "电网与备用":"Power Grid and Reserve","市场交易与成本":"Market Transactions and Costs","不确定性与求解算法":"Uncertainty and Solution Algorithms"}
    out=[r"\appendixtitles{yes}",r"\appendixstart",r"\appendix",r"\section{Nomenclature}",r"\label{app:nomenclature}",
         "The unit 1 denotes a dimensionless quantity; Length and Time indicate dimensions where the calculation unit is not specified, and Mixed denotes quantities with different units.",""]
    for primary in registry["primary_groups"]:
        out+=[r"\subsection{"+names[primary]+"}"]
        for secondary in registry["secondary_groups"]:
            subset=next(g["entries"] for g in registry["groups"] if g["primary"]==primary and g["secondary"]==secondary)
            if not subset:continue
            out+=[r"\subsubsection{"+names[secondary]+"}"]
            for start in range(0,len(subset),9):
                cap=names[primary]+" for "+names[secondary].lower()+(" (continued)" if start else "")+"."
                out += [r"\begin{table}[H]",r"\small",r"\caption{"+cap+"}",r"\begin{adjustwidth}{-\extralength}{0cm}",
                        r"\begin{tabularx}{\fulllength}{@{}>{\raggedright\arraybackslash}p{0.25\fulllength}>{\raggedright\arraybackslash}X>{\raggedright\arraybackslash}p{0.16\fulllength}>{\raggedright\arraybackslash}p{0.105\fulllength}@{}}",
                        r"\toprule",r"\textbf{Symbol} & \textbf{Definition} & \textbf{Unit} & \textbf{First use}\\",r"\midrule"]
                for e in subset[start:start+9]:
                    sym=r",\newline ".join("$"+x+"$" for x in e["symbol_latex"].split(r",\ "))
                    out.append(sym+" & "+e["definition_en"]+" & "+e["unit"]+" & "+e["first_occurrence"]+r"\\")
                out += [r"\bottomrule",r"\end{tabularx}",r"\end{adjustwidth}",r"\end{table}",""]
    out += [r"\input{appendices/parameter_values}", ""]
    (DEST/"appendices/nomenclature.tex").write_text("\n".join(out))
    return len(added),sum(len(g["entries"]) for g in registry["groups"])

def parameter_values(tables,target,m):
    records=[]
    def add(group,name,value,context,source):records.append({'group':group,'quantity_en':name,'value':value,'scenario':context,'source':source})
    add('Data Centers','Data volume per task','1 GB','Parallel task data transmission and execution.','Sec. 2.1')
    add('Data Centers','Optical-fiber propagation speed factor','0.69','Multiplier of the speed of light.','Eq. (6)')
    add('Data Centers','Approximate refractive index','1.45','Propagation speed approximation.','Sec. 2.1')
    add('Market Transactions and Costs','Trading period duration','1 h','Single-period joint energy and reserve clearing.','Sec. 3.3; Sec. 5.1')
    add('Power Grid and Reserve','Total upward reserve requirement','150 MW','Generating-unit withdrawal scenarios; baseline 166 MW.','Sec. 5.3.4 (author addition)')
    def cell(c):return ' '.join(target[s['id']] for pid in c['paragraph_ids'] for s in source_by[pid])
    source_by=collections.defaultdict(list)
    for s in load(BASE/'alignment/batch_05_06.json'):source_by[s['source_locator']].append(s)
    # Keep complete value lists and their resource/bus association; do not recalculate totals.
    for row in tables['T03']['rows'][1:]:
        resource=cell(row[2]);area=cell(row[0]);bus=cell(row[1]);context=f'{resource}, region {area}, bus {bus}.'
        if cell(row[3])!='—':add('Market Transactions and Costs','Energy offer prices',cell(row[3])+' CNY/(MW·h)',context,'Table 3')
        if cell(row[4])!='—':add('Market Transactions and Costs','Reserve offer prices',cell(row[4])+' CNY/(MW·h)',context,'Table 3')
    add('Market Transactions and Costs','Energy offer blocks','5 blocks; 100 MW per block','Conventional generating units.','Sec. 5.1')
    add('Market Transactions and Costs','Reserve offer blocks','3 blocks; 10 MW per block','Reserve capacity offers.','Sec. 5.1')
    for ci in range(2,9):
        header=cell(tables['T04']['rows'][0][ci]);values='; '.join(cell(row[0])+': '+cell(row[ci]) for row in tables['T04']['rows'][1:])
        add('Power Grid and Reserve',header,values,'Generating unit physical limits; dash means not given.','Table 4')
    for ci in [1,3,4,5,6,7]:
        header=cell(tables['T05']['rows'][0][ci]);values='; '.join(('Region '+cell(row[0]) if cell(row[0])!='Total system' else 'Total system')+': '+cell(row[ci]) for row in tables['T05']['rows'][1:])
        add('Power Grid and Reserve',header,values,'Wind and regional reserve settings; displayed totals retained.','Table 5')
    for ri in [0,2]:
        values='; '.join('Bus '+cell(b)+': '+cell(v) for b,v in zip(tables['T06']['rows'][ri][1:],tables['T06']['rows'][ri+1][1:]))
        add('Power Grid and Reserve','Bus load forecasts / MW',values,'Forecast loads at the listed buses.','Table 6')
    for tid,group in [('T08','Data Centers'),('T09','Data Centers'),('T10','Data Centers'),('T11','Market Transactions and Costs')]:
        rows=tables[tid]['rows'];first=0 if tid=='T10' else 1
        for ci in range(first,len(rows[0])):
            header=cell(rows[0][ci]);values='; '.join((cell(row[0])+': ' if first else '')+cell(row[ci]) for row in rows[1:])
            actual=group
            if tid=='T10' and ci in [5,6]:actual='Uncertainty and Solution Algorithms'
            if tid=='T11' and ci>=3:actual='Uncertainty and Solution Algorithms'
            add(actual,header,values,'Case-study data center settings; equivalent-task units retained.',f'Table {int(tid[1:])}')
    dump(BASE/'source/numerical_parameter_values.json',records)
    out=[r'\section{Numerical Parameter Values}',r'\label{app:parameter-values}',r'\setcounter{table}{0}',r'\renewcommand{\thetable}{B\arabic{table}}',
         'Values below are taken from the manuscript text and parameter tables; no unreported values are inferred. Resource-specific lists retain their original association and displayed precision.','']
    for group in ['Data Centers','Power Grid and Reserve','Market Transactions and Costs','Uncertainty and Solution Algorithms']:
        rows=[r for r in records if r['group']==group];out += [r'\subsection{'+group+'}']
        for start in range(0,len(rows),6):
            out += [r'\begin{table}[H]',r'\small',r'\caption{Numerical settings for '+group.lower()+(' (continued)' if start else '')+'.}',r'\begin{adjustwidth}{-\extralength}{0cm}',r'\begin{tabularx}{\fulllength}{@{}>{\raggedright\arraybackslash}p{0.21\fulllength}>{\raggedright\arraybackslash}X>{\raggedright\arraybackslash}p{0.23\fulllength}>{\raggedright\arraybackslash}p{0.11\fulllength}@{}}',r'\toprule',r'\textbf{Quantity and unit} & \textbf{Value} & \textbf{Scenario} & \textbf{Source}\\',r'\midrule']
            for row in rows[start:start+6]:out += [' & '.join(render(row[k],m) for k in ['quantity_en','value','scenario','source'])+r'\\']
            out += [r'\bottomrule',r'\end{tabularx}',r'\end{adjustwidth}',r'\end{table}','']
    (DEST/'appendices/parameter_values.tex').write_text('\n'.join(out))

if __name__=='__main__':main()
