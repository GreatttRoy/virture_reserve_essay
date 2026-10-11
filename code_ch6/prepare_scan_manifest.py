"""Declare the full requested scan before estimating local/server work."""
import itertools
from .common import RESULTS,write_csv,write_json


def main():
    axes={
        'bandwidth_factor':[0,.5,1,2,4],
        'destination_reserve_factor':[0,.5,1,1.5,2],
        'reserve_demand_factor':[.5,.75,1,1.25,1.5],
        'task_load_factor':[.5,1,1.5,2,3,4],
        'migration_cost_factor':[0,.5,1,2,4],
        'migration_energy_factor':[.5,1,2],
        'deadline_period':[63,71,79,87,95],
        'risk_limit_fraction':[0,.0025,.005,.01,.02],
        'markup_factor':[0,.5,1,2,4]}
    records=[]
    regenerate={'task_load_factor','migration_cost_factor','migration_energy_factor','deadline_period','risk_limit_fraction'}
    for axis,values in axes.items():
        for value in values:
            records.append(dict(run_id=f'{axis}_{value}',group='one_factor',parameter=axis,value=str(value),
                requires_feasible_plan_revaluation=int(axis in regenerate),status='PLANNED_NOT_EXECUTED'))
    for count in range(4):
        for members in itertools.combinations(['CRVRC-1','CRVRC-2','CRVRC-3'],count):
            records.append(dict(run_id='members_'+('_'.join(members) or 'none'),group='membership',
                parameter='active_consortia',value=';'.join(members),requires_feasible_plan_revaluation=0,status='PLANNED_NOT_EXECUTED'))
    for b,a in itertools.product([.5,1,2],repeat=2):
        records.append(dict(run_id=f'joint_bw{b}_avail{a}',group='joint_scan',parameter='bandwidth;availability',value=f'{b};{a}',requires_feasible_plan_revaluation=0,status='PLANNED_NOT_EXECUTED'))
    for unit in ['A1','A2','A5']:
        records.append(dict(run_id=f'outage_{unit}',group='discrete_outage',parameter='outage_unit',value=unit,requires_feasible_plan_revaluation=0,status='PLANNED_NOT_EXECUTED'))
    write_csv(RESULTS/'sensitivity_run_manifest.csv',records)
    write_json(RESULTS/'sensitivity_manifest_notes.json',dict(planned_runs_before_deduplication=len(records),
        main_scenarios_separate=4,
        warnings=['CVaR sensitivity uses absolute task-loss limits equal to 0, 0.25%, 0.5%, 1% and 2% of the fixed nominal task batch; never multiply the zero base limit.',
                  'Deadline cases retain 96 electricity periods, retime the same task batch, and regenerate the DR outside option.',
                  'Inactive consortium centers participate in DR, generators remain available for conventional reserve.',
                  'Outage is a physical outage, unlike a change to reserve-only availability.',
                  'This design manifest is not execution evidence; the separate run_scan_batch.py supports five numeric axes, with migration-energy offer regeneration required, and a bandwidth-availability joint grid.',
                  'Every feasible-plan revaluation includes a sequence of subproblems, not just one SCUC.'],
        budget_seconds=7200))
    print(f'已登记 {len(records)} 个敏感性候选运行，另有 4 个主场景；尚未执行',flush=True)


if __name__=='__main__':main()
