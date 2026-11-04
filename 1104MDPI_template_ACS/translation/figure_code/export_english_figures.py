"""Render saved figure data with approved terminology; never overwrite original outputs."""
from pathlib import Path
import sys,json,hashlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
ROOT=Path(__file__).resolve().parents[3]
CODE=Path(__file__).resolve().parent
OUT=ROOT/'1104MDPI_template_ACS/figures'
sys.path[:0]=[str(CODE),str(ROOT)]
nb=json.loads((CODE/'paper_figures_en.ipynb').read_text())
context={'__name__':'__paper_figure_export__'}
exec(compile(''.join(nb['cells'][1]['source']),'figure_setup','exec'),context)
mapping={(ROOT/item['current']).resolve():f'figure_{n:02}' for n,item in context['FIGURES'].items() if isinstance(n,int)}
mapping[(ROOT/'outputs/paper_figures/edited/arrival_detail/capacity_detail.png').resolve()]='supplement_01'
mapping[(ROOT/'outputs/paper_figures/edited/arrival_paired_capacity/capacity_heatmap.png').resolve()]='supplement_02'
save=Figure.savefig;manifest= json.loads((OUT.parent/'translation/source/english_figure_exports.json').read_text()) if len(sys.argv)>1 else []
selected={int(v) for v in sys.argv[1:]} if len(sys.argv)>1 else None
def save_only_copy(fig,filename,*args,**kwargs):
    path=Path(filename).resolve();stem=mapping.get(path)
    if stem is None:raise ValueError(f'Unmapped output {path}')
    options={k:v for k,v in kwargs.items() if k not in ('dpi','format','metadata')}
    with plt.rc_context({'pdf.fonttype':42,'ps.fonttype':42}):
        for ext in ['pdf','png']:
            target=OUT/f'{stem}.{ext}'
            save(fig,target,dpi=600,format=ext,**options)
            manifest[:]=[e for e in manifest if e['path']!=str(target.relative_to(ROOT/'1104MDPI_template_ACS'))]
            manifest.append({'path':str(target.relative_to(ROOT/'1104MDPI_template_ACS')),'original_save_target':str(path.relative_to(ROOT)),'sha256':hashlib.sha256(target.read_bytes()).hexdigest()})
Figure.savefig=save_only_copy
plt.show=lambda *args,**kwargs:None
context['display']=lambda *args,**kwargs:None
for i,c in enumerate(nb['cells']):
    if c['cell_type']!='code' or i<=1 or (selected is not None and i not in selected):continue
    print('Rendering cell',i,flush=True)
    exec(compile(''.join(c['source']),f'english_figure_cell_{i}','exec'),context)
    plt.close('all')
(OUT.parent/'translation/source/english_figure_exports.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print('Exported',len(manifest),'assets',flush=True)
