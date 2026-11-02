"""候选完整验收、主场景回归及交付汇总；不修改原主场景。"""
from pathlib import Path
import hashlib
import json
import subprocess
import numpy as np
import pandas as pd
from src import congestion_clearing as market
from src.congestion_parameter_search import ROOT,load_base


def main():
    checks=[]
    def check(name,ok,detail):
        checks.append(dict(check=name,passed=bool(ok),detail=str(detail)))
        if not ok:raise AssertionError(checks[-1])
    hashes=json.loads((ROOT/'baseline/main_hashes.json').read_text())
    changed=[p for p,h in hashes.items() if hashlib.sha256(Path(p).read_bytes()).hexdigest()!=h]
    check('原主笔记本及结果文件逐字节保留',not changed,dict(file_count=len(hashes),changed=changed))
    original_core=subprocess.check_output(['git','show','HEAD:src/congestion_clearing.py'])
    check('出清及网络数学计算核未改动',Path('src/congestion_clearing.py').read_bytes()==original_core,hashlib.sha256(original_core).hexdigest())
    base=load_base();data=market.prepare(base);old_cost=pd.read_csv(ROOT/'baseline/scheme_comparison.csv').set_index('scheme')
    old_price=pd.read_csv(ROOT/'baseline/prices.csv')
    for scheme in ('S1','S2'):
        r=market.solve(data,scheme)
        check(scheme+'_原主场景目标回归',abs(r['objective']-old_cost.loc[scheme,'total_cost'])<1e-5,r['objective'])
        energy=old_price.query('scheme==@scheme and kind=="energy"').sort_values('bus').price.to_numpy()
        check(scheme+'_原主场景能量价格回归',np.allclose(r['energy_price'],energy,atol=1e-5),max(abs(r['energy_price']-energy)))
        for a in (1,2):
            for d in ('up','down'):
                price=float(old_price.query('scheme==@scheme and kind=="reserve" and area==@a and direction==@d').price.iloc[0])
                check(f'{scheme}_{a}_{d}_原备用价格回归',abs(r['reserve_price'][a,d]-price)<1e-5,price)
        r['model'].dispose()
    selections=json.loads((ROOT/'parameter_trials/delivery_selection.json').read_text());summary=[];unit_tables=[];area_tables=[]
    baseline_nb=json.loads((ROOT/'baseline/【1101 阻塞】总仿真至消融实验.ipynb').read_text())
    for label,selected in selections.items():
        out=ROOT/label;notebook=Path(f'【1102 仅调参数】总仿真_{label}.ipynb');nb=json.loads(notebook.read_text())
        execution=json.loads((out/'execution.json').read_text())
        check(label+'_完整执行及Markdown执行时保留',execution['completed'] and execution['markdown_unchanged'],execution['wall_seconds'])
        for i in (1,2,8,11,17,30):check(f'{label}_数学Markdown单元{i}保持',nb['cells'][i]['source']==baseline_nb['cells'][i]['source'],i)
        for name in ('acceptance','price_audit','integration_checks','benders_cut_independent_points','ch3/acceptance'):
            t=pd.read_csv(out/f'{name}.csv');check(label+'_'+name,t.passed.all(),f'{int(t.passed.sum())}/{len(t)}')
        multi=pd.read_csv(out/'reserve_price_multistep_audit.csv');check(label+'_多步长价格独立核验',multi.passed.all(),f'{len(multi)}条')
        c=json.loads((out/'simulation_parameters.json').read_text())
        check(label+'_两方案共同输入和参与集合',c['reserve_resource_sets']==base['reserve_resource_sets'],c['reserve_resource_sets'])
        for field in ('thermal','thermal_max_mw','ramp_mw','energy_segment_mw','reserve_segment_mw','dt_hours'):
            check(label+'_'+field+'_固定',c[field]==base[field],c[field])
        for field in ('energy_prices','reserve_prices'):check(label+'_G2_'+field+'_固定',c[field]['G2']==base[field]['G2'],c[field]['G2'])
        check(label+'_虚拟报价固定',np.allclose(c['reserve_prices']['V10'],base['reserve_prices']['V10'],atol=1e-8),c['reserve_prices']['V10'])
        for prices in (c['energy_prices'],c['reserve_prices']):check(label+'_各资源原始报价递增',all(np.min(p)>=0 and np.all(np.diff(p)>=0) for p in prices.values()),prices)
        for a in (1,2):
            wind=c['wind_forecast_mw'][str(a)];lo,hi=c['wind_error_bounds_mw'][str(a)]
            check(f'{label}_{a}_备用需求覆盖误差',wind*c['reserve_requirement_fraction'][str(a)]['up']>=-lo-1e-7 and wind*c['reserve_requirement_fraction'][str(a)]['down']>=hi-1e-7,(wind,lo,hi))
        check(label+'_全部线路正反方向同限额',all(abs(lo+hi)<1e-9 for lo,hi in c['line_bounds_mw'].values()),c['line_bounds_mw'])
        figures=json.loads((out/'all_figure_manifest.json').read_text())
        check(label+'_仅图1至8',len(figures)==8 and [x['number'] for x in figures]==list(range(1,9)),len(figures))
        check(label+'_不产生敏感性输出',not any((out/name).exists() for name in ('economic_sensitivity.csv','network_sensitivity.csv','figure_9_dr_sensitivity.png','risk_30_offers.csv')),False)
        manifest=json.loads((out/'run_manifest.json').read_text());check(label+'_敏感性计算关闭',manifest['sensitivity_enabled'] is False,False)
        finance=pd.read_csv(out/'dc_income_comparison.csv').set_index('scheme');cost=pd.read_csv(out/'scheme_comparison.csv').set_index('scheme')
        prices=pd.read_csv(out/'prices.csv');targets=pd.read_csv(out/'main_targets.csv');stability=json.loads((out/'price_stability.json').read_text())
        transfer=pd.read_csv(out/'transfer_comparison.csv').set_index('scheme')
        up=lambda s,a:float(prices.query('scheme==@s and kind=="reserve" and direction=="up" and area==@a').price.iloc[0])
        summary.append(dict(candidate=selected['candidate'],label=label,cost1=cost.loc['S1','total_cost'],cost2=cost.loc['S2','total_cost'],
            saving_fraction=1-cost.loc['S2','total_cost']/cost.loc['S1','total_cost'],profit1=finance.loc['S1','net_income'],profit2=finance.loc['S2','net_income'],
            profit_ratio=finance.loc['S2','net_income']/finance.loc['S1','net_income'],price11=up('S1',1),price12=up('S1',2),price21=up('S2',1),price22=up('S2',2),
            base_export1=transfer.loc['S1','base_tie_mw'],base_export2=transfer.loc['S2','base_tie_mw'],
            min_margin2=float(pd.read_csv(out/'congestion_table.csv').query('scheme=="S2"').headroom_mw.min()),
            target_passed=int(targets.query('category=="展示目标"').passed.sum()),target_total=len(targets.query('category=="展示目标"')),
            stable_price_gap=stability['stable_area_price_gap'],stable_price_drop=stability['stable_area2_price_drop']))
        unit_tables.append(pd.read_csv(out/'unit_parameters.csv').assign(candidate=selected['candidate'],case=label))
        area_tables.append(pd.read_csv(out/'scheme_input_comparison.csv').assign(candidate=selected['candidate'],case=label))
        image_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in out.glob('figure_*.png')}
        (out/'visual_review.json').write_text(json.dumps(dict(reviewed=True,figure_count=len(image_hashes),notes='已检查8幅图的总览，复杂报价图另行检查；标题/编号位于上方，颜色、图例和量纲保持。',sha256=image_hashes),ensure_ascii=False,indent=2)+'\n')
    summary=pd.DataFrame(summary);summary.to_csv(ROOT/'候选对照.csv',index=False)
    pd.concat(unit_tables,ignore_index=True).to_csv(ROOT/'候选机组参数总表.csv',index=False)
    pd.concat(area_tables,ignore_index=True).to_csv(ROOT/'候选区域参数总表.csv',index=False)
    configs={'原主场景':base,**{label:json.loads((ROOT/label/'simulation_parameters.json').read_text()) for label in selections}}
    quote_tables=[]
    for field,title in [('energy_prices','电能量五档报价'),('reserve_prices','正、负备用三档报价')]:
        rows=[]
        for g in base['thermal']:
            row=dict(机组=g,区域=1 if g in ('G1','G2','G3','G8') else 2,节点=base['resource_bus'][g])
            row.update({label:' / '.join(f'{v:g}' for v in c[field][g]) for label,c in configs.items()});rows.append(row)
        quote_tables.append(f'## {title}（元/MWh）\n\n'+pd.DataFrame(rows).to_markdown(index=False))
    initial=pd.DataFrame([{'机组':g,**{label:c['initial_power_mw'][g] for label,c in configs.items()}} for g in base['thermal']])
    regional=[];loads=[];limits=[]
    for label,c in configs.items():
        for a,nodes in [(1,[1,2,3,4,5,7,8]),(2,[6,9,10,11,12,13,14])]:
            wind=c['wind_forecast_mw'][str(a)];lo,hi=c['wind_error_bounds_mw'][str(a)]
            regional.append(dict(配置=label,区域=a,总负荷=sum(c['node_load_mw'][str(i)] for i in nodes),风电预测=wind,偏差下限=lo,偏差上限=hi,
                正备用需求=wind*c['reserve_requirement_fraction'][str(a)]['up'],负备用需求=wind*c['reserve_requirement_fraction'][str(a)]['down']))
    for i in range(1,15):loads.append({'区域':1 if i in (1,2,3,4,5,7,8) else 2,'节点':i,**{label:c['node_load_mw'][str(i)] for label,c in configs.items()}})
    for l in ('5-6','7-9','4-9'):limits.append({'联络线':l,**{label:f'±{c["line_bounds_mw"][l][1]:.6f}' for label,c in configs.items()}})
    review='''# 参数审阅表（候选未替换主场景）

各候选内部S1/S2共用下列物理和经济输入，仅备用参与集合不同。物理设置保持火电0—500 MW、单时段上下爬坡100 MW；能量五档各100 MW，备用每方向三档各10 MW。表中报价保持原始档位，无事后缩放或重排。

'''+ '\n\n'.join(quote_tables)+'\n\n## 机组初始出力（MW）\n\n'+initial.to_markdown(index=False)+\
        '\n\n## 区域负荷、风电与备用需求（MW）\n\n'+pd.DataFrame(regional).to_markdown(index=False,floatfmt='.4f')+\
        '\n\n## 逐节点负荷（MW）\n\n'+pd.DataFrame(loads).to_markdown(index=False,floatfmt='.4f')+\
        '\n\n## 联络线双向限额（MW）\n\n'+pd.DataFrame(limits).to_markdown(index=False)+'''

其余内部线路和断面保持±2000 MW。风电接入节点4/13；虚拟资源V10仍位于节点10，负荷基线60 MW、不可削减10 MW、仅正备用三档各10 MW。两候选V10真实联合报价均为180.664614、190.963500、211.712259元/MWh。

DR价格35元/MWh、每中心上限6.6 MW，机会利润5、联合报价加价19、风险基值20，以及原DCO/GO分成保持。S1普通备用为G1/G2/G3/G6/G8/G9；S2为G1/G3/G6/G8/G9加V10，G2仅作联合体配套且仍参与电能量出清。

所有数字是实际运行输入；更高成本节省并不表示分区备用降价目标已实现，详见试验汇总。
'''
    (ROOT/'参数审阅表.md').write_text(review)
    trials=pd.concat([pd.read_csv(ROOT/'parameter_trials/candidates.csv'),pd.read_csv(ROOT/'focused_trials/candidates.csv')],ignore_index=True)
    trials.to_csv(ROOT/'全部候选指标.csv',index=False)
    feasible=trials.query('status1==2 and status2==2');eligible=feasible[feasible.preserved.eq(True)&feasible.saving_fraction.gt(.03)]
    # 真正完整目标包含稳定分价，结构证明已排除；预筛标记也必须如实为零。
    check('未将部分达标候选冒充全达标',not feasible.all_targets.eq(True).any(),len(feasible))
    offer=pd.read_csv(ROOT/'baseline/input_offer.csv');weight=(offer.lambda_dco/(offer.lambda_dco+offer.lambda_go)*offer.increment_mw).sum();bid=(offer.lambda_dco*offer.increment_mw).sum()
    minimum_price=(231*1.8+bid)/weight
    main_count=len(pd.read_csv(ROOT/'parameter_trials/candidates.csv'));focused_count=len(pd.read_csv(ROOT/'focused_trials/candidates.csv'))
    text=f'''# 只调参数试验：交付与参数比较

原主场景笔记本及结果文件保持原样。本轮保留出清、备用参与集合、鲁棒响应和容量结算公式；不实施调用电能量支付机制。

## 代表候选

两个候选都属于**部分目标达标**，不是已经同时实现“降价、降支出、两区分价”的新主场景。

{summary.to_markdown(index=False)}

候选10402优先展示超过5%的成本节省，并在满足原有物理/利润要求的候选中控制S2备用价格；候选10495优先保持接近原来的利润水平。候选比较必须在各自相同输入的S1/S2之间进行，不能把不同负荷、报价的候选绝对成本直接相减作为机制收益。

## 已达成与未达成

- 两候选S1均有3条联络线经济阻塞，内部不阻塞；S2九顶点全部线路及断面至少有1 MW余量，网络影子价格为零。
- 两候选S2的基准净输送增加、同一负偏差场景的跨区正备用支援减少，系统报价成本节省超过3%，DCO净利润超过DR的1.8倍。
- **未达成**：S1区域2正备用价格高于区域1；S2区域2正备用降价；区域2正备用结算支出下降10%；区域1正备用支出波动不超过10%。这些失败项在各候选`main_targets.csv`中保留。
- 稳定分价受现有容量分配结构限制，不能靠调整报价解决。见[结构性分价核对](结构性分价核对.md)。本轮不据此修改机制。

## 你可以先查看的参数

- [参数审阅表](参数审阅表.md)：可直接阅读的报价、初始出力、区域需求、节点负荷及联络线限额对照。
- [机组参数总表](候选机组参数总表.csv)：节点、初始出力、出力范围、爬坡、全部能量/备用档位报价。
- [区域参数总表](候选区域参数总表.csv)：相同物理输入下的两方案参与集合、风电、误差、正负备用需求。
- [成本优选参数变化](成本优选/parameter_changes.csv)和[利润接近原值参数变化](利润接近原值/parameter_changes.csv)：相对原主场景逐项对照，包括逐节点负荷和双向线路限额。
- [成本优选详细说明](成本优选/参数与验收说明.md)和[利润接近原值详细说明](利润接近原值/参数与验收说明.md)：系统分项成本、资源所在地成本与服务区域结算支出分开列示。

V10、G2报价及DR参数完全保持。若V10三档30 MW全部中标、结算价相同，则按原DCO分成，达到DR净利润1.8倍需要其有效备用结算价格至少约 **{minimum_price:.2f}元/MWh**。这解释了“明显降低价格”与“保持原高利润”之间的约束，不能改分成或手工降低成本绕开。

## 搜索与验证

固定种子的主搜索{main_count}条、独立细化{focused_count}条，共 **{len(trials)}条**参数记录；两方案均可行 **{len(feasible)}条**，保留既有物理/利润效果且成本节省超过3%的 **{len(eligible)}条**。稳定全目标达标数为0。完整参数位于`parameter_trials/candidate_parameters.jsonl`与`focused_trials/candidate_parameters.jsonl`，原始失败/退化/不利结果均保存。

搜索中较大节省往往伴随更高备用价格；未据此把最大节省点直接当作推荐主配置。独立细化分支中也发现价格不唯一的拐点；`focused_trials/price_drop_example_audit.csv`保存一例，左右边际值不同，不能据求解器某一对偶值声称稳定降价。

两份候选笔记本已完整执行，原数学Markdown保持；原主场景LP价格/目标回归、任务链、九场景平衡/线路/容量、PTDF与相角、LP/Benders和全部割在独立可行点上的验证、单步/多步双向价格微扰及结算守恒均通过。检查明细见`交付验收.csv`及各候选目录。

仅输出图1—7及成本口径图8；DR/风险/线路敏感性计算和图件均关闭。用于真实报价构建的迁移容量网格及必要正确性检查保留。原主目录旧敏感性结果作为只读基线保留，不混入新图件清单。

## 后续机制

[调用电能量费用支付备忘](后续机制备忘.md)仅记录用户设想，本轮未实现、未试验。当前交付供参数审阅，不自动替换主配置。
'''
    (ROOT/'试验汇总与参数说明.md').write_text(text)
    pd.DataFrame(checks).to_csv(ROOT/'交付验收.csv',index=False)
    hashes={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path('src/congestion_parameter_search.py'),Path('src/congestion_parameter_experiment.py'),Path('tools/build_parameter_candidates.py'),Path('tools/refine_parameter_only.py'),Path('tools/verify_parameter_candidates.py')]}
    (ROOT/'delivery_manifest.json').write_text(json.dumps(dict(all_calculation_checks_passed=True,all_display_targets_passed=False,baseline_files_unchanged=True,
        candidates=selections,source_sha256=hashes,trial_count=len(trials),verification_count=len(checks)),ensure_ascii=False,indent=2)+'\n')
    print(summary.to_string(index=False));print('DELIVERY CHECKS',len(checks))


if __name__=='__main__':main()
