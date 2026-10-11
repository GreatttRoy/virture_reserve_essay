"""Resumable, bounded server batch for currently supported chapter 6 scans.

Only transformations in scan_inputs.SUPPORTED enter this batch. Cases that
change task samples, DR outside options, or physical membership need separate
revaluation code and are deliberately absent.
"""
import argparse
import concurrent.futures
import json
import subprocess
import sys
import time
from pathlib import Path

from .common import LOGS, RESULTS, ROOT, sha256, write_json
from .scan_inputs import SUPPORTED


def cases(group='all'):
    out = []
    def add(group, token, changes):
        if set(changes) - SUPPORTED:
            raise ValueError(f'Unsupported transformation: {changes}')
        prior = {
            ('bandwidth','0p02'):'diag_demand3_bw0p02_fixed',
            ('bandwidth','0p1'):'diag_demand3_bw0p1_fixed',
            ('bandwidth','1'):'diag_demand3_bw1_fixed',
            ('demand','2p5'):'diag_demand2p5_fixed',
            ('demand','3'):'diag_demand3_bw1_fixed',
            ('demand','3p5'):'diag_demand3p5_fixed',
            ('demand','3p55'):'diag_demand3p55_fixed',
            ('demand','3p625'):'diag_demand3p625_fixed',
            ('availability','0'):'local_goavailability_0',
            ('availability','0p02'):'local_goavailability_0p02',
            ('availability','1'):'diag_demand3_bw1_fixed',
            ('markup','1'):'diag_demand3p5_fixed',
            ('joint','b0p1_a1'):'diag_demand3_bw0p1_fixed',
            ('joint','b0p02_a1'):'diag_demand3_bw0p02_fixed',
            ('joint','b1_a0'):'local_goavailability_0',
            ('joint','b1_a0p02'):'local_goavailability_0p02',
            ('joint','b1_a1'):'diag_demand3_bw1_fixed',
        }
        tag = prior.get((group,token),f'server_{group}_{token}')
        if tag == 'diag_demand3_bw1_fixed':
            changes = {'reserve_demand_factor':3,'bandwidth_factor':1.0}
        elif tag in {'diag_demand3_bw0p1_fixed','diag_demand3_bw0p02_fixed'} and group == 'joint':
            changes = {'reserve_demand_factor':3,'bandwidth_factor':changes['bandwidth_factor']}
        elif tag == 'diag_demand3p5_fixed' and group == 'markup':
            changes = {'reserve_demand_factor':3.5}
        elif tag.startswith('local_goavailability_') and group == 'joint':
            changes = {'reserve_demand_factor':3,
                       'destination_reserve_factor':changes['destination_reserve_factor']}
        out.append(dict(group=group, run_id=tag, scenario='S3', changes=changes))
    # 105 MW is the first previously observed positive-award demand point.
    anchor = {'reserve_demand_factor': 3.0}
    for b in [.02, .1, .25, .5, 1, 2]:
        add('bandwidth', str(b).replace('.', 'p'), {**anchor, 'bandwidth_factor': b})
    # The paired offer uses only ~5 MW of a 91 MW baseline cap; scan near that
    # boundary rather than increasing a nonbinding cap above the baseline.
    for a in [0, .005, .02, .05, 1]:
        add('availability', str(a).replace('.', 'p'), {**anchor, 'destination_reserve_factor': a})
    for d in [2.5, 3, 3.25, 3.5, 3.55, 3.625]:
        add('demand', str(d).replace('.', 'p'), {'reserve_demand_factor': d})
    # Markup is an exogenous common bid parameter, not strategic bidding.
    for p in [0, .5, 1, 1.5, 2]:
        add('markup', str(p).replace('.', 'p'), {'reserve_demand_factor': 3.5, 'markup_factor': p})
    # The four corners isolate the interaction; zero-GO rows repeat the
    # availability-zero structural case and add no mechanism information.
    for b in [.02, 1]:
        for a in [.02, 1]:
            add('joint', f'b{str(b).replace(".", "p")}_a{str(a).replace(".", "p")}',
                {**anchor, 'bandwidth_factor': b, 'destination_reserve_factor': a})
    if group != 'all':
        out = [case for case in out if case['group'] == group]
    # A multiplicative factor of one leaves the physical/offer input unchanged.
    # Keep the first matching point, preferring the already-audited diagnostics.
    unique = {}
    for case in out:
        signature = tuple(sorted((key,float(value)) for key,value in case['changes'].items()
                                 if float(value) != 1.0))
        unique.setdefault(signature,case)
    return list(unique.values())


def existing_state(case):
    tag = case['run_id']
    path = RESULTS / f'{tag}_status.json'
    if not path.exists():
        return 'pending'
    try:
        state = json.loads(path.read_text(encoding='utf-8'))
        if state.get('scenario') != case['scenario'] or state.get('sensitivity_changes') != case['changes']:
            return 'conflict'
        if state.get('offer_sha256') != sha256(RESULTS / 'DCO_offer_candidates.csv'):
            return 'conflict'
        if state.get('solver_status') == 3 and state.get('sol_count') == 0:
            return 'infeasible'
        audit = json.loads((RESULTS / f'{tag}_independent_audit.json').read_text(encoding='utf-8'))
        if (state.get('solver_status') == 2 and state.get('SCED_status') == 2
                and state.get('exports_complete') and audit.get('status') == 'PASS'
                and (RESULTS / f'{tag}_member_economics.csv').exists()):
            return 'complete'
    except (OSError, ValueError, KeyError):
        pass
    return 'retry'


def run_one(case, python, threads):
    tag = case['run_id']
    LOGS.mkdir(parents=True, exist_ok=True)
    log_path = LOGS / f'{tag}_terminal.log'
    commands = [
        [python, '-u', '-m', 'code_ch6.run_consortium', '--scenario', case['scenario'],
         '--run-id', tag, '--changes-json', json.dumps(case['changes'], separators=(',', ':')),
         '--threads', str(threads)],
        [python, '-u', '-m', 'code_ch6.evaluate_consortium', '--scenario', case['scenario'], '--run-id', tag],
        [python, '-u', '-m', 'code_ch6.audit_scenario', '--run-id', tag],
    ]
    with log_path.open('w', encoding='utf-8') as log:
        for step, command in enumerate(commands, 1):
            log.write(f'[{tag}] stage {step}/3: {" ".join(command[:4])}\n')
            log.flush()
            result = subprocess.run(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
                                    check=False)
            if result.returncode:
                return {'run_id': tag, 'state': f'error_stage_{step}', 'exit_code': result.returncode}
            if step == 1:
                # A completed solve has no audit yet; inspect raw solver status.
                raw = json.loads((RESULTS / f'{tag}_status.json').read_text(encoding='utf-8'))
                if raw.get('solver_status') == 3 and raw.get('sol_count') == 0:
                    return {'run_id': tag, 'state': 'infeasible'}
                if raw.get('solver_status') != 2 or not raw.get('exports_complete'):
                    return {'run_id': tag, 'state': 'incomplete_solve'}
    return {'run_id': tag, 'state': existing_state(case)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--group',choices=['all','bandwidth','availability','demand','markup','joint'],default='all')
    parser.add_argument('--jobs',type=int,default=2)
    parser.add_argument('--threads-per-job',type=int,default=4)
    parser.add_argument('--python',default=sys.executable,help='Python with Gurobi and chapter 6 dependencies')
    parser.add_argument('--dry-run',action='store_true',help='Only list cases and current status; never solve')
    parser.add_argument('--retry-incomplete',action='store_true',help='Rerun an incomplete prior case')
    args = parser.parse_args()
    if args.jobs < 1 or args.threads_per_job < 1:
        parser.error('jobs and threads-per-job must be positive')
    if not Path(args.python).exists():
        parser.error(f'Python does not exist: {args.python}')
    selected = cases(args.group)
    states = {c['run_id']: existing_state(c) for c in selected}
    print(f'[批量预检] 总计 {len(selected)} 工况；并行 {args.jobs} 个，每工况 {args.threads_per_job} 线程',flush=True)
    for i,c in enumerate(selected,1):
        print(f'[{i}/{len(selected)}] {c["run_id"]} {c["changes"]}：{states[c["run_id"]]}',flush=True)
    conflicts = [k for k,v in states.items() if v == 'conflict']
    if conflicts:
        parser.error(f'Existing run-id has different inputs or offer file: {conflicts}')
    if args.dry_run:
        return
    blocked = [k for k,v in states.items() if v == 'retry']
    if blocked and not args.retry_incomplete:
        parser.error(f'Incomplete outputs need inspection before --retry-incomplete: {blocked}')
    todo = [c for c in selected if states[c['run_id']] == 'pending' or
            (args.retry_incomplete and states[c['run_id']] == 'retry')]
    total = len(selected)
    finished = total - len(todo)
    print(f'[批量进度] {finished}/{total} 已复用已核验/不可行状态；待运行 {len(todo)}',flush=True)
    started = time.monotonic()
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        future_map = {}
        for case in list(todo)[:args.jobs]:
            future_map[pool.submit(run_one,case,args.python,args.threads_per_job)] = case
        waiting = iter(todo[args.jobs:])
        pending = set(future_map)
        stop_scheduling = False
        while pending:
            done, pending = concurrent.futures.wait(pending,timeout=15,
                return_when=concurrent.futures.FIRST_COMPLETED)
            for future in done:
                case = future_map[future]
                try: result = future.result()
                except Exception as exc: result = {'run_id':case['run_id'],'state':'runner_error','error':str(exc)}
                results.append(result)
                finished += 1
                print(f'[批量进度] {finished}/{total} 完成 {case["run_id"]}：{result["state"]}；'
                      f'终端日志 outputs/logs/ch6/{case["run_id"]}_terminal.log',flush=True)
                if result['state'] not in ('complete','infeasible'):
                    stop_scheduling = True
                    print('[批量暂停] 出现未核验/失败工况，停止派发新工况；等待当前工况结束。',flush=True)
                next_case = None if stop_scheduling else next(waiting,None)
                if next_case is not None:
                    next_future = pool.submit(run_one,next_case,args.python,args.threads_per_job)
                    future_map[next_future] = next_case
                    pending.add(next_future)
            if pending:
                names = ', '.join(future_map[f]['run_id'] for f in pending)
                print(f'[批量进度] {finished}/{total}，已用 {time.monotonic()-started:.0f}s；'
                      f'当前工况 {names}；每项当前阶段见对应 _terminal.log',flush=True)
    report = {'group':args.group,'total':total,'finished':finished,
              'not_started':total-finished,'reused':total-len(todo),'results':results,
              'elapsed_s':time.monotonic()-started}
    write_json(RESULTS/f'server_batch_{args.group}_report.json',report)
    bad = [r for r in results if r['state'] not in ('complete','infeasible')]
    print(f'[批量结束] {finished}/{total}，新增通过 {sum(r["state"]=="complete" for r in results)}，'
          f'不可行 {sum(r["state"]=="infeasible" for r in results)}，需排查 {len(bad)}',flush=True)
    if bad or finished < total:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
