"""以已备份1030为基线构建集成副本；源notebook只读。"""
import ast
import copy
import json
import re
from pathlib import Path
import nbformat as nbf

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/ch4_1030'
current=ROOT/'【1030】总仿真.ipynb'
if current.exists() and "'g9_initial_power_mw'" in current.read_text(encoding='utf-8'):
    raise RuntimeError('当前总notebook已包含G9与用户修改，旧基线构建器不能安全覆盖；请在现场notebook上修改。')
base=nbf.read(OUT/'baselines/【1030】总仿真.ipynb',as_version=4)
source=nbf.read(ROOT/'纯出清模型验证.ipynb',as_version=4)
nb=copy.deepcopy(base)
for c in nb.cells:
    if c.cell_type=='code':c.outputs=[];c.execution_count=None
config='''
# 第四章全部新增运算参数；各章输出隔离，不覆盖源实验。
SHOW_CH23_FIGURES = False
CH4_CONFIG = {
    'output_dir': 'outputs/ch4_1030',
    'offer_mode': 'queued',
    'expected_g': 5.0,
    'dr_price': 70.0,
    'dr_cap_mw': [6.6, 6.6],
    'dr_prices': [70.0, 140.0, 350.0, 700.0, 3500.0],
    'dr_total_caps': [6.6, 13.2, 26.4],
    'risk_bases': [20.0, 30.0, 50.0],
    'line_factors': [1.05, 1.0, 0.95, 0.90],
    'validation_tolerance': 1e-5,
    'dr_optimality_tolerance': 1e-4,
    'dual_tolerance': 1e-6,
    'nonanticipation_hour': 20,
    'future_arrival_factor': 2.0,
    'ordinary_go_curve': [[10.,160.],[10.,180.],[10.,200.]],
    'paired_go_curve': [[10.,150.],[10.,160.],[10.,180.]],
    # 机组在申报前选择参与身份；下列集合是输入，不是出清变量。
    'reserve_resource_sets': {
        'S1': {'ordinary_thermal': ['G1','G2','G6','G8'], 'paired_thermal': [], 'virtual': []},
        'S2': {'ordinary_thermal': ['G1','G6','G8'], 'paired_thermal': ['G2'], 'virtual': ['V10']},
    },
    'source_access_date': '2026-10-30',
    'source_timeout_seconds': 30,
}
PARAMETERS['output_dir'] = 'outputs/ch4_1030/ch2'
CH3_PARAMETERS['output_dir'] = 'outputs/ch4_1030/ch3'
# 仅修复旧文件名；既有配套GO覆盖值150/160/180不变。
CH3_PARAMETERS['generator_notebook'] = '纯出清模型验证.ipynb'
'''
nb.cells[2].source+=config
nb.cells[4].source='print("第二章容量与原始调度已写入", RESULT["output_dir"])\nif SHOW_CH23_FIGURES:\n'+''.join('    '+line+'\n' for line in base.cells[4].source.splitlines())
nb.cells[5].source='FIGURE_PATHS = []\nif SHOW_CH23_FIGURES:\n'+''.join('    '+line+'\n' for line in base.cells[5].source.splitlines())
nb.cells[6].source='assert RESULT["checks"].passed.all()\nprint("第二章计算验收：", int(RESULT["checks"].passed.sum()), "/", len(RESULT["checks"]))'
nb.cells[8].source='''from src.ch3_simulation import run_experiments as run_ch3_experiments
from IPython.display import display, Image, Markdown
CH3_RESULT = run_ch3_experiments(CH3_PARAMETERS, RESULT['parameters'], ROOT)
CH3_PNGS = []
if SHOW_CH23_FIGURES:
    from src.ch3_figures import plot_results as plot_ch3_results, write_report as write_ch3_report
    CH3_FIRST_FIGURE = len([p for p in FIGURE_PATHS if p.suffix == '.png']) + 1
    CH3_FIGURE_PATHS = plot_ch3_results(CH3_RESULT, CH3_FIRST_FIGURE)
    CH3_REPORT_PATH = write_ch3_report(CH3_RESULT, CH3_FIGURE_PATHS)
    CH3_PNGS = [p for p in CH3_FIGURE_PATHS if p.suffix == '.png']
print('第三章计算完成，g=', CH3_RESULT['parameters']['opportunity_profit_per_task'])
print(CH3_RESULT['offers'].to_string(index=False))
'''
for i in (9,11):nb.cells[i].source='if SHOW_CH23_FIGURES:\n'+''.join('    '+line+'\n' for line in base.cells[i].source.splitlines())
nb.cells[12].source='''CH3_CALCULATION_CHECKS = CH3_RESULT['checks'].query("category == 'calculation'")
assert CH3_CALCULATION_CHECKS.passed.all()
print('第三章计算验收：', int(CH3_CALCULATION_CHECKS.passed.sum()), '/', len(CH3_CALCULATION_CHECKS))
print('第三章展示目标：')
print(CH3_RESULT['checks'].query("category == 'experiment'").to_string(index=False))
'''
nb.cells[14].source=source.cells[1].source.replace(
    'B_total = np.array([[10.,180.],[10.,200.],[10.,230.]])',
    "CH4_OFFER = CH3_RESULT['offers'].query('mode == @CH4_CONFIG[\"offer_mode\"]').copy()\nB_total = CH4_OFFER[['increment_mw','lambda_joint']].to_numpy(float)")
# 不依赖pandas对字典下标的query解析。
nb.cells[14].source=nb.cells[14].source.replace("CH4_OFFER = CH3_RESULT['offers'].query('mode == @CH4_CONFIG[\"offer_mode\"]').copy()", "CH4_MODE = CH4_CONFIG['offer_mode']\nCH4_OFFER = CH3_RESULT['offers'].query('mode == @CH4_MODE').copy()")
nb.cells[14].source=nb.cells[14].source.replace("Path('outputs/results/ch3_clearing_validation')", "ROOT / CH4_CONFIG['output_dir'] / 'clearing'")
nb.cells[17].source=source.cells[4].source.replace("ROOT / 'outputs/results/ch3_clearing_validation'", "ROOT / CH4_CONFIG['output_dir'] / 'clearing'")
nb.cells[17].source=nb.cells[17].source.replace(
    '# u(m)=2, v(m)=10；源端虚拟备用与节点2火电分别建模。',
    '# u(m)=10（迁出侧）, v(m)=2（迁入侧）；节点2虚拟资源与节点2火电分别建模。')
nb.cells[17].source=nb.cells[17].source.replace(
    "(OUT/'simulation_parameters.json').write_text(",
    "PARAMETERS['reserve_resource_sets'] = copy.deepcopy(CH4_CONFIG['reserve_resource_sets'])\n(OUT/'simulation_parameters.json').write_text(")
# 原出清函数与算法代码逐字保留；合并编号另有对应表。
for i in (19,21):nb.cells[i].source=base.cells[i].source
# 保留完整LP/Benders结构，仅按用户授权统一备用集合及其适用范围。
sets_helper='''from src.ch4_integration import select_reserve_sets

def reserve_sets(switch):
    # switch只在模型创建前选取方案；模型内部没有身份选择变量。
    return select_reserve_sets(CH4_CONFIG, f'S{switch+1}', THERMAL, VIRTUAL, AREA)

'''
nb.cells[19].source=sets_helper+nb.cells[19].source
nb.cells[19].source=nb.cells[19].source.replace(
    'def add_recourse(model, p, switch, demand_shift=None):\n',
    'def add_recourse(model, p, switch, demand_shift=None):\n    chosen = reserve_sets(switch)\n    eligible = chosen["eligible"]\n    eligible_members = chosen["members"]\n')
nb.cells[19].source=nb.cells[19].source.replace(
    '    for g in RESOURCES:\n        for direction',
    '''    for g in RESOURCES:
        # 固定零变量仅用于保持导出表结构；备用约束及鲁棒响应按eligible集合求和。
        if g not in eligible:
            for direction in ['up','down']:
                r[g,direction].UB = 0
                for k in range(3): q[g,direction,k].UB = 0
            for sigma in SIGNS: tau[g,sigma].UB = 0
        for direction''')
nb.cells[19].source=nb.cells[19].source.replace("cap = 30*switch if g == 'V10' else 0", 'cap = 30 if g in chosen["virtual"] else 0')
nb.cells[19].source=nb.cells[19].source.replace('for g in MEMBERS[a]', 'for g in eligible_members[a]')
nb.cells[19].source=nb.cells[19].source.replace("for g in RESOURCES for d in ['up','down'] for k in range(3)", "for g in eligible for d in ['up','down'] for k in range(3)")
formula_rows=[]
s=source.cells[2].source
for num in re.findall(r'\\tag\{(\d+)\}',s):
    formula_rows.append(dict(chapter='clearing',original_formula_id=int(num),merged_formula_id=int(num)+47,
       implementation='原notebook add_energy/add_recourse/solve_full 或 solve_subproblem/run_benders；eq名保留原编号',
       authority='仅续编号及tau→chi；算法与关系不变',symbols_units='MW, MW·h, 元, 元/(MW·h)',
       verification='原LP/Benders、九场景PTDF/相角、Farkas及价格扰动验收'))
def renumber(s,offset):
    s=re.sub(r'\\tag\{(\d+)\}',lambda m:'\\tag{'+str(int(m[1])+offset)+'}',s)
    s=re.sub(r'\((\d+)\)',lambda m:'('+str(int(m[1])+offset)+')',s)
    s=re.sub(r'（(\d+)）',lambda m:'（'+str(int(m[1])+offset)+'）',s)
    return s
merged = renumber(s,47).replace('\\tau','\\chi')
corrections = [
    ('本次两方案均关闭源端虚拟备用，S2只开放目的端虚拟备用：', '本次两方案均关闭迁入侧虚拟备用，S2只开放迁出侧虚拟备用：'),
    (r'0\le r_{v(m)}^{V,+}\le s\,\overline R_{v(m)}^{V,+},\qquad r_{u(m)}^{V,+}=0',
     r'0\le r_{u(m)}^{V,+}\le s\,\overline R_{u(m)}^{V,+},\qquad r_{v(m)}^{V,+}=0'),
    ('式(92)包括目的端 $v(m)$ 和本算例关闭的源端虚拟资源。', '式(92)包括迁出侧 $u(m)$ 和本算例关闭的迁入侧虚拟资源。'),
    (r'$u(m)=2$、$v(m)=10$，$\overline R_{v(m)}^{V,+}=30$ MW',
     r'$u(m)=10$、$v(m)=2$，$\overline R_{u(m)}^{V,+}=30$ MW'),
    ('目的端按三段各10 MW、180/200/230元/(MW·h)申报；',
     '迁出侧按第三章联合体曲线申报，三段各10 MW；'),
    ('新增虚拟备用开关、源端关闭与不提供负备用约束', '新增虚拟备用开关、迁入侧关闭与不提供负备用约束'),
]
for before, after in corrections:
    assert merged.count(before)==1, f'公式方向修正定位失败：{before}'
    merged=merged.replace(before,after)
nb.cells[15].source=merged
nb.cells[15].source=nb.cells[15].source.replace(
    r'$\mathcal G=\mathcal G^T\cup\mathcal G^V$ **同时包含火电与虚拟备用**',
    r'$\mathcal G=\mathcal G^R\cup\mathcal G^V$ 为本方案可参与普通备用响应的火电与虚拟资源集合，其中 $\mathcal G^R\subseteq\mathcal G^T$；$\mathcal G^T$ 始终为全部电能量火电机组')
start=nb.cells[15].source.index('## 4.5 虚拟备用参与规则与消融开关')
end=nb.cells[15].source.index('### 公式修订对照',start)
sets_markdown=r'''## 4.5 出清前确定的参与集合

火电机组在报量报价前确定参与身份。普通备用火电集合为 $\mathcal G^R$，虚拟备用配套火电集合为 $\mathcal G^{C}$，两者互斥且均为外生输入；电能量火电集合 $\mathcal G^T=\mathcal G^R\cup\mathcal G^{C}$ 不变。配套机组仍申报电能量，其配套备用通过联合体曲线采购，不另以普通备用资源参与偏差响应。

| 方案 | 普通备用火电 $\mathcal G^R$ | 配套火电 $\mathcal G^{C}$ | 虚拟备用 $\mathcal G^V$ |
|---|---|---|---|
| S1 | G1、G2、G6、G8 | 空集 | 空集 |
| S2 | G1、G6、G8 | G2（节点2） | V10（节点10） |

备用优化资源集合为 $\mathcal G=\mathcal G^R\cup\mathcal G^V$，区域子集为 $\mathcal G_a=\{g\in\mathcal G:K_{ag}=1\}$。式（48）的备用成本、式（52）—（53）的备用变量、式（58）—（59）的区域需求以及式（63）—（79）的偏差响应和鲁棒转换均使用此集合。式（49）、（54）—（57）的电能量出力与基准潮流仍使用全部 $\mathcal G^T$。备用鲁棒转换的代数形式不变，但其求和域随申报前确定的集合改变。

用 $u(m)$、$v(m)$ 分别表示任务迁出侧和迁入侧，本算例 $u(m)=10$、$v(m)=2$。$\mathcal M^V$ 为已申报虚拟备用的联合体集合，$\mathcal G^V_{all}$ 为全部候选虚拟资源。S1的 $\mathcal M^V$ 为空；S2包含本联合体。申报资源受容量约束，未申报虚拟资源固定为零：

$$0\le r_{u(m)}^{V,+}\le\overline R_{u(m)}^{V,+},\quad m\in\mathcal M^V;\qquad r_g^+=0,\quad g\in\mathcal G^V_{all}\setminus\mathcal G^V.\tag{91}$$

$$r_g^-=0,\quad\forall g\in\mathcal G^V_{all}.\tag{92}$$

迁入侧V2始终不属于 $\mathcal G^V$，因此其虚拟备用为零。S2的G2属于配套集合，不属于普通备用优化资源集合，其普通 $r_{G2}^{+}$、$r_{G2}^{-}$ 及两个方向的 $\chi_{G2}^{\sigma}$ 均为零。代码为导出表保留这些固定零的占位变量；区域备用、参与系数归一化和鲁棒潮流系数仅遍历实际申报集合。模型内部没有参与身份变量 $s$；函数参数 `switch` 仅在建模前选取S1或S2集合，不是求解器变量。

S2迁出侧按第三章联合体曲线申报，三段各10 MW；本实验保持单时段电网出清，第三章迁移及恢复成本通过报价接入。配套机组容量按实际中标量另作可交付核对。

'''
nb.cells[15].source=nb.cells[15].source[:start]+sets_markdown+nb.cells[15].source[end:]
nb.cells[15].source=nb.cells[15].source.replace('新增虚拟备用开关、迁入侧关闭与不提供负备用约束','申报前固定参与集合、未申报虚拟资源关闭与不提供负备用约束')
nb.cells[16].source=nb.cells[16].source.replace('节点2源端虚拟备用关闭，保留节点2火电普通备用', '节点10为迁出侧，节点2为迁入侧；G2在S1参加普通备用，在S2仅作虚拟备用配套火电')
nb.cells[23].source=nb.cells[23].source.replace("name+'_source_virtual_disabled'", "name+'_destination_virtual_disabled'")
nb.cells[23].source=nb.cells[23].source.replace('for name,result in FULL.items():\n', 'for name,result in FULL.items():\n    chosen = reserve_sets(0 if name == "S1" else 1)\n',1)
nb.cells[23].source=nb.cells[23].source.replace("(10. if g in THERMAL or (g=='V10' and name=='S2' and d=='up') else 0.)", "(10. if g in chosen['ordinary_thermal'] or (g in chosen['virtual'] and d=='up') else 0.)")
nb.cells[23].source=nb.cells[23].source.replace(
    "reserve_mw=r[g,d], tau=tau[g,'-' if d=='up' else '+'], bid_cost=cost)",
    "reserve_mw=r[g,d], wind_deviation='负偏差' if d=='up' else '正偏差', tau=tau[g,'-' if d=='up' else '+'], bid_cost=cost)")
nb.cells[25].source=nb.cells[25].source.replace("'V2':'源端虚拟备用'", "'V2':'迁入侧虚拟备用'")
nb.cells[27].source=nb.cells[27].source.replace(
    '两个方案火电基准出力相同，成本差异来自区域2正备用采购替代。',
    'S2中G2保留电能量出清、退出普通备用；区域1与区域2的备用成本变化均影响系统结果。')
dr=source.cells[15].source
# DR原式1—4续为93—96，跨章引用7、15、33不改。
dr=re.sub(r'\\tag\{([1-4])\}',lambda m:'\\tag{'+str(int(m[1])+92)+'}',dr)
dr=dr.replace('式（1）','式（93）')
nb.cells[28].source=dr
for n in range(1,5):formula_rows.append(dict(chapter='DR',original_formula_id=n,merged_formula_id=92+n,
    implementation='src/ch4_integration.py: solve_dr/simulate_dr/dr_risk',authority='原5.7；用户确认联合风险扣一次；EDF执行规则和LP上界另说明',
    symbols_units='削减MW，价格元/MWh，风险及收益元',verification='因果运行与LP上界、逐层守恒、清空、零DR、非预见性'))
nb.cells[29].source='''from src.ch4_integration import run_integration
from src.ch4_figures import plot_results as plot_ch4_results, write_report as write_ch4_report
CH4_RESULT = run_integration(globals(), CH3_RESULT, CH4_CONFIG)
CH4_FIRST_FIGURE = 2 + len(figure_files)//2
if SHOW_CH23_FIGURES:
    CH4_FIRST_FIGURE += len(FIGURE_PATHS)//2 + len(CH3_PNGS)
CH4_FIGURES = plot_ch4_results(CH4_RESULT, CH4_FIRST_FIGURE)
# 总图序包含前面的报价模板图与4幅原出清图。
CH4_BASE_PNGS = []
if SHOW_CH23_FIGURES:
    CH4_BASE_PNGS += [str(p) for p in FIGURE_PATHS if p.suffix == '.png'] + [str(p) for p in CH3_PNGS]
CH4_BASE_PNGS += [str(output_dir/'clearing_bid_curves.png')]
CH4_BASE_PNGS += [str(ROOT/p) for p in figure_files if p.endswith('.png')]
CH4_ALL_FIGURES = [dict(figure=i+1,files=[p],name=Path(p).stem) for i,p in enumerate(CH4_BASE_PNGS)] + CH4_FIGURES
(CH4_RESULT['output_dir']/'all_figure_manifest.json').write_text(json.dumps(CH4_ALL_FIGURES,ensure_ascii=False,indent=2))
CH4_REPORT = write_ch4_report(CH4_RESULT)
print(CH4_RESULT['ratios'].to_string(index=False))
print(CH4_RESULT['finance'].to_string(index=False))
print('计算验收：')
print(CH4_RESULT['checks'].to_string(index=False))
print('主实验展示目标（未达标保留原结果）：')
print(CH4_RESULT['targets'].to_string(index=False))
for item in CH4_FIGURES:
    print(f"图{item['figure']}：{item['caption']}")
    display(Image(filename=item['files'][0]))
display(Markdown(CH4_REPORT.read_text(encoding='utf-8')))
'''
intro=nbf.v4.new_markdown_cell('''# 1030 总仿真：第二、三章报价接入与第四章消融

计算入口为下方首代码块。第二、三章默认只运行计算和验收，设置 `SHOW_CH23_FIGURES=True` 可显示原章图表；所有新结果保存于 `outputs/ch4_1030/`。源文件备份及哈希见该目录的 `baselines/`。

保留$t$（运行时段）、$\\tau$（市场报量报价时段）；出清参与系数记为$\\chi_g^\\pm$，代码仍为 `tau`。出清公式（48）—（92）与原验证模型（1）—（45）逐一对应，算法代码注释和约束名称保留原编号；DR原式续为（93）—（96）。
''')
notes=nbf.v4.new_markdown_cell('''## 集成执行说明（优先于下方保留的原验证案例参数叙述）

本次实际输入以第三章 `queued` 报价和首代码块配置为准。节点10为任务迁出侧 $u(m)$，节点2为迁入侧 $v(m)$。按用户确认采用申报前固定集合：S1普通火电包含G2、配套集合为空；S2普通火电剔除G2、配套集合包含G2、虚拟备用集合包含V10。节点2虚拟资源V2始终关闭，G2在S2仍参与电能量，但普通正负备用与偏差参与系数均为零。配套GO为150/160/180，节点2普通备用模板为160/180/200（仅S1使用）。

原出清算法仍负责单时段市场优化。第三章任务运行及恢复成本通过报价传入，没有扩展成跨时段电网联合优化。IEEE14节点负荷与原始两中心功率曲线是不同尺度的算例输入，实际中标可交付性单列核对。

方案1电力出清与DR分别优化，比较成本扣DR净收益；方案2只领虚拟备用分成。两家数据中心风险先合并再计算，**总目标仅扣一次风险**。DR原式的求和括号按此已确认含义执行。主图收入采用S1的DR净收益和S2公式（46）的分成收入，毛/净口径另图完整呈现。
''')
nb.cells.insert(13,notes);nb.cells.insert(0,intro)
# 验证核心函数AST逐字一致。
def functions(notebook):
    ans={}
    for c in notebook.cells:
        if c.cell_type!='code':continue
        for node in ast.parse(c.source).body:
            if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
                ans[node.name]=ast.get_source_segment(c.source,node)
    return ans
old=functions(source);new=functions(nb)
names=['new_model','base_flows','add_energy','add_recourse','solve_full','solve_subproblem','run_benders']
preserved=[n for n in names if old[n]==new[n]]
assert set(names)-set(preserved)=={'add_recourse'}
nb.metadata.kernelspec=dict(display_name='env_gurobi',language='python',name='ch3_gurobi')
nbf.write(nb,ROOT/'【1030】总仿真.ipynb')
import pandas as pd
# 保存实际原式与执行关系，避免只有编号没有数学对应。
for row in formula_rows:
    markdown = source.cells[2].source if row['chapter']=='clearing' else source.cells[15].source
    marker = r'\tag{' + str(row['original_formula_id']) + '}'
    row['original_relation'] = next((x.strip() for x in re.findall(r'\$\$(.*?)\$\$',markdown,re.S) if marker in x), '')
    if row['chapter']=='clearing':
        row['execution_relation'] = '保持原关系；合并编号+47、参与系数tau记为chi；代码eq编号不变。'
        if row['original_formula_id'] in [1,5,6,11,12,*range(16,34)]:
            row['execution_relation'] += ' 普通备用、参与系数和鲁棒响应统一使用申报前固定集合G=G^R∪G^V；G2在S2不在此集合，电能量GT仍含G2。'
            row['authority'] = '用户明确要求通过互斥集合选择普通火电与虚拟备用配套火电；保持LP及Benders结构。'
        if row['original_formula_id']==44:
            row['execution_relation'] = '0 <= r_{u(m)}^{V,+} <= Rbar_{u(m)}^{V,+}，m属于申报联合体集合；未申报虚拟资源为0；u=10迁出侧，v=2迁入侧；无s变量。'
            row['authority'] = '用户明确更正迁移方向，并要求在申报前通过互斥集合选择G2身份；S1普通包含G2、配套空集，S2普通剔除G2、配套包含G2。'
    else:
        row['execution_relation'] = {1:'sum_omega(lambda_DR * deltaP_omega * dt) - joint_incremental_CVaR_risk；风险扣一次',2:'deltaP = baseline_power - actual_power',3:'0 <= deltaP <= cap；逐样本交付；原队列和处理容量约束',4:'全部时段迁移量为0，任务保留至清空'}[row['original_formula_id']]
for num,rel,implementation in [
    (35,'lambda_DCO[k]=(C_DCO[k]-C_DCO[k-1])/(deltaR[k]*dt)','src/ch3_simulation.py:build_offers'),
    (38,'lambda_joint=lambda_DCO+lambda_GO+lambda_profit','src/ch3_simulation.py:build_offers'),
    (39,'revenue[k]=clearing_price*awarded[k]；本例dt=1h','src/ch4_integration.py:settle_dco'),
    (44,'phi_DCO=lambda_DCO/(lambda_DCO+lambda_GO)','src/ch4_integration.py:settle_dco'),
    (46,'revenue_DCO=sum_k(phi_DCO[k]*revenue[k])','src/ch4_integration.py:settle_dco')]:
    formula_rows.append(dict(chapter='chapter3_interface',original_formula_id=num,merged_formula_id=num,
        original_relation=rel,execution_relation=rel,implementation=implementation,authority='沿用第三章原式，不改编号',symbols_units='MW, h, 元/(MW·h), 元',verification='报价逐项一致、逐档收入回算与分成守恒'))
pd.DataFrame(formula_rows).to_csv(OUT/'formula_audit.csv',index=False)
(OUT/'algorithm_preservation.json').write_text(json.dumps(dict(functions=names,preserved_functions=preserved,
    authorized_modified_functions=['add_recourse'],modification='申报前固定集合，普通备用与鲁棒响应统一剔除S2的G2；LP及Benders结构保留',
    source_code_identical=False,formula_number_offset=47),ensure_ascii=False,indent=2)+'\n')
print('已生成总notebook；6个原函数逐字保留，add_recourse按授权统一备用集合。')
