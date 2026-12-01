from engines.monte_carlo import simulate
from engines.response_model import ResponseModel


def simulate_event(members, scenario, runs, seed):
    if scenario.scenario_type != 'event':
        raise ValueError('Expected event scenario')
    p = [ResponseModel().predict(m,scenario) for m in members]
    return {'response_metric':'registrations', **simulate(p,runs,seed,scenario.capacity)}

