"""
基线验证核定调度（事后核定）

在三个场景的市场出清完成后执行，不改变任何出清结果：
  1. 按"场景 × 联合体"构造核定单元，核定对象为源区域（迁出侧数据中心聚合）
  2. 对每个单元蒙特卡洛生成"相似日序列 → 基线估计 → 当日真值 → 执行交付 → 计量读数"
  3. 读取市场事前发布的统一偏差考核门槛 ε_market
  4. 输出逐样本明细、单元汇总、门槛敏感性与两张图
"""

import csv
import os

import numpy as np

from params import SCENARIO2, SCENARIO3, OUTPUT_DIR, VERIFICATION_CFG
from baseline import (build_day_shape, generate_candidate_days, select_similar_days,
                      compute_baseline, generate_today, simulate_delivery,
                      compute_deviation, sweep_epsilon, settle)
from plots import plot_baseline_verification, plot_epsilon_curve

SAMPLE_FIELDS = ["场景", "核定单元", "源区域数据中心", "时段", "重复序号", "相似日数",
                 "基线估计(MW)", "当日真值(MW)", "调用前实测(MW)", "交付期间实测(MW)",
                 "申报容量(MW)", "计划交付量(MW)", "实交付量(MW)", "交付短缺(MW)",
                 "偏差率", "是否合格",
                 "结算容量(MW)", "扣减金额(元)"]

UNIT_FIELDS = ["场景", "核定单元", "源区域数据中心", "相似日数", "中标容量(MW)",
               "源端基线功率(MW)", "申报容量占基线比例", "基线偏移率",
               "平均偏差率", "偏差率95%分位", "市场ε", "合格率", "平均结算比例",
               "预期日扣减(元)"]


CURVE_FIELDS = ["ε", "合格率", "平均结算比例"]


def _build_units(scenario_results):
    """按"场景 × 联合体"构造核定单元；核定对象为源区域（迁出侧数据中心聚合）"""
    units = []
    specs = [("场景2", SCENARIO2, "s2"), ("场景3", SCENARIO3, "s3")]
    index = 0
    for label, scenario, key in specs:
        result = scenario_results[key]
        for name in scenario["consortia"]:
            consortium = scenario["consortia"][name]
            datacenters = consortium["dco"]["datacenters"]
            sources = sorted({path["from"] for path in consortium["dco"]["paths"]})
            level_mw = sum(datacenters[u]["alpha"] * datacenters[u]["base_load"]
                           for u in sources)
            awarded = result["allocations"].get(name, {}).get("capacity", 0.0)
            units.append({
                "index": index,
                "label": label,
                "name": name,
                "sources": sources,
                "level_mw": level_mw,
                "awarded_mw": awarded,
                "clearing_price": result["clearing_price"],
            })
            index += 1
    return units


def _run_unit(unit, cfg, shape_norm, use_baseline_error=True, use_exec_error=True,
              use_meas_error=True):
    """跑完一个单元的全部蒙特卡洛样本，返回逐样本数组字典"""
    n_periods = cfg["n_periods"]
    declared = unit["awarded_mw"] * shape_norm
    rows = {key: [] for key in ("n_ref", "baseline_est", "pre_measured", "today_true",
                                "declared", "planned_delivery", "delivered",
                                "delivery_shortfall", "actual_measured",
                                "measured_reserve", "deviation", "period", "rep")}
    for rep in range(cfg["n_mc"]):
        rng = np.random.default_rng(cfg["seed"] + 1000 * (unit["index"] + 1) + rep)
        candidates = generate_candidate_days(cfg, rng, shape_norm)
        similar = select_similar_days(candidates, cfg)
        baseline_rel, _ = compute_baseline(similar)
        today_rel = generate_today(cfg, rng, shape_norm)
        out = simulate_delivery(unit["level_mw"], shape_norm, today_rel, baseline_rel,
                                declared, cfg, rng,
                                use_baseline_error=use_baseline_error,
                                use_exec_error=use_exec_error,
                                use_meas_error=use_meas_error)
        rows["n_ref"].append(np.full(n_periods, len(similar), dtype=float))
        for key in ("baseline_est", "pre_measured", "today_true", "declared",
                    "planned_delivery", "delivered", "delivery_shortfall",
                    "actual_measured", "measured_reserve"):
            rows[key].append(out[key])
        rows["deviation"].append(compute_deviation(out["measured_reserve"], declared))
        rows["period"].append(np.arange(n_periods, dtype=float))
        rows["rep"].append(np.full(n_periods, rep, dtype=float))
    return {key: np.concatenate(value) for key, value in rows.items()}


def _write_csv(path, fields, rows):
    with open(path, "w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.writer(handle)
        writer.writerow(fields)
        writer.writerows(rows)
    print(f"  已导出: {path}")


def run_verification(scenario_results, cfg=None):
    """执行基线验证核定，写出 CSV 与图，并打印报告"""
    cfg = VERIFICATION_CFG if cfg is None else cfg
    shape = build_day_shape(cfg["n_periods"], cfg["shape_base"], cfg["shape_peaks"])
    shape_norm = shape / shape.mean()
    periods = np.arange(cfg["n_periods"])
    units = _build_units(scenario_results)

    # 第一遍：主口径（三类误差全开），逐样本明细
    samples = {}
    dev_parts = []
    for unit in units:
        data = _run_unit(unit, cfg, shape_norm)
        samples[unit["index"]] = data
        dev_parts.append(data["deviation"])
    all_dev = np.concatenate(dev_parts)

    # 统一市场考核口径由市场事前发布，蒙特卡洛样本只用于检验和结算。
    eps_star = float(cfg["market_epsilon"])
    grid = np.round(np.arange(cfg["eps_grid"][0], cfg["eps_grid"][1] + cfg["eps_grid"][2] / 2,
                              cfg["eps_grid"][2]), 6)
    # 合格率也采用最不利联合体口径；结算比例仍按全部样本汇总。
    unit_pass_rates = np.vstack([
        (data["deviation"][:, None] <= grid[None, :]).mean(axis=0)
        for data in samples.values()
    ]) if samples else np.zeros((0, grid.size))
    pass_rate = unit_pass_rates.min(axis=0) if samples else np.zeros(grid.size)
    _, settle_ratio = sweep_epsilon(all_dev, grid)

    # 不从本批样本反推市场门槛；误差分布的分位数仅作为交付偏差统计量报告。
    decompositions = []

    # 逐样本明细
    sample_rows = []
    for unit in units:
        data = samples[unit["index"]]
        settled, deduction = settle(data["deviation"], eps_star, data["declared"],
                                    unit["clearing_price"])
        source_text = "+".join(unit["sources"])
        for i in range(data["deviation"].size):
            sample_rows.append([
                unit["label"], unit["name"], source_text,
                int(data["period"][i]), int(data["rep"][i]), int(data["n_ref"][i]),
                 f"{data['baseline_est'][i]:.4f}", f"{data['today_true'][i]:.4f}",
                 f"{data['pre_measured'][i]:.4f}", f"{data['actual_measured'][i]:.4f}",
                 f"{data['declared'][i]:.4f}", f"{data['planned_delivery'][i]:.4f}",
                 f"{data['delivered'][i]:.4f}", f"{data['delivery_shortfall'][i]:.4f}",
                 f"{data['deviation'][i]:.6f}",
                "合格" if data["deviation"][i] <= eps_star else "不合格",
                f"{settled[i]:.4f}", f"{deduction[i]:.4f}",
            ])
    _write_csv(os.path.join(OUTPUT_DIR, "verification_samples.csv"), SAMPLE_FIELDS, sample_rows)

    # 单元汇总
    unit_rows = []
    summary = []
    for unit in units:
        data = samples[unit["index"]]
        dev = data["deviation"]
        settled, deduction = settle(dev, eps_star, data["declared"], unit["clearing_price"])
        bias = np.abs(data["baseline_est"] - data["pre_measured"]) / data["pre_measured"]
        record = {
            "label": unit["label"], "name": unit["name"],
            "sources": "+".join(unit["sources"]),
            "n_ref": float(np.mean(data["n_ref"])),
            "awarded_mw": unit["awarded_mw"],
            "level_mw": unit["level_mw"],
            "baseline_ratio": unit["awarded_mw"] / unit["level_mw"] if unit["level_mw"] > 0 else 0.0,
            "bias": float(np.mean(bias)),
            "mean_dev": float(np.mean(dev)),
            "p95_dev": float(np.quantile(dev, 0.95)),
            "eps": eps_star,
            "pass_rate": float(np.mean(dev <= eps_star)),
            "settle_ratio": float(np.mean(settled / data["declared"])),
            "deduction": float(np.sum(deduction)) / cfg["n_mc"],
        }
        summary.append(record)
        unit_rows.append([
            record["label"], record["name"], record["sources"],
            f"{record['n_ref']:.1f}", f"{record['awarded_mw']:.2f}",
            f"{record['level_mw']:.2f}", f"{record['baseline_ratio']:.4f}",
            f"{record['bias']:.6f}", f"{record['mean_dev']:.6f}",
            f"{record['p95_dev']:.6f}", f"{record['eps']:.6f}",
            f"{record['pass_rate']:.4f}", f"{record['settle_ratio']:.4f}",
            f"{record['deduction']:.2f}",
        ])
    _write_csv(os.path.join(OUTPUT_DIR, "verification_summary.csv"), UNIT_FIELDS, unit_rows)

    # ε 扫描
    curve_rows = [[f"{grid[i]:.3f}", f"{pass_rate[i]:.4f}", f"{settle_ratio[i]:.4f}"]
                  for i in range(grid.size)]
    _write_csv(os.path.join(OUTPUT_DIR, "epsilon_curve.csv"), CURVE_FIELDS, curve_rows)

    # 绘图：取首个核定单元作为代表
    rep_unit = units[0]
    rep = samples[rep_unit["index"]]
    period_index = rep["period"].astype(int)
    curves = {
        "基线估计": np.array([rep["baseline_est"][period_index == t].mean() for t in periods]),
        "调用前实测": np.array([rep["pre_measured"][period_index == t].mean() for t in periods]),
        "交付期间实测": np.array([rep["actual_measured"][period_index == t].mean() for t in periods]),
        "申报容量": np.array([rep["declared"][period_index == t].mean() for t in periods]),
    }
    dev_profile = np.array([rep["deviation"][period_index == t].mean() for t in periods])
    dev_p95 = np.array([np.quantile(rep["deviation"][period_index == t], 0.95) for t in periods])
    plot_baseline_verification(f"{rep_unit['label']} {rep_unit['name']}",
                               periods, curves, dev_profile, dev_p95, eps_star,
                               OUTPUT_DIR, "baseline_verification")
    plot_epsilon_curve(grid, pass_rate, settle_ratio, eps_star,
                       OUTPUT_DIR, "epsilon_pass_rate")

    # 控制台报告
    print("\n" + "=" * 70)
    print("基线验证核定（事后核定，不改变出清结果）")
    print("=" * 70)
    print(f"核定单元: {len(units)} 个（场景2 的 CRVRC-1；场景3 的 CRVRC-1/2/3）")
    print(f"样本数: {all_dev.size}（单元 x {cfg['n_periods']} 时段 x {cfg['n_mc']} 次重复）")
    print(f"市场预设 ε_market = {eps_star:.4f}")
    print("-" * 70)
    print(f"{'单元':<16}{'申报(MW)':>11}{'占基线':>9}{'平均偏差':>11}{'95%分位':>10}"
          f"{'合格率':>9}{'预期日扣减(元)':>14}")
    for record in summary:
        name = f"{record['label']}-{record['name']}"
        print(f"{name:<16}{record['awarded_mw']:>11.2f}{record['baseline_ratio']:>9.1%}"
              f"{record['mean_dev']:>11.2%}{record['p95_dev']:>10.2%}"
              f"{record['pass_rate']:>9.1%}{record['deduction']:>14.2f}")
    print("-" * 70)
    print("=" * 70)

    return {
        "eps_star": eps_star,
        "summary": summary,
        "decompositions": decompositions,
        "grid": grid,
        "pass_rate": pass_rate,
        "settle_ratio": settle_ratio,
    }
