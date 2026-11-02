"""从保存基线同步目标总仿真；不修改源纯出清本及其他旧笔记本。"""
from pathlib import Path
from copy import deepcopy
from pprint import pformat
import json,re
import numpy as np

ROOT=Path.cwd();OUT=ROOT/'outputs/ch4_congestion_1101';BASE=OUT/'baselines/before.ipynb'
n=json.loads(BASE.read_text());ns={};exec(''.join(n['cells'][3]['source']),ns)
selected=OUT/'parameter_trials/accepted_candidate.json'
if not selected.exists():raise RuntimeError('先完成主场景参数验收，不将未验收候选作为默认值')
clearing=json.loads(selected.read_text());clearing['output_dir']='outputs/ch4_congestion_1101';clearing['offer_mode']='queued'
# 主配置采用联络线正反方向对称限额，保留候选文件原始记录。
for line in ('5-6','7-9','4-9'):
    upper=clearing['line_bounds_mw'][line][1];clearing['line_bounds_mw'][line]=[-upper,upper]
clearing.pop('search_options',None)
ch4=deepcopy(ns['CH4_CONFIG']);ch4.update(output_dir='outputs/ch4_congestion_1101',min_headroom_mw=1.,min_saving_fraction=.01,
 min_region_cost_ratio=1.1,min_profit_improvement=.1,min_scan_line_limit_mw=1e-4)
ch4.pop('reserve_demand_wind_factor',None)
parameters=deepcopy(ns['PARAMETERS']);parameters['output_dir']='outputs/ch4_congestion_1101/ch2'
ch3=deepcopy(ns['CH3_PARAMETERS']);ch3['output_dir']='outputs/ch4_congestion_1101/ch3';ch3['generator_notebook']='纯出清模型验证.ipynb'
source='''# 全部计算配置；候选搜索不在主实验运行时自动启动。
from pathlib import Path
import sys
import numpy as np
import pandas as pd
ROOT = Path.cwd()
if not (ROOT/'src/ch2_simulation.py').exists(): raise RuntimeError('请从项目根目录运行')
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
SHOW_CH23_FIGURES = False
PARAMETERS = '''+pformat(parameters,width=100,sort_dicts=False)+'\n\nCH3_PARAMETERS = '+pformat(ch3,width=100,sort_dicts=False)+'\n\nCH4_CONFIG = '+pformat(ch4,width=100,sort_dicts=False)+'\n\nCLEARING_CONFIG = '+pformat(clearing,width=100,sort_dicts=False)+'\n'

def code(i,s):n['cells'][i].update(source=s.splitlines(keepends=True),outputs=[],execution_count=None)
def md(i,s):n['cells'][i]['source']=s.splitlines(keepends=True)
code(3,source)
for cell in n['cells']:
    if cell['cell_type']=='code':
        text=''.join(cell['source']).replace('FIGURE_PATHS = plot_results(RESULT)','FIGURE_PATHS = plot_results(RESULT, label_panels=True)').replace('plot_ch3_results(CH3_RESULT, CH3_FIRST_FIGURE)','plot_ch3_results(CH3_RESULT, CH3_FIRST_FIGURE, label_panels=True)')
        cell['source']=text.splitlines(keepends=True)
md(0,'''# 1101 阻塞总仿真：任务报价、区域共享备用与消融

从首代码块依次执行。第二、三章采用现有任务模型和同一样本，queued联合报价接入六机组出清。首单元集中全部计算配置，绘图参数在绘图单元；全部新结果写入 `outputs/ch4_congestion_1101/`。

主图1—6沿用纯出清本样式，图7为数据中心利润，后续为成本口径和DR、风险、线路敏感性。参考源纯出清本与旧总仿真不回写；本目标本第四章及必要的服务区域结算公式已同步。
''')
md(14,'''## 集成执行说明

S1普通备用包含六台火电，关闭虚拟备用；S2的G2仍参与电能量但作为配套火电退出普通备用，V10接入第三章queued正备用报价。参与集合在出清前确定。资源可以为不同服务区域分配备用，按各服务区域边际价格结算。

基准使用预测风电；实际误差与备用响应共同进入调用潮流，不加入全量备用注入。跨区交换可变，逐联络线和断面设双向限额。第二、三章恢复与风险成本通过报价接入，本次电网仍为单时段DC联合出清。

S1数据中心独立参与DR，S2获得虚拟备用分成。DCO利润为各档分成收入减实际中标DCO报价成本；任务模型另计算实际中标量的真实模拟增量成本作核验。DR两中心风险合并后只扣一次，不回写电网负荷，扣DR后的比较成本与原调度报价成本分别报告。
''')
md(15,'''# 六机组出清与独立验证

采用Gurobi环境及 `ch3_gurobi` 内核。虚拟备用三档价格来自本次第三章queued计算，普通G2报价保持160/180/200，配套GO报价保持150/160/180。报价模板只打印和保存，不占主图编号。
''')
code(16,'''CH4_MODE = CH4_CONFIG['offer_mode']
CH4_OFFER = CH3_RESULT['offers'].query('mode==@CH4_MODE').copy()
B_total = CH4_OFFER[['increment_mw','lambda_joint']].to_numpy(float)
B_GO = np.asarray(CH4_CONFIG['ordinary_go_curve'],float)
print('本次真实虚拟备用报价：'); display(CH4_OFFER)
''')
md(17,(ROOT/'docs/1101_阻塞出清与结算公式.md').read_text())
md(18,'''# 5 IEEE14算例及求解

区域1为节点1—5、7、8，区域2为节点6、9—14；联络线为5—6、7—9、4—9。风电接入节点4和13；节点3同时保留G3火电。六台火电能量报价五档各100 MW，普通备用三档各10 MW，新增G3/G9沿用目标本原报价。

负荷、风电规模与误差、初始出力及线路容量均是本次设计算例参数，以首代码块为准；原始IEEE14拓扑、阻抗和变压器变比保留。节点10基线60 MW含固定功耗10 MW；中标还受任务、配套机组和申报容量限制。
''')
code(19,'''import importlib
import src.congestion_clearing as market
import src.congestion_figures as market_figures
import src.ch4_congestion_integration as integration
import src.ch4_congestion_figures as integration_figures
for module in (market,market_figures,integration,integration_figures): importlib.reload(module)
NOTEBOOK = ROOT/'【1101 阻塞】总仿真至消融实验.ipynb'
DATA_CONFIG, _ = integration.attach_offer(CLEARING_CONFIG, CH3_RESULT)
DATA = market.prepare(DATA_CONFIG)
print('总负荷 / 风电预测 / 火电需求 MW：',DATA['load'].sum(),DATA['wind'].sum(),DATA['load'].sum()-DATA['wind'].sum())
print('服务区域正负备用需求：',DATA['requirements'])
''')
code(21,'''# 对应第四章48—92及附加编号：完整LP、Benders和价格物理验算。
GRID = integration.run_clearing(CLEARING_CONFIG,CH3_RESULT,NOTEBOOK)
FULL = GRID['results']; FRAMES = GRID['frames']
display(FRAMES['energy_dispatch']); display(FRAMES['reserve_awards'])
''')
code(23,'''# 固定等式对偶和含变量界的Farkas证书，分别生成最优性割和可行性割。
display(FRAMES['benders_history'])
print('完整LP/Benders目标：',[(s,r['objective'],GRID['benders'][s]['upper']) for s,r in FULL.items()])
''')
code(25,'''print('表1 联络线阻塞、余量和影子价格')
display(FRAMES['congestion_table'].query('is_tie'))
print('市场计算验收：',int(FRAMES['acceptance'].passed.sum()),'/',len(FRAMES['acceptance']))
print('价格微扰核验：',int(FRAMES['price_audit'].passed.sum()),'/',len(FRAMES['price_audit']))
display(FRAMES['regional_costs']); display(FRAMES['resource_settlement'])
assert FRAMES['acceptance'].passed.all() and FRAMES['price_audit'].passed.all()
''')
md(26,'''## 5.5 图1—6：网络、价格、报价及成本

全系统报价按原始档位排序；颜色表示资源所在地，粗线为真实中标。服务区域容量另图展示，不把区域分配比例缩放进报价档宽。两区需求各自从零起计；电能量图同时标出总负荷和扣除预测风电后的火电需求。

区域价格用不同线型和交错标记，同价时仍可辨认；区域内存在节点价差时，节点均价只作描述，不当成统一结算价。报价阶梯与联合边际价格不保证在需求处相交。
''')
code(27,'''# 图形配置独立于计算；前六图与源纯出清本统一。
PLOT_STYLE = dict(fonts=['Arial Unicode MS','Heiti SC','SimHei','DejaVu Sans'],
 font_size=10,title_size=14,dpi=180,formats=['png','pdf'],dark='#4C566A',bright='#00A6A6',
 reserve_resource_colors={'G1':'#173A63','G2':'#57335C','G3':'#66501F','G8':'#285943',
                         'G6':'#F5A623','G9':'#F2776A','V10':'#00CFE3'},
 label_subplots=True,show_lower_flow_limit=True,transfer_size=(14,5.5),energy_size=(15,10),reserve_size=(16,18),cost_size=(17,5.5),benders_size=(12,5))
MAIN_FIGURES = market_figures.plot_results(GRID['data'],FRAMES,GRID['out'],PLOT_STYLE)
for item in MAIN_FIGURES:
 print('图',item['number'],item['title']);display(Image(filename=item['files'][0]))
''')
md(28,'''## 5.6 市场结果与适用边界

资源所在地报价成本、服务区域容量支付及数据中心净利润分别保存。第二、三章任务模型与电网保持原目标本的独立尺度，通过可交付容量和真实报价相连；未扩展为多时段电网恢复模型。无功、电压、交流安全和调用后的电能量结算不在本轮范围。
''')
code(29,'''print('两方案完整LP目标：',{s:r['objective'] for s,r in FULL.items()})
print('S2虚拟正备用：',FULL['S2']['r'].get(('V10','up'),0.))
display(FRAMES['dco_settlement']);display(FRAMES['dco_service_segment_settlement'])
''')
code(31,'''# 第三章真实成本与报价接入服务区域结算、DR及式97利润。
INTEGRATED = integration.run_integration(GRID,CH3_RESULT,CH4_CONFIG)
EXTRA_FIGURES = integration_figures.plot_integration(INTEGRATED,first_figure=7,style={'label_subplots':True})
ALL_FIGURES = MAIN_FIGURES+EXTRA_FIGURES
import json
(INTEGRATED['out']/'all_figure_manifest.json').write_text(json.dumps(ALL_FIGURES,ensure_ascii=False,indent=2)+'\\n')
REPORT_PATH = integration_figures.write_report(INTEGRATED,NOTEBOOK)
display(INTEGRATED['finance']);display(INTEGRATED['targets']);display(INTEGRATED['checks'])
for item in EXTRA_FIGURES:
 print('图',item['number'],item['title']);display(Image(filename=item['files'][0]))
print('报告：',REPORT_PATH)
''')
# 只改第三章收入表达及解释，报价成本、分成比例与风险公式不改。
s=''.join(n['cells'][11]['source'])
new39=r'''$$R_{revenue}^{m,k}(\tau)=\begin{cases}\dfrac{q_{m,k}}{\sum_jq_{m,j}}I_m,&\sum_jq_{m,j}>0,\\0,&\sum_jq_{m,j}=0.\end{cases}\tag{39}$$

$$I_m=\Delta t\sum_{a\in\mathcal A}\pi_a^{R+}r_{ma}^+.\tag{39a}$$

$$I_g^{R\pm}=\Delta t\sum_{a\in\mathcal A}\pi_a^{R\pm}r_{ga}^{\pm}.\tag{39b}$$'''
s=re.sub(r'\$\$(.*?)\$\$',lambda m:new39 if '(39)' in m.group(1) else m.group(0),s,flags=re.S)
s=s.replace('其中，$\\lambda_{clear}(t)$为市场统一备用出清价格。','其中，$q_{m,k}$为实际中标档位容量；联合体按服务区域结算总收入，再按各档实际中标容量比例拆分。该比例只用于结算，不改变原始报价或出清结果。常规备用资源同样按式（39b）结算。')
md(11,s)
s=''.join(n['cells'][32]['source']).replace('（默认显示为图6）','（默认显示为图7）');md(32,s)
# 删除过时的跨区固定计划叙述，其余DR93—96原式保留。
n['metadata']['kernelspec']={'display_name':'env_gurobi','language':'python','name':'ch3_gurobi'}
for cell in n['cells']:
 if cell['cell_type']=='code':cell['outputs']=[];cell['execution_count']=None
path=ROOT/'【1101 阻塞】总仿真至消融实验.ipynb';path.write_text(json.dumps(n,ensure_ascii=False,indent=1)+'\n')
(OUT/'main_clearing_config.json').write_text(json.dumps(clearing,ensure_ascii=False,indent=2)+'\n')
(OUT/'main_integration_config.json').write_text(json.dumps(ch4,ensure_ascii=False,indent=2)+'\n')
print(path)
