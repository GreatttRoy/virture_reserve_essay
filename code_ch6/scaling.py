"""Explicit physical-to-normalized conversion and fixed-integer LP pricing."""
from dataclasses import dataclass
import math
import gurobipy as gp
from gurobipy import GRB


@dataclass(frozen=True)
class Scales:
    power_MW: float = 100.
    tasks: float = 100000.
    money_CNY: float = 10000.
    dt_h: float = .25

    def __post_init__(self):
        if any(not math.isfinite(v) or v <= 0 for v in
               (self.power_MW, self.tasks, self.money_CNY, self.dt_h)):
            raise ValueError('All scales and time interval must be positive and finite')

    def service(self, rate_tasks_h):
        return rate_tasks_h * self.dt_h / self.tasks

    def power_from_service(self, amount_normalized, alpha_MWh_task):
        return amount_normalized * self.tasks * alpha_MWh_task / (self.dt_h * self.power_MW)

    def power_cost(self, power_normalized, price_CNY_MWh):
        return power_normalized * self.power_MW * price_CNY_MWh * self.dt_h / self.money_CNY

    def marginal_price(self, rhs_dual, rhs_scale_MW=None, rhs_direction=1.):
        # Rows written supply >= demand use direction +1. For -supply <= -demand,
        # RHS perturbation with respect to demand is negative, hence direction -1.
        scale = self.power_MW if rhs_scale_MW is None else rhs_scale_MW
        return rhs_dual * rhs_direction * self.money_CNY / scale / self.dt_h


def fixed_integer_dispatch(model, time_limit=900):
    """Copy every constraint, fix all integer choices, reoptimize all continuous vars.

    Deliberately refuses indicator/SOS/nonlinear models: the caller must export
    their exact fixed-choice linear equivalent first, rather than drop them.
    """
    if model.SolCount < 1:
        raise ValueError('An incumbent is required before fixing integer choices')
    model.update()
    if model.NumGenConstrs or model.NumSOS or model.NumQConstrs or model.NumQNZs:
        raise ValueError('Pricing requires the complete linear fixed-choice formulation')
    dispatch = model.copy()
    dispatch.ModelName = model.ModelName + '_SCED'
    dispatch.Params.TimeLimit = time_limit
    dispatch.Params.MIPGap = 0
    original = model.getVars()
    for source, target in zip(original, dispatch.getVars()):
        if source.VType in (GRB.BINARY, GRB.INTEGER):
            value = round(source.X)
            target.LB = value
            target.UB = value
            target.VType = GRB.CONTINUOUS
        elif source.VType != GRB.CONTINUOUS:
            raise ValueError('Semi-continuous/integer domains need explicit binary encoding')
    dispatch.update()
    dispatch.optimize()
    if dispatch.Status != GRB.OPTIMAL:
        raise RuntimeError(f'SCED must solve to LP optimality before dual pricing: {dispatch.Status}')
    return dispatch
