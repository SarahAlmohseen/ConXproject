from engines.community_graph import CommunityGraph
from services.twin_loader import TwinLoader


class SynchronizationService:

    def __init__(self, loader=None):

        self.loader = loader or TwinLoader()

    def synchronize(
        self,
        source="synthetic"
    ) -> CommunityGraph:

        # Always retrieve a fresh population.
        # Do not reuse stale member data.

        snapshot = self.loader.load_population(source)

        community = CommunityGraph(snapshot)

        return community