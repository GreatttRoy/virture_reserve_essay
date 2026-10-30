"""按当前出力核对报价容量，标出有序图号；不重建或更改优化模型。"""
from pathlib import Path
import shutil
import nbformat as nbf
p=Path('【1030】总仿真.ipynb');out=Path('outputs/ch4_1030');backup=out/'before_price_and_figure_audit';backup.mkdir(exist_ok=True)
if (backup/p.name).exists():raise RuntimeError('已有修改前备份；避免重复执行覆盖备份')
shutil.copy2(p,backup/p.name)
for name in ['clearing/reserve_segments.csv','clearing/price_sensitivity_audit.csv','clearing/regional_down_reserve_curves.png','all_figure_manifest.json','仿真说明与验收.md']:
 src=out/name
 if src.exists():shutil.copy2(src,backup/src.name)
n=nbf.read(p,as_version=4)
def cell(fragment,kind='code'):
 found=[c for c in n.cells if c.cell_type==kind and fragment in c.source]
 if len(found)!=1:raise ValueError(f'无法唯一定位 {fragment!r}，发现{len(found)}处')
 return found[0]
def replace(c,a,b):
 count=c.source.count(a)
 if count!=1:raise ValueError(f'无法唯一替换 {a!r}，发现{count}处')
 c.source=c.source.replace(a,b,1)
c=cell('segments=pd.DataFrame(segment_rows)')
a=c.source.index("# 报价原始三档仍保留；")
b=c.source.index("prices=pd.DataFrame(price_rows)",a)
block='''# 原始报价不变；图中按各方案的基准出力截取当前物理可留备用。
segments['network_deliverable_mw'] = segments.offered_mw
for (scheme,g,direction), indexes in segments.groupby(['scheme','resource','direction']).groups.items():
    group = segments.loc[indexes]
    if g in THERMAL:
        base_power = FULL[scheme]['p'][g].X
        physical = max(0., 500. - base_power) if direction == 'up' else max(0., base_power)
    elif g == 'V10' and direction == 'up':
        physical = max(0., LOAD[BUS[g]-1] - CH4_CONFIG['virtual_fixed_load_mw'])
    else:
        physical = 0.
    physical = min(30., physical)  # 三档申报上限及本算例响应爬坡上限。
    segments.loc[indexes, 'network_deliverable_mw'] = np.minimum(
        group.offered_mw, np.maximum(0., physical - (group.segment-1)*10.))
check('逐档中标不超过当前基准出力下可交付档位',
      bool((segments.awarded_mw <= segments.network_deliverable_mw + FEAS_TOL).all()),
      '各机组容量界与分段容量联合核对')
'''
c.source=c.source[:a]+block+c.source[b:]
c.source+='''\n# 诊断不同含义的价格：固定现有基准出力和重新联合优化分别扰动备用需求。
from src.ch4_price_diagnostics import diagnose as diagnose_reserve_price
PRICE_DIAGNOSTICS = diagnose_reserve_price(globals(), OUT, EPS, segments)
print('区域2负备用：固定基准出力与联合优化扰动对照')
print(PRICE_DIAGNOSTICS.to_string(index=False))
'''
c=cell("fig,axes=plt.subplots(1,2,figsize=(12,4),layout='constrained',sharey=True)")
needle="for suffix in ('png','pdf'): fig.savefig(output_dir/f'clearing_bid_curves.{suffix}',dpi=180,bbox_inches='tight')"
replace(c,needle,"CH23_FIGURE_COUNT = len([x for x in FIGURE_PATHS if x.suffix == '.png']) + len(CH3_PNGS)\nfig.text(.5,-.025,f'图 {CH23_FIGURE_COUNT+1}',ha='center',va='top',fontsize=11)\n"+needle+"\nprint(f'图 {CH23_FIGURE_COUNT+1}：原始联合体与节点2备用报价')")
c=cell('def save_plot(fig,name):')
needle="def save_plot(fig,name):\n    for suffix in ('png','pdf'):"
replace(c,needle,"def save_plot(fig,name):\n    number = CH23_FIGURE_COUNT + 2 + len(figure_files)//2\n    fig.text(.5,-.015,f'图 {number}',ha='center',va='top',fontsize=11)\n    print(f'图 {number}：{name}')\n    for suffix in ('png','pdf'):")
replace(c,"xlabel='累计有效可交付容量 / MW'", "xlabel='当前基准出力下累计可用报价容量 / MW'")
replace(c,"label=f'出清价 {price:g} 元/(MW·h)'", "label=f'联合边际价 {price:g} 元/(MW·h)'")
replace(c,"ax.plot(demand,price,'o',color='#CC3311',ms=5,zorder=5)", "ax.plot(demand,price,'o',color='#CC3311',ms=5,zorder=5,label='需求量与联合边际价')")
c=cell('## 5.5 备用阶梯曲线与成本对比','markdown')
c.source+='\n\n图中阶梯按机组当前基准出力裁剪各档可用备用容量；原始申报档宽保留在 `reserve_segments.csv` 的 `offered_mw`。虚线为电能量与备用联合优化得到的备用需求边际值，不强制位于固定基准出力的报价阶梯上。扰动与容量核对见 `fixed_vs_joint_price_audit.csv` 和 `thermal_reserve_capacity_audit.csv`。\n'
for c in n.cells:
 if c.cell_type=='code':c.execution_count=None;c.outputs=[]
nbf.write(n,p)
print('已更新现场notebook；原始版本备份于',backup)
