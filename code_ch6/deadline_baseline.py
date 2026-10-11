"""Explicit no-migration reference retiming for a fixed initial task batch."""
import numpy as np


def retime_batch(shape_rates, capacity_rates, batch_tasks, deadline, dt_h=.25):
    """Preserve batch amount, redistribute by reference shape subject to capacity.

    The entire batch is known at release. This deterministic reference rule does
    not use future random arrivals. Infeasible work remains as deadline loss;
    it is never removed from the denominator or executed after expiration.
    """
    shape=np.asarray(shape_rates,dtype=float);capacity=np.asarray(capacity_rates,dtype=float)
    if shape.shape!=capacity.shape or shape.ndim!=1 or not 0<=deadline<len(shape):raise ValueError('Invalid profile/deadline')
    if batch_tasks<0 or (shape<0).any() or (capacity<0).any():raise ValueError('Negative task input')
    weights=shape[:deadline+1].copy();caps=capacity[:deadline+1]
    if weights.sum()==0:weights=np.ones_like(weights)
    # A positive shape floor permits spare slots to serve known initial work.
    weights=np.maximum(weights,weights.max()*1e-12)
    feasible=min(batch_tasks,float(caps.sum()*dt_h));lo=0.;hi=max(1.,float(np.max(caps/weights)))
    for _ in range(80):
        mid=(lo+hi)/2
        if np.minimum(mid*weights,caps).sum()*dt_h<feasible:lo=mid
        else:hi=mid
    rates=np.zeros_like(shape);rates[:deadline+1]=np.minimum(hi*weights,caps)
    loss=max(0.,batch_tasks-float(rates.sum()*dt_h))
    if abs(rates.sum()*dt_h+loss-batch_tasks)>1e-6:raise AssertionError('Task conservation failed')
    return rates,loss
