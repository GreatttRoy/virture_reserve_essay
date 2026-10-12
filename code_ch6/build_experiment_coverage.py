"""Build a reviewer-facing nine-dimension evidence matrix from current files."""
import json

from .common import FIGURES, RESULTS, Progress, sha256, write_csv, write_json


DIMENSIONS = [
    dict(name="区域3正备用需求", key="reserve_demand",
         runs="diag_demand1_fixed diag_demand2_fixed diag_demand2p5_fixed diag_demand3_bw1_fixed diag_demand3p5_fixed diag_demand3p55_fixed diag_demand3p625_fixed diag_demand3p75_fixed diag_demand4_fixed",
         figure="demand_scan.png", conclusion="六个可行离散点及三个不可行高需求点；点间不插值",
         remains="时段0的126 MW备用上限已解释三个不可行点；更细的网络瓶颈未分解"),
    dict(name="通信带宽", key="bandwidth",
         runs="diag_demand3_bw0p02_fixed diag_demand3_bw0p1_fixed diag_demand3_bw1_fixed S2_d3p5 diag_demand3p5_fixed",
         figure="bandwidth_scan.png", conclusion="105 MW需求下三档带宽市场结果；122.5 MW需求下S2/S3同输入窄/宽带宽对照另见四场景区间图",
         remains="低带宽×低配套上限点未取得整数可行解；高需求S2/S3最优采购目标区间仍重叠"),
    dict(name="目的端机组配套备用可用量", key="generator_availability",
         runs="local_goavailability_0 server_availability_0p005 local_goavailability_0p02 server_availability_0p05 diag_demand3_bw1_fixed diag_demand3p5_fixed outage_A5_d3p5 outage_A1_d3p5 outage_A2_d3p5",
         figure="generator_outage_market.png", conclusion="五档配套申报上限及三个目的端机组单独停运市场结果；两类可用性分开解释",
         remains="多机组同时停运及真实GO机会成本尚未校准"),
    dict(name="任务负载", key="task_load",
         runs="task_load_0p5_fixedstart diag_demand3p5_fixed task_load_1p5 task_load_2p0",
         figure="task_load_market_status.png",
         conclusion="0.5、1、1.5倍市场点均经SCED及双状态网络审计；2倍联合模型有容量不可行证书",
         remains="2倍固定正常状态容量矛盾已证；中间任务量、成本口径及激励规律仍待扩展"),
    dict(name="迁移成本（双端传输能耗）", key="migration_cost",
         runs="migration_energy_0p5 diag_demand3p5_fixed migration_energy_2",
         figure="migration_energy_scan.png", conclusion="三个离散能耗档位完成市场及成员审计",
         remains="其他机会成本和风险成本参数不随该系数联动"),
    dict(name="任务截止时间", key="deadline",
         runs="deadline_63 deadline_71 deadline_79 deadline_87_fixedstart deadline_95", figure="deadline_market_bounds.png",
         conclusion="87档有经审计的0.688%间隙市场区间，95档达到0.1%阈值；63档爬坡矛盾、71档名义UC松弛不可行，79档仍未解",
         remains="79档UC-only起点重试120秒仍无整数解；87档间隙收敛及零中标是否为最优"),
    dict(name="CVaR风险限额", key="risk_limit",
         runs="diag_demand3p5_fixed risk_0p0025 risk_0p005 risk_0p01 risk_0p02", figure="risk_five_case_market.png",
         conclusion="五档报价、市场与独立审计完成；0.25%档达到0.1%间隙，0.5%、1%、2%档限时有界；导出成本相同但风险轨迹非唯一",
         remains="三个限时档的最优界收敛、风险轨迹选择及成员分账稳定性"),
    dict(name="联合体成员集合", key="membership",
         runs="members_none_d3p5 members_C1_d3p5 members_C2_d3p5 members_C3_d3p5 members_C1C2_d3p5 members_C1C3_d3p5 members_C2C3_d3p5 members_all_d3p5",
         figure="membership_high_demand_contrast.png", conclusion="高需求八种集合均有SCED；C2+C3仅限时有界",
         remains="基准需求下八种集合未全部复算；成员真实成本仍待校准"),
    dict(name="利润空间（统一外生报价加成）", key="profit_margin",
         runs="server_markup_0 server_markup_0p5 diag_demand3p5_fixed server_markup_1p5 server_markup_2",
         figure="server_scan_markup.png", conclusion="五档市场及成员审计；仅表示预设加成，不是策略报价",
         remains="GO真实增发成本与成员自愿参与条件"),
]


def market_state(run_id):
    path = RESULTS / f"{run_id}_status.json"
    if not path.is_file():
        return "NO_MARKET", []
    status = json.loads(path.read_text(encoding="utf-8"))
    sources = [path]
    if run_id == "deadline_71":
        cert_path = RESULTS / "deadline_71_relaxation_certificate.json"
        if cert_path.is_file():
            cert = json.loads(cert_path.read_text(encoding="utf-8"))
            if (cert.get("status") == "PASS" and
                    cert.get("conclusion") == "JOINT_INFEASIBLE_BY_NOMINAL_UC_RELAXATION" and
                    all((RESULTS.parents[2] / rel).is_file() and
                        sha256(RESULTS.parents[2] / rel) == digest
                        for rel, digest in cert.get("source_sha256", {}).items())):
                return "PROVEN_INFEASIBLE", [path, cert_path]
    if status.get("solver_status") == 3 and status.get("sol_count", 0) == 0:
        return "PROVEN_INFEASIBLE", sources
    if not status.get("exports_complete") or status.get("SCED_status") != 2:
        return "UNRESOLVED", sources
    audit = RESULTS / f"{run_id}_independent_audit.json"
    if not audit.is_file() or json.loads(audit.read_text(encoding="utf-8")).get("status") != "PASS":
        return "UNVERIFIED_EXPORT", sources
    sources.append(audit)
    if status.get("solver_status") == 2 and status.get("gap", 1) <= .001 + 1e-10:
        return "VERIFIED_MARKET", sources
    return "BOUNDED_MARKET", sources


def robust_box_state(run_id, market):
    if market not in ("VERIFIED_MARKET", "BOUNDED_MARKET"):
        return "NOT_APPLICABLE", []
    path = RESULTS / f"{run_id}_robust_box_audit.json"
    if not path.is_file():
        return "MISSING", []
    audit = json.loads(path.read_text(encoding="utf-8"))
    if (audit.get("status") != "PASS" or audit.get("states") != ["0", "c"]
            or audit.get("run_id") != run_id or audit.get("periods") != 96
            or audit.get("samples") != 21):
        return "INVALID", [path]
    return "PASS", [path]


def main():
    progress = Progress(len(DIMENSIONS) + 1, "第六章九维证据覆盖表")
    rows, sources = [], []
    for item in DIMENSIONS:
        runs = item["runs"].split()
        states = {run_id: market_state(run_id) for run_id in runs}
        figure = FIGURES / item["figure"]
        if not figure.is_file():
            raise FileNotFoundError(figure)
        sources.append(figure)
        for _, paths in states.values():
            sources.extend(paths)
        robust = {run_id: robust_box_state(run_id, state)
                  for run_id, (state, _) in states.items()}
        for _, paths in robust.values():
            sources.extend(paths)
        counts = {kind: sum(state == kind for state, _ in states.values())
                  for kind in ("VERIFIED_MARKET", "BOUNDED_MARKET", "PROVEN_INFEASIBLE", "UNRESOLVED", "UNVERIFIED_EXPORT", "NO_MARKET")}
        rows.append(dict(dimension=item["name"], key=item["key"],
                         curated_run_count=len(runs), **counts,
                         ROBUST_BOX_PASS=sum(state == "PASS" for state, _ in robust.values()),
                         ROBUST_BOX_MISSING=sum(state == "MISSING" for state, _ in robust.values()),
                         ROBUST_BOX_INVALID=sum(state == "INVALID" for state, _ in robust.values()),
                         run_states="; ".join(f"{run_id}:{state}" for run_id, (state, _) in states.items()),
                         robust_box_states="; ".join(f"{run_id}:{state}" for run_id, (state, _) in robust.items()),
                         figure=str(figure.relative_to(RESULTS.parent.parent)),
                         evidence_summary=item["conclusion"], remaining_work=item["remains"]))
        progress.step(f'{item["name"]}：正式{counts["VERIFIED_MARKET"]}、有界{counts["BOUNDED_MARKET"]}、未解{counts["UNRESOLVED"]}')
    csv_path = RESULTS / "chapter6_nine_dimension_coverage.csv"
    write_csv(csv_path, rows)
    csv_path.write_bytes(csv_path.read_bytes().replace(b"\r\n", b"\n"))
    md = ["# 第六章九维实验覆盖核对", "", "本表按当前状态文件、固定整数SCED和独立CSV审计分类；只列代表性离散工况，不把计划清单当作结果。`VERIFIED_MARKET`指SCUC达到0.1%间隙阈值、SCED最优且独立任务/收益审计通过；`BOUNDED_MARKET`指有可行SCUC与最优固定整数SCED，但未达到该阈值。鲁棒网络列另统计正常与调用双状态的独立风电盒审计；同一运行可在多个维度重复出现，不应跨行求和。", "",
          "| 维度 | 达阈值市场点 | 限时有界点 | 双状态网络审计通过 | 网络审计缺失/无效 | 明确不可行点 | 仍需完成 |", "|---|---:|---:|---:|---:|---:|---|"]
    for row in rows:
        md.append(f'| {row["dimension"]} | {row["VERIFIED_MARKET"]} | {row["BOUNDED_MARKET"]} | {row["ROBUST_BOX_PASS"]} | {row["ROBUST_BOX_MISSING"] + row["ROBUST_BOX_INVALID"]} | {row["PROVEN_INFEASIBLE"]} | {row["remaining_work"]} |')
    md.extend(["", "逐点状态和代表图见 `outputs/results/ch6/chapter6_nine_dimension_coverage.csv`；人工复核每个工况的 `*_status.json`、`*_independent_audit.json`、`*_robust_box_audit.json`，并检查图题只描述已计算的离散点。截止71档的完整联合SCUC虽限时无解，但经同任务、同机组的35 MW名义网络UC松弛模型不可行及逐时72 MW虚拟报价上限证明其在当前固定正常状态模型下不可行；证书及输入哈希另见 `deadline_71_relaxation_certificate.json`。双状态网络审计不代替任务归属、通信和真实资源成本审计。任务负载已有三个经审计市场点和一个有容量证书的不可行点；截止79档和CVaR最优界仍待解决。", ""])
    (RESULTS.parent.parent / "ch6_experiment_coverage.md").write_text("\n".join(md), encoding="utf-8")
    sources = sorted(set(sources))
    write_json(RESULTS / "chapter6_nine_dimension_coverage_manifest.json", dict(
        dimensions=len(rows), csv_sha256=sha256(csv_path),
        source_sha256={str(path.relative_to(RESULTS.parent.parent)):sha256(path) for path in sources}))
    progress.step("保存CSV、人工审阅表和来源哈希")


if __name__ == "__main__":
    main()
