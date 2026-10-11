"""Download/copy legal full texts and validate headers and page counts."""
from __future__ import annotations
import csv
import json
import shutil
import subprocess
import urllib.request
from pathlib import Path
from .common import ROOT,Progress,write_csv,write_json

FOLDER=ROOT/"refs/ch6_experiments"
AUTHORS={
 1:"Zhang, Weiqi and Roald, Line A. and Chien, Andrew A. and Birge, John R. and Zavala, Victor M.",
 2:"Acun, Fatih and Paschalidis, Ioannis Ch. and Coskun, Ayse K.",
 3:"De Maio, Vincenzo and Prodan, Radu and Benedict, Shajulin and Kecskemeti, Gabor",
 4:"Dvorkin, Vladimir",
 5:"Tsiligkaridis, Athanasios and Andrianesis, Panagiotis and Coskun, Ayse K. and Caramanis, Michael C. and Paschalidis, Ioannis Ch.",
 6:"Chen, Min and Gao, Ciwei and Shahidehpour, Mohammad and Li, Zuyi"
}
PAPERS=[
 (1,2020,"Flexibility from Networks of Data Centers: A Market Clearing Formulation with Virtual Links","Electric Power Systems Research","10.1016/j.epsr.2020.106723","https://arxiv.org/abs/1910.05443","https://arxiv.org/pdf/1910.05443","01_virtual_links.pdf","market_efficiency"),
 (2,2024,"Conductor: A Collaboration Framework for Multi-Data-Center Demand Response","IGSC","10.1109/IGSC64514.2024.00013","https://ieeexplore.ieee.org/document/10765842/","https://www.bu.edu/peaclab/files/2024/10/CollaborationDataCentersIGSCC24CameraReadyv5-1.pdf","02_conductor.pdf","collaboration_DR"),
 (3,2016,"Modelling energy consumption of network transfers and virtual machine migration","Future Generation Computer Systems","10.1016/j.future.2015.07.007","https://researchonline.ljmu.ac.uk/id/eprint/3971/","https://researchonline.ljmu.ac.uk/id/eprint/3971/1/fgcs-post-refereeing-final-07072015.pdf","03_migration_energy.pdf","migration_cost"),
 (4,2025,"Agent Coordination via Contextual Regression (AgentCONCUR) for Data Center Flexibility","IEEE Transactions on Power Systems","10.1109/TPWRS.2024.3442954","https://doi.org/10.1109/TPWRS.2024.3442954","https://arxiv.org/pdf/2309.16792","04_agentconcur.pdf","coordination_incentives"),
 (5,2025,"Distributed Economic Dispatch in Power Networks Incorporating Data Center Flexibility","IEEE Transactions on Sustainable Computing","10.1109/TSUSC.2025.3538817","https://doi.org/10.1109/TSUSC.2025.3538817","https://www.bu.edu/peaclab/files/2025/05/Distributed_Economic_Dispatch_in_Power_Networks_Incorporating_Data_Center_Flexibility.pdf","05_distributed_dispatch.pdf","system_cost"),
 (6,2021,"Incentive-Compatible Demand Response for Spatially Coupled Internet Data Centers in Electricity Markets","IEEE Transactions on Smart Grid","10.1109/TSG.2021.3053433","https://doi.org/10.1109/TSG.2021.3053433","local","06_incentive_compatible_DR.pdf","welfare_and_income")
]

def main():
    for p in [FOLDER/"pdfs",FOLDER/"metadata",FOLDER/"logs"]:p.mkdir(parents=True,exist_ok=True)
    entries=[]
    for rank,year,title,journal,doi,article,url,filename,scope in PAPERS:
        entries.append(dict(rank=rank,scope=scope,year=year,title=title,journal=journal,doi=doi,publisher="IEEE" if doi.startswith("10.1109") else "Elsevier",article_url=article,local_pdf="",target_filename=filename,notes="Author/open manuscript or existing local copy; verify version before citation"))
    with (FOLDER/"papers.tsv").open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(entries[0]),delimiter="\t");w.writeheader();w.writerows(entries)
    write_csv(FOLDER/"papers.csv",entries)
    subprocess.run(["/usr/bin/python3",str(Path.home()/".codex/skills/download-institutional-papers/scripts/normalize_paper_folder.py"),str(FOLDER)],check=True)
    progress=Progress(len(PAPERS),"论文全文")
    manifest=[]
    for rank,year,title,journal,doi,article,url,filename,scope in PAPERS:
        target=FOLDER/"pdfs"/filename;status="existing-local" if url=="local" else "downloaded-oa";reason="existing user-supplied full text" if url=="local" else "author/open manuscript; journal citation does not imply identical published layout";pages=0
        try:
            if not target.exists():
                if url=="local":
                    matches=list((ROOT/"refs").glob("**/Chen*Incentive-Compatible*/*_origin.pdf"))
                    if not matches:raise FileNotFoundError("Local manuscript not found")
                    shutil.copy2(matches[0],target);status="existing-local";reason=str(matches[0].relative_to(ROOT))
                else:
                    req=urllib.request.Request(url,headers={"User-Agent":"Academic reference retrieval"})
                    with urllib.request.urlopen(req,timeout=30) as response:
                        body=response.read()
                    if not body.startswith(b"%PDF-"):raise ValueError("Returned content is not a PDF; no retries against access controls")
                    target.write_bytes(body)
            with target.open("rb") as f:
                if f.read(5)!=b"%PDF-":raise ValueError("Invalid PDF header")
            info=subprocess.run(["/opt/homebrew/bin/pdfinfo",str(target)],capture_output=True,text=True,check=True).stdout
            pages=int(next(x.split(":",1)[1].strip() for x in info.splitlines() if x.startswith("Pages:")))
            subprocess.run(["/opt/homebrew/bin/pdftotext","-layout",str(target),str(FOLDER/"metadata"/(target.stem+".txt"))],check=True)
            write_json(FOLDER/"metadata"/(target.stem+".json"),dict(title=title,doi=doi,article_url=article,download_url=url,pages=pages,version_note=reason))
        except Exception as e:
            status="failed";reason=str(e)
            if target.exists():target.unlink()
        manifest.append(dict(rank=rank,status=status,title=title,doi=doi,publisher="IEEE" if doi.startswith("10.1109") else "Elsevier",article_url=article,saved_path=str(target.relative_to(ROOT)) if target.exists() else "",pages=pages,bytes=target.stat().st_size if target.exists() else 0,reason=reason))
        progress.step(f"{filename}: {status}, {pages}页")
    with (FOLDER/"download_manifest.tsv").open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(manifest[0]),delimiter="\t");w.writeheader();w.writerows(manifest)
    for entry,item in zip(entries,manifest):
        entry['local_pdf']=item['saved_path']
    with (FOLDER/"papers.tsv").open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(entries[0]),delimiter="\t");w.writeheader();w.writerows(entries)
    (FOLDER/"README.md").write_text("# 第六章实验参数与市场效率参考全文\n\n"
        +"已校验 PDF 文件头、页数，并保存可搜索文本。开放作者稿与出版版本可能不同；本地已有全文不标记为本轮网络下载。\n\n"
        +"\n".join(f"- {x['rank']}. {x['title']}：{x['status']}，{x['pages']} 页。" for x in manifest)
        +"\n\n详见 papers.tsv、download_manifest.tsv、references.bib 与 metadata/。正文引用前按实际版本核验。\n",encoding="utf-8")
    write_bibliography()


def write_bibliography():
    entries=[]
    for r,y,t,j,d,article,url,filename,scope in PAPERS:
        kind='inproceedings' if r==2 else 'article'
        venue='booktitle' if r==2 else 'journal'
        note='Local full text: arXiv:1910.05443v1 (2019), 7 pages; published-version metadata not independently compared' if r==1 else 'Full-text version and provenance recorded in download_manifest.tsv'
        entries.append(f"@{kind}{{ch6ref{r},\n  author = {{{AUTHORS[r]}}},\n  title = {{{t}}},\n  year = {{{y}}},\n  {venue} = {{{j}}},\n  doi = {{{d}}},\n  url = {{{article}}},\n  note = {{{note}}}\n}}")
    (FOLDER/'references.bib').write_text('\n\n'.join(entries)+'\n',encoding='utf-8')


if __name__=="__main__":main()
