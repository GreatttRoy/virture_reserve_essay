"""Resolve audited workload-specific task samples without silent fallback."""
from __future__ import annotations

import math
import pandas as pd

from .common import RESULTS, sha256


def task_samples_for_factor(factor):
    factor = float(factor)
    if not math.isfinite(factor) or factor <= 0:
        raise ValueError('Task-load factor must be finite and positive')
    index = RESULTS / 'task_load_input_scan_metrics.csv'
    metrics = pd.read_csv(index)
    matches = metrics[abs(metrics.factor - factor) < 1e-12]
    if len(matches) != 1:
        raise ValueError(f'No unique audited task-load input for factor {factor:g}')
    row = matches.iloc[0]
    path = RESULTS / str(row.file)
    if not path.is_file() or sha256(path) != row.sha256:
        raise ValueError(f'Task-load input hash does not match manifest: {path}')
    if int(row.centers) != 12 or int(row.samples) != 21 or int(row.rows) != 24192:
        raise ValueError('Unexpected task-load input dimensions')
    return path
