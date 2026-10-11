"""Reusable formulation of manuscript (30a)-(30b), in normalized task units."""
import gurobipy as gp


def add_attribution(model, batches, delivery_periods, samples, migration,
                    baseline_amount, called_amount, arrival_period=None,
                    eligibility=None, batch_upper=None, prefix='attribution'):
    """All task expressions are amounts / task_scale, NOT rates.

    batches: (source, destination, departure[, arrival_candidate]) keys.
    migration[b]: shared first-stage migrated amount / task_scale.
    baseline_amount[u,t,e], called_amount[u,t,e]: service amount / task_scale.
    Fixed arrivals use arrival_period[b]; endogenous arrivals use binary
    eligibility[b,t] supplied by the transmission model and tight batch_upper[b].
    Eligibility must mean 'arrived by t', not merely 'path selected'.
    The source reduction includes only delivery periods. Outside-window temporal
    rescheduling is permitted by the queue model and creates no reserve credit.
    """
    if (arrival_period is None) == (eligibility is None):
        raise ValueError('Supply exactly one arrival representation')
    if eligibility is not None and batch_upper is None:
        raise ValueError('Endogenous arrival gating needs normalized batch upper bounds')
    batches, samples = list(batches), list(samples)
    allocations, constraints = {}, {}
    by_source_period = {}
    for b in batches:
        u, v, h = b[:3]
        label='_'.join(map(str,b))
        eligible_periods = [t for t in delivery_periods[u]
                            if arrival_period is None or t >= arrival_period[b]]
        for e in samples:
            terms = []
            for t in eligible_periods:
                key = (*b, t, e)
                x = model.addVar(lb=0, name=f'{prefix}_x_{label}_{t}_{e}')
                allocations[key] = x
                terms.append(x)
                by_source_period.setdefault((u,t,e), []).append(x)
                if eligibility is not None:
                    constraints[('arrival', *key)] = model.addConstr(
                        x <= batch_upper[b] * eligibility[b,t],
                        name=f'{prefix}_arrival_{label}_{t}_{e}')
            constraints[('once', *b, e)] = model.addConstr(
                gp.quicksum(terms) <= migration[b],
                name=f'{prefix}_once_{label}_{e}')
    for u, periods in delivery_periods.items():
        for t in periods:
            for e in samples:
                key = (u,t,e)
                constraints[('support', *key)] = model.addConstr(
                    baseline_amount[key] - called_amount[key]
                    <= gp.quicksum(by_source_period.get(key, [])),
                    name=f'{prefix}_support_{u}_{t}_{e}')
    return allocations, constraints
