"""Export every displayed plot in 论文图片.ipynb from saved data, without simulation."""
from pathlib import Path
import json, re, sys, csv
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from src.paper_figure_style import normalize_figure_text
from PIL import Image

OUT=ROOT/'outputs/paper_figures/latex_hd'
OUT.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({'pdf.fonttype':42,'ps.fonttype':42,'savefig.dpi':600})
notebook=json.loads((ROOT/'论文图片.ipynb').read_text())
namespace={'__name__':'__paper_figure_export__'}
original_savefig=Figure.savefig
records=[]
current={}
def save_hd(fig,filename,*args,**kwargs):
    stem=current['stem']
    normalize_figure_text(fig)
    assert not any(r['stem']==stem for r in records),f'Duplicate figure: {stem}'
    options={k:v for k,v in kwargs.items() if k not in ('dpi','format','metadata')}
    for extension in ('pdf','png'):
        original_savefig(fig,OUT/f'{stem}.{extension}',dpi=600,format=extension,**options)
    with Image.open(OUT/f'{stem}.png') as im:
        size=im.size; dpi=im.info.get('dpi')
    records.append(dict(stem=stem,notebook_cell=current['cell'],title=current['title'],
                        original_save_path=str(filename),width_px=size[0],height_px=size[1],dpi=round(dpi[0]),
                        pdf=f'{stem}.pdf',png=f'{stem}.png'))
    print(f'EXPORTED {stem}: {size[0]} x {size[1]} px + vector PDF',flush=True)
Figure.savefig=save_hd
plt.show=lambda *args,**kwargs:plt.close('all')
heading='';supplement=0
for i,cell in enumerate(notebook['cells']):
    source=''.join(cell.get('source',[]))
    if cell['cell_type']=='markdown':
        heading=source.splitlines()[0].lstrip('# ').strip() if source.strip() else heading
        continue
    if not source.strip():continue
    if i==1:
        import os
        os.chdir(ROOT)
        exec(compile(source,f'论文图片.ipynb:cell_{i}','exec'),namespace)
        namespace['display']=lambda *args,**kwargs:None
        continue
    if cell.get('id') == 'combined-arrivals':
        current.update(stem='figure_02_combined', cell=i, title='图片 2 · Combined arrivals and samples')
        exec(compile(source, f'论文图片.ipynb:cell_{i}', 'exec'), namespace)
        plt.close('all')
        continue
    match=re.match(r'图片\s*(\d+)',heading)
    if match:stem=f'figure_{int(match[1]):02d}'
    else:
        supplement+=1;stem=f'supplement_{supplement:02d}'
    current.update(stem=stem,cell=i,title=heading)
    exec(compile(source,f'论文图片.ipynb:cell_{i}','exec'),namespace)
    plt.close('all')
    if stem != 'figure_01' and not any(r['stem'] == stem for r in records):
        raise RuntimeError(f'No figure exported from {heading}')
with (OUT/'figure_manifest.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator="\n");w.writeheader();w.writerows(records)
(OUT/'figure_manifest.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
lines=['% Add \\usepackage{graphicx} in the preamble.','% Paths below assume compilation from the project root.','']
lines += [
    r'\begin{figure}[htbp]',
    r'  \centering',
    r'  \includegraphics[width=7cm]{outputs/paper_figures/edited/figure_01_topology.png}',
    r'  \caption{Topology of the modified IEEE-14-bus system.}',
    r'  \label{fig:figure-01}',
    r'\end{figure}',
    '',
]
for r in records:
    lines += [f"% {r['title']}",r'\begin{figure}[htbp]',r'  \centering',
              f"  \\includegraphics[scale=1]{{outputs/paper_figures/latex_hd/{r['pdf']}}}",
              r'  \caption{Replace with the final manuscript caption.}',f"  \\label{{fig:{r['stem'].replace('_','-')}}}",r'\end{figure}','']
(OUT/'include_figures.tex').write_text('\n'.join(lines))
(OUT/'README.txt').write_text('本文件夹包含论文图片.ipynb的图2—图27及两幅补充图。\n每幅提供矢量PDF和600 dpi PNG，依据笔记本绘图代码及已保存数据重新生成，未重新运行仿真。\nLaTeX优先使用PDF，坐标、曲线与文字保持矢量；热力图数据层可含栅格，按600 dpi导出。\nfigure_manifest.csv/json记录图号、标题、笔记本单元格、像素及原路径。\ninclude_figures.tex为插图示例，路径以项目根目录为编译目录，caption需要替换为正文图注。\n图1以本目录的最新 figure_01.png 为源图，7 cm 方形版另存于 edited/figure_01_topology.png。\n重新导出：/opt/anaconda3/bin/python scripts/export_paper_figures_hd.py\n')
print(f'COMPLETE: {len(records)} figures, {len(records)*2} image files; {OUT}',flush=True)
