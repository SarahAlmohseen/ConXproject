import pytest
from engines.monte_carlo import simulate

def test_deterministic():
    assert simulate([.2,.8],1000,42)==simulate([.2,.8],1000,42)

def test_certain_demand_and_capacity():
    r=simulate([1,1,1],100,42,2)
    assert r['demand']['mean']==3 and r['accepted']['mean']==2
    assert r['probability_exceeding_capacity']==1 and r['expected_unserved']==1

def test_no_demand():
    assert simulate([0,0],100)['demand']['upper_90']==0

def test_mean_close_to_analytic():
    r=simulate([.2,.5,.8]*10,10000)
    assert abs(r['demand']['mean']-15)<.15
    assert r['demand']['lower_90']<=r['demand']['median']<=r['demand']['upper_90']

@pytest.mark.parametrize('p',[[],[-.1],[1.1],[float('nan')]])
def test_invalid_probability(p):
    with pytest.raises(ValueError): simulate(p)

def test_histogram():
    r=simulate([.5]*5,500)
    assert sum(x['frequency'] for x in r['demand']['distribution'])==500