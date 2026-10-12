"""Index Chapter 6's existing files without moving or copying solver artifacts.

The catalog describes observed files. Prefix-based run association is explicitly
marked as inferred and must not be mistaken for a provenance/hash certificate.
"""
import ast
import csv
import json
from pathlib import Path

from .common import ROOT, RESULTS, FIGURES, LOGS, Progress


CATALOG=ROOT/'ch6_workspace/08_catalog'
SCANS=(('raw_data',ROOT/'data'),('code',ROOT/'code_ch6'),
       ('result',RESULTS),('figure',FIGURES),('log',LOGS),
       ('reference',ROOT/'refs/ch6_experiments'))
RAW_MARKET={'migration','reserve','prices','awards','dispatch','task_trajectory',
            'deadline_losses','recourse','attribution'}
MEMBER={'member_economics','period_settlement'}
AUDITS={'independent_audit':'code_ch6.audit_scenario',
        'robust_box_audit':'code_ch6.audit_joint_robust_box',
        'solver_solution_audit':'code_ch6.audit_solver_solution'}
FIGURE_PRODUCERS={
    'S0_S1_DR_network_check':'plot_dr_network_check',
    'S1_eventonly_120s_market_result':'plot_market_result',
    'baseline_bandwidth_fixed_outcome':'plot_results',
    'diag_demand3_bw1_fixed_market_diagnostic':'plot_market_result',
    'diag_demand3_bw1_fixed_member_comparison':'plot_member_comparison',
    'S1_S2_S3_high_demand_bounds':'plot_s1_s2_s3_high_demand',
    'DR_price_break_even_fixed_market':'analyze_dr_break_even',
    'full_SCED_price_degeneracy':'plot_full_sced_price_audit',
    'price_envelope_member_incentives':'plot_price_envelope',
    'consistent_price_vector_contrast':'plot_consistent_price_vectors',
    'S2_S3_bilateral_incentive_same_demand':'plot_s2_s3_bilateral_incentive',
    'demand_scan':'plot_demand_scan',
    'service_window_demand_increment':'plot_window_demand_increment',
    'bandwidth_scan':'plot_bandwidth_scan',
    'incentive_feasibility_bounds':'plot_incentive_bounds',
    'server_scan_availability':'plot_scan_metrics',
    'generator_outage_market':'plot_generator_outage',
    'server_scan_markup':'plot_scan_metrics',
    'migration_energy_scan':'plot_migration_energy_scan',
    'task_load_dr_boundary':'plot_task_load_dr_boundary',
    'task_load_market_status':'plot_task_load_market',
    'deadline_dr_diagnostic':'plot_deadline_dr_diagnostic',
    'deadline63_fixed_baseline_cliff':'plot_deadline_feasibility',
    'deadline_offer_diagnostic':'plot_deadline_offers',
    'deadline_market_bounds':'plot_deadline_market_bounds',
    'risk_five_case_market':'plot_risk_limit_scan',
    'risk_equal_cost_diagnostic':'plot_risk_degeneracy',
    'risk_0p005_member_allocation_nonunique':'plot_risk_allocation_nonunique',
    'member_entry_quote_price_diagnostic':'plot_member_entry_diagnostic',
    'membership_high_demand_contrast':'plot_membership_high_demand',
    'server_scan_joint_partial':'plot_scan_metrics',
    'membership_cost_decomposition':'plot_membership_cost_decomposition',
    'market_efficiency_three_metrics':'plot_market_efficiency_metrics',
}


def rel(path):
    return path.relative_to(ROOT).as_posix()


def run_statuses():
    rows=[]
    for path in sorted(RESULTS.glob('*_status.json')):
        name=path.name[:-len('_status.json')]
        try:state=json.loads(path.read_text(encoding='utf-8'))
        except (OSError,json.JSONDecodeError):state={}
        if name.endswith('_DR_pool'):
            family='DR';run=name[:-len('_DR_pool')]
        elif name.endswith('_offer_generation'):
            family='offer';run=name[:-len('_offer_generation')]
        elif name.endswith('_DR'):
            family='DR';run=name[:-len('_DR')]
        else:
            family='market_or_diagnostic';run=name
        rows.append(dict(run_id=run,status_file=rel(path),family=family,
                         scenario=str(state.get('scenario','')),
                         solver_status=state.get('solver_status',state.get('status','')),
                         SCED_status=state.get('SCED_status',''),
                         exports_complete=state.get('exports_complete',''),
                         gap=state.get('gap','')))
    return rows


def infer_run(name,run_ids):
    matches=[run for run in run_ids if name.startswith(run+'_')]
    return max(matches,key=len) if matches else ''


def classify_result(path,run):
    name=path.name
    if name in {'dc_curve_reconstruction.csv','dc_profiles.csv','task_samples.csv',
                'wind_box.csv','wind_validation.csv','wind_calibration.json',
                'centers.csv','calibrated_generator_candidates.json',
                'network_buses.csv','network_branches.csv','network_ptdf.csv'}:
        return 'prepared_input','code_ch6.prepare_data / prepare_network / prepare_generators'
    if name.endswith('_DR_pool_status.json') or '_DR_pool_' in name:
        return 'DR_baseline','code_ch6.run_dr_baselines'
    if name.endswith('_offer_generation_status.json') or '_DCO_offer_' in name:
        return 'offer','code_ch6.generate_dco_offers'
    for suffix,producer in AUDITS.items():
        if name.endswith('_'+suffix+'.json'):
            return 'audit',producer
    if name.endswith('_status.json'):
        return 'run_status','code_ch6.run_consortium or scenario-specific runner; verify status JSON'
    for suffix in RAW_MARKET:
        if name==f'{run}_{suffix}.csv' and run:
            producer='code_ch6.run_s1_joint_dr' if run.startswith('S1_') else 'code_ch6.run_consortium'
            return 'market_export',producer
    for suffix in MEMBER:
        if name==f'{run}_{suffix}.csv' and run:
            return 'member_settlement','code_ch6.evaluate_consortium'
    if name.endswith(('_manifest.csv','_manifest.json','_sources.csv')):
        return 'provenance','see matching analysis/plot module and manifest contents'
    if name.endswith(('_metrics.csv','_summary.csv','_bounds.csv')):
        return 'analysis_summary','see code-to-output table; verify matching module'
    return 'analysis_or_diagnostic','producer not automatically certified; inspect README or source'


def file_rows(statuses):
    run_ids={x['run_id'] for x in statuses}
    rows=[]
    for kind,folder in SCANS:
        for path in sorted(folder.rglob('*')):
            if not path.is_file() or '__pycache__' in path.parts or path.name=='.DS_Store':
                continue
            run=infer_run(path.name,run_ids) if kind in {'result','log'} else ''
            if kind=='result':stage,producer=classify_result(path,run)
            elif kind=='figure':
                stem=path.stem.removesuffix('_manifest')
                module=FIGURE_PRODUCERS.get(stem)
                stage='manuscript_figure' if module else 'diagnostic_figure'
                producer=f'code_ch6.{module}' if module else 'not mapped; inspect figure manifest'
            elif kind=='log':stage,producer='solver_log','corresponding run or diagnostic command'
            elif kind=='raw_data':stage,producer='raw_measurement','external source; see input_sources.csv'
            elif kind=='reference':stage,producer='paper_or_metadata','code_ch6.collect_references / manual source'
            else:
                stem=path.stem
                stage=('model_or_runner' if stem in {'joint_model','unit_commitment','task_queue',
                       'communication','robust_network','demand_response','run_consortium'} else
                       'audit_or_plot' if stem.startswith(('audit_','verify_','plot_')) else 'support_code')
                producer='source file'
            rows.append(dict(path=rel(path),area=kind,stage=stage,run_id_inferred=run,
                             producer_hint=producer,size_bytes=path.stat().st_size,
                             association='filename inference; inspect status/manifest for proof' if run else ''))
    return rows


def write_csv(path,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader();writer.writerows(rows)


def link(path):
    return f'[打开](../../{path})'


def module_index():
    groups={'输入与标定':[],'核心模型':[],'运行入口':[],
            '核验与审计':[],'分析与证书':[],'CSV绘图':[],'其他支持':[]}
    core={'common','scaling','experiment_inputs','scan_inputs','membership',
          'joint_model','unit_commitment','task_queue','communication',
          'robust_network','demand_response','attribution','economics'}
    for path in sorted((ROOT/'code_ch6').glob('*.py')):
        stem=path.stem
        if stem.startswith('plot_'):group='CSV绘图'
        elif stem.startswith(('audit_','verify_','validate_')):group='核验与审计'
        elif stem in core:group='核心模型'
        elif stem.startswith(('prepare_','calibrate_')) or stem=='collect_references':
            group='输入与标定'
        elif stem.startswith(('run_','generate_')):group='运行入口'
        elif stem.startswith(('analyze_','summarize_','certify_','diagnose_','build_','collect_')):
            group='分析与证书'
        else:group='其他支持'
        try:description=ast.get_docstring(ast.parse(path.read_text(encoding='utf-8')))
        except (SyntaxError,UnicodeDecodeError):description=None
        description=(description or '模块未写顶层说明').splitlines()[0].strip().replace('|','/').replace('`',"'")
        groups[group].append((stem,description))
    lines=['# `code_ch6` 模块索引','',
           '按职责导航现有模块，不移动源码。正式运行仍从仓库根目录执行 `python -m code_ch6.<模块名>`；依赖与输出见[仿真文件对照表](../08_catalog/experiment_file_map.md)。',
           '']
    for group,items in groups.items():
        lines += [f'## {group}（{len(items)}）','', '| 模块 | 源文件首行说明 |', '|---|---|']
        for stem,description in items:
            lines.append(f'| [{stem}](code_ch6/{stem}.py) | {description} |')
        lines.append('')
    out=ROOT/'ch6_workspace/02_model_code/module_index.md'
    out.write_text('\n'.join(lines),encoding='utf-8')
    return sum(map(len,groups.values()))


def main():
    CATALOG.mkdir(parents=True,exist_ok=True)
    progress=Progress(8,'第六章文件对照目录')
    statuses=run_statuses()
    progress.step(f'识别{len(statuses)}个状态文件与运行族')
    files=file_rows(statuses)
    progress.step(f'盘点{len(files)}个实际文件（排除缓存和.DS_Store）')
    n=module_index()
    progress.step(f'按职责编排{n}个Python模块并读取顶层说明')
    write_csv(CATALOG/'artifact_inventory.csv',files)
    progress.step('逐文件CSV写入：路径、阶段、运行ID、生产脚本提示、大小')
    write_csv(CATALOG/'run_status_index.csv',statuses)
    progress.step('运行状态CSV写入：场景、状态、SCED、间隙')
    md=['# 第六章仿真文件 → 输出文件对照表','',
        '本表由当前工作区的实际文件生成。入口路径保持原位，以免破坏 `python -m code_ch6...` 命令、固定输出路径和已有来源哈希；`ch6_workspace` 的分区使用相对软链接作导航，不复制求解结果。',
        '',f'- 实际文件：{len(files)} 个；状态文件：{len(statuses)} 个。',
        '- [逐文件清单](artifact_inventory.csv)：逐一列出实际路径、阶段、关联运行ID（若可由文件名推断）、生产脚本提示和字节数。**文件名前缀关联不是来源证明**。',
        '- [运行状态索引](run_status_index.csv)：逐个状态JSON的求解器状态、SCED状态和间隙；“限时无整数解”不能算不可行。',
        '- [正文图片索引](../../outputs/Figures/figure_manifest.md)：中文稿实际引用的PNG、PDF、清单与人工检查点。',
        '',
        '## 主链路：代码、输入与落盘结果','',
        '| 阶段 | 运行入口 / 核心代码 | 主要输入 | 直接输出（实际目录） | 审阅要点 |',
        '|---|---|---|---|---|',
        '| 24点电量及风电重构 | [prepare_data.py](../../code_ch6/prepare_data.py) | `data/数据中心 24 点电功率曲线/*.csv`、`data/风电 96 点电功率数据/wind_cleaned_matrix.csv` | `outputs/results/ch6/{dc_curve_reconstruction,dc_profiles,task_samples,wind_box,wind_validation}.csv`、`data_preparation.json` | 核对电量→15分钟功率、样本数、alpha、风电盒覆盖率 |',
        '| IEEE14网络 | [prepare_network.py](../../code_ch6/prepare_network.py) | IEEE14源参数与区域研究设定 | `network_{buses,branches,ptdf}.csv`、`network_verification.json` | 核对母线区域、线路容量、PTDF、基准可行性 |',
        '| 机组标定 | [prepare_generators.py](../../code_ch6/prepare_generators.py) | 蔡帜等附表A1/A2及显式缩放 | `generator_source_Cai_A1_A2.csv`、`generator_candidates.csv`、`calibrated_generator_candidates.json`、`generator_parameter_provenance.json` | 区分论文原值与本算例研究设定 |',
        '| 独立DR外部选择 | [run_dr_baselines.py](../../code_ch6/run_dr_baselines.py) | `task_samples.csv`、`centers.csv`、DR参数 | 基准 `DR_pool_{metrics,trajectory,settings}`；变体 `<run_id>_DR_pool_*` | 不把资源池DR直接当成电网可行S1 |',
        '| 数据中心报价 | [generate_dco_offers.py](../../code_ch6/generate_dco_offers.py) | 同档任务、中心、DR输入与风险限额 | 基准 `DCO_offer_{attempts,candidates}.csv`；变体 `<run_id>_DCO_offer_*.csv` 与 `*_offer_generation_status.json` | 查每一候选可行状态与输入哈希 |',
        '| 归一化SCUC/SCED | [run_consortium.py](../../code_ch6/run_consortium.py)、[joint_model.py](../../code_ch6/joint_model.py) | 机组、网络、风电盒、任务、报价、场景变化 | `<run_id>_status.json`、9类原始市场CSV、`outputs/logs/ch6/<run_id>*.log/.sol` | 先看状态和求解界，再看出清；限时解不能冒充最优 |',
        '| 成员逐时结算 | [evaluate_consortium.py](../../code_ch6/evaluate_consortium.py) | 同一run的备用量、价格、归属、DR外部收益 | `<run_id>_{period_settlement,member_economics}.csv` | 数据中心净收益与GO报价成本代理分开校核 |',
        '| 独立可行性审计 | [audit_scenario.py](../../code_ch6/audit_scenario.py)、[audit_joint_robust_box.py](../../code_ch6/audit_joint_robust_box.py) | 原始CSV及状态记录的来源哈希 | `<run_id>_{independent_audit,robust_box_audit}.json` | 两项PASS含义不同，不能以一项代替另一项 |',
        '| 汇总及论文图 | `code_ch6/analyze_*`、`plot_*`、`build_review_index.py` | 经审计市场CSV及来源清单 | `outputs/results/ch6/*metrics/*summary`、`outputs/Figures/ch6/*.png/.pdf/*manifest.csv` | 所有正文图由CSV驱动；详见下表与正文图片索引 |',
        '',
        '### 场景与九维敏感性：运行文件到汇总图','',
        '下表的`<id>`表示实际运行ID前缀；只有对应状态、SCED和独立审计合格的文件才能成为正文证据。汇总图均从结果CSV生成。',
        '',
        '| 研究问题 | 主要运行ID / 输入准备 | 结果表与诊断 | 正文图（PNG/PDF） |',
        '|---|---|---|---|',
        '| S0—S3同需求对照 | `members_none_d3p5`、`S1_eventonly_120s`、`S2_d3p5`、`diag_demand3p5_fixed`；`run_s1_joint_dr.py`、`run_consortium.py` | `scenario_params.csv`、`method_metrics.csv`、`S1_S2_S3_high_demand_bounds.csv` | `S0_S1_DR_network_check`、`S1_S2_S3_high_demand_bounds` |',
        '| 备用需求 | `diag_demand{1,2,2p5,3,3p5,3p625,3p75,4}*`；`run_consortium.py` | `demand_scan_metrics.csv`、`high_demand_capacity_infeasibility.csv` | `demand_scan`、`service_window_demand_increment` |',
        '| 通信带宽 | `diag_baseline_bw0p1_fixed`、`diag_demand3_bw*`及联合角点；`run_consortium.py` | `bandwidth_scan_metrics.csv`、`joint_bandwidth_availability_corner_bounds.csv` | `bandwidth_scan`、`server_scan_joint_partial` |',
        '| 目的端机组可用性 | `server_availability_*`、`outage_A*`；`run_consortium.py` | `server_scan_availability_metrics.csv`、`generator_outage_market_metrics.csv` | `server_scan_availability`、`generator_outage_market` |',
        '| 任务负载 | `task_load_*`；`prepare_task_load_scan.py`→`run_dr_baselines.py`→`generate_dco_offers.py`→`run_consortium.py` | `task_load_market_status_metrics.csv`、容量诊断及`*_DR_pool_*` | `task_load_dr_boundary`、`task_load_market_status` |',
        '| 迁移双端电耗 | `migration_energy_*`；逐档重算报价后出清 | `migration_energy_scan_metrics.csv`、成员结算 | `migration_energy_scan` |',
        '| 任务截止时段 | `deadline_{63,71,79,87,95}*`；`prepare_deadline_scan.py`→DR→报价→出清 | `deadline_fixed_baseline_network_summary.csv`、`deadline_market_bounds_metrics.csv`、不可行证书 | `deadline_dr_diagnostic`、`deadline_offer_diagnostic`、`deadline_market_bounds` |',
        '| CVaR绝对限额 | `risk_{0,0p0025,0p005,0p01,0p02}*`；`prepare_risk_scan.py`→DR→报价→出清 | `risk_limit_cases.csv`、`risk_five_case_market_metrics.csv`、`risk_pairwise_objective_bounds.csv` | `risk_five_case_market`、`risk_equal_cost_diagnostic` |',
        '| 联合体成员集合 | `members_{none,C1,C2,C3,C1C2,C1C3,C2C3,all}_d3p5` | `membership_high_demand_metrics.csv`、`membership_cost_decomposition.csv` | `membership_high_demand_contrast`、`membership_cost_decomposition` |',
        '| 利润空间/外生加成 | `server_markup_*`、`diag_demand3p5_fixed`；逐时结算与价格审计 | `server_scan_markup_metrics.csv`、`*_member_economics.csv`、`diag_demand3p5_fixed_joint_price_income_bounds.csv` | `server_scan_markup`、`price_envelope_member_incentives`、`consistent_price_vector_contrast` |',
        '',
        '### 单次市场运行的文件后缀','',
        '| 文件模式 | 内容 | 生产者 |',
        '|---|---|---|',
        '| `<run_id>_status.json` | 场景、输入哈希、SCUC/SCED状态、间隙、导出完整性 | `run_consortium`（S1特殊运行需看状态及源脚本） |',
        '| `<run_id>_{migration,reserve,prices,awards,dispatch,task_trajectory,deadline_losses,recourse,attribution}.csv` | 通信、备用、价格、中标、机组、任务、损失、风电追补、容量归属 | `run_consortium` |',
        '| `<run_id>_{period_settlement,member_economics}.csv` | 逐时结算及成员收益 | `evaluate_consortium` |',
        '| `<run_id>_{independent_audit,robust_box_audit,solver_solution_audit}.json` | 守恒/分账、双状态盒式网络、原模型解复核 | 对应`audit_*`脚本 |',
        '| `outputs/logs/ch6/<run_id>*.log/.sol/.ilp` | 求解日志、解及诊断冲突 | 求解器/运行入口 |',
        '',
        '## 已存在的运行状态文件（逐项）','',
        '| 运行ID | 类型 | 场景 | 求解状态 | SCED | 间隙 | 状态文件 |',
        '|---|---|---|---:|---:|---:|---|']
    for row in statuses:
        gap=row['gap']
        if isinstance(gap,(int,float)):gap=f'{gap:.4%}'
        md.append(f"| `{row['run_id']}` | {row['family']} | {row['scenario']} | {row['solver_status']} | {row['SCED_status']} | {gap} | {link(row['status_file'])} |")
    md += ['',
           '## 正文图片：图 → 绘图脚本 → 来源清单','',
           '| 正文PNG（同名PDF） | 绘图/分析脚本 | 来源清单 |',
           '|---|---|---|']
    figure_index=ROOT/'outputs/Figures/figure_manifest.md'
    referenced=[]
    for line in figure_index.read_text(encoding='utf-8').splitlines():
        if '[PNG](ch6/' not in line:continue
        name=line.split('[PNG](ch6/',1)[1].split(')',1)[0]
        stem=name[:-4]
        module=FIGURE_PRODUCERS.get(stem,'待人工核实')
        manifest=('baseline_bandwidth_fixed_figure_manifest.csv' if stem=='baseline_bandwidth_fixed_outcome'
                  else f'{stem}_manifest.csv')
        for path in (ROOT/f'code_ch6/{module}.py',FIGURES/name,
                     FIGURES/f'{stem}.pdf',FIGURES/manifest):
            if not path.is_file():raise FileNotFoundError(f'正文图片映射缺文件：{path}')
        referenced.append(stem)
        md.append(f'| [图](../../outputs/Figures/ch6/{name}) | '
                  f'[{module}](../../code_ch6/{module}.py) | '
                  f'[CSV](../../outputs/Figures/ch6/{manifest}) |')
    if len(set(referenced))!=len(referenced) or set(referenced)-set(FIGURE_PRODUCERS):
        raise ValueError('Manuscript figure map incomplete or duplicated')
    progress.step(f'核对{len(referenced)}张正文图片的绘图脚本与清单')
    md += ['',
           '## 使用顺序','',
           '1. 先查上方运行状态表，确认同一输入、状态与最优界；再查看逐文件CSV筛选该`run_id_inferred`的结果。',
           '2. 对照`*_independent_audit.json`和`*_robust_box_audit.json`；审计文件的PASS只覆盖其明示内容。',
           '3. 从正文图片索引打开PNG/PDF，对照每图manifest的CSV哈希；回写中文稿时只引用已审计数值。',
           '4. 未自动归属的文件在`artifact_inventory.csv`中仍保留；按源码/状态/manifest确认后再作正式结论。',
           '']
    (CATALOG/'experiment_file_map.md').write_text('\n'.join(md),encoding='utf-8')
    progress.step('详细代码→输出→状态→图表Markdown对照表写入')
    progress.step('目录生成完成；未复制或搬动求解工件')


if __name__=='__main__':main()
