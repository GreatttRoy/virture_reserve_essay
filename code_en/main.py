import os
from params import OUTPUT_DIR
from scenario1 import run_scenario1
from scenario2 import run_scenario2
from scenario3 import run_scenario3
from plots import generate_flowchart_figures


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    generate_flowchart_figures(OUTPUT_DIR)

    print("=" * 70)
    print("运行场景1（基准场景）...")
    r1 = run_scenario1()

    print("\n" + "=" * 70)
    print("运行场景2（单个联合体）...")
    r2, _rev2 = run_scenario2()

    print("\n" + "=" * 70)
    print("运行场景3（多联合体）...")
    r3, _rev3 = run_scenario3()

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


if __name__ == "__main__":
    main()
