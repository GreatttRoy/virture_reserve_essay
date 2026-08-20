"""入口：运行全部场景"""
import os
import csv
from params import OUTPUT_DIR
from scenario1 import run_scenario1
from scenario2 import run_scenario2
from scenario3 import run_scenario3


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
        w.writerow(["场景", "竞标方", "中标容量(MW)", "成本(元)", "收益(元)"])
        for label, r in [("场景1", r1), ("场景2", r2), ("场景3", r3)]:
            for name, alloc in r["allocations"].items():
                if alloc["capacity"] > 0.01:
                    revenue = alloc["capacity"] * r["clearing_price"]
                    w.writerow([label, name, f"{alloc['capacity']:.2f}",
                                f"{alloc['cost']:.2f}", f"{revenue:.2f}"])
        w.writerow([])

        # 收益分配
        w.writerow(["联合体收益分配"])
        w.writerow(["场景", "联合体", "DCO收益(元)", "GO收益(元)", "总收益(元)"])
        for label, rev in [("场景2", rev2), ("场景3", rev3)]:
            for name, r in rev.items():
                w.writerow([label, name, f"{r['dco_revenue']:.2f}",
                            f"{r['go_revenue']:.2f}", f"{r['total_revenue']:.2f}"])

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

    # 导出 CSV
    export_csv(r1, r2, rev2, r3, rev3)


if __name__ == "__main__":
    main()
