"""Exact empirical capacity planning from the existing demand histogram."""
from collections import Counter
from math import isfinite
import numpy as np
from engines.monte_carlo import summarize


def samples_from_report(report):
    histogram = report['demand']['distribution']
    counts = Counter()
    for item in histogram:
        n, f = item['responses'], item['frequency']
        if type(n) is not int or type(f) is not int or not 0 <= n <= report['population_size'] or f <= 0:
            raise ValueError('Invalid demand histogram')
        counts[n] += f
    if sum(counts.values()) != report['runs'] or not 100 <= report['runs'] <= 20000:
        raise ValueError('Invalid histogram frequency total')
    return np.repeat(list(counts.keys()), list(counts.values()))


def capacity_plan(report, capacity, risk_tolerance=0.05):
    if report['scenario']['scenario_type'] != 'event':
        raise ValueError('Capacity planning applies to events only')
    if type(capacity) is not int or capacity < 1:
        raise ValueError('Capacity must be a positive integer')
    if not isfinite(risk_tolerance) or not 0 < risk_tolerance <= 1:
        raise ValueError('Risk tolerance must be in (0,1]')
    demand = samples_from_report(report)
    # Strictly less than tolerance, not <=. Minimum one seat.
    ordered = np.sort(demand)
    lo, hi = 1, max(1, int(ordered[-1]))
    while lo < hi:
        mid = (lo + hi) // 2
        risk = (len(ordered) - np.searchsorted(ordered, mid, side='right')) / len(ordered)
        if risk < risk_tolerance:
            hi = mid
        else:
            lo = mid + 1
    accepted = np.minimum(demand, capacity)
    return {'capacity':capacity, 'risk_tolerance':risk_tolerance,
            'recommended_capacity':lo,
            'recommended_capacity_risk':float(np.mean(demand > lo)),
            'capacity_risk':float(np.mean(demand > capacity)),
            'expected_demand':float(demand.mean()),
            'expected_registrations':float(accepted.mean()),
            'expected_occupancy':float(accepted.mean()/capacity),
            'expected_unserved':float((demand-accepted).mean()),
            'assumption':'Demand unchanged when capacity changes'}


def apply_capacity(report, capacity, risk_tolerance=0.05):
    import copy
    plan = capacity_plan(report, capacity, risk_tolerance)
    result = copy.deepcopy(report)
    demand = samples_from_report(report)
    result['capacity'] = capacity
    result['scenario']['capacity'] = capacity
    result['accepted'] = summarize(np.minimum(demand, capacity))
    result['expected_response_rate'] = result['accepted']['mean']/report['population_size']
    result['probability_exceeding_capacity'] = plan['capacity_risk']
    result['expected_unserved'] = plan['expected_unserved']
    result['capacity_plan'] = plan
    return result
