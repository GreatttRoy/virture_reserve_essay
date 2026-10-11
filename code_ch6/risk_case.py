"""Resolve one audited absolute CVaR task-loss budget and pool allocations."""
from __future__ import annotations

import math
import json
import pandas as pd

from .common import RESULTS, sha256


def risk_limits_for_fraction(fraction):
    fraction=float(fraction)
    if not math.isfinite(fraction) or fraction<0:
        raise ValueError('CVaR limit fraction must be finite and nonnegative')
    m=pd.read_csv(RESULTS/'risk_limit_cases.csv')
    rows=m[abs(m.limit_fraction_of_nominal_batch-fraction)<1e-12]
    if len(rows)!=3 or rows.consortium.nunique()!=3:
        raise ValueError(f'No unique three-pool risk budget for fraction {fraction:g}')
    global_limit=float(rows.global_CVaR_limit_tasks.iloc[0])
    if rows.global_CVaR_limit_tasks.nunique()!=1:
        raise ValueError('Inconsistent global risk limit in case manifest')
    pool={str(r.consortium):float(r.pool_CVaR_limit_tasks) for r in rows.itertuples()}
    if abs(sum(pool.values())-global_limit)>1e-6:
        raise ValueError('Pool risk allocations do not sum to global limit')
    provenance=json.loads((RESULTS/'risk_limit_cases_provenance.json').read_text(encoding='utf-8'))
    if (provenance['task_samples_sha256']!=sha256(RESULTS/'task_samples.csv')
            or provenance['centers_sha256']!=sha256(RESULTS/'centers.csv')):
        raise ValueError('Risk budget nominal workload inputs changed')
    return global_limit,pool
