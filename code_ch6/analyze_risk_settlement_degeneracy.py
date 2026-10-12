"""Compare the two audited equal-cost CVaR schedules at price and dispatch level."""
import json

import pandas as pd

from .common import RESULTS, Progress, sha256, write_csv, write_json


RUNS=("risk_0p005","risk_0p005_focus2_d3p5")
SPECS=(
    ("reserve",["consortium","t"],["quantity_MW"]),
    ("awards",["offer"],["quantity_MW"]),
    ("prices",["region","t","direction"],["price_CNY_MWh"]),
    ("dispatch",["generator","t"],["power","up","down","paired"]),
    ("deadline_losses",["center","sample"],["loss_tasks"]),
    ("period_settlement",["consortium","t"],["revenue_CNY","DCO_income_CNY","GO_income_CNY"]),
)


def main():
    progress=Progress(len(SPECS)+3,"CVaR同成本调度差异复核")
    statuses=[json.loads((RESULTS/f"{run}_status.json").read_text(encoding="utf-8")) for run in RUNS]
    for run,status in zip(RUNS,statuses):
        audit=json.loads((RESULTS/f"{run}_robust_box_audit.json").read_text(encoding="utf-8"))
        if not status.get("exports_complete") or status.get("SCED_status")!=2 or audit.get("status")!="PASS":
            raise ValueError(f"{run}: missing complete audited SCED")
    for key in ("sensitivity_changes","offer_sha256","task_samples_sha256","risk_manifest_sha256"):
        if statuses[0].get(key)!=statuses[1].get(key):
            raise ValueError(f"Different case input: {key}")
    if abs(statuses[0]["SCED_objective_CNY"]-statuses[1]["SCED_objective_CNY"])>1e-4:
        raise ValueError("The two dispatch objectives differ")
    progress.step("核对相同任务、报价、风险参数与采购目标")
    summary=[];changed_prices=[];sources=[]
    for stem,keys,columns in SPECS:
        paths=[RESULTS/f"{run}_{stem}.csv" for run in RUNS]
        tables=[pd.read_csv(path) for path in paths]
        merged=tables[0].merge(tables[1],on=keys,suffixes=("_original","_repeat"),
                               validate="one_to_one")
        if len(merged)!=len(tables[0]) or len(merged)!=len(tables[1]):
            raise ValueError(f"{stem}: row sets differ")
        for column in columns:
            left=f"{column}_original";right=f"{column}_repeat"
            delta=merged[right]-merged[left]
            changed=delta.abs()>1e-6
            summary.append(dict(table=stem,quantity=column,rows=len(merged),
                                changed_rows=int(changed.sum()),max_absolute_difference=float(delta.abs().max()),
                                sum_original=float(merged[left].sum()),sum_repeat=float(merged[right].sum())))
            if stem=="prices" and column=="price_CNY_MWh":
                changed_prices=merged.loc[changed,[*keys,left,right]].copy()
                changed_prices["difference_CNY_MWh"]=delta[changed]
        sources.extend(paths)
        progress.step(f"{stem}：{len(merged)}行逐键比较")
    summary_path=RESULTS/"risk_0p005_equal_cost_dispatch_difference.csv"
    prices_path=RESULTS/"risk_0p005_equal_cost_price_changes.csv"
    write_csv(summary_path,summary)
    write_csv(prices_path,changed_prices.to_dict("records"))
    for path in (summary_path,prices_path):
        path.write_bytes(path.read_bytes().replace(b"\r\n",b"\n"))
    progress.step("保存逐项差异与变化的区域备用价格")
    provenance=RESULTS/"risk_0p005_equal_cost_dispatch_difference_manifest.json"
    sources += [RESULTS/f"{run}_{stem}" for run in RUNS for stem in
                ("status.json","robust_box_audit.json")]
    write_json(provenance,dict(runs=list(RUNS),summary_sha256=sha256(summary_path),
                               prices_sha256=sha256(prices_path),
                               source_sha256={path.name:sha256(path) for path in sources}))
    progress.step("保存模型结果来源哈希")


if __name__=="__main__":
    main()
