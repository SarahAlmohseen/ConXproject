import numpy as np
from scipy.special import expit
from engines.response_model import ResponseModel, COEFFICIENTS


def sensitivity(members, scenario, delta=0.1):
    if not members:
        raise ValueError('Empty population')
    model = ResponseModel()
    co = COEFFICIENTS[scenario.scenario_type]
    features = [model.features(m,scenario) for m in members]
    baseline = np.array([co['intercept']+sum(co[k]*v for k,v in f.items()) for f in features])
    base = float(expit(baseline).sum())
    rows=[]
    for k in features[0]:
        x=np.array([f[k] for f in features])
        low=float(expit(baseline+co[k]*(np.clip(x-delta,0,1)-x)).sum())
        high=float(expit(baseline+co[k]*(np.clip(x+delta,0,1)-x)).sum())
        rows.append({'feature':k,'low_expected_demand':low,'high_expected_demand':high,
                     'change_low':low-base,'change_high':high-base,'span':high-low})
    return {'method':'one_at_a_time_feature_perturbation','delta':delta,
            'baseline_expected_demand':base,'factors':sorted(rows,key=lambda r:r['span'],reverse=True)}

