"""保留用户现场内容，调整节点3/4/9；不重建旧基线。"""
from pathlib import Path
import shutil
import nbformat as nbf
root=Path.cwd();path=root/'【1030】总仿真.ipynb';out=root/'outputs/ch4_1030';arc=out/'before_g3_g9_wind4';arc.mkdir(parents=True,exist_ok=True)
nb=nbf.read(path,as_version=4)
if any("'G3'" in c.source and 'reserve_resource_sets' in c.source for c in nb.cells if c.cell_type=='code'):
 raise RuntimeError('当前文件已含G3配置，停止以保护修改前备份')
shutil.copy2(path,arc/path.name)
for f in ['scheme_comparison.csv','dc_income_comparison.csv','economic_sensitivity.csv','network_sensitivity.csv','仿真说明与验收.md','execution_report.json','parameters.json','formula_audit.csv']:
 q=out/f
 if q.exists():shutil.copy2(q,arc/f)
for f in ['wind_inputs.csv','resource_awards.csv','reserve_prices.csv','energy_dispatch.csv','simulation_parameters.json']:
 q=out/'clearing'/f
 if q.exists():shutil.copy2(q,arc/('clearing_'+f))
def cell(fragment,typ):
 x=[c for c in nb.cells if c.cell_type==typ and fragment in c.source]
 if len(x)!=1:raise ValueError((fragment,len(x)))
 return x[0]
def rep(c,a,b):
 count=c.source.count(a)
 if count!=1:raise ValueError((a,count))
 c.source=c.source.replace(a,b,1)
config=cell("'reserve_resource_sets':",'code')
rep(config,"'ordinary_thermal': ['G1','G2','G6','G8','G9']", "'ordinary_thermal': ['G1','G2','G3','G6','G8','G9']")
rep(config,"'ordinary_thermal': ['G1','G6','G8','G9']", "'ordinary_thermal': ['G1','G3','G6','G8','G9']")
rep(config,"# 新增节点9火电的算例假设：初始出力50 MW，报价各档高于A4/G1 50元。", "# 节点9初始出力沿用50 MW；各档报价比节点6机组高50元。节点3机组复制节点2的参数。")
p=cell('wind_specs =','code')
rep(p,"wind_specs = [(1, 3, '2023-07-28', 't07'), (2, 13, '2023-01-28', 't08')]", "wind_specs = [(1, 4, '2023-07-28', 't07'), (2, 13, '2023-01-28', 't08')]")
rep(p,"THERMAL = ['G1', 'G2', 'G6', 'G8', 'G9']", "THERMAL = ['G1', 'G2', 'G3', 'G6', 'G8', 'G9']")
rep(p,"BUS = dict(zip(RESOURCES, [1, 2, 6, 8, 9, 2, 10]))", "BUS = dict(zip(RESOURCES, [1, 2, 3, 6, 8, 9, 2, 10]))")
rep(p,"P0 = dict(zip(THERMAL, [355., 300., 50., 100., CH4_CONFIG['g9_initial_power_mw']]))", "P0 = {'G1':355., 'G2':300., 'G3':300., 'G6':50., 'G8':100., 'G9':CH4_CONFIG['g9_initial_power_mw']}")
a=p.source.index('ENERGY_PRICE = dict(zip(THERMAL,')
b=p.source.index('assert np.all(B_GO[:,0]',a)
block='''# 节点3复制节点2的电能量、正负备用报价及初始出力；节点9逐档比节点6高50元。
ENERGY_PRICE = {'G1':[223,253,283,313,343], 'G2':[181,221,271,331,401],
                'G6':[314,354,374,394,414], 'G8':[242,272,312,362,422]}
ENERGY_PRICE['G3'] = ENERGY_PRICE['G2'].copy()
ENERGY_PRICE['G9'] = [x + CH4_CONFIG['g9_bid_adder_yuan'] for x in ENERGY_PRICE['G6']]
RESERVE_PRICE = {'G1':[220,240,280], 'G2':B_GO[:,1].tolist(), 'G6':[320,340,380],
                 'G8':[230,250,280], 'V2':[180,200,230], 'V10':B_total[:,1].tolist()}
RESERVE_PRICE['G3'] = RESERVE_PRICE['G2'].copy()
RESERVE_PRICE['G9'] = [x + CH4_CONFIG['g9_bid_adder_yuan'] for x in RESERVE_PRICE['G6']]
'''
p.source=p.source[:a]+block+p.source[b:]
plot=cell("COLORS={'G1'",'code')
rep(plot,"'G2':'#228833','G6'", "'G2':'#228833','G3':'#117755','G6'")
rep(plot,"'G2':'火电 G2','G6'", "'G2':'火电 G2','G3':'火电 G3（节点3）','G6'")
text=cell('## 4.5 出清前确定的参与集合','markdown')
rep(text,'| S1 | G1、G2、G6、G8、G9 |', '| S1 | G1、G2、G3、G6、G8、G9 |')
rep(text,'| S2 | G1、G6、G8、G9 |', '| S2 | G1、G3、G6、G8、G9 |')
info=cell('## 5.1 参数与网络矩阵','markdown')
rep(info,'| 风电节点3 / 13 | 指定数据转MW后四舍五入为26 / 44 MW |','| 风电节点4 / 13 | 原区域1风电从节点3移至4，数据不变；指定数据转MW后四舍五入为26 / 44 MW |')
rep(info,'| 新增节点9火电G9 | 电能量报价273/303/333/363/393；正、负备用各270/290/330，分别为A4/G1对应档位+50元/(MW·h)；0—500 MW、单时段爬坡100 MW |','| 新增节点9火电G9 | 电能量报价364/404/424/444/464；正、负备用各370/390/430，分别为节点6机组对应档位+50元/(MW·h)；0—500 MW、单时段爬坡100 MW |\n| 新增节点3火电G3 | 电能量、正负备用价格与节点2机组相同，初始出力300 MW，出力及爬坡限制也相同；在两个方案均参加普通备用 |')
rep(info,'| 火电1 / 2 / 6 / 8 / 9初始出力 | 355 / 300 / 50 / 100 / 50 MW；G9初值为本次算例假设 |','| 火电1 / 2 / 3 / 6 / 8 / 9初始出力 | 355 / 300 / 300 / 50 / 100 / 50 MW；G3复制G2，G9初值为算例假设 |')
notes=cell('## 集成执行说明','markdown')
notes.source+='\n本轮将区域1风电由节点3调整至节点4，节点3新增G3火电并复制G2全部报价和初始出力；G3两方案均参加普通备用。G9报价改为节点6机组逐档加50元。上述调整不改变原误差和备用需求比例。\n'
for c in nb.cells:
 if c.cell_type=='code':c.execution_count=None;c.outputs=[]
nbf.write(nb,path)
print('已按现场文件更新节点；修改前备份：',arc)
