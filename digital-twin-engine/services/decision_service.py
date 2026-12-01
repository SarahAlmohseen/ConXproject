from time import perf_counter
from models.member_twin import CommunitySnapshot
from engines.community_graph import CommunityGraph
from engines.capacity_planner import capacity_plan, apply_capacity
from engines.decision_optimizer import rank_scenarios
from services.simulation_service import SimulationService


class DecisionService:
    def __init__(self, client=None):
        if client is None:
            from services.supabase_client import supabase
            client=supabase
        self.client=client

    def rpc(self, name, **params):
        return self.client.rpc(name,params).execute().data

    def run_and_save(self, admin, scenarios, runs, seed, risk_tolerance=0.05, max_capacity=None):
        source=scenarios[0].data_source
        if len({(s.data_source,s.scenario_type) for s in scenarios})!=1:
            raise ValueError('Scenarios must have the same source and type')
        raw=self.rpc('get_lifecycle_population',p_source=source)
        snapshot=CommunitySnapshot.model_validate(raw)
        if snapshot.data_source != source:
            raise ValueError('Source mismatch')
        community=CommunityGraph(snapshot)
        # Pass self as unused synchronization dependency: _run uses supplied graph.
        engine=SimulationService(sync=self)
        reports=[]
        for s in scenarios:
            start=perf_counter()
            report=engine._run(community,s,runs,seed)
            report['execution_time_ms']=max(1,round((perf_counter()-start)*1000))
            reports.append(report)
        decision=rank_scenarios(reports,risk_tolerance,max_capacity)
        saved=self.rpc('save_lifecycle_reports',p_auth=admin,p_reports=reports,p_fingerprint=raw['fingerprint'])
        return {'scenarios':saved,'decision':decision}

    def get(self,admin,scenario_id):
        return self.rpc('get_lifecycle_scenario',p_auth=admin,p_id=str(scenario_id))

    def plan(self,admin,scenario_id,capacity,risk_tolerance,apply=False):
        saved=self.get(admin,scenario_id)
        if not apply:
            return capacity_plan(saved['report'],capacity,risk_tolerance)
        if saved['status']!='simulated':
            raise ValueError('Only simulated scenarios can be revised')
        report=apply_capacity(saved['report'],capacity,risk_tolerance)
        # New immutable scenario; old scenario remains in history.
        return self.rpc('save_lifecycle_reports',p_auth=admin,p_reports=[report],p_fingerprint=saved['fingerprint'])[0]
