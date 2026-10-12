"""Locate fixed-baseline UC conflicts before full consortium coupling."""
import argparse
import json

import gurobipy as gp
from gurobipy import GRB

from .calibrate_baseline import inputs
from .common import LOGS, RESULTS, Progress, sha256, write_json
from .robust_network import add_robust_network
from .unit_commitment import Generator, add_unit_commitment


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--deadline-period", type=int, default=63)
    parser.add_argument("--baseline-task", action="store_true", help="Use the original deadline-95 sample as a control")
    parser.add_argument("--task-load-factor", type=float, choices=(.5, 1., 1.5, 2.),
                        help="Use a prepared task-load sample at deadline 95")
    parser.add_argument("--outage-generator", help="Remove one generator before the 96-period study")
    parser.add_argument("--reserve-demand-factor", type=float, default=1.)
    parser.add_argument("--time-limit", type=float, default=90.)
    parser.add_argument("--export-joint-mip-start", action="store_true",
                        help="Export a no-migration binary start after robust feasibility")
    parser.add_argument("--uc-only-start", action="store_true",
                        help="Export only UC binaries; leave migration choices to the joint solver")
    args = parser.parse_args()
    if args.deadline_period not in (63, 71, 79, 87, 95) or args.reserve_demand_factor <= 0 or args.time_limit <= 0:
        parser.error("Use a prepared deadline period and positive bounds")
    if args.task_load_factor is not None and (args.baseline_task or args.deadline_period != 95):
        parser.error("Task-load diagnostics require deadline 95 and no --baseline-task")
    start_supported = (not args.outage_generator and
                       ((args.reserve_demand_factor == 3.5 and
                         ((args.task_load_factor == .5 and args.deadline_period == 95)
                          or (args.task_load_factor is None and args.deadline_period in (79, 87)
                              and not args.baseline_task)))
                        or (args.uc_only_start and args.task_load_factor is None
                            and args.deadline_period == 79 and not args.baseline_task
                            and 1. <= args.reserve_demand_factor <= 3.5)))
    if args.uc_only_start and not args.export_joint_mip_start:
        parser.error("--uc-only-start requires --export-joint-mip-start")
    if args.export_joint_mip_start and not start_supported:
        parser.error("Joint start export supports 0.5x task load or deadline 79/87 at demand factor 3.5")
    load_tag = f"{args.task_load_factor:.1f}".replace(".", "p") if args.task_load_factor is not None else None
    task_path = RESULTS / (f"task_load_inputs/task_samples_load_{load_tag}.csv" if load_tag else
                           "task_samples.csv" if args.baseline_task else
                           f"deadline_inputs/task_samples_deadline_{args.deadline_period}.csv")
    s, _, regions, ptdf, limits, loads, forecast, errors, samples = inputs(task_path)
    saved = RESULTS / "calibrated_generator_candidates.json"
    gens = [Generator(**{**item, "energy_segments": tuple(tuple(x) for x in item["energy_segments"])})
            for item in json.loads(saved.read_text(encoding="utf-8"))]
    if args.outage_generator:
        if args.outage_generator not in {g.name for g in gens}:
            parser.error("Unknown outage generator")
        gens = [g for g in gens if g.name != args.outage_generator]
    case_tag = f"taskload{load_tag}" if load_tag else "baseline" if args.baseline_task else f"deadline{args.deadline_period}"
    if args.outage_generator:
        case_tag += f"_outage{args.outage_generator}"
    tag = f'{case_tag}_network_d{args.reserve_demand_factor:g}'.replace(".", "p")
    progress = Progress(5 if args.export_joint_mip_start else 4, f"{tag}分层网络诊断")
    t0, t1 = ((94, 95) if args.deadline_period == 95 else
              (args.deadline_period, args.deadline_period + 1))
    load_before = sum(loads[n, t0, 0, "0"] for n in regions) * s.power_MW
    load_after = sum(loads[n, t1, 0, "0"] for n in regions) * s.power_MW
    wind_before = sum(forecast.get((n, t0), 0) for n in regions) * s.power_MW
    wind_after = sum(forecast.get((n, t1), 0) for n in regions) * s.power_MW
    required_generation_drop = (load_before - wind_before) - (load_after - wind_after)
    possible_generation_drop_bound = sum(max(g.ramp_down_MW_h * s.dt_h, g.pmin) for g in gens)
    total_pmax = sum(g.pmax for g in gens)
    regional_up_requirement = 35 * args.reserve_demand_factor + 10
    peak_net_load, peak_period = max(
        (sum(loads[n, t, 0, "0"] - forecast.get((n, t), 0) for n in regions) * s.power_MW, t)
        for t in range(96))
    fixed_baseline_headroom_deficit = peak_net_load + regional_up_requirement - total_pmax
    progress.step(f"{t0}→{t1}时段所需降出力 {required_generation_drop:.2f} MW，逐台宽松上界 {possible_generation_drop_bound:.2f} MW")
    rows = []
    with gp.Env(params={"OutputFlag": 0}) as env, gp.Model(tag, env=env) as m:
        m.Params.TimeLimit = args.time_limit
        m.Params.Threads = 4
        m.Params.MIPGap = .001
        uc, cost, _ = add_unit_commitment(m, gens, 96, s)
        for g in gens:
            for t in range(96):
                uc["paired"][g.name, t].UB = 0
        progress.step("读取相应截止时段的基线负荷与同一机组初态")
        for t in range(96):
            injection = {n: gp.quicksum(uc["power"][g.name, t] for g in gens if g.bus == n)
                         + forecast.get((n, t), 0) - loads[n, t, 0, "0"] for n in regions}
            m.addConstr(gp.quicksum(injection.values()) == 0)
            for a in (1, 2, 3):
                up_need = 35 * args.reserve_demand_factor if a == 3 else 5
                m.addConstr(gp.quicksum(uc["up"][g.name, t] for g in gens if g.region == a) >= up_need / s.power_MW)
                m.addConstr(gp.quicksum(uc["down"][g.name, t] for g in gens if g.region == a) >= 5 / s.power_MW)
            for line, (lower, upper) in limits.items():
                flow = gp.quicksum(ptdf[line, n] * injection[n] for n in regions)
                m.addConstr(flow >= lower / s.power_MW)
                m.addConstr(flow <= upper / s.power_MW)
        m.setObjective(cost)
        m.optimize()
        rows.append(dict(stage="nominal_96period_UC", solver_status=m.Status,
                         solutions=m.SolCount, runtime_s=m.Runtime,
                         objective_CNY=m.ObjVal * s.money_CNY if m.SolCount else None))
        progress.step(f"96时段名义网络UC状态 {m.Status}、可行解 {m.SolCount}")
        if m.SolCount:
            add_robust_network(m, gens, uc, 96, samples, ["0"], list(regions), regions, ptdf,
                               {line: (lower/s.power_MW, upper/s.power_MW)
                                for line, (lower, upper) in limits.items()},
                               forecast, errors, loads, s)
            m.optimize()
            rows.append(dict(stage="fixed_baseline_robust_network", solver_status=m.Status,
                             solutions=m.SolCount, runtime_s=m.Runtime,
                             objective_CNY=m.ObjVal * s.money_CNY if m.SolCount else None))
            export_joint_start = bool(args.export_joint_mip_start and m.SolCount)
            if args.export_joint_mip_start and not m.SolCount:
                progress.step("鲁棒阶段未得可行解，不导出起点")
            if export_joint_start:
                import itertools
                import pandas as pd
                centers = pd.read_csv(RESULTS / "centers.csv")
                task_rows = pd.read_csv(task_path)
                if task_rows.baseline_deadline_loss_tasks.max() > 1e-7:
                    raise AssertionError("No-migration task baseline has deadline loss")
                selected = []
                for label in ("on", "start", "stop"):
                    for key, var in uc[label].items():
                        value = round(var.X)
                        if value not in (0, 1) or abs(var.X - value) > 1e-6:
                            raise AssertionError(f"Nonbinary UC value: {var.VarName}")
                        selected.append(f"{var.VarName} {value}")
                if not args.uc_only_start:
                    for _, group in centers.groupby("consortium"):
                        source = group[group.role == "source"].center.tolist()
                        destination = group[group.role == "destination"].center.tolist()
                        for u, v, h in itertools.product(source, destination, (38, 39)):
                            selected.append(f"arrive_choice_{u}_{v}_{h}_1 0")
                expected_entries = 2304 if args.uc_only_start else 2328
                if len(selected) != expected_entries:
                    raise AssertionError(f"Expected {expected_entries} binary choices, got {len(selected)}")
                start_path = LOGS / f"{tag}_{'uc_only_' if args.uc_only_start else ''}joint_integer_start.sol"
                if start_path.exists():
                    raise FileExistsError(start_path)
                start_path.write_text(("# UC-only binary candidate; migration decisions unspecified\n"
                                      if args.uc_only_start else
                                      "# Zero-migration binary candidate for this prepared case\n")
                                      + "\n".join(selected) + "\n", encoding="utf-8")
                write_json(RESULTS / f"{tag}_joint_integer_start_manifest.json", dict(
                    status="CANDIDATE_START", note="Gurobi must independently validate this partial start in the full joint model",
                    robust_model_status=m.Status, robust_model_solutions=m.SolCount,
                    binary_entries=len(selected), uc_only_start=args.uc_only_start,
                    start_file=str(start_path),
                    start_sha256=sha256(start_path), task_samples_sha256=sha256(task_path),
                    generators_sha256=sha256(saved)))
                progress.step(f"保存{len(selected)}项{'仅UC' if args.uc_only_start else '零迁移'}二进制候选起点；待联合模型验证")
            progress.step(f"加入风电盒与样本网络后状态 {m.Status}、可行解 {m.SolCount}")
        else:
            if args.export_joint_mip_start:
                progress.step("名义阶段无可行解，不导出起点")
            progress.step("名义跨时段模型未得可行解，鲁棒阶段未启动")
    write_json(RESULTS / f"{tag}_diagnostic.json", dict(
        status="DIAGNOSTIC_ONLY", deadline_period=95 if args.baseline_task else args.deadline_period,
        task_load_factor=args.task_load_factor,
        outage_generator=args.outage_generator,
        reserve_demand_factor=args.reserve_demand_factor,
        scope="Fixed no-migration task baseline; separates nominal UC from wind-box/sample-network feasibility",
        transition_periods=[t0, t1],
        load_before_MW=load_before, load_after_MW=load_after,
        wind_before_MW=wind_before, wind_after_MW=wind_after,
        **({"load_t63_MW": load_before, "load_t64_MW": load_after,
            "wind_t63_MW": wind_before, "wind_t64_MW": wind_after} if t0 == 63 else {}),
        required_generation_drop_MW=required_generation_drop,
        generous_downward_transition_bound_MW=possible_generation_drop_bound,
        fixed_baseline_transition_ruled_out=bool(required_generation_drop > possible_generation_drop_bound + 1e-7),
        total_generator_pmax_MW=total_pmax,
        peak_nominal_net_load_MW=peak_net_load,
        peak_nominal_net_load_period=peak_period,
        total_regional_up_requirement_MW=regional_up_requirement,
        peak_fixed_baseline_headroom_deficit_MW=fixed_baseline_headroom_deficit,
        fixed_baseline_headroom_ruled_out=bool(fixed_baseline_headroom_deficit > 1e-7),
        headroom_bound_scope="Necessary aggregate Pmax bound with fixed no-migration load and nominal wind; not an infeasibility proof for movable-load joint model",
        transition_bound_scope=f"Per-unit max of stay-on 15-min ramp-down and shutdown pmin drop; a necessary bound only for fixed baseline at periods {t0} to {t1}",
        task_samples_sha256=sha256(task_path), calibrated_generators_sha256=sha256(saved),
        stages=rows))


if __name__ == "__main__":
    main()
