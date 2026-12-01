from models.advisor import AdvisorRequest
from services.book_verifier import normalize

class StrategicAdvisor:
    def __init__(self, predictive=None, ai=None, verifier=None, simulation=None):
        if predictive is None:
            from services.predictive_service import PredictiveService
            predictive=PredictiveService()
        self.predictive=predictive
        self.ai=ai
        self.verifier=verifier
        self.simulation=simulation

    def recommend(self, req: AdvisorRequest):
        analysis=self.predictive.analyze(req.data_source,req.horizon_weeks,10,180)
        if analysis['data_source']!=req.data_source:
            raise ValueError('Unexpected analysis source')
        output={'data_source':req.data_source,'horizon_weeks':req.horizon_weeks,
                'capture':analysis['capture'],'forecast_model':analysis['model_version'],
                'events':[],'books':[],'warnings':[],
                'limitations':['Future topic priority is heuristic; simulations use CURRENT eligible member weights, not future members.',
                'Book catalog match verifies existence, not availability, quality or licensing.',
                'AI rationale is qualitative; numerical explanations are generated from engine results.',
                'Synthetic history is illustrative; forecasts and response model are not calibrated on real outcomes.',
                'Forecast and simulation are separate reads and may reflect different cohort states.']}
        kinds=['event','book'] if req.kind=='both' else [req.kind]
        eligible={k:[r for r in analysis[k+'_topic_priorities'] if r['forecast_interest'] is not None] for k in kinds}
        if not any(eligible.values()):
            output['status']='insufficient_history'
            return output
        from models.scenario import SimulationScenario
        from engines.decision_optimizer import rank_scenarios
        if self.simulation is None:
            from services.simulation_service import SimulationService
            self.simulation=SimulationService()
        community=self.simulation.sync.synchronize(req.data_source)
        if community.snapshot.data_source!=req.data_source or len(community.snapshot.members)<10:
            output['status']='insufficient_population'
            return output
        for kind in kinds:
            rows=eligible[kind]
            allowed={r['topic_id']:r for r in rows}
            if not rows:
                output['warnings'].append(kind+': insufficient forecast evidence')
                continue
            # Send only allowlisted aggregate fields, no IDs of people, profile text or raw interactions.
            fields=('topic_id','topic_name','priority_score','current_interest','forecast_interest','growth','goal_skill_gap','available_services','direction','interested_members')
            evidence={'source':req.data_source,'horizon_weeks':req.horizon_weeks,'topics':[{f:r[f] for f in fields} for r in rows]}
            origin='openai'
            try:
                if self.ai is None:
                    from services.openai_advisor import OpenAIAdvisor
                    self.ai=OpenAIAdvisor()
                candidates=self.ai.generate(kind,evidence,req.candidates_per_kind)
            except Exception:
                origin='predictive_fallback'
                output['warnings'].append(kind+': AI generation unavailable')
                # deterministic event-topic fallback, no fabricated books
                from models.advisor import Candidate
                candidates=[Candidate(title=r['topic_name'],author='',description='Topic selected from forecast priority.',topic_ids=[r['topic_id']],rationale='Ranked by the predictive engine.') for r in rows[:req.candidates_per_kind]] if kind=='event' else []
            seen=set(); items=[]; reports=[]
            for c in candidates[:req.candidates_per_kind]:
                ids=list(dict.fromkeys(c.topic_ids))
                if not (1<=len(ids)<=3 and all(i in allowed for i in ids) and 1<=len(c.title.strip())<=200 and len(c.description)<=2000 and len(c.rationale)<=2000):
                    output['warnings'].append(kind+': invalid candidate rejected')
                    continue
                key=normalize(c.title)
                if not key or key in seen:
                    continue
                book=None
                if kind=='book':
                    if self.verifier is None:
                        from services.book_verifier import BookVerifier
                        self.verifier=BookVerifier()
                    try:
                        book=self.verifier.verify(c.title,c.author)
                    except Exception:
                        output['warnings'].append('Book catalog unavailable for a candidate')
                        continue
                    if not book:
                        output['warnings'].append('Unverified book omitted: '+c.title)
                        continue
                    if book['catalog_id'] in seen or len(book['title'])>200:
                        continue
                    seen.add(book['catalog_id'])
                seen.add(key)
                scenario=SimulationScenario(title=book['title'] if book else c.title.strip(),scenario_type=kind,
                    topics={i:1.0 if j==0 else .8 for j,i in enumerate(ids)},
                    format=req.format if kind=='event' else 'any', preferred_time=req.preferred_time if kind=='event' else 'any',
                    capacity=min(req.capacity,req.max_capacity) if kind=='event' else None,data_source=req.data_source)
                report=self.simulation._run(community,scenario,req.runs,req.seed)
                reports.append(report)
                items.append({'generation_source':origin,'title':scenario.title,'description':c.description,'qualitative_rationale':c.rationale,
                    'book':book,'topic_evidence':[allowed[i] for i in ids],
                    'future_topic_priority':sum(allowed[i]['priority_score'] for i in ids)/len(ids),
                    'scenario':scenario.model_dump(mode='json'), 'simulation':report})
            if not reports:
                continue
            decision=rank_scenarios(reports,req.risk_tolerance,req.max_capacity)
            for rank,choice in enumerate(decision['choices'],1):
                item=items[choice['index']]
                item.update(simulation_rank=rank,decision=choice,simulation_basis='current_snapshot',
                    explanation={'expected_current_responses':choice['expected_responses'],
                        'feasible':choice['feasible'],'forecast_topic_priority':item['future_topic_priority'],
                        'primary_topic':item['topic_evidence'][0]['topic_name'],
                        'ranking_basis':'feasibility, then forecast topic priority, then expected current responses; simulation_rank separately ranks current responses'})
                if 'capacity_plan' in choice:
                    item['scenario']['capacity']=choice['capacity_plan']['capacity']
                output['events' if kind=='event' else 'books'].append(item)
        for key in ('events','books'):
            output[key].sort(key=lambda item:(not item['decision']['feasible'],-item['future_topic_priority'],-item['decision']['expected_responses'],item['title']))
            for rank,item in enumerate(output[key],1):
                item['rank']=rank
        output['status']='ok' if all(output['events' if k=='event' else 'books'] for k in kinds) else 'partial' if output['events'] or output['books'] else 'no_verified_candidates'
        return output
