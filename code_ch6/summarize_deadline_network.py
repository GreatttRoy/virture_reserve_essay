"""Summarize fixed-baseline deadline diagnostics without overstating time limits."""
import json

from .common import RESULTS, Progress, sha256, write_csv, write_json


PERIODS = (63, 71, 79, 87, 95)


def label(stage):
    if stage is None:
        return "NOT_RUN"
    if stage["solver_status"] == 2 and stage["solutions"] > 0:
        return "FEASIBLE"
    if stage["solver_status"] == 3 and stage["solutions"] == 0:
        return "PROVEN_INFEASIBLE"
    if stage["solver_status"] == 9 and stage["solutions"] == 0:
        return "TIME_LIMIT_NO_SOLUTION"
    return f'STATUS_{stage["solver_status"]}_SOL_{stage["solutions"]}'


def main():
    progress = Progress(len(PERIODS) + 1, "截止时间固定基线网络诊断汇总")
    rows, sources = [], {}
    for period in PERIODS:
        path = RESULTS / f"deadline{period}_network_d1_diagnostic.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        if data["deadline_period"] != period or data["reserve_demand_factor"] != 1:
            raise ValueError(f"unexpected diagnostic inputs: {path}")
        stages = {stage["stage"]: stage for stage in data["stages"]}
        nominal = stages.get("nominal_96period_UC")
        robust = stages.get("fixed_baseline_robust_network")
        transition = data.get("transition_periods", [period, period + 1])
        rows.append(dict(
            deadline_period=period,
            transition=f'{transition[0]}→{transition[1]}',
            required_generation_drop_MW=round(data["required_generation_drop_MW"], 4),
            generous_drop_bound_MW=round(data["generous_downward_transition_bound_MW"], 4),
            bound_violated=data["fixed_baseline_transition_ruled_out"],
            nominal_UC=label(nominal), robust_network=label(robust),
            diagnostic_scope="fixed_no_migration_baseline",
        ))
        sources[path.name] = sha256(path)
        progress.step(f'{period}档：名义{label(nominal)}，风电盒网络{label(robust)}')
    csv_path = RESULTS / "deadline_fixed_baseline_network_summary.csv"
    write_csv(csv_path, rows)
    write_json(RESULTS / "deadline_fixed_baseline_network_summary_manifest.json", dict(
        csv_sha256=sha256(csv_path), source_sha256=sources,
        warning="These statuses concern a fixed no-migration baseline, not the full consortium market; time limits do not prove infeasibility."))
    progress.step("保存五档CSV及来源哈希")


if __name__ == "__main__":
    main()
