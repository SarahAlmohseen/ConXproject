from engines.event_simulator import simulate_event
from engines.book_simulator import simulate_book
from engines.sensitivity import sensitivity
from engines.response_model import MODEL_VERSION, COEFFICIENTS
from services.synchronization_service import SynchronizationService

class SimulationService:
    def __init__(self, sync=None):
        self.sync = sync or SynchronizationService()

    def _run(self, community, scenario, runs, seed):
        snapshot = community.snapshot
        if snapshot.data_source != scenario.data_source:
            raise ValueError('Source mismatch')
        if not snapshot.members:
            raise ValueError('No eligible members')
        if not set(scenario.topics).issubset(snapshot.topics):
            raise ValueError('Unknown scenario topic')
        members = sorted(snapshot.members, key=lambda m: str(m.twin_id))
        fn = simulate_event if scenario.scenario_type == 'event' else simulate_book
        result = fn(members,scenario,runs,seed)
        return {**result,'scenario':scenario.model_dump(mode='json'),
                'data_source':snapshot.data_source,'snapshot_at':snapshot.snapshot_at.isoformat(),
                'model_version':MODEL_VERSION,'coefficients':COEFFICIENTS[scenario.scenario_type],
                'assumptions':['Uncalibrated heuristic probabilities','Independent member responses','No social influence modeled','All eligible members assumed exposed','90% interval conditional on model and snapshot'],
                'sensitivity':sensitivity(members,scenario), 'graph_statistics':community.statistics()}

    def run(self, request):
        community = self.sync.synchronize(request.scenario.data_source)
        return self._run(community,request.scenario,request.runs,request.seed)

    def compare(self, request):
        community = self.sync.synchronize(request.scenarios[0].data_source)
        results=[self._run(community,s,request.runs,request.seed) for s in request.scenarios]
        ranking=sorted(range(len(results)),key=lambda i:results[i]['accepted']['mean'],reverse=True)
        return {'comparison_metric':results[0]['response_metric'], 'ranking_by_expected_responses':ranking,
                'snapshot_at':community.snapshot.snapshot_at.isoformat(), 'results':results}
