import numpy as np


def summarize(samples):
    q = np.quantile(samples, [0.05, 0.5, 0.95], method='inverted_cdf')
    values, counts = np.unique(samples, return_counts=True)
    return {'mean': float(np.mean(samples)), 'lower_90': int(q[0]),
            'median': int(q[1]), 'upper_90': int(q[2]),
            'std': float(np.std(samples)),
            'distribution': [{'responses': int(v), 'frequency': int(c)} for v,c in zip(values,counts)]}


def simulate(probabilities, runs=10000, seed=42, capacity=None):
    p = np.asarray(probabilities, dtype=float)
    if p.ndim != 1 or not len(p) or not np.all(np.isfinite(p)) or np.any((p<0)|(p>1)):
        raise ValueError('Nonempty valid probability vector required')
    if not 100 <= runs <= 20000 or not 0 <= seed <= 4294967295:
        raise ValueError('Invalid runs or seed')
    if capacity is not None and capacity <= 0:
        raise ValueError('Invalid capacity')
    if len(p)*runs > 100_000_000:
        raise ValueError('Simulation workload exceeds MVP limit')
    rng = np.random.default_rng(seed)
    demand = np.empty(runs, dtype=np.int64)
    batch = max(1, min(256, 1_000_000 // len(p)))
    for i in range(0,runs,batch):
        n = min(batch,runs-i)
        demand[i:i+n] = (rng.random((n,len(p))) < p).sum(axis=1)
    accepted = demand if capacity is None else np.minimum(demand,capacity)
    return {'population_size':len(p),'runs':runs,'seed':seed,
            'expected_demand_analytic':float(p.sum()), 'demand':summarize(demand),
            'accepted':summarize(accepted), 'capacity':capacity,
            'probability_exceeding_capacity':None if capacity is None else float(np.mean(demand>capacity)),
            'expected_unserved':float(np.mean(demand-accepted)),
            'expected_response_rate':float(np.mean(accepted)/len(p))}
