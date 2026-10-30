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
core=['new_model','base_flows','add_energy','solve_full','run_benders']
check('5个出清主函数保留；集合和Farkas证书计算按算例调整',all(newf[k]==oldf[k] for k in core) and newf['add_recourse']!=oldf['add_recourse'] and 'farkas_proof_from_original_rows' in newf['solve_subproblem'])
md=[src(c) for c in nb['cells'] if c['cell_type']=='markdown']
check('第二三章全部Markdown原样保留',all(src(c) in md for c in dc['cells'] if c['cell_type']=='markdown'))
s=next(x for x in md if x.startswith('# 4 电能量'))
s=s.replace('\\chi','\\tau')
s=re.sub(r'\\tag\{(\d+)\}',lambda m:'\\tag{'+str(int(m[1])-47)+'}',s)
s=re.sub(r'\((\d+)\)',lambda m:'('+str(int(m[1])-47)+')',s)
s=re.sub(r'（(\d+)）',lambda m:'（'+str(int(m[1])-47)+'）',s)
expected=src(old['cells'][2])
changed_start=s.index('## 4.5 出清前确定的参与集合')
changed_end=s.index('### 公式修订对照',changed_start)
old_start=expected.index('## 4.5 虚拟备用参与规则与消融开关')
old_end=expected.index('### 公式修订对照',old_start)
check('集合定义明确迁出侧和配套机组','S1' in s[changed_start:changed_end] and 'S2' in s[changed_start:changed_end] and 'G2' in s[changed_start:changed_end] and 'V10' in s[changed_start:changed_end])
check('公式91无决策开关s',r'\tag{44}' in s[changed_start:changed_end] and r's\,\overline' not in s[changed_start:changed_end])
s=s[:changed_start]+expected[old_start:old_end]+s[changed_end:]
s=s.replace(r'$\mathcal G=\mathcal G^R\cup\mathcal G^V$ 为本方案可参与普通备用响应的火电与虚拟资源集合，其中 $\mathcal G^R\subseteq\mathcal G^T$；$\mathcal G^T$ 始终为全部电能量火电机组',r'$\mathcal G=\mathcal G^T\cup\mathcal G^V$ **同时包含火电与虚拟备用**')
s=s.replace('申报前固定参与集合、未申报虚拟资源关闭与不提供负备用约束','新增虚拟备用开关、源端关闭与不提供负备用约束')
s=s.replace(r'区域正、负备用需求各取风电预测出力的0.8倍，即 $R_a^+=R_a^-=0.8\widetilde w_a=8\delta_a$；实际预测误差区间仍为 $[-\delta_a,\delta_a]$。',r'区域备用需求为 $R_a^+=R_a^-=3\delta_a$，实际预测误差区间仍为 $[-\delta_a,\delta_a]$，不扩大三倍。')
check('其他出清原文保留',s==expected)
check('数值出清使用统一备用集合',all(x in newf['add_recourse'] for x in ['eligible = chosen["eligible"]','eligible_members = chosen["members"]','for g in eligible_members[a]']))
s=next(x for x in md if x.startswith('## 5.7'))
s=re.sub(r'\\tag\{(9[3-6])\}',lambda m:'\\tag{'+str(int(m[1])-92)+'}',s).replace('式（93）','式（1）')
check('DRMarkdown仅续编号变更',s==src(old['cells'][15]))
for c in old['cells']:
 if c['cell_type']=='markdown' and c not in [old['cells'][2],old['cells'][15]]:
  original=src(c).replace('节点2源端虚拟备用关闭，保留节点2火电普通备用', '节点10为迁出侧，节点2为迁入侧；G2在S1参加普通备用，在S2仅作虚拟备用配套火电')
  if original.startswith('# 5 IEEE14'):
   updated=next(x for x in md if x.startswith('# 5 IEEE14'))
   check('参数说明包含G9与0.8倍需求','新增节点9火电G9' in updated and '风电预测值×0.8' in updated)
  elif original.startswith('## 5.5 备用阶梯曲线'):
   updated=next(x for x in md if x.startswith('## 5.5 备用阶梯曲线'))
   check('曲线说明保留原文并解释当前出力上限',updated.startswith(original) and '当前基准出力' in updated)
  else:check('其余出清原文及授权方向说明:'+src(c).splitlines()[0],original in md)
audit=pd.read_csv(OUT/'formula_audit.csv')
original_audit=audit[audit.chapter.isin(['clearing','DR'])]
check('45个出清及4个DR原式均有数学内容',original_audit.original_relation.notna().all())
check('公式48至96完整续号',sorted(original_audit.merged_formula_id)==list(range(48,97)))
check('公式97位于最后代码块之后',nb['cells'][-1]['cell_type']=='markdown' and r'\tag{97}' in src(nb['cells'][-1]) and len(audit.query("chapter == 'dco_profit' and merged_formula_id == 97"))==1)
correction=audit.query("chapter == 'clearing' and original_formula_id == 44").iloc[0]
check('公式审计记录原式44及用户确认的方向修正', 'r_{v(m)}' in correction.original_relation and 'r_{u(m)}' in correction.execution_relation and '互斥集合' in correction.authority)
settlement=pd.read_csv(OUT/'dco_settlement.csv')
# 直接代入各档λ与实际中标，独立回算公式46。
manual=sum(row.clearing_price*row.awarded_mw*row.lambda_dco/(row.lambda_dco+row.lambda_go) for row in settlement.itertuples())
check('公式46手工代入',abs(manual-settlement.dco_revenue.sum())<1e-9,manual)
ratios=pd.read_csv(OUT/'saving_ratios.csv')
check('节省比例独立回算',np.allclose((ratios.S1-ratios.S2)/ratios.S1,ratios.saving_fraction))
finance=pd.read_csv(OUT/'dc_income_comparison.csv')
dt=json.loads((OUT/'clearing/simulation_parameters.json').read_text())['dt_hours']
manual_profit=settlement.dco_revenue.sum()-sum(row.awarded_mw*row.lambda_dco*dt for row in settlement.itertuples())
check('公式97利润由各档实际中标量独立回算',abs(finance.iloc[1].main_bar_income-manual_profit)<1e-8,manual_profit)
check('双方净收益回算',np.allclose(finance.gross_income-finance.incremental_cost,finance.net_income))
check('风险只扣一次',abs(finance.iloc[0].gross_income-finance.iloc[0].risk_cost-finance.iloc[0].net_income)<1e-9)
manifest=json.loads((OUT/'all_figure_manifest.json').read_text())
check('全部图件连续编号', [x['figure'] for x in manifest]==list(range(1,len(manifest)+1)),len(manifest))
check('图件文件存在',all(Path(x['files'][0]).exists() for x in manifest))
execution=json.loads((OUT/'execution_report_profit97.json').read_text())
check('指定内核完整执行且Markdown不变',execution['completed'] and execution['markdown_unchanged'] and execution['kernel']=='ch3_gurobi')
check('所有代码单元已执行',all(c['execution_count'] is not None and not any(o.get('output_type')=='error' for o in c['outputs']) for c in nb['cells'] if c['cell_type']=='code'))
cfg=json.loads((OUT/'parameters.json').read_text())
integration=cfg['integration']
expected_economy=len(set(integration['dr_prices']) | {integration['dr_price']})*len(integration['dr_total_caps'])+sum(x!=cfg['chapter3']['risk_base'] for x in integration['risk_bases'])
check('经济情景含主实验价格',len(pd.read_csv(OUT/'economic_sensitivity.csv'))==expected_economy,expected_economy)
check('160个线路试验',len(pd.read_csv(OUT/'network_sensitivity.csv'))==160)
check('全部DR经济试验因果最优验算通过',pd.read_csv(OUT/'economic_sensitivity.csv').dr_optimality_verified.all())
for file,h in json.loads((OUT/'baselines/source_hashes.json').read_text()).items():check('源文件哈希:'+file,hashlib.sha256((ROOT/file).read_bytes()).hexdigest()==h)
params=json.loads((OUT/'clearing/simulation_parameters.json').read_text())
previous=json.loads((OUT/'before_g9_08/clearing_simulation_parameters.json').read_text())
check('G9电能量报价逐档比G6高50元',np.allclose(np.array(params['energy_prices']['G9'])-np.array(params['energy_prices']['G6']),50))
check('G9正负备用报价逐档比G6高50元',np.allclose(np.array(params['reserve_prices']['G9'])-np.array(params['reserve_prices']['G6']),50))
check('G3电能量、正负备用报价与G2相同',params['energy_prices']['G3']==params['energy_prices']['G2'] and params['reserve_prices']['G3']==params['reserve_prices']['G2'])
check('G3初始出力复制G2',params['previous_power_mw']['G3']==params['previous_power_mw']['G2'])
check('G3和G2出力范围及爬坡限制相同',params['thermal_limits_mw']==[0,500] and params['ramp_mw']==100)
check('原有机组电能量与备用报价不变',all(params['energy_prices'][g]==previous['energy_prices'][g] and params['reserve_prices'][g]==previous['reserve_prices'][g] for g in ['G1','G2','G6','G8']))
wind=pd.read_csv(OUT/'clearing/wind_inputs.csv')
check('两区域正负备用需求为预测出力的0.8倍',np.allclose(wind.reserve_requirement_mw,wind.forecast_mw*.8),wind.reserve_requirement_mw.tolist())
check('区域1风电由节点3移至节点4',int(wind.loc[wind.area==1,'bus'].iloc[0])==4)
membership=pd.read_csv(OUT/'reserve_eligibility.csv')
check('G9在两方案普通备用集合',membership.query("resource == 'G9'").ordinary_thermal.all())
check('G3在两方案普通备用集合',membership.query("resource == 'G3'").ordinary_thermal.all())
pr=pd.read_csv(OUT/'clearing/virtual_participation_range.csv').iloc[0]
check('固定出力和中标档位的V10偏差参与系数范围有效',pr.min_negative_deviation-1e-6<=pr.chosen_negative_deviation<=pr.max_negative_deviation+1e-6)
check('G9初始出力50MW已记录',params['previous_power_mw']['G9']==50,params['previous_power_mw']['G9'])
check('节点10可削减计算负荷上限20MW',membership.query("scheme == 'S2' and resource == 'V10'").ordinary_up_mw.max() <= 20+1e-6)
segments=pd.read_csv(OUT/'clearing/reserve_segments.csv')
v10=segments.query("scheme == 'S2' and resource == 'V10' and direction == 'up'")
check('虚拟备用原始报价30MW、网络可交付20MW',abs(v10.offered_mw.sum()-30)<1e-6 and abs(v10.network_deliverable_mw.sum()-20)<1e-6)
check('中标段未超越有效可交付档位',(segments.awarded_mw<=segments.network_deliverable_mw+1e-6).all())
thermal=pd.read_csv(OUT/'clearing/thermal_reserve_capacity_audit.csv')
g6=thermal.query("resource == 'G6' and direction == 'down'")
check('G6负备用可用量等于当前出力距下限并受报价上限限制',np.allclose(g6.effective_mw,np.minimum(g6.physical_headroom_mw,g6.offered_mw)))
prices=pd.read_csv(OUT/'clearing/fixed_vs_joint_price_audit.csv')
joint=prices.query("kind == '联合优化' and demand_shift_mw > 0")
check('对偶价由能量和备用的联合边际成本回算',np.allclose(joint.objective_marginal_yuan_per_mwh,joint.energy_marginal_yuan_per_mwh+joint.reserve_marginal_yuan_per_mwh,atol=1e-5) and np.allclose(joint.objective_marginal_yuan_per_mwh,joint.base_dual_yuan_per_mwh,atol=1e-3))
check('固定出力与联合优化正向扰动均有独立状态',len(prices.query("kind == '固定基准出力' and demand_shift_mw > 0"))==2)
dispatch=pd.read_csv(OUT/'clearing/energy_dispatch.csv')
for scheme in ['S1','S2']:
 point=dispatch.query('scheme == @scheme').set_index('resource').power_mw.to_dict()
 cuts=json.loads((OUT/f'clearing/{scheme}_benders_cuts.json').read_text())
 feasible_cuts=[c for c in cuts if c['kind']=='feasibility']
 valid=all(sum(c['ray'][g]*(point[g]-c['point'][g]) for g in point)>=c['proof']-1e-6 for c in feasible_cuts)
 check(scheme+'实际Farkas割保留完整模型最优点',bool(feasible_cuts) and valid,len(feasible_cuts))
pd.DataFrame(checks).to_csv(OUT/'independent_artifact_checks.csv',index=False)
print(pd.DataFrame(checks).to_string(index=False))
assert all(x['passed'] for x in checks)
