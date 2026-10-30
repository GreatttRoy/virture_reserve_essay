"""独立验收：源文本/算法保留、公式续号、数值回算及完整执行状态。"""
import ast,hashlib,json,re
from pathlib import Path
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/ch4_1030'
nb=json.loads((ROOT/'【1030】总仿真.ipynb').read_text());old=json.loads((ROOT/'纯出清模型验证.ipynb').read_text());dc=json.loads((ROOT/'【1029】数据中心建模和虚拟备用报量报价.ipynb').read_text())
checks=[]
def check(name,passed,detail=''):checks.append(dict(check=name,passed=bool(passed),detail=str(detail)))
def src(c):return ''.join(c['source'])
def funcs(n):
 ans={}
 for c in n['cells']:
  if c['cell_type']=='code':
   code=src(c)
   for node in ast.parse(code).body:
    if isinstance(node,ast.FunctionDef):ans[node.name]=ast.get_source_segment(code,node)
 return ans
newf=funcs(nb);oldf=funcs(old)
core=['new_model','base_flows','add_energy','add_recourse','solve_full','solve_subproblem','run_benders']
check('7个出清函数逐字一致',all(newf[k]==oldf[k] for k in core))
md=[src(c) for c in nb['cells'] if c['cell_type']=='markdown']
check('第二三章全部Markdown原样保留',all(src(c) in md for c in dc['cells'] if c['cell_type']=='markdown'))
s=next(x for x in md if x.startswith('# 4 电能量'))
s=s.replace('\\chi','\\tau')
s=re.sub(r'\\tag\{(\d+)\}',lambda m:'\\tag{'+str(int(m[1])-47)+'}',s)
s=re.sub(r'\((\d+)\)',lambda m:'('+str(int(m[1])-47)+')',s)
s=re.sub(r'（(\d+)）',lambda m:'（'+str(int(m[1])-47)+'）',s)
expected=src(old['cells'][2])
fixes=[
 ('本次两方案均关闭源端虚拟备用，S2只开放目的端虚拟备用：','本次两方案均关闭迁入侧虚拟备用，S2只开放迁出侧虚拟备用：'),
 (r'0\le r_{v(m)}^{V,+}\le s\,\overline R_{v(m)}^{V,+},\qquad r_{u(m)}^{V,+}=0',r'0\le r_{u(m)}^{V,+}\le s\,\overline R_{u(m)}^{V,+},\qquad r_{v(m)}^{V,+}=0'),
 ('式(45)包括目的端 $v(m)$ 和本算例关闭的源端虚拟资源。','式(45)包括迁出侧 $u(m)$ 和本算例关闭的迁入侧虚拟资源。'),
 (r'$u(m)=2$、$v(m)=10$，$\overline R_{v(m)}^{V,+}=30$ MW',r'$u(m)=10$、$v(m)=2$，$\overline R_{u(m)}^{V,+}=30$ MW'),
 ('目的端按三段各10 MW、180/200/230元/(MW·h)申报；','迁出侧按第三章联合体曲线申报，三段各10 MW；'),
 ('新增虚拟备用开关、源端关闭与不提供负备用约束','新增虚拟备用开关、迁入侧关闭与不提供负备用约束'),
]
for a,b in fixes: expected=expected.replace(a,b)
check('出清Markdown仅含授权编号符号和迁移方向修正',s==expected)
check('公式91开放迁出侧、关闭迁入侧',r'r_{u(m)}^{V,+}\le s\,\overline R_{u(m)}^{V,+}' in s and r'r_{v(m)}^{V,+}=0' in s)
check('数值出清开放V10关闭V2',"cap = 30*switch if g == 'V10' else 0" in newf['add_recourse'])
s=next(x for x in md if x.startswith('## 5.7'))
s=re.sub(r'\\tag\{(9[3-6])\}',lambda m:'\\tag{'+str(int(m[1])-92)+'}',s).replace('式（93）','式（1）')
check('DRMarkdown仅续编号变更',s==src(old['cells'][15]))
for c in old['cells']:
 if c['cell_type']=='markdown' and c not in [old['cells'][2],old['cells'][15]]:
  original=src(c).replace('节点2源端虚拟备用关闭，保留节点2火电普通备用', '节点2迁入侧虚拟备用关闭，保留节点2火电普通备用；节点10为迁出侧')
  check('其余出清原文及授权方向说明:'+src(c).splitlines()[0],original in md)
audit=pd.read_csv(OUT/'formula_audit.csv')
check('45个出清及4个DR原式均有数学内容',audit.query("chapter != 'chapter3_interface'").original_relation.notna().all())
check('公式48至96完整续号',sorted(audit.query("chapter != 'chapter3_interface'").merged_formula_id)==list(range(48,97)))
correction=audit.query("chapter == 'clearing' and original_formula_id == 44").iloc[0]
check('公式审计记录原式44及用户确认的方向修正', 'r_{v(m)}' in correction.original_relation and 'r_{u(m)}' in correction.execution_relation and '用户明确更正' in correction.authority)
settlement=pd.read_csv(OUT/'dco_settlement.csv')
# 直接代入各档λ与实际中标，独立回算公式46。
manual=sum(row.clearing_price*row.awarded_mw*row.lambda_dco/(row.lambda_dco+row.lambda_go) for row in settlement.itertuples())
check('公式46手工代入',abs(manual-settlement.dco_revenue.sum())<1e-9,manual)
ratios=pd.read_csv(OUT/'saving_ratios.csv')
check('节省比例独立回算',np.allclose((ratios.S1-ratios.S2)/ratios.S1,ratios.saving_fraction))
finance=pd.read_csv(OUT/'dc_income_comparison.csv')
check('双方净收益回算',np.allclose(finance.gross_income-finance.incremental_cost,finance.net_income))
check('风险只扣一次',abs(finance.iloc[0].gross_income-finance.iloc[0].risk_cost-finance.iloc[0].net_income)<1e-9)
manifest=json.loads((OUT/'all_figure_manifest.json').read_text())
check('全部图件连续编号', [x['figure'] for x in manifest]==list(range(1,len(manifest)+1)),len(manifest))
check('图件文件存在',all(Path(x['files'][0]).exists() for x in manifest))
execution=json.loads((OUT/'execution_report.json').read_text())
check('指定内核完整执行且Markdown不变',execution['completed'] and execution['markdown_unchanged'] and execution['kernel']=='ch3_gurobi')
check('所有代码单元已执行',all(c['execution_count'] is not None and not any(o.get('output_type')=='error' for o in c['outputs']) for c in nb['cells'] if c['cell_type']=='code'))
check('17个经济情景',len(pd.read_csv(OUT/'economic_sensitivity.csv'))==17)
check('160个线路试验',len(pd.read_csv(OUT/'network_sensitivity.csv'))==160)
check('全部DR经济试验因果最优验算通过',pd.read_csv(OUT/'economic_sensitivity.csv').dr_optimality_verified.all())
for file,h in json.loads((OUT/'baselines/source_hashes.json').read_text()).items():check('源文件哈希:'+file,hashlib.sha256((ROOT/file).read_bytes()).hexdigest()==h)
pd.DataFrame(checks).to_csv(OUT/'independent_artifact_checks.csv',index=False)
print(pd.DataFrame(checks).to_string(index=False))
assert all(x['passed'] for x in checks)
