import pytest
from engines.capacity_planner import capacity_plan,apply_capacity
from engines.decision_optimizer import rank_scenarios

@pytest.fixture
def report():
    return {'scenario':{'scenario_type':'event','title':'Demo','capacity':1},'capacity':1,'response_metric':'registrations','data_source':'synthetic','snapshot_at':'same','population_size':10,'runs':100,'demand':{'distribution':[{'responses':1,'frequency':80},{'responses':2,'frequency':15},{'responses':3,'frequency':5}]},'accepted':{'mean':1}}

def test_risk(report):
    p=capacity_plan(report,1)
    assert p['capacity_risk']==pytest.approx(.2)
    assert p['expected_unserved']==pytest.approx(.25)

def test_strict_threshold(report):
    assert capacity_plan(report,1,.05)['recommended_capacity']==3
    assert capacity_plan(report,1,.051)['recommended_capacity']==2

def test_occupancy(report):
    assert capacity_plan(report,2)['expected_occupancy']==pytest.approx(.6)

def test_apply_preserves_original(report):
    r=apply_capacity(report,3)
    assert r['accepted']['mean']==pytest.approx(1.25)
    assert r['expected_unserved']==0
    assert report['scenario']['capacity']==1
    assert r['scenario']['capacity']==3

def test_invalid_histogram(report):
    report['runs']=101
    with pytest.raises(ValueError): capacity_plan(report,1)

def test_book_rejected(report):
    report['scenario']['scenario_type']='book'
    with pytest.raises(ValueError): capacity_plan(report,1)

def test_optimizer_infeasible(report):
    assert rank_scenarios([report],max_capacity=1)['recommended_index'] is None

def test_optimizer_feasible(report):
    assert rank_scenarios([report])['recommended_index']==0

def test_different_snapshots(report):
    with pytest.raises(ValueError): rank_scenarios([report,{**report,'snapshot_at':'different'}])
