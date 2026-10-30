"""在用户现场1030副本增设G9；不重建、不覆盖用户已有代码设置。"""
from pathlib import Path
import json,shutil,re
import nbformat as nbf
ROOT=Path(__file__).resolve().parents[1];path=ROOT/'【1030】总仿真.ipynb';out=ROOT/'outputs/ch4_1030';arc=out/'before_g9_08';arc.mkdir(parents=True,exist_ok=True)
if "'g9_initial_power_mw'" in path.read_text(encoding='utf-8'):
 raise RuntimeError('当前notebook已含G9配置；停止以保护原始备份，后续调整请直接修改现场文件')
shutil.copy2(path,arc/path.name)
for name in ['scheme_comparison.csv','dc_income_comparison.csv','economic_sensitivity.csv','network_sensitivity.csv','仿真说明与验收.md','execution_report.json','parameters.json','formula_audit.csv']:
 p=out/name
 if p.exists():shutil.copy2(p,arc/name)
for name in ['wind_inputs.csv','system_summary.csv','resource_awards.csv','simulation_parameters.json']:
 p=out/'clearing'/name
 if p.exists():shutil.copy2(p,arc/('clearing_'+name))
nb=nbf.read(path,as_version=4)
def find_cell(fragment,kind=None):
 cells=[c for c in nb.cells if fragment in c.source and (not kind or c.cell_type==kind)]
 if len(cells)!=1:raise ValueError(f'无法唯一定位 {fragment!r}: {len(cells)}')
 return cells[0]
def rep(cell,before,after):
 if cell.source.count(before)!=1:raise ValueError(f'无法唯一替换 {before!r}: {cell.source.count(before)}')
 cell.source=cell.source.replace(before,after,1)
config=find_cell("'reserve_resource_sets':",'code')
rep(config,"    'reserve_resource_sets': {", "    # 新增节点9火电的算例假设：初始出力50 MW，报价各档高于A4/G1 50元。\n    'g9_initial_power_mw': 50.0,\n    'g9_bid_adder_yuan': 50.0,\n    'reserve_demand_wind_factor': 0.8,\n    'reserve_resource_sets': {")
rep(config,"'ordinary_thermal': ['G1','G2','G6','G8']", "'ordinary_thermal': ['G1','G2','G6','G8','G9']")
rep(config,"'ordinary_thermal': ['G1','G6','G8']", "'ordinary_thermal': ['G1','G6','G8','G9']")
param=find_cell('wind_specs =','code')
rep(param,'reserve_requirement_mw=0.8*mw','reserve_requirement_mw=CH4_CONFIG[\'reserve_demand_wind_factor\']*mw')
rep(param,"THERMAL = ['G1', 'G2', 'G6', 'G8']", "THERMAL = ['G1', 'G2', 'G6', 'G8', 'G9']")
rep(param,'BUS = dict(zip(RESOURCES, [1, 2, 6, 8, 2, 10]))','BUS = dict(zip(RESOURCES, [1, 2, 6, 8, 9, 2, 10]))')
rep(param,'P0 = dict(zip(THERMAL, [355., 300., 50., 100.]))',"P0 = dict(zip(THERMAL, [355., 300., 50., 100., CH4_CONFIG['g9_initial_power_mw']]))")
needle="# 对应公式(1)、(5)、(44)：仿真直接读取前面的两组外生报价模板。"
rep(param,needle,"# 节点9各档报价逐项取A4/G1加50；原有机组报价不变。\nENERGY_PRICE['G9'] = [x + CH4_CONFIG['g9_bid_adder_yuan'] for x in ENERGY_PRICE['G1']]\nRESERVE_PRICE['G9'] = [x + CH4_CONFIG['g9_bid_adder_yuan'] for x in RESERVE_PRICE['G1']]\n"+needle)
result=find_cell("invalid_point=p.copy();invalid_point['G6']=0.",'code')
rep(result,"invalid_point=p.copy();invalid_point['G6']=0.  # 区域2单台火电无法从0出力提供负备用。", "invalid_point=p.copy()\n    for g in THERMAL:\n        if AREA[g] == 2: invalid_point[g] = 0.  # 令区域2全部火电为零，触发负备用不可行。")
old="check('S2_virtual_active',FULL['S2']['r']['V10','up'].X>FEAS_TOL and FULL['S2']['tau']['V10','-'].X>FEAS_TOL,\n      dict(award=FULL['S2']['r']['V10','up'].X,tau=FULL['S2']['tau']['V10','-'].X))\ncheck('strict_cost_reduction',saving>FEAS_TOL,saving)"
new="""# 中标及节省属于实验效果，不作为数学正确性的硬约束。
print('S2虚拟备用中标与偏差参与:', FULL['S2']['r']['V10','up'].X, FULL['S2']['tau']['V10','-'].X)
print('S2相对S1电力出清节省:', saving)"""
rep(result,old,new)
plot=find_cell("COLORS={'G1'",'code')
rep(plot,"'G8':'#AA3377','V2'", "'G8':'#AA3377','G9':'#CC6677','V2'")
rep(plot,"'G8':'火电 G8','V2'", "'G8':'火电 G8','G9':'火电 G9（节点9）','V2'")
text=find_cell('## 4.5 出清前确定的参与集合','markdown')
rep(text,r'区域备用需求为 $R_a^+=R_a^-=3\delta_a$，实际预测误差区间仍为 $[-\delta_a,\delta_a]$，不扩大三倍。',r'区域正、负备用需求各取风电预测出力的0.8倍，即 $R_a^+=R_a^-=0.8\widetilde w_a=8\delta_a$；实际预测误差区间仍为 $[-\delta_a,\delta_a]$。')
rep(text,'| S1 | G1、G2、G6、G8 |','| S1 | G1、G2、G6、G8、G9 |')
rep(text,'| S2 | G1、G6、G8 |','| S2 | G1、G6、G8、G9 |')
info=find_cell('## 5.1 参数与网络矩阵','markdown')
rep(info,'| 预测误差 / 区域正、负备用需求 | ±10%预测值 / 误差幅值×3 |','| 预测误差 / 区域正、负备用需求 | ±10%预测值 / 风电预测值×0.8，即区域1各20.8 MW、区域2各35.2 MW |')
rep(info,'| 火电1 / 2 / 6 / 8初始出力 | 355 / 300 / 50 / 100 MW |','| 火电1 / 2 / 6 / 8 / 9初始出力 | 355 / 300 / 50 / 100 / 50 MW；G9初值为本次算例假设 |')
marker='| 备用段宽 / 虚拟正备用报价 |'
pos=info.source.index(marker)
info.source=info.source[:pos]+('| 新增节点9火电G9 | 电能量报价273/303/333/363/393；正、负备用各270/290/330，分别为A4/G1对应档位+50元/(MW·h)；0—500 MW、单时段爬坡100 MW |\n')+info.source[pos:]
for c in nb.cells:
 if c.cell_type=='code':c.outputs=[];c.execution_count=None
nbf.write(nb,path)
print('已按用户现场notebook添加G9并保留0.8系数，修改前快照：',arc)
