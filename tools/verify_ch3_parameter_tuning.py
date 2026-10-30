"""Gurobi真实回归：g=50/500仍输出，展示未达标不阻断；不覆盖主实验。"""
from pathlib import Path
import hashlib
import json
import pandas as pd
from src.ch3_simulation import read_generator_curve, run_experiments
from src.ch3_figures import plot_results, write_report


def main():
    root=Path(__file__).resolve().parents[1]
    out=root/'outputs/ch3_1029'
    actual=json.loads((out/'parameters.json').read_text())
    chapter2=json.loads((root/'outputs/ch2_1029/parameters.json').read_text())
    primary_costs=pd.read_csv(out/'cost_scan.csv')
    original_go_curve=read_generator_curve(root/actual['generator_notebook']).tolist()
    records=[]
    for profit in actual['regression_opportunity_values']:
        configured={**actual,'opportunity_profit_per_task':profit,
                    'output_dir':f"outputs/ch3_1029/parameter_trials/g{profit:g}"}
        r=run_experiments(configured,chapter2,root)
        figures=plot_results(r,13)
        write_report(r,figures)
        calc=r['checks'].query("category == 'calculation'")
        targets=r['checks'].query("category == 'experiment'")
        assert calc.passed.all()
        assert r['parameters']['opportunity_profit_per_task']==profit
        assert r['parameters']['lambda_profit']==actual['lambda_profit']
        assert r['parameters']['risk_base']==actual['risk_base']
        assert r['parameters']['processing_limits']==actual['processing_limits']
        same_schedule=all(hashlib.sha256((out/name).read_bytes()).hexdigest()==
                          hashlib.sha256((r['output_dir']/name).read_bytes()).hexdigest()
                          for name in ['hourly.csv','age_layers.csv','admission.csv'])
        assert same_schedule, '利润系数影响了不应依赖经济系数的接收和EDF调度'
        scale=profit/actual['opportunity_profit_per_task']
        assert (abs(r['costs'].opportunity_cost.to_numpy()-primary_costs.opportunity_cost.to_numpy()*scale)<actual['trend_tolerance']).all()
        records.append(dict(g=profit,completed=True,calculation_passed=bool(calc.passed.all()),
            calculation_checks=len(calc),experiment_targets_passed=bool(targets.passed.all()),
            failed_experiment_targets=int((~targets.passed).sum()),
            lambda_profit=r['parameters']['lambda_profit'],risk_base=r['parameters']['risk_base'],
            target_capacity=r['parameters']['processing_limits'][1],same_schedule_as_primary=same_schedule,
            joint_quote_min=r['offers'].lambda_joint.min(),joint_quote_max=r['offers'].lambda_joint.max(),
            output_dir=configured['output_dir']))
        print(pd.DataFrame(records).tail(1).to_string(index=False),flush=True)
    assert read_generator_curve(root/actual['generator_notebook']).tolist()==original_go_curve
    table=pd.DataFrame(records)
    table.to_csv(out/'parameter_tuning_regression.csv',index=False)
    print('回归通过：g=50/500未触发利润冻结或候选展示目标异常。')


if __name__=='__main__':
    main()
