"""CSV-only wind-box audit of joint-market base and contingency states."""
import argparse
import hashlib
import json

import numpy as np
import pandas as pd

from .common import RESULTS, Progress, sha256, write_json


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--run-id',default='diag_demand3p5_fixed')
    args=parser.parse_args()
    tag=args.run_id
    progress=Progress(6,f'{tag}双状态风电盒复核')
    status_path=RESULTS/f'{tag}_status.json'
    prior_audit_path=RESULTS/f'{tag}_independent_audit.json'
    status=json.loads(status_path.read_text(encoding='utf-8'))
    prior=json.loads(prior_audit_path.read_text(encoding='utf-8'))
    if (status.get('scenario') not in ('S2','S3') or status.get('SCED_status')!=2
            or not status.get('exports_complete') or prior.get('status')!='PASS'):
        raise AssertionError('Audited complete S2/S3 fixed-integer SCED required')
    paths={stem:RESULTS/f'{tag}_{stem}.csv' for stem in
           ('dispatch','recourse','task_trajectory')}
    line_endings={}
    for stem,path in paths.items():
        raw=path.read_bytes()
        if hashlib.sha256(raw).hexdigest()==status['export_sha256'][stem]:
            line_endings[stem]='original_bytes'
        elif (b'\r\n' not in raw and
              hashlib.sha256(raw.replace(b'\n',b'\r\n')).hexdigest()
              ==status['export_sha256'][stem]):
            line_endings[stem]='LF_normalized_after_solve_original_CRLF_hash_verified'
        else:
            raise AssertionError(f'Export differs from solved joint-market status beyond line endings: {stem}')
    task_samples_path=RESULTS/status.get('task_samples_file','task_samples.csv')
    if status.get('task_samples_sha256') and sha256(task_samples_path)!=status['task_samples_sha256']:
        raise AssertionError('Task samples changed after joint-market solve')
    generator_path=RESULTS/'calibrated_generator_candidates.json'
    if (status.get('calibrated_generators_sha256')
            and sha256(generator_path)!=status['calibrated_generators_sha256']):
        raise AssertionError('Generator candidates changed after joint-market solve')
    progress.step('SCED、既有审计及三份导出CSV哈希一致')

    buses=pd.read_csv(RESULTS/'network_buses.csv')
    branches=pd.read_csv(RESULTS/'network_branches.csv')
    ptdf=pd.read_csv(RESULTS/'network_ptdf.csv')
    wind=pd.read_csv(RESULTS/'wind_box.csv')
    centers=pd.read_csv(RESULTS/'centers.csv')
    dispatch=pd.read_csv(paths['dispatch'])
    recourse=pd.read_csv(paths['recourse'])
    task=pd.read_csv(paths['task_trajectory'])
    generators={g['name']:g for g in json.loads(
        generator_path.read_text(encoding='utf-8'))}
    outage=status.get('sensitivity_changes',{}).get('generator_outage')
    if outage:
        if outage not in generators:
            raise AssertionError('Outage generator absent from calibrated candidates')
        del generators[outage]
    names=set(generators);samples=sorted(recourse['sample'].unique().tolist())
    states=sorted(recourse['state'].astype(str).unique().tolist())
    if states!=['0','c'] or len(recourse)!=len(names)*96*len(samples)*2:
        raise AssertionError('Expected both base/contingency recourse states for every sample')
    if (recourse.duplicated(['generator','t','sample','state']).any()
            or set(recourse.generator)!=names or recourse.t.nunique()!=96
            or len(dispatch)!=len(names)*96 or dispatch.duplicated(['generator','t']).any()):
        raise AssertionError('Generator/time/sample recourse or dispatch coverage mismatch')
    if task.duplicated(['center','t','sample']).any() or len(task)!=len(centers)*96*len(samples):
        raise AssertionError('Task power coverage mismatch')
    bus_ids=sorted(int(n) for n in buses.bus)
    bus_region=dict(zip(buses.bus,buses.region))
    wind_rows={(int(r.bus),int(r.t)):r for r in wind.itertuples(index=False)}
    wind_buses=sorted(int(n) for n in wind.bus.unique())
    ptdf_map={(int(r.line),int(r.bus)):float(r.ptdf) for r in ptdf.itertuples(index=False)}
    limits={int(r.line):(30. if r.is_region3_cut else 150.)
            for r in branches.itertuples(index=False)}
    other={int(r.bus):float(r.original_other_load_MW) for r in buses.itertuples(index=False)}
    gen={(r.generator,int(r.t)):(float(r.power),float(r.up),float(r.down),float(r.paired))
         for r in dispatch.itertuples(index=False)}
    delta={(r.generator,int(r.t),int(r.sample),str(r.state)):float(r.delta_MW)
           for r in recourse.itertuples(index=False)}
    task=task.merge(centers[['center','bus']],on='center',validate='many_to_one')
    base_load=task.groupby(['bus','t','sample']).baseline_power_MW.sum().to_dict()
    event_load=task.groupby(['bus','t','sample']).power_MW.sum().to_dict()
    mu={};on={};mu_repeat=0.;on_repeat=0.;base_repeat=0.
    for (name,t),frame in recourse.groupby(['generator','t']):
        vals=frame.wind_participation.to_numpy()
        ons=frame.on.to_numpy();powers=frame.base_power_MW.to_numpy()
        mu[name,int(t)]=float(vals[0]);on[name,int(t)]=int(round(ons[0]))
        mu_repeat=max(mu_repeat,float(np.max(np.abs(vals-vals[0]))))
        on_repeat=max(on_repeat,float(np.max(np.abs(ons-ons[0]))),abs(ons[0]-on[name,int(t)]))
        base_repeat=max(base_repeat,float(np.max(np.abs(powers-gen[name,int(t)][0]))))
    progress.step(f'{len(samples)}样本×96时段×2状态的再调度与负荷覆盖完整')

    mu_sum_error=0.;mu_bound_violation=0.;regional_box={};support={}
    for t in range(96):
        for region in sorted(set(bus_region.values())):
            local=[name for name,g in generators.items() if g['region']==region]
            mu_sum_error=max(mu_sum_error,abs(sum(mu[name,t] for name in local)-1.))
            for name in local:
                mu_bound_violation=max(mu_bound_violation,-mu[name,t],mu[name,t]-on[name,t])
            wind_local=[n for n in wind_buses if bus_region[n]==region]
            regional_box[region,t]=(
                sum(float(wind_rows[n,t].error_lower_MW) for n in wind_local),
                sum(float(wind_rows[n,t].error_upper_MW) for n in wind_local))
        for line in limits:
            upper=0.;lower=0.
            for n in wind_buses:
                local=[name for name,g in generators.items() if g['region']==bus_region[n]]
                coefficient=(ptdf_map[line,n]
                             -sum(ptdf_map[line,generators[name]['bus']]*mu[name,t] for name in local))
                box=wind_rows[n,t]
                low=float(box.error_lower_MW);high=float(box.error_upper_MW)
                upper+=max(coefficient*low,coefficient*high)
                lower+=max(-coefficient*low,-coefficient*high)
            support[line,t]=(upper,lower)
    progress.step('重建三区域风电误差及所有线路的精确盒式支撑值')

    observed={state:dict(balance_error_MW=0.,line_violation_MW=0.,
                         reserve_response_violation_MW=0.,generator_limit_violation_MW=0.,
                         ramp_violation_MW=0.) for state in states}
    for state in states:
        loads=base_load if state=='0' else event_load
        result=observed[state]
        for sample in samples:
            for t in range(96):
                injection={}
                for n in bus_ids:
                    generation=sum(gen[name,t][0]+delta[name,t,sample,state]
                                   for name,g in generators.items() if g['bus']==n)
                    forecast=float(wind_rows[n,t].forecast_MW) if (n,t) in wind_rows else 0.
                    injection[n]=generation+forecast-other[n]-loads.get((n,t,sample),0.)
                result['balance_error_MW']=max(result['balance_error_MW'],abs(sum(injection.values())))
                for line,limit in limits.items():
                    flow=sum(ptdf_map[line,n]*injection[n] for n in bus_ids)
                    sup_hi,sup_lo=support[line,t]
                    result['line_violation_MW']=max(result['line_violation_MW'],
                        flow+sup_hi-limit,-flow+sup_lo-limit)
                for name,g in generators.items():
                    power,up,down,paired=gen[name,t]
                    d=delta[name,t,sample,state];part=mu[name,t]
                    low,high=regional_box[g['region'],t]
                    actual_hi=power+d-part*low
                    actual_lo=power+d-part*high
                    paired_allowance=paired if state=='c' else 0.
                    result['reserve_response_violation_MW']=max(
                        result['reserve_response_violation_MW'],
                        d-part*low-up-paired_allowance,-down-(d-part*high))
                    result['generator_limit_violation_MW']=max(
                        result['generator_limit_violation_MW'],
                        actual_hi-g['pmax']*on[name,t],g['pmin']*on[name,t]-actual_lo)
                    if t==0:
                        prev_hi=prev_lo=g['initial_power_MW'];prev_on=g['initial_on']
                    else:
                        prev_power=gen[name,t-1][0]
                        prev_delta=delta[name,t-1,sample,state]
                        prev_mu=mu[name,t-1]
                        prev_low,prev_high=regional_box[g['region'],t-1]
                        prev_hi=prev_power+prev_delta-prev_mu*prev_low
                        prev_lo=prev_power+prev_delta-prev_mu*prev_high
                        prev_on=on[name,t-1]
                    ramp_up=(prev_on*g['ramp_up_MW_h']*.25
                             +(on[name,t]-prev_on)*g['pmin']+(1-on[name,t])*g['pmax'])
                    ramp_down=(on[name,t]*g['ramp_down_MW_h']*.25
                               -(on[name,t]-prev_on)*g['pmin']+(1-prev_on)*g['pmax'])
                    result['ramp_violation_MW']=max(result['ramp_violation_MW'],
                        actual_hi-prev_lo-ramp_up,prev_hi-actual_lo-ramp_down)
        progress.step(f'{state}状态：逐样本功率平衡、盒式线路及机组响应/爬坡')
    shared=dict(mu_sum_error=mu_sum_error,mu_bound_violation=max(0.,mu_bound_violation),
                mu_repeat_error=mu_repeat,on_repeat_error=on_repeat,
                base_power_repeat_error_MW=base_repeat)
    if (any(value>1e-6 for value in shared.values())
            or any(value>1e-6 for result in observed.values() for value in result.values())):
        raise AssertionError(f'Joint-market robust box audit failed: {shared}, {observed}')
    write_json(RESULTS/f'{tag}_robust_box_audit.json',dict(
        status='PASS',run_id=tag,
        scope='Independent CSV evaluation of exact affine wind-box constraints in base 0 and joint-reserve c states; excludes economic settlement and task attribution, audited separately',
        periods=96,samples=len(samples),states=states,wind_buses=len(wind_buses),
        generators=len(generators),lines=len(limits),shared=shared,observed=observed,
        export_line_ending_provenance=line_endings,
        input_sha256={name:sha256(RESULTS/name) for name in
            ('network_buses.csv','network_branches.csv','network_ptdf.csv','wind_box.csv',
             'centers.csv','calibrated_generator_candidates.json')},
        task_samples_file=str(task_samples_path.relative_to(RESULTS)),
        task_samples_sha256=sha256(task_samples_path),
        generator_outage=outage,
        export_sha256={path.name:sha256(path) for path in [*paths.values(),status_path,prior_audit_path]}))
    progress.step('保存双状态鲁棒网络审计与来源哈希')


if __name__=='__main__':
    main()
