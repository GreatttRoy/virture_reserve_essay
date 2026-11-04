"""Build the sentence-aligned fourth chapter from the designated Word source."""
from pathlib import Path
import collections
import hashlib
import json
import re
from build_batch_01 import latex, tex_sentence

ROOT=Path(__file__).resolve().parents[3]
DEST=ROOT/'1104MDPI_template_ACS'
BASE=DEST/'translation'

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
    walk(load(BASE/'source/pandoc_source.json'))
    original=load(BASE/'source/math_objects.json');assert len(original)==len(converted)==366
    result={}
    for obj,raw in zip(original[214:328],converted[214:328]):
        text=raw.strip();changes=[]
        replacements=[(r'\mathrm{\Delta}',r'{\Delta}'),('Α',r'\mathrm{A}'),('，',r',\quad '),('、',r',\ '),('和',r'\text{ and }')]
        for a,b in replacements:
            if a in text:text=text.replace(a,b);changes.append('Typography or mathematical text translation: '+a+' -> '+b)
        if 's.t.式' in text:text=text.replace('s.t.式',r'\mathrm{s.t.}');changes.append('Translate constraint introduction; equation references remain in the aligned prose')
        if re.search(r'\\\s*$',text):text=re.sub(r'\\\s*$','',text).rstrip();changes.append('Remove trailing escaped space')
        # Explicit author corrections and manually edited equation indices.
        mid=obj['id']
        if mid=='M0266':
            text=text.replace(r'r_{ga}^{-}, \geq',r'r_{ga}^{-} \geq');changes.append('Author: remove extra comma in Equation 57')
        if mid in {'M0236','M0265','M0266','M0267','M0295'}:
            text=re.sub(r'(?:\\\s+)*\\forall',lambda _:r',\quad\forall',text)
            changes.append('Author: add comma before the universal quantifier')
        if mid in {'M0271','M0275','M0277','M0297','M0306','M0309'}:
            text=text.replace('p_{g}', 'P_{g}');changes.append('Author: capitalize generating output P, including matching post-activation notation')
        if mid=='M0275':
            text=text.replace(r'P_{g}^{\min}',r'P_{f}^{\min}').replace(r'P_{g}^{\max}',r'P_{f}^{\max}').replace(r'\forall l,',r'\forall f,')
            changes.append('Author clarification: retain sum over g; use f for line bounds and quantifier')
        if mid=='M0285':
            text+=r',\quad\forall g';changes.append('Author: add forall g in Equation 66')
        if mid=='M0289':
            text+=r',\quad\forall g';changes.append('Author: add forall g in Equation 67; note g is also a bound summation index')
        if mid=='M0288':
            text=r'\left\lbrack {\widetilde{w}}_{g}+W_{g,min},{\widetilde{w}}_{g}+W_{g,max} \right\rbrack';changes.append('Author: add forecast output to both output-interval bounds')
        if mid=='M0299':
            text=text.replace('A_{l,g}','A_{f,g}');changes.append('Preserve author manual correction in Equation 72')
        if mid=='M0304':
            text=text.replace('y_{g,g -}','y_{f,g -}');changes.append('Preserve author manual correction in auxiliary variable definition')
        if mid=='M0306':
            text=text.replace(r'P_{g}^{\max}',r'P_{f}^{\max}');changes.append('Author: Equation 73 flow upper limit P_f max')
        if mid=='M0319':
            text=text.replace(r'y^{-}',r'-y^{-}')
            changes.append('Author: represent the nonpositive auxiliary component by -y^- in the nonnegative LP vector')
        if mid=='M0309':
            text=text.replace(r'P_{l}^{\min}',r'P_{f}^{\min}');changes.append('Author: Equation 76 flow lower limit P_f min')
        # Reflow long formulas without altering bounds, signs, or source indices.
        if obj['id']=='M0297':
            text=text.replace(r' + \sum_{g \in \mathcal{G}}^{}', r'\\'+'\n&+ '+r'\sum_{g \in \mathcal{G}}^{}',1)
            text=r'\begin{aligned}'+'\n&'+text+'\n'+r'\end{aligned}';changes.append('Two-line layout only')
        if obj['id'] in {'M0306','M0309'}:
            lhs,rhs=text.split(r' \leq ' if obj['id']=='M0306' else r' \geq ',1)
            sign=r'\leq' if obj['id']=='M0306' else r'\geq'
            text=r'\begin{aligned}'+'\n&'+lhs+r'\\'+'\n&'+sign+' '+rhs+'\n'+r'\end{aligned}'
            changes.append('Two-line layout; line limit corrected as requested by author')
        result[obj['id']]={'latex':text,'raw_pandoc_latex':raw,'source_locator':obj['locator'],
          'source_omml_sha256':hashlib.sha256(obj['omml'].encode()).hexdigest(),'typographic_changes':changes}
    dump(BASE/'source/chapter_04_math_map.json',result);return result


AUTHOR_INLINE={'A0401':r'W_g','A0402':r'W_{g,\max}','A0403':r'W_g','A0404':r'W_{g,\min}'}

def inline(mid,mapping,english=True):
    text=mapping[mid]['latex'] if english else mapping[mid]['raw_pandoc_latex']
    # Separate math objects around translated conjunctions to allow normal paragraph wrapping.
    if english and r'\text{ and }' in text:
        return ' and '.join('$'+part+'$' for part in text.split(r'\text{ and }'))
    return '$'+text+'$'

def render(text,mapping):
    text=tex_sentence(text)
    text=re.sub(r'Equations? \((\d+)\)',lambda m:('Equations' if m[0].startswith('Equations') else 'Equation')+r'~\eqref{eq:'+m[1]+'}',text)
    # Remaining parenthesized references in ranges/lists are also equation numbers in this chapter.
    text=re.sub(r'\((\d{2})\)',lambda m:r'\eqref{eq:'+m[1]+'}',text)
    text=re.sub(r'⟦(M\d+)⟧',lambda m:inline(m[1],mapping),text)
    return re.sub(r'⟦(A\d+)⟧',lambda m:'$'+AUTHOR_INLINE[m[1]]+'$',text)

def references():
    p=DEST/'references.bib';text=p.read_text();text=re.sub(r'^@\w+\{ref(?:39|40),\n.*?^}\n\s*','',text,flags=re.M|re.S).rstrip()
    specs=[(39,{'author':'Liu, S. and Zhang, M. and Xia, Q. and Yang, Z. and Chen, Q.','title':'{Design of Spot Market Mechanism Based on Demand Bidding of Reserve Ancillary Service}','journal':'Autom. Electr. Power Syst.','year':'2022','volume':'46','number':'22','pages':'72--82'}),
           (40,{'author':'Cai, Z. and Ding, Q. and Cui, H. and Dai, S. and Li, Q. and Li, Y.','title':'{Configuration Scheme of Provincial Reserve Capacity in Regional Power Grid (Part II): Optimization Model}','journal':'Proc. CSEE','year':'2023','volume':'43','number':'3','pages':'1037--1047','doi':'10.13334/j.0258-8013.pcsee.212547'})]
    source={int(re.match(r'\[(\d+)\]',p['text'])[1]):p for p in load(BASE/'source/paragraphs.json') if p['role']=='reference'}
    chunks=[];records=[]
    for n,fields in specs:
        chunks.append('\n'.join([f'@article{{ref{n},']+[f'  {k} = {{{v}}},' for k,v in fields.items()]+['}','']))
        records.append({'key':f'ref{n}','source_locator':source[n]['id'],'original_entry':source[n]['text'],'fields':fields,'verification':'designated Word source only'})
    p.write_text(text+'\n\n'+'\n'.join(chunks));dump(BASE/'source/batch_04_reference_map.json',records)


def main():
    mapping=math_map();ledger=load(BASE/'alignment/sentences.json');target=load(BASE/'alignment/batch_04_translations.json')
    batch=[s for s in ledger if s['chapter']=='4'];assert len(batch)==43;assert set(target)=={s['id'] for s in batch}
    for s in batch:
        en=target[s['id']]
        assert collections.Counter(re.findall(r'⟦M\d+⟧',s['zh_original']))==collections.Counter(re.findall(r'⟦M\d+⟧',en)),s['id']
        nums=lambda x:re.findall(r'\d+(?:\.\d+)?',re.sub(r'⟦[MA]\d+⟧','',x))
        if s['role']!='heading' and s['id']!='P0196-S01':assert nums(s['zh_original'])==nums(en),(s['id'],nums(s['zh_original']),nums(en))
        if s['id']=='P0196-S01':assert nums(en)==['72']
        assert re.findall(r'\[[\d,]+\]',s['zh_original'])==re.findall(r'\[[\d,]+\]',en),s['id']
        s['en']=en;s['status']='translated_awaiting_user_review'
    for s in ledger:
        if s['chapter'] in {'front','1','2','3'} and s['en']:s['status']='approved_by_user'
    dump(BASE/'alignment/sentences.json',ledger);dump(BASE/'alignment/batch_04.json',batch)
    by=collections.defaultdict(list)
    for s in batch:by[s['source_locator']].append(s)
    out=['% Chapter 4: sentence-aligned translation; source model ambiguities retained.','']
    review=['# 第四章逐句中英对照与公式映射','','> 39个文字单元、4个标题、43个公式(46)—(88)、114个数学对象。','','中文与原始数学结构保留供回查；仅英文数学文字及排版作必要适配，模型疑点见校核报告。','']
    for p in [p for p in load(BASE/'source/paragraphs.json') if p['chapter']=='4']:
        if p['role']=='empty':continue
        if p['role']=='display_equation':
            n=int(re.search(r'\((\d+)\)\s*$',p['text'])[1]);mid,=p['math_ids']
            out += [f"% {p['id']} / {mid}",r'\begin{equation}',r'\label{eq:'+str(n)+'}',mapping[mid]['latex'],r'\end{equation}','']
            review += [f"## {p['id']} · 公式({n})",'','英文LaTeX：','```latex',mapping[mid]['latex'],'```','','原始转换（未改索引）：','```latex',mapping[mid]['raw_pandoc_latex'],'```','']
            if n==88:
                note=r'Here, $\lambda_P$ is an optimal extreme point of the dual subproblem when the subproblem has a finite optimal solution, and $\lambda_R$ is an extreme ray of its dual when the subproblem is infeasible; they are used to construct Benders optimality and feasibility cuts, respectively.'
                out += ['% Author-supplied clarification, not present in the original Word.',note,'']
                review += ['## 用户补充：对偶极点与极射线定义','','中文：λ_P 表示子问题存在有限最优解时其对偶问题对应的最优极点；λ_R 表示子问题不可行时其对偶问题对应的极射线，分别用于构造 Benders 最优性割和可行性割。','','英文：'+note,'']
            continue
        if p['role']=='heading':
            s,=by[p['id']];cmd=['section','subsection','subsubsection'][p['outline_level']]
            out += [f"% {s['id']}",'\\'+cmd+'{'+latex(s['en'])+'}']
            if p['outline_level']==0:out += [r'\label{sec:joint-optimization}']
            out.append('')
        else:
            for s in by[p['id']]:out += [f"% {s['id']}",render(s['en'],mapping)]
            out.append('')
            if p['id']=='P0212':
                note=r'The nonnegative component $-y^{-}$ represents the negative auxiliary variable $y^{-}$; the corresponding coefficients in $q$ and the columns of $W$ are expressed in terms of $-y^{-}$, so their signs are reversed relative to a formulation using $y^{-}$.'
                out += ['% Author-approved standard-form substitution.',note,'']
                review += ['## 用户补充：非负变量替换','','中文：以 $-y^{-}$ 作为非负分量；目标系数 $q$ 及约束矩阵 $W$ 中相应系数按变量替换同步改变符号。','','英文：'+note,'']
        for s in by[p['id']]:
            zh=re.sub(r'⟦(M\d+)⟧',lambda m:inline(m[1],mapping,False),s['zh_original']);en=re.sub(r'⟦(M\d+)⟧',lambda m:inline(m[1],mapping),s['en']);en=re.sub(r'⟦(A\d+)⟧',lambda m:'$'+AUTHOR_INLINE[m[1]]+'$',en)
            review += [f"## {s['id']}",'','中文：'+zh,'','英文：'+en,'']
    (DEST/'sections/04_joint_optimization.tex').write_text('\n'.join(out))
    (BASE/'alignment/第4章逐句对照.md').write_text('\n'.join(review))
    references();added,total=symbols()
    for fname in ['source/protected_hashes.json','review/batch_01_approved_hashes.json','review/batch_02_approved_hashes.json','review/batch_03_approved_hashes.json']:
        for path,wanted in load(BASE/fname).items():
            actual=ROOT/path if fname.startswith('source/') else DEST/path
            assert hashlib.sha256(actual.read_bytes()).hexdigest()==wanted,path
    print(f'Chapter 4: {len(batch)} aligned units, 43 equations, 114 math objects; {added} new symbols, {total} cumulative.')

# The shared nomenclature rendering convention is copied from the approved third batch.

def symbols():
    registry=load(DEST/"appendices/registry.json")
    added=[]
    for line in (DEST/"appendices/chapter_04_symbols.txt").read_text().splitlines():
        if not line or line.startswith("#"):continue
        primary,secondary,symbol,definition,unit,locator,occurrence,note=line.split("|")
        added.append({"primary":primary,"secondary":secondary,"symbol_latex":symbol,"definition_en":definition,"unit":unit,
                      "first_source_locator":locator,"first_occurrence":occurrence,"chapter":"4","notes":note})
    for g in registry["groups"]:
        g["entries"]=[e for e in g["entries"] if e["chapter"]!="4"]+[e for e in added if e["primary"]==g["primary"] and e["secondary"]==g["secondary"]]
    registry["status"]="through_chapter_4_prepared_for_review"
    registry["reviewed_batches"]["batch_03"]["status"]="approved_by_user"
    registry["reviewed_batches"]["batch_04"]={"chapter":"4","symbol_entries":len(added),"status":"awaiting_user_review"}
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
                        r"\begin{tabularx}{\fulllength}{@{}p{0.25\fulllength}Xp{0.16\fulllength}p{0.105\fulllength}@{}}",
                        r"\toprule",r"\textbf{Symbol} & \textbf{Definition} & \textbf{Unit} & \textbf{First use}\\",r"\midrule"]
                for e in subset[start:start+9]:
                    sym=r",\newline ".join("$"+x+"$" for x in e["symbol_latex"].split(r",\ "))
                    out.append(sym+" & "+e["definition_en"]+" & "+e["unit"]+" & "+e["first_occurrence"]+r"\\")
                out += [r"\bottomrule",r"\end{tabularx}",r"\end{adjustwidth}",r"\end{table}",""]
    out += [r"\section{Numerical Parameter Values}",r"\label{app:parameter-values}",r"\setcounter{table}{0}",r"\renewcommand{\thetable}{B\arabic{table}}",
            r"\subsection{Data Centers}",r"\begin{table}[H]",r"\small",r"\caption{Numerical assumptions explicitly stated in Sections 2--4.}",
            r"\begin{adjustwidth}{-\extralength}{0cm}",r"\begin{tabularx}{\fulllength}{@{}p{0.30\fulllength}p{0.13\fulllength}Xp{0.105\fulllength}@{}}",
            r"\toprule",r"\textbf{Quantity} & \textbf{Value} & \textbf{Context} & \textbf{Source}\\",r"\midrule",
            r"Data volume per task & 1 GB & Parallel task data transmission and execution. & Sec.~2.1\\",
            r"Optical-fiber propagation speed factor & 0.69 & Multiplier of the speed of light in Equation~(6). & Sec.~2.1\\",
            r"Approximate refractive index & 1.45 & Estimation of the propagation speed factor. & Sec.~2.1\\",
            r"Trading period duration & 1 h & Time resolution of joint energy and reserve clearing. & Sec.~3.3\\",
            r"\bottomrule",r"\end{tabularx}",r"\end{adjustwidth}",r"\end{table}",""]
    (DEST/"appendices/nomenclature.tex").write_text("\n".join(out))
    return len(added),sum(len(g["entries"]) for g in registry["groups"])


if __name__=="__main__":main()
