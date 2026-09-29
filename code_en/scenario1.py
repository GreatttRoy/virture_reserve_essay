"""场景1：基准场景（仅传统备用）"""
from params import SCENARIO1, OUTPUT_DIR
from models import build_traditional_curve, market_clearing
from plots import setup_chinese_fonts, plot_supply_curve, plot_clearing_result, plot_cost_analysis


def run_scenario1():
    setup_chinese_fonts()
    params = SCENARIO1

    # 合并所有供应商的机组为一条总供应曲线（用于绘图）
    all_units = {}
    for supplier_name, units in params["suppliers"].items():
        for unit_name, tiers in units.items():
            all_units[f"{supplier_name}-{unit_name}"] = tiers

    total_curve = build_traditional_curve(all_units)

    # 市场出清：每个供应商作为独立竞标方
    curves = []
    for supplier_name, units in params["suppliers"].items():
        curve = build_traditional_curve(units)
        curves.append({"name": supplier_name, **curve})

    result = market_clearing(curves, params["reserve_demand"])

    # 打印结果
    print("\n" + "=" * 70)
    print("场景1：基准场景市场出清结果")
    print("=" * 70)
    print(f"备用需求: {params['reserve_demand']} MW")
    print(f"出清价格: {result['clearing_price']:.2f} 元/MWh")
    print(f"总成本: {result['total_cost']:.2f} 元")
    for name, alloc in result["allocations"].items():
        if alloc["capacity"] > 0.01:
            revenue = alloc["capacity"] * result["clearing_price"]
            print(f"  {name}: {alloc['capacity']:.2f} MW, "
                  f"成本: {alloc['cost']:.2f} 元, 收益: {revenue:.2f} 元")
    print("=" * 70)

    # 绘图
    plot_supply_curve(total_curve, params["reserve_demand"], result["clearing_price"],
                      "Scenario 1: Traditional Reserve Supply Curve", OUTPUT_DIR, "figure-4")
    plot_clearing_result(result["allocations"], result["clearing_price"],
                         result["total_cost"], "场景1：市场出清结果",
                         OUTPUT_DIR, "figure-5", panel_labels=True)
    plot_cost_analysis(result["allocations"], result["clearing_price"],
                       result["total_cost"], params["reserve_demand"],
                       "Scenario 1: Cost Analysis", OUTPUT_DIR, "figure-6", y_max=8000)

    return result


if __name__ == "__main__":
    run_scenario1()
