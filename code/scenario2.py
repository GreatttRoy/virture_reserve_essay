"""场景2：单个联合体虚拟备用服务"""
from params import SCENARIO2, OUTPUT_DIR, LAMBDA_PROFIT
from models import (build_dco_curve, build_go_curve, solve_theoretical_max_capacity,
                    merge_crvrc_curve, build_traditional_curve, market_clearing,
                    revenue_distribution)
from plots import (setup_chinese_fonts, plot_individual_curves,
                   plot_market_supply_curve, plot_clearing_result)


def _build_total_supply_curve(individual_curves):
    """合并所有竞标方曲线为总供应曲线（按成本排序）"""
    all_tiers = []
    for name, curve in individual_curves.items():
        cap = curve["cumulative_capacity"]
        prices = curve["prices"]
        for i in range(1, len(cap)):
            all_tiers.append({"capacity": cap[i] - cap[i - 1], "cost": prices[i]})
    all_tiers.sort(key=lambda x: x["cost"])

    cum_cap = [0.0]
    prices = [0.0]
    for t in all_tiers:
        cum_cap.append(cum_cap[-1] + t["capacity"])
        prices.append(t["cost"])
    return {"cumulative_capacity": cum_cap, "prices": prices}


def run_scenario2():
    setup_chinese_fonts()
    params = SCENARIO2

    # 构建 CRVRC-1 曲线
    crvrc_data = params["consortia"]["CRVRC-1"]
    dco_curve = build_dco_curve(crvrc_data["dco"]["datacenters"], crvrc_data["dco"]["paths"])
    go_curve = build_go_curve(crvrc_data["go"])
    theory_max_cap = solve_theoretical_max_capacity(
        crvrc_data["dco"]["datacenters"],
        crvrc_data["dco"]["paths"],
        go_curve["cumulative_capacity"][-1],
    )
    crvrc_curve = merge_crvrc_curve(dco_curve, go_curve, LAMBDA_PROFIT, theory_max_cap)

    # 构建传统 S1 曲线
    trad_curve = build_traditional_curve(params["traditional"]["S1"])

    # 市场出清
    curves = [
        {"name": "CRVRC-1", **crvrc_curve},
        {"name": "S1", **trad_curve},
    ]
    result = market_clearing(curves, params["reserve_demand"])

    # 收益分配
    rev_dist = revenue_distribution(
        result["clearing_price"], result["tier_allocations"],
        {"CRVRC-1": crvrc_curve}
    )

    # 打印结果
    print("\n" + "=" * 70)
    print("场景2：单个联合体虚拟备用服务市场出清结果")
    print("=" * 70)
    print(f"备用需求: {params['reserve_demand']} MW")
    print(f"出清价格: {result['clearing_price']:.2f} 元/MWh")
    print(f"总成本: {result['total_cost']:.2f} 元")
    for name, alloc in result["allocations"].items():
        if alloc["capacity"] > 0.01:
            revenue = alloc["capacity"] * result["clearing_price"]
            print(f"  {name}: {alloc['capacity']:.2f} MW, "
                  f"成本: {alloc['cost']:.2f} 元, 收益: {revenue:.2f} 元")
    print("\n收益分配:")
    for name, rev in rev_dist.items():
        print(f"  {name}: DCO收益={rev['dco_revenue']:.2f} 元, "
              f"GO收益={rev['go_revenue']:.2f} 元")
    print("=" * 70)

    # 绘图
    individual = {"GO-j-1": go_curve, "DCO-1": dco_curve, "CRVRC-1": crvrc_curve, "S1": trad_curve}
    plot_individual_curves(individual, "场景2：各组件量价曲线",
                           OUTPUT_DIR, "scenario2_individual_curves")

    all_curves = {"CRVRC-1": crvrc_curve, "S1": trad_curve}
    total_curve = _build_total_supply_curve(all_curves)
    plot_market_supply_curve(all_curves, total_curve, params["reserve_demand"],
                             result["clearing_price"], "场景2：市场总供应曲线",
                             OUTPUT_DIR, "scenario2_market_supply_curve", y_max=100)

    plot_clearing_result(result["allocations"], result["clearing_price"],
                         result["total_cost"], "场景2：市场出清结果",
                         OUTPUT_DIR, "scenario2_clearing_result")

    return result, rev_dist


if __name__ == "__main__":
    run_scenario2()
