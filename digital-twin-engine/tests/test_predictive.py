from datetime import date,timedelta
import pytest
from engines.interest_forecasting import forecast
from engines.strategic_topic_ranker import rank_topics
from services.predictive_service import PredictiveService

def points(values):
    return [{'snapshot_day':(date(2026,1,1)+timedelta(weeks=i)).isoformat(),'mean_interest':v} for i,v in enumerate(values)]

def test_rising():
    r=forecast(points([.1,.2,.3,.4,.5,.6]))
    assert r['direction']=='rising' and r['method']=='anchored_linear_trend'
    assert r['forecast_interest']==pytest.approx(1)

def test_declining():
    r=forecast(points([.6,.5,.4,.3,.2,.1]))
    assert r['direction']=='declining' and r['forecast_interest']==0

def test_constant():
    r=forecast(points([.3]*6))
    assert r['method']=='persistence_baseline' and r['forecast_interest']==.3

def test_insufficient():
    assert forecast(points([.2,.3]))['forecast']==[]

def test_invalid():
    with pytest.raises(ValueError): forecast(points([1.2]))

def test_duplicate():
    p=points([.1,.2]); p[1]['snapshot_day']=p[0]['snapshot_day']
    with pytest.raises(ValueError): forecast(p)

def test_rank_separate_supply():
    base=dict(topic_name='Topic',current_interest=.4,forecast_interest=.5,goal_rate=.3,skill_rate=.1,direction='rising',method='anchored_linear_trend',interested_members=20)
    a=dict(base,topic_id='a',event_supply=0,book_supply=5); b=dict(base,topic_id='b',event_supply=5,book_supply=0)
    assert rank_topics([a,b],'event')[0]['topic_id']=='a'
    assert rank_topics([a,b],'book')[0]['topic_id']=='b'

def test_rank_small_group():
    assert rank_topics([{'interested_members':4}],'event')==[]

class FakeClient:
    def __init__(self, rows): self.rows=rows
    def rpc(self,name,params):
        from types import SimpleNamespace
        result={'snapshot_day':'2026-02-05','rows_written':1} if name=='capture_interest_snapshot' else self.rows
        return SimpleNamespace(execute=lambda:SimpleNamespace(data=result))

def rows(source='synthetic'):
    return [dict(p,source=source,topic_id='a',topic_name='AI',population_size=500,interested_members=100,goal_rate=.2,skill_rate=.1,event_supply=0,book_supply=1,origin='demo_history' if source=='synthetic' else 'captured') for p in points([.1,.2,.3,.4,.5,.6])]

def test_service():
    r=PredictiveService(FakeClient(rows())).analyze()
    assert r['event_topic_priorities'][0]['topic_id']=='a' and r['emerging_topics'][0]['topic_id']=='a'

def test_source_mismatch():
    with pytest.raises(ValueError): PredictiveService(FakeClient(rows('observed'))).analyze()

def test_stale_omitted():
    assert PredictiveService(FakeClient(rows()[:-1])).analyze()['topics']==[]
