"""只替换指定笔记本代码单元；Markdown及其顺序必须完全不变。"""
import json
from pathlib import Path
from pprint import pformat

root=Path.cwd();path=root/'【1031 加入阻塞】纯出清模型验证.ipynb'
n=json.loads(path.read_text());before=[c['source'] for c in n['cells'] if c['cell_type']=='markdown']
config=json.loads((root/'outputs/results/congestion_1101/main_config.json').read_text())
code={
1:'''from pathlib import Path
import importlib
import numpy as np
import pandas as pd
from IPython.display import display, Image

ROOT = Path.cwd()
NOTEBOOK = ROOT / '【1031 加入阻塞】纯出清模型验证.ipynb'
assert NOTEBOOK.exists(), '请从项目根目录启动笔记本'

# 全部计算参数：风电/误差/需求分别配置；主运行不自动覆盖参数或重启候选搜索。
# 本轮原Markdown完整保留；旧参数描述的执行适配见输出目录的独立修改记录。
CONFIG = '''+pformat(config,width=105,sort_dicts=False)+'''

# 外生报价模板，每行[增量容量MW, 边际报价元/(MW·h)]。
B_total = np.column_stack([np.full(3, CONFIG['reserve_segment_mw']), CONFIG['reserve_prices']['V10']])
B_GO = np.column_stack([np.full(3, CONFIG['reserve_segment_mw']), CONFIG['reserve_prices']['G2']])
print('执行新版公式(1)—(43)；保留的旧版公式、旧参数叙述及DR草稿不作为运行配置。')
print('B_total =', B_total.tolist(), '\\nB_GO =', B_GO.tolist())
''',
4:'# 原Markdown完整保留。执行适配独立输出，不在此修改公式。\n',
6:'''import src.congestion_clearing as clearing
import src.congestion_figures as figures
importlib.reload(clearing)
importlib.reload(figures)
DATA = clearing.prepare(CONFIG)
print('基准状态W=0；预测出力与备用调用状态分别处理。')
print('总负荷 / 风电预测 / 火电需求（MW）：', DATA['load'].sum(), DATA['wind'].sum(), DATA['load'].sum()-DATA['wind'].sum())
display(pd.DataFrame([dict(area=a, wind_forecast_mw=CONFIG['wind_forecast_mw'][str(a)],
    error_lower_mw=DATA['intervals'][a][0], error_upper_mw=DATA['intervals'][a][1],
    up_requirement_mw=DATA['requirements'][a,'up'], down_requirement_mw=DATA['requirements'][a,'down']) for a in (1,2)]))
''',
8:'''# 新版公式(1)—(43)：同一模型分别执行完整LP、Benders和独立价格/物理验算。
EXPERIMENT = clearing.run_experiment(CONFIG, NOTEBOOK)
FULL = EXPERIMENT['results']
FRAMES = EXPERIMENT['frames']
for scheme, result in FULL.items():
    print(scheme, '联合成本 =', result['objective'], '能量成本 =', result['energy_cost'], '备用成本 =', result['reserve_cost'])
display(FRAMES['energy_dispatch'])
display(FRAMES['reserve_awards'])
''',
10:'''# 对应公式(33)—(43)：包含变量界贡献的Farkas证书及最优性割。
BENDERS = EXPERIMENT['benders']
display(FRAMES['benders_history'])
print('完整LP与Benders目标已独立核对；全部割在完整LP最优点上的有效性已检查。')
''',
12:'''# 表1：约束活跃和经济阻塞分别记录；完整20条线路保存在CSV。
print('表1 联络线阻塞与余量')
display(FRAMES['congestion_table'].query('is_tie'))
print('计算验收：', int(FRAMES['acceptance'].passed.sum()), '/', len(FRAMES['acceptance']))
print('价格双向微扰：', int(FRAMES['price_audit'].passed.sum()), '/', len(FRAMES['price_audit']))
display(FRAMES['transfer_comparison'])
display(FRAMES['prices'])
assert FRAMES['acceptance'].passed.all()
''',
14:'''# 绘图参数单独配置；所有图仅消费同一份FRAMES，不修改求解结果。
PLOT_STYLE = dict(fonts=['Arial Unicode MS','Heiti SC','SimHei','DejaVu Sans'],
    font_size=10, title_size=14, dpi=180, formats=['png','pdf'], dark='#4C566A', bright='#00A6A6',
    reserve_resource_colors={'G1':'#173A63','G2':'#57335C','G8':'#285943',
                             'G6':'#F5A623','V10':'#00CFE3'},
    transfer_size=(14,5.5), energy_size=(15,10), reserve_size=(15,17),
    cost_size=(17,5.5), benders_size=(12,5))
FIGURE_MANIFEST = figures.plot_results(EXPERIMENT['data'], FRAMES, EXPERIMENT['out'], PLOT_STYLE)
for item in FIGURE_MANIFEST:
    print('图', item['number'], item['title'])
    display(Image(filename=next(p for p in item['files'] if p.endswith('.png'))))
''',
16:'''REPORT_PATH = figures.write_report(EXPERIMENT, NOTEBOOK)
print('展示目标逐项记录（不与计算验收混淆）：')
display(FRAMES['experiment_targets'])
print('独立修改记录与验算：', REPORT_PATH)
print('完整结果：', EXPERIMENT['out'].resolve())
''',
18:"print('第5.7节DR公式为保留草稿，不参与本次出清求解。')\n"
}
for index,source in code.items():
 assert n['cells'][index]['cell_type']=='code'
 n['cells'][index]['source']=source.splitlines(keepends=True);n['cells'][index]['outputs']=[];n['cells'][index]['execution_count']=None
assert before==[c['source'] for c in n['cells'] if c['cell_type']=='markdown']
n['metadata']['kernelspec']={'display_name':'env_gurobi','language':'python','name':'ch3_gurobi'}
path.write_text(json.dumps(n,ensure_ascii=False,indent=1)+'\n')
print(path)
