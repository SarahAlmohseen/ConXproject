from engines.monte_carlo import simulate
from engines.response_model import ResponseModel


def simulate_book(members, scenario, runs, seed):
    if scenario.scenario_type != 'book' or scenario.capacity is not None:
        raise ValueError('Book scenario must have no capacity')
    p = [ResponseModel().predict(m,scenario) for m in members]
    return {'response_metric':'book_saves', **simulate(p,runs,seed)}

