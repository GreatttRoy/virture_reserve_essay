"""Recompute legacy tables without importing the plotting/runner side effects."""
import importlib.util

from .common import ROOT, RESULTS, Progress, write_csv, write_json
from .prepare_data import legacy_params


def main():
    spec=importlib.util.spec_from_file_location("old_models",ROOT/"code/models.py")
    old=importlib.util.module_from_spec(spec); spec.loader.exec_module(old)
    params=legacy_params(); progress=Progress(3,"旧模型利润审计")
    summaries=[];tiers=[];members=[]
    for number in range(1,4):
        par=getattr(params,f"SCENARIO{number}"); consortia={}
        for name,data in par.get("consortia",{}).items():
            dco=old.build_dco_curve(data["dco"]["datacenters"],data["dco"]["paths"])
            go=old.build_go_curve(data["go"])
            cap=old.solve_theoretical_max_capacity(data["dco"]["datacenters"],data["dco"]["paths"],go["cumulative_capacity"][-1])
            consortia[name]=old.merge_crvrc_curve(dco,go,params.LAMBDA_PROFIT,cap)
        curves=[dict(name=k,**v) for k,v in consortia.items()]
        for name,units in par.get("suppliers",par.get("traditional",{})).items():
            curves.append(dict(name=name,**old.build_traditional_curve(units)))
        result=old.market_clearing(curves,par["reserve_demand"])
        rev=old.revenue_distribution(result["clearing_price"],result["tier_allocations"],consortia)
        for name,a in result["allocations"].items():
            income=a["capacity"]*result["clearing_price"]
            markup=params.LAMBDA_PROFIT*a["capacity"] if name in consortia else 0
            summaries.append(dict(scenario=number,supplier=name,capacity_MW=a["capacity"],
                                  clearing_price_CNY_per_MWh=result["clearing_price"],
                                  bid_cost_old_interval=a["cost"],income_old_interval=income,
                                  income_minus_bid_old_interval=income-a["cost"],
                                  embedded_markup_old_interval=markup,
                                  income_minus_component_cost_old_interval=income-a["cost"]+markup,
                                  time_basis="legacy: no dt factor; not reinterpreted as 15min"))
        tiers.extend(dict(scenario=number,**t) for t in result["tier_allocations"])
        members.extend(dict(scenario=number,consortium=name,**a) for name,a in rev.items())
        progress.step(f"场景{number}: 出清价{result['clearing_price']:.6f}")
    write_csv(RESULTS/"legacy_profit_audit.csv",summaries)
    write_csv(RESULTS/"legacy_tier_audit.csv",tiers)
    write_csv(RESULTS/"legacy_member_income.csv",members)
    write_json(RESULTS/"legacy_audit_notes.json",{
        "basis":"Exact code/ calls; unchanged legacy parameters, not revised model validation",
        "issues":["Income minus bid includes the profit markup as a cost; also report income minus the DCO+GO component costs.",
                  "Old code has no explicit dt factor; do not silently re-label old values as 15-minute settlement.",
                  "Revenue-distribution lookups use cumulative awarded capacity; audit alignment with original tier location before reusing.",
                  "Original scenario 3 changes traditional capacity as well as the consortium population."]})


if __name__=="__main__":main()
