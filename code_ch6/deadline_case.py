"""Resolve audited deadline-specific task samples without silent fallback."""
from __future__ import annotations

import pandas as pd

from .common import RESULTS, sha256


def task_samples_for_deadline(deadline):
    if isinstance(deadline, bool) or int(deadline) != deadline or not 0 <= int(deadline) < 96:
        raise ValueError('Deadline must be an integer within the 96-period horizon')
    deadline = int(deadline)
    metrics = pd.read_csv(RESULTS/'deadline_input_scan_metrics.csv')
    matches = metrics[metrics.deadline_period == deadline]
    if len(matches) != 1:
        raise ValueError(f'No unique audited deadline input for period {deadline}')
    row = matches.iloc[0]
    path = RESULTS/str(row.file)
    if not path.is_file() or sha256(path) != row.sha256:
        raise ValueError(f'Deadline input hash does not match manifest: {path}')
    if int(row.centers) != 12 or int(row.samples) != 21 or int(row.rows) != 24192:
        raise ValueError('Unexpected deadline input dimensions')
    return path
