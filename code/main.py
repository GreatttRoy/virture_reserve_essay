"""入口：运行全部场景"""
import os
import csv
from params import OUTPUT_DIR, VERIFICATION_CFG
from scenario1 import run_scenario1
from scenario2 import run_scenario2
from scenario3 import run_scenario3
from verify import run_verification
from plots import plot_clearing_result


def _apply_settlement_adjustments(rev_dist, label, verification):
    """将基线核定的日扣减额折算为单个1 h结算时段并扣减联合体收益。"""
    records = {(r["label"], r["name"]): r for r in verification["summary"]}
    n_periods = VERIFICATION_CFG["n_periods"]
    for name, revenue in rev_dist.items():
        record = records[(label, name)]
        daily_deduction = float(record["deduction"])
        interval_deduction = daily_deduction / n_periods
        gross_total = float(revenue["total_revenue"])
        gross_dco = float(revenue["dco_revenue"])
        gross_go = float(revenue["go_revenue"])
        factor = max(0.0, 1.0 - interval_deduction / gross_total) if gross_total > 0 else 0.0
        revenue["gross_dco_revenue"] = gross_dco
        revenue["gross_go_revenue"] = gross_go
        revenue["gross_total_revenue"] = gross_total
        revenue["daily_deduction"] = daily_deduction
        revenue["settlement_deduction"] = interval_deduction
        revenue["dco_revenue"] = gross_dco * factor
        revenue["go_revenue"] = gross_go * factor
        revenue["total_revenue"] = gross_total - interval_deduction
    return rev_dist


def export_csv(r1, r2, rev2, r3, rev3):
    """将仿真结果导出为 CSV"""
    path = os.path.join(OUTPUT_DIR, "simulation_results.csv")
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)

        # 场景对比
        w.writerow(["场景对比"])
        w.writerow(["场景", "出清价格(元/MWh)", "总成本(元)", "备用满足量(MW)"])
        for label, r in [("场景1", r1), ("场景2", r2), ("场景3", r3)]:
            total_cap = sum(a["capacity"] for a in r["allocations"].values())
            w.writerow([label, f"{r['clearing_price']:.2f}", f"{r['total_cost']:.2f}", f"{total_cap:.2f}"])
        if r1["total_cost"] > 0:
            w.writerow(["场景2 vs 场景1 成本降低", f"{(1 - r2['total_cost']/r1['total_cost'])*100:.1f}%"])
        w.writerow([])

        # 各场景中标分配
        w.writerow(["中标分配明细"])
        w.writerow(["场景", "竞标方", "中标容量(MW)", "成本(元)", "毛收益(元)",
                    "偏差结算扣减(元)", "净收益(元)"])
        for label, r in [("场景1", r1), ("场景2", r2), ("场景3", r3)]:
            for name, alloc in r["allocations"].items():
                if alloc["capacity"] > 0.01:
                    gross_revenue = alloc["capacity"] * r["clearing_price"]
                    rev_map = rev2 if label == "场景2" else rev3 if label == "场景3" else {}
                    rev_info = rev_map.get(name)
                    deduction = rev_info["settlement_deduction"] if rev_info else 0.0
                    revenue = rev_info["total_revenue"] if rev_info else gross_revenue
                    w.writerow([label, name, f"{alloc['capacity']:.2f}",
                                f"{alloc['cost']:.2f}", f"{gross_revenue:.2f}",
                                f"{deduction:.4f}", f"{revenue:.2f}"])
        w.writerow([])

        # 收益分配
        w.writerow(["联合体收益分配"])
        w.writerow(["场景", "联合体", "DCO毛收益(元)", "GO毛收益(元)",
                    "偏差结算扣减(元)", "DCO净收益(元)", "GO净收益(元)", "总净收益(元)"])
        for label, rev in [("场景2", rev2), ("场景3", rev3)]:
            for name, r in rev.items():
                w.writerow([label, name, f"{r['gross_dco_revenue']:.2f}",
                            f"{r['gross_go_revenue']:.2f}",
                            f"{r['settlement_deduction']:.4f}",
                            f"{r['dco_revenue']:.2f}", f"{r['go_revenue']:.2f}",
                            f"{r['total_revenue']:.2f}"])

    print(f"  已导出: {path}")


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("=" * 70)
    print("运行场景1（基准场景）...")
    r1 = run_scenario1()

    print("\n" + "=" * 70)
    print("运行场景2（单个联合体）...")
    r2, rev2 = run_scenario2()

    print("\n" + "=" * 70)
    print("运行场景3（多联合体）...")
    r3, rev3 = run_scenario3()

    # 对比总结
    print("\n" + "=" * 70)
    print("场景对比总结")
    print("=" * 70)
    print(f"{'场景':<8} {'出清价格(元/MWh)':<18} {'总成本(元)':<15}")
    print(f"{'场景1':<8} {r1['clearing_price']:<18.2f} {r1['total_cost']:<15.2f}")
    print(f"{'场景2':<8} {r2['clearing_price']:<18.2f} {r2['total_cost']:<15.2f}")
    print(f"{'场景3':<8} {r3['clearing_price']:<18.2f} {r3['total_cost']:<15.2f}")
    if r1["total_cost"] > 0:
        print(f"\n场景2 vs 场景1 成本降低: {(1 - r2['total_cost']/r1['total_cost'])*100:.1f}%")
    print("=" * 70)

    # 基线验证核定（事后核定，不改变上述出清结果）
    verification = run_verification({"s2": r2, "s3": r3})
    _apply_settlement_adjustments(rev2, "场景2", verification)
    _apply_settlement_adjustments(rev3, "场景3", verification)

    # 基线偏差结算只改变结算收益，不改变市场出清容量、价格或成本。
    plot_clearing_result(
        r2["allocations"], r2["clearing_price"], r2["total_cost"],
        "场景2：市场出清结果", OUTPUT_DIR, "scenario2_clearing_result",
        revenue_overrides={
            "CRVRC-1": rev2["CRVRC-1"]["total_revenue"],
            "S1": r2["allocations"]["S1"]["capacity"] * r2["clearing_price"],
        },
    )
    plot_clearing_result(
        r3["allocations"], r3["clearing_price"], r3["total_cost"],
        "场景3：市场出清结果", OUTPUT_DIR, "scenario3_clearing_result",
        revenue_overrides={
            name: rev3[name]["total_revenue"] for name in rev3
        },
    )

    print("\n偏差结算后的联合体净收益（按1 h结算时段）:")
    for label, rev in [("场景2", rev2), ("场景3", rev3)]:
        for name, item in rev.items():
            print(f"  {label} {name}: 扣减={item['settlement_deduction']:.4f} 元, "
                  f"净收益={item['total_revenue']:.2f} 元")

    # 导出 CSV
    export_csv(r1, r2, rev2, r3, rev3)


if __name__ == "__main__":
    main()
