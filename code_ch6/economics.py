"""Settlement and empirical risk evaluation, independent of LP auxiliaries."""
import math


def empirical_cvar(losses, confidence=.9):
    values=list(map(float,losses))
    if not values or not 0<confidence<1 or any(not math.isfinite(v) or v<-1e-6 for v in values):
        raise ValueError('Finite nonnegative empirical losses and confidence required')
    values=[max(0.,v) for v in values]
    return min(eta+sum(max(v-eta,0.) for v in values)/((1-confidence)*len(values))
               for eta in {0.,*values})


def allocate_revenue(revenue, dco_bid_cost, go_bid_cost):
    """Manuscript (55)-(57), applied per period including delayed GO periods.

    No inter-period transfer is invented. A GO can incur a later cost in a
    period without consortium revenue; the rule does NOT guarantee profit.
    """
    if min(dco_bid_cost,go_bid_cost)<-1e-8:raise ValueError('Bid contributions must be nonnegative')
    total=dco_bid_cost+go_bid_cost
    weight=dco_bid_cost/total if total>1e-10 else .5
    dco=weight*revenue
    return dco,revenue-dco


def evaluate_members(rows, migration_cost, incremental_risk_cost, dr_opportunity):
    """rows: (settlement_revenue, DCO_bid_cost, GO_bid_cost) by actual period.

    GO bid is an explicit proxy for its resource cost until a separate cost
    measurement is provided. Markup is excluded from both cost shares.
    """
    dr_income=go_income=total_revenue=go_cost=0.
    for revenue,dco,go in rows:
        x,y=allocate_revenue(revenue,dco,go)
        dr_income+=x;go_income+=y;total_revenue+=revenue;go_cost+=go
    dco_net=dr_income-migration_cost-incremental_risk_cost
    return dict(consortium_revenue=total_revenue,DCO_income=dr_income,GO_income=go_income,
                DCO_net_before_opportunity=dco_net,DCO_increment_over_DR=dco_net-dr_opportunity,
                GO_profit_using_bid_cost_proxy=go_income-go_cost,
                combined_profit_before_DR=total_revenue-migration_cost-incremental_risk_cost-go_cost)
