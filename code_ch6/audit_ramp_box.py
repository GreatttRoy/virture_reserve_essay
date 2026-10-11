"""Necessary regional ramp-width test for independent consecutive wind errors."""
import pandas as pd
from .common import RESULTS,write_csv,write_json,Progress


def main():
    g=pd.read_csv(RESULTS/'generator_candidates.csv')
    w=pd.read_csv(RESULTS/'wind_box.csv')
    progress=Progress(2,'风电盒与爬坡必要条件')
    # Wind is at bus 3, region 2. Any participation allocation sums to one.
    # Sum of upper/lower ramp inequalities eliminates planned dispatch changes.
    width=(w.error_upper_MW-w.error_lower_MW).to_numpy()
    regional=g[g.region==2]
    rows=[]
    for t in range(1,len(w)):
        required=width[t]+width[t-1]
        available=.25*(regional.ramp_up_MW_h.sum()+regional.ramp_down_MW_h.sum())
        rows.append(dict(t=t,region=2,combined_error_width_MW=required,
                         combined_ramp_budget_MW=available,margin_MW=available-required,
                         passes_necessary_condition=int(required<=available+1e-8)))
    write_csv(RESULTS/'wind_ramp_necessary_checks.csv',rows)
    progress.step('95 个相邻时段的区域必要条件')
    factor=max(r['combined_error_width_MW']/r['combined_ramp_budget_MW'] for r in rows)
    write_json(RESULTS/'wind_ramp_necessary_audit.json',dict(
        status='FAIL_NECESSARY_CONDITION' if factor>1 else 'PASS_NECESSARY_ONLY',
        minimum_ramp_multiplier=factor,failed_transitions=sum(not r['passes_necessary_condition'] for r in rows),
        explanation='For each generator, interval width of consecutive-output change must fit combined up/down ramp headroom. Taking mu sums by region yields this necessary bound even before dispatch changes.',
        scope='All region-2 candidate units continuously on; startup/shutdown cannot carry independent wind error through an offline unit. Not a sufficient feasibility test.',
        proposed_next='Evaluate explicitly reported fast-ramp research setting; keep wind data and uncertainty calibration unchanged.'))
    progress.step(f'所需爬坡倍数至少 {factor:.4f}，不是充分可行性保证')


if __name__=='__main__':main()
