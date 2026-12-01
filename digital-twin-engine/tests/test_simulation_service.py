import pytest
from tests.test_community_graph import make_twin, make_snapshot, TOPIC
from tests.test_synchronization import MockLoader
from services.synchronization_service import SynchronizationService
from services.simulation_service import SimulationService
from models.scenario import SimulationScenario
from models.simulation_result import RunRequest, CompareRequest


def scenario(**kw):
    return SimulationScenario(**({'title':'Dynamic initiative','scenario_type':'event','topics':{TOPIC:1.0}}|kw))

def setup():
    a,b=make_twin(),make_twin()
    loader=MockLoader(make_snapshot([a,b]))
    return SimulationService(SynchronizationService(loader)),loader,a,b

def test_fresh_population():
    svc,loader,a,b=setup()
    req=RunRequest(scenario=scenario(),runs=100)
    assert svc.run(req)['population_size']==2
    loader.snapshot=make_snapshot([a])
    assert svc.run(req)['population_size']==1
    loader.snapshot=make_snapshot([a,b,make_twin()])
    assert svc.run(req)['population_size']==3

def test_book_and_sensitivity():
    svc,*_=setup()
    r=svc.run(RunRequest(scenario=scenario(scenario_type='book'),runs=100))
    assert r['response_metric']=='book_saves'
    assert all(f['span']==0 for f in r['sensitivity']['factors'] if f['feature'] in ('format','time'))

def test_capacity():
    svc,*_=setup()
    r=svc.run(RunRequest(scenario=scenario(capacity=1),runs=100))
    assert r['accepted']['upper_90']<=1

def test_comparison_same_snapshot():
    svc,loader,*_=setup()
    calls=[]
    original=loader.load_population
    def load(source):
        calls.append(source)
        return original(source)
    loader.load_population=load
    r=svc.compare(CompareRequest(scenarios=[scenario(),scenario(title='Alternative')],runs=100))
    assert len(calls)==1
    assert r['results'][0]['demand']==r['results'][1]['demand']
    assert r['results'][0]['snapshot_at']==r['results'][1]['snapshot_at']

def test_no_population():
    svc,loader,*_=setup()
    loader.snapshot=make_snapshot([])
    with pytest.raises(ValueError): svc.run(RunRequest(scenario=scenario(),runs=100))

def test_mixed_comparison_rejected():
    with pytest.raises(ValueError): CompareRequest(scenarios=[scenario(),scenario(scenario_type='book')])

def test_book_capacity_rejected():
    svc,*_=setup()
    with pytest.raises(ValueError): svc.run(RunRequest(scenario=scenario(scenario_type='book',capacity=2),runs=100))
