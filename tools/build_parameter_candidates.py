"""从当前主场景复制独立候选入口；不覆盖原笔记本或主配置。"""
import argparse
from copy import deepcopy
import json
from pathlib import Path
from pprint import pformat

ROOT=Path.cwd();OUT=ROOT/'outputs/ch4_congestion_parameter_only_1102'
BASE=OUT/'baseline/【1101 阻塞】总仿真至消融实验.ipynb'


def build(label, selection):
    nb=json.loads(BASE.read_text());scope={};exec(''.join(nb['cells'][3]['source']),scope)
    name=f'【1102 仅调参数】总仿真_{label}.ipynb';dest=ROOT/name
    out=f'outputs/ch4_congestion_parameter_only_1102/{label}'
    ch2=deepcopy(scope['PARAMETERS']);ch2['output_dir']=out+'/ch2'
    ch3=deepcopy(scope['CH3_PARAMETERS']);ch3['output_dir']=out+'/ch3'
    ch4=deepcopy(scope['CH4_CONFIG']);ch4.update(output_dir=out,run_sensitivities=False,parameter_only_targets=True,min_saving_fraction=.03,min_profit_improvement=.8)
    clearing=deepcopy(selection['parameters']);clearing.update(output_dir=out,offer_mode='queued')
    def code(i,s):nb['cells'][i].update(source=s.splitlines(keepends=True),outputs=[],execution_count=None)
    code(3,'''# 全部计算输入；只调参数，原主场景保持。普通运行不自动搜索。
from pathlib import Path
import sys
import numpy as np
import pandas as pd
ROOT=Path.cwd()
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
SHOW_CH23_FIGURES=False
'''+f'CANDIDATE_ID={selection["candidate"]}\n'+
        'PARAMETERS='+pformat(ch2,width=110,sort_dicts=False)+'\n\nCH3_PARAMETERS='+pformat(ch3,width=110,sort_dicts=False)+
        '\n\nCH4_CONFIG='+pformat(ch4,width=110,sort_dicts=False)+'\n\nCLEARING_CONFIG='+pformat(clearing,width=110,sort_dicts=False)+'\n')
    code(4,'''from IPython.display import display, Image, Markdown
import src.congestion_parameter_experiment as experiment
RESULT,CH3_RESULT=experiment.run_task_chain(PARAMETERS,CH3_PARAMETERS,ROOT)
print('同样本任务→真实虚拟备用报价完整重算；不运行压力/风险/带宽敏感性。')
print('任务链验收：',int(CH3_RESULT['checks'].passed.sum()),'/',len(CH3_RESULT['checks']))
display(CH3_RESULT['offers'].query('mode=="queued"'))
''')
    for i in (5,6,9,10,12):code(i,"# 本候选屏蔽额外敏感性；真实成本/报价及任务正确性已在任务链计算。\n")
    s=''.join(nb['cells'][19]['source']).replace("NOTEBOOK = ROOT/'【1101 阻塞】总仿真至消融实验.ipynb'",f'NOTEBOOK = ROOT/{name!r}')
    code(19,s)
    code(31,'''# 原容量结算及式97不变；关闭所有经济/风险/线路敏感性。
INTEGRATED=integration.run_integration(GRID,CH3_RESULT,CH4_CONFIG)
EXTRA_FIGURES=integration_figures.plot_integration(INTEGRATED,first_figure=7,style={'label_subplots':True})
ALL_FIGURES=MAIN_FIGURES+EXTRA_FIGURES
import json
(INTEGRATED['out']/'all_figure_manifest.json').write_text(json.dumps(ALL_FIGURES,ensure_ascii=False,indent=2)+'\\n')
REPORT_PATH=experiment.finish_candidate(INTEGRATED,NOTEBOOK,CANDIDATE_ID)
display(INTEGRATED['finance']);display(INTEGRATED['targets']);display(INTEGRATED['checks'])
for item in EXTRA_FIGURES:
 print('图',item['number'],item['title']);display(Image(filename=item['files'][0]))
print('参数与验收说明：',REPORT_PATH)
''')
    if label=='成本优选':
        plot_code=''.join(nb['cells'][27]['source']).replace('label_subplots=True,show_lower_flow_limit=True',
            "label_subplots=True,show_all_deviation_scenarios=True,main_transfer_scenario='both_positive_upper',show_lower_flow_limit=True")
        plot_code += "\nprint('补充图：全部九个偏差场景')\ndisplay(Image(filename=str(GRID['out']/'supplement_all_scenarios.png')))\nfrom src.congestion_scenario_figures import write_scenario_guide\nSCENARIO_GUIDE = write_scenario_guide(GRID['data'], FRAMES, GRID['out'])\ndisplay(Markdown(SCENARIO_GUIDE))\n"
        code(27,plot_code)
    # 数学Markdown逐字保留，只替换实验运行说明中的过时输出描述。
    for i in (0,14,15,18,26,28,32):
        s=''.join(nb['cells'][i]['source'])
        if i==0:s=f'''# 只调参数候选：{label}（编号{selection['candidate']}）

独立输出至 `{out}/`，原主场景未替换。固定G2报价、档宽、第三章真实虚拟报价、DR经济参数及分成关系。只显示主图1—7与成本口径补充图8，不计算或展示敏感性分析。

本候选不是“全目标已达标”：以末尾目标验收表为准。区域备用稳定分价的结构性限制见 `outputs/ch4_congestion_parameter_only_1102/结构性分价核对.md`。其余数学公式保持原文。
'''
        else:
            s=s.replace('新增G3/G9沿用目标本原报价','G3/G9报价按本候选首代码块设置').replace('其后为成本口径、DR、风险、线路敏感性','其后仅保留成本口径补充图，敏感性已关闭')
        nb['cells'][i]['source']=s.splitlines(keepends=True)
    for cell in nb['cells']:
        if cell['cell_type']=='code':cell['outputs']=[];cell['execution_count']=None
    dest.write_text(json.dumps(nb,ensure_ascii=False,indent=1)+'\n')
    directory=ROOT/out;directory.mkdir(parents=True,exist_ok=True)
    (directory/'selected_search_candidate.json').write_text(json.dumps(selection,ensure_ascii=False,indent=2)+'\n')
    return dest


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--selection',default=str(OUT/'parameter_trials/delivery_selection.json'));args=parser.parse_args()
    selected=json.loads(Path(args.selection).read_text())
    for label,candidate in selected.items():print(build(label,candidate))
