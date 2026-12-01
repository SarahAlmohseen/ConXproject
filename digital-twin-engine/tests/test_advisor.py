from types import SimpleNamespace
from unittest.mock import Mock
import httpx
import pytest
from models.advisor import AdvisorRequest, Candidate, CandidateBatch
from services.book_verifier import BookVerifier
from services.openai_advisor import OpenAIAdvisor
from services.strategic_advisor import StrategicAdvisor

TID='8b222547-3a8d-45c0-894e-9cfd28dbb00e'

def test_book_match():
    client=httpx.Client(transport=httpx.MockTransport(lambda r:httpx.Response(200,json={'docs':[{'key':'/works/OL123W','title':'Example Book','author_name':['Jane Smith']}]})))
    verifier=BookVerifier(client)
    assert verifier.verify('Example Book','Jane Smith')['catalog_id']=='/works/OL123W'
    verifier.close()

def test_wrong_author_rejected():
    client=httpx.Client(transport=httpx.MockTransport(lambda r:httpx.Response(200,json={'docs':[{'key':'/works/OL123W','title':'Example Book','author_name':['Other Writer']}]})))
    verifier=BookVerifier(client)
    assert verifier.verify('Example Book','Jane Smith') is None
    verifier.close()

def test_book_api_error():
    client=httpx.Client(transport=httpx.MockTransport(lambda r:httpx.Response(503)))
    verifier=BookVerifier(client)
    with pytest.raises(httpx.HTTPStatusError): verifier.verify('Book','Author')
    verifier.close()

def test_structured_output():
    client=Mock(); client.responses.parse.return_value=SimpleNamespace(status='completed',output_parsed=CandidateBatch(candidates=[]))
    assert OpenAIAdvisor(client).generate('event',{},3)==[]
    assert client.responses.parse.call_args.kwargs['store'] is False

def test_refusal():
    client=Mock(); client.responses.parse.return_value=SimpleNamespace(status='incomplete',output_parsed=None)
    with pytest.raises(RuntimeError): OpenAIAdvisor(client).generate('event',{},3)

def analysis(rows):
    return {'data_source':'synthetic','capture':{},'model_version':'test','event_topic_priorities':rows,'book_topic_priorities':rows}

def test_insufficient_history_no_ai():
    p=Mock(); p.analyze.return_value=analysis([]); ai=Mock()
    assert StrategicAdvisor(p,ai).recommend(AdvisorRequest())['status']=='insufficient_history'
    ai.generate.assert_not_called()

def test_source_mismatch():
    p=Mock(); p.analyze.return_value=analysis([])
    with pytest.raises(ValueError): StrategicAdvisor(p).recommend(AdvisorRequest(data_source='observed'))

def test_validation():
    with pytest.raises(ValueError): AdvisorRequest(risk_tolerance=0)

def test_orchestration():
    pytest.importorskip('models.scenario')
    pytest.importorskip('engines.decision_optimizer')
    row={'topic_id':TID,'topic_name':'CX','priority_score':.2,'current_interest':.2,'forecast_interest':.3,'growth':.1,'goal_skill_gap':.1,'available_services':0,'direction':'rising','interested_members':50}
    p=Mock(); p.analyze.return_value=analysis([row]); ai=Mock(); verifier=Mock(); sim=Mock()
    ai.generate.return_value=[Candidate(title='Book',author='Jane Smith',description='desc',topic_ids=[TID],rationale='reason'),Candidate(title='Bad',author='X',description='desc',topic_ids=['invalid'],rationale='reason')]
    verifier.verify.return_value={'title':'Book','catalog_id':'/works/OL123W'}
    sim.sync.synchronize.return_value=SimpleNamespace(snapshot=SimpleNamespace(data_source='synthetic',members=list(range(50))))
    def run(community,s,runs,seed):
        return {'scenario':s.model_dump(mode='json'),'accepted':{'mean':10},'response_metric':'book_saves','data_source':'synthetic','snapshot_at':'test'}
    sim._run.side_effect=run
    result=StrategicAdvisor(p,ai,verifier,sim).recommend(AdvisorRequest(kind='book'))
    assert result['status']=='ok' and len(result['books'])==1
    assert result['books'][0]['decision']['expected_responses']==10
    assert result['warnings']
    sim.sync.synchronize.assert_called_once_with('synthetic')
