"""Build the third chapter, preserving source symbols and sentence mappings."""
from pathlib import Path
import collections
import hashlib
import json
import re
from urllib.parse import quote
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
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)
    walk(load(BASE / "source/pandoc_source.json"))
    source = load(BASE / "source/math_objects.json")
    assert len(source) == len(converted) == 366
    mapping = {}
    for original, raw in zip(source[115:214], converted[115:214]):
        text = raw.strip()
        changes = []
        if re.search(r"\\\s*$", text):
            text = re.sub(r"\\\s*$", "", text).rstrip()
            changes.append("Removed trailing escaped space")
        for old,new in [(r"\mathcal{\in E}",r"\in\mathcal{E}"), ("，",r",\quad "),
                        (r"\mathrm{\Delta}",r"{\Delta}")]:
            if old in text:
                text = text.replace(old,new)
                changes.append("Font/punctuation normalization: " + old + " -> " + new)
        if text.startswith(r"\begin{array}{r}") and text.endswith(r"\end{array}"):
            inner = text[len(r"\begin{array}{r}"):-len(r"\end{array}")].strip()
            if r"\\" not in inner:
                text = inner
                changes.append("Removed single-row array wrapper")
        if original["id"] == "M0138":
            text = text.replace(" = ", " &= ", 1).replace(r" + C_{risk,t}", "\\\\\n&+ C_{risk,t}", 1)
            text = r"\begin{aligned}" + "\n" + text + "\n" + r"\end{aligned}"
            changes.append("Line break only in the cost sum")
        if original["id"] == "M0162":
            text = (r"\begin{aligned}"+"\n"+
                    r"\mathcal{R}_m^{(d)}(x^c)&=\min_{\eta_m,\zeta_{m,e}}\left\{\eta_m+\frac{1}{(1-\theta)L}\sum_{e=1}^{L}\zeta_{m,e}\;\middle|\;\right."+r"\\"+"\n"+
                    r"&\left.\zeta_{m,e}\ge H_{m,t,e}^{(d)}(x^c)-\eta_m,\ \zeta_{m,e}\ge0\right\},"+r"\\"+"\n"+
                    r"&e=1,2,\ldots,L,\quad d\ge D"+"\n"+r"\end{aligned}")
            changes.append("Reflowed the same CVaR objective and conditions across three lines")
        # Author-approved corrections, retaining the original OMML alongside each override.
        mid = original["id"]
        if mid == "M0125":
            text = text.replace(r"(v,u)", r"(u,v)").replace(r"y_{v \rightarrow u,t}", r"y_{u \rightarrow v,t}")
            changes.append("Author correction: migration direction u to v, including path index")
        if r"\widehat{a}" in text:
            text = text.replace(r"\widehat{a}", r"\widetilde{a}")
            changes.append("Author correction: forecast values use tilde")
        if mid == "M0161":
            text = text.replace(r"r_{t,e}", r"r_{v,t,e}")
            changes.append("Author correction: add data center index v to r")
        if mid == "M0169":
            text = text.replace(r"\begin{array}{r}", "").replace(r"\end{array}", "").replace(r"\\", " ").strip()
            text = r"\resizebox{0.84\linewidth}{!}{$\displaystyle " + text + "$}"
            changes.append("Author request: display Equation 32 on one line")
        if mid == "M0170":
            text = text.replace("DCO,,m", "DCO,m")
            changes.append("Author correction: remove extra comma")
        if mid == "M0209":
            text = r"R_{revenue}^{DCO,m,k}(\tau) = \phi_{DCO}^{m,k} \cdot R_{revenue}^{m,k}(\tau)"
            changes.append("Author correction: Equation 40 uses DCO allocation factor from Equation 42")
        if mid == "M0210":
            text = text.replace(r"\phi_{2}^{m,k}", r"\phi_{GO - j}^{m,k}")
            changes.append("Author correction: Equation 41 uses GO-j allocation factor from Equation 43")
        if mid == "M0212":
            text = text.replace(r"\lambda_{GO}^{(k)}", r"\lambda_{GO - j}^{(k)}")
            changes.append("Author correction: numerator uses GO-j as in denominator")
        mapping[original["id"]] = {"latex":text,"raw_pandoc_latex":raw,
            "source_locator":original["locator"],"source_omml_sha256":hashlib.sha256(original["omml"].encode()).hexdigest(),
            "typographic_changes":changes}
    assert mapping["M0209"]["latex"] != mapping["M0210"]["latex"]
    dump(BASE/"source/chapter_03_math_map.json",mapping)
    return mapping


def inline(mid, mapping, english=True):
    if mid == "M0140" and english:
        raw = mapping[mid]["latex"]
        left,right = raw.split(r",\quad ",1)
        return "$"+left+"$, respectively, and $"+right+"$"
    return "$"+mapping[mid]["latex"]+"$"


def render(text,mapping):
    text = tex_sentence(text)
    # Only these prose references are equation numbers, not author years.
    text = re.sub(r"Equation \((\d+)\)",lambda m:r"Equation~\eqref{eq:"+m[1]+"}",text)
    text = re.sub(r"Table ([12])\b",lambda m:r"Table~\ref{tab:"+m[1]+"}",text)
    text = re.sub(r"⟦(M\d+)⟧",lambda m:inline(m[1],mapping),text)
    return text.replace("≤",r"$\leq$").replace("≥",r"$\geq$")


def references():
    specs = [
      (28,"misc",{"author":"{Independent Electricity System Operator (IESO)}","title":"{Operating Reserve Markets}","year":"2024"}),
      (29,"misc",{"author":"{NVIDIA}","title":"{NeMo Distributed Checkpoint User Guide}","year":"2025","note":"NeMo Framework 25.04"}),
      (30,"misc",{"author":"{National Development and Reform Commission and National Energy Administration}","title":"{Basic Rules for the Electricity Ancillary Services Market}","year":"2025"}),
      (31,"misc",{"author":"{Independent Electricity System Operator (IESO)}","title":"{Renewed Market Rules for the Ontario Electricity Market}","year":"2024","note":"Chapter 0.5, Appendix 5.1, Sections 1.2.4--1.2.6, Issue 1.0, November 11"}),
      (32,"misc",{"author":"{Shanxi Regulatory Office of the National Energy Administration}","title":"{Implementation Rules for Trading in the Shanxi Upward Reserve Ancillary Services Market (Trial)}","year":"2023","note":"Articles 4 and 7"}),
      (33,"misc",{"author":"{PJM Interconnection}","title":"{Manual 12: Balancing Operations}","year":"2024","note":"Revision 52, Section 4"}),
      (34,"misc",{"author":"{Lawrence Berkeley National Laboratory}","title":"{Demand Response and Open Automated Demand Response Opportunities for Data Centers}","year":"2010","note":"LBNL-3047E"}),
      (35,"misc",{"author":"{Hunan Administration for Market Regulation}","title":"{Notice on Energy Metering Reviews of Key Energy-Consuming Universities and Data Centers in 2024}","year":"2024","note":"Parts 2 and 3 (review based on JJF 1356.1--2023)"}),
      (36,"misc",{"author":"{State Administration for Market Regulation and Standardization Administration of China}","title":"{Guidelines for Monitoring and Evaluating Electricity Demand Response}","year":"2024","note":"GB/T 32127--2024. National Public Service Platform for Standards Information"}),
      (37,"book",{"author":"Aumann, R. J. and Shapley, L. S.","title":"{Values of Non-Atomic Games}","publisher":"Princeton University Press","address":"Princeton, NJ, USA","year":"1974"}),
      (38,"inproceedings",{"author":"Ju, G. and Zhang, L.","title":"{A Study of Reserve Aumann-Shapley Pricing Mechanism in a Competitive Electricity Market}","booktitle":"2006 International Conference on Power System Technology","year":"2006","doi":"10.1109/ICPST.2006.321498"})
    ]
    source = {int(re.match(r"\[(\d+)\]",p["text"])[1]):p for p in load(BASE/"source/paragraphs.json") if p["role"]=="reference"}
    path=DEST/"references.bib"; base=path.read_text()
    base=re.sub(r"^@\w+\{ref(?:2[89]|3[0-8]),\n.*?^}\n\s*","",base,flags=re.M|re.S).rstrip()
    chunks=[];manifest=[]
    for n,kind,fields in specs:
        original=source[n]
        assert fields["year"] in original["text"]
        match=re.search(r"https?://\S+",original["text"])
        if match and "doi" not in fields:
            fields["url"]=quote(match[0].rstrip("."),safe=":/?=&%._-~")
            # The supplied MDPI misc style prints howpublished, not url.
            fields["howpublished"]="Available online: \\url{"+fields["url"]+"}"
        if "doi" in fields:assert fields["doi"] in original["text"]
        lines=[f"@{kind}{{ref{n:02},"]+[f"  {k} = {{{v}}}," for k,v in fields.items()]+["}",""]
        chunks.append("\n".join(lines))
        manifest.append({"key":f"ref{n:02}","source_locator":original["id"],"original_entry":original["text"],"fields":fields,
                         "verification":"source_word_only; Chinese titles and organizations translated, not claimed as official English names"})
    path.write_text(base+"\n\n"+"\n".join(chunks))
    dump(BASE/"source/batch_03_reference_map.json",manifest)


def symbols():
    registry=load(DEST/"appendices/registry.json")
    added=[]
    for line in (DEST/"appendices/chapter_03_symbols.txt").read_text().splitlines():
        if not line or line.startswith("#"):continue
        primary,secondary,symbol,definition,unit,locator,occurrence,note=line.split("|")
        added.append({"primary":primary,"secondary":secondary,"symbol_latex":symbol,"definition_en":definition,"unit":unit,
                      "first_source_locator":locator,"first_occurrence":occurrence,"chapter":"3","notes":note})
    for g in registry["groups"]:
        g["entries"]=[e for e in g["entries"] if e["chapter"]!="3"]+[e for e in added if e["primary"]==g["primary"] and e["secondary"]==g["secondary"]]
    registry["status"]="through_chapter_3_prepared_for_review"
    registry["reviewed_batches"]["batch_02"]["status"]="approved_by_user"
    registry["reviewed_batches"]["batch_03"]={"chapter":"3","symbol_entries":len(added),"status":"awaiting_user_review"}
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
            r"\subsection{Data Centers}",r"\begin{table}[H]",r"\small",r"\caption{Numerical assumptions explicitly stated in Sections 2 and 3.}",
            r"\begin{adjustwidth}{-\extralength}{0cm}",r"\begin{tabularx}{\fulllength}{@{}p{0.30\fulllength}p{0.13\fulllength}Xp{0.105\fulllength}@{}}",
            r"\toprule",r"\textbf{Quantity} & \textbf{Value} & \textbf{Context} & \textbf{Source}\\",r"\midrule",
            r"Data volume per task & 1 GB & Parallel task data transmission and execution. & Sec.~2.1\\",
            r"Optical-fiber propagation speed factor & 0.69 & Multiplier of the speed of light in Equation~(6). & Sec.~2.1\\",
            r"Approximate refractive index & 1.45 & Estimation of the propagation speed factor. & Sec.~2.1\\",
            r"Trading period duration & 1 h & Time resolution of joint energy and reserve clearing. & Sec.~3.3\\",
            r"\bottomrule",r"\end{tabularx}",r"\end{adjustwidth}",r"\end{table}",""]
    (DEST/"appendices/nomenclature.tex").write_text("\n".join(out))
    return len(added),sum(len(g["entries"]) for g in registry["groups"])


def main():
    mapping=math_map();ledger=load(BASE/"alignment/sentences.json");target=load(BASE/"alignment/batch_03_translations.json")
    batch=[s for s in ledger if s["chapter"]=="3"]
    assert set(target)=={s["id"] for s in batch}
    for s in batch:
        en=target[s["id"]]
        assert collections.Counter(re.findall(r"⟦M\d+⟧",s["zh_original"]))==collections.Counter(re.findall(r"⟦M\d+⟧",en)),s["id"]
        def nums(x):return re.findall(r"\d+(?:\.\d+)?",re.sub(r"⟦M\d+⟧","",x))
        if s["role"] not in {"heading","caption"}:
            expected=nums(s["zh_original"])
            if s["id"]=="P0134-S02":
                assert "第四章" in s["zh_original"]
                expected=["4"]
            assert expected==nums(en),(s["id"],expected,nums(en))
        assert re.findall(r"\[[0-9,]+\]",s["zh_original"])==re.findall(r"\[[0-9,]+\]",en),s["id"]
        s["en"]=en;s["status"]="translated_awaiting_user_review"
    for s in ledger:
        if s["chapter"] in {"front","1","2"} and s["en"]:s["status"]="approved_by_user"
    dump(BASE/"alignment/sentences.json",ledger);dump(BASE/"alignment/batch_03.json",batch)
    by=collections.defaultdict(list)
    for s in batch:by[s["source_locator"]].append(s)
    source=load(BASE/"source/paragraphs.json")
    out=["% Chapter 3, translated sentence by sentence; unresolved source equations are retained.",""]
    review=["# 第三章逐句中英对照与公式映射","","> 71个文字单元、12个标题、2条表题和38个表格单元；公式(24)—(45)。","",
            "中文按原Word保留；用户授权的公式修改见数学映射与校核报告。",""]
    tables={t["id"]:t for t in load(BASE/"source/tables.json")}
    for p in [p for p in source if p["chapter"]=="3" and p["id"].startswith("P")]:
        role=p["role"]
        if role=="empty":continue
        if role=="display_equation":
            n=int(re.search(r"\((\d+)\)\s*$",p["text"])[1]);mid,=p["math_ids"]
            out += [f"% {p['id']} / {mid}",r"\begin{equation}",r"\label{eq:"+str(n)+"}",mapping[mid]["latex"],r"\end{equation}",""]
            review += [f"## {p['id']} · 公式({n})","","```latex",mapping[mid]["latex"],"```",""]
            if n==27 and (BASE/"source/chapter_03_author_additions.json").exists():
                note=load(BASE/"source/chapter_03_author_additions.json")[0]
                out += ["% U0301: author-supplied clarification.",note["en"],""]
                review += ["## U0301 · 用户新增释义","","中文："+note["zh"],"","英文："+note["en"],""]
            continue
        if role=="caption":
            n=1 if p["id"]=="P0078" else 2;tid=f"T{n:02}";caption=by[p["id"]][0]["en"]
            first=r">{\raggedright\arraybackslash}p{0.16\fulllength}" if n==1 else r">{\raggedright\arraybackslash}p{0.17\fulllength}"
            col="@{}"+first+(r">{\raggedright\arraybackslash}X"*(2 if n==1 else 3))+"@{}"
            out += [r"\begin{table}[H]",r"\small",r"\caption{"+latex(caption)+r".\label{tab:"+str(n)+"}}",
                    r"\begin{adjustwidth}{-\extralength}{0cm}",r"\begin{tabularx}{\fulllength}{"+col+"}",r"\toprule"]
            for ri,row in enumerate(tables[tid]["rows"]):
                cells=[]
                for cell in row:
                    pieces=[s for pid in cell["paragraph_ids"] for s in by[pid]]
                    value=" ".join(render(s["en"],mapping) for s in pieces)
                    cells.append(r"\textbf{"+value+"}" if ri==0 else value)
                out.append(" & ".join(cells)+r"\\")
                if ri==0:out.append(r"\midrule")
            out += [r"\bottomrule",r"\end{tabularx}",r"\end{adjustwidth}",r"\end{table}",""]
        elif role=="heading":
            s,=by[p["id"]];cmd=["section","subsection","subsubsection"][p["outline_level"]]
            out += [f"% {s['id']}","\\"+cmd+"{"+latex(s["en"])+"}"]
            if p["outline_level"]==0:out += [r"\label{sec:service-design}"]
            out.append("")
        else:
            for s in by[p["id"]]:out += [f"% {s['id']}",render(s["en"],mapping)]
            out.append("")
        for s in by[p["id"]]:
            zh=re.sub(r"⟦(M\d+)⟧",lambda m:inline(m[1],mapping,False),s["zh_original"])
            en=re.sub(r"⟦(M\d+)⟧",lambda m:inline(m[1],mapping),s["en"])
            review += [f"## {s['id']}","","中文："+zh,"","英文："+en,""]
        if role=="caption":
            for s in [x for x in batch if x["source_locator"].startswith(tid+"-")]:
                zh=re.sub(r"⟦(M\d+)⟧",lambda m:inline(m[1],mapping,False),s["zh_original"])
                en=re.sub(r"⟦(M\d+)⟧",lambda m:inline(m[1],mapping),s["en"])
                review += [f"## {s['id']}","","中文："+zh,"","英文："+en,""]
    (DEST/"sections/03_virtual_reserve_design.tex").write_text("\n".join(out))
    (BASE/"alignment/第3章逐句对照.md").write_text("\n".join(review))
    references();added,total=symbols()
    for fname in ["source/protected_hashes.json","review/batch_01_approved_hashes.json","review/batch_02_approved_hashes.json"]:
        for path,expected in load(BASE/fname).items():
            actual=(ROOT/path) if fname.startswith("source/") else (DEST/path)
            assert hashlib.sha256(actual.read_bytes()).hexdigest()==expected,path
    print(f"Chapter 3: {len(batch)} aligned units, 22 equations, 2 tables, 99 math objects; {added} new symbols, {total} cumulative.")


if __name__=="__main__":main()
