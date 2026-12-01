from typing import Literal

from models.member_twin import CommunitySnapshot


class TwinLoader:

    def __init__(self, client=None):

        if client is None:
            from services.supabase_client import supabase
            client = supabase

        self.client = client

    def load_population(
        self,
        source: Literal[
            "synthetic", "observed"
        ] = "synthetic"
    ) -> CommunitySnapshot:

        if source not in ("synthetic", "observed"):
            raise ValueError("Invalid data source")

        response = self.client.rpc(
            "get_simulation_population",
            {"p_source": source}
        ).execute()

        if response.data is None:
            raise RuntimeError(
                "No simulation population returned"
            )

        snapshot = CommunitySnapshot.model_validate(
            response.data
        )

        if snapshot.data_source != source:
            raise ValueError("Unexpected data source")

        return snapshot