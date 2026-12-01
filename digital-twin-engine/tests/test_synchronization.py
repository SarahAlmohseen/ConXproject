from models.member_twin import FollowEdge

from services.synchronization_service import (
    SynchronizationService
)

from tests.test_community_graph import (
    make_twin,
    make_snapshot
)


class MockLoader:

    def __init__(self, snapshot):
        self.snapshot = snapshot

    def load_population(self, source):
        return self.snapshot


def test_new_member_is_added():

    a = make_twin()
    b = make_twin()

    loader = MockLoader(
        make_snapshot([a])
    )

    service = SynchronizationService(loader)

    before = service.synchronize()

    assert before.statistics()[
        "population_size"
    ] == 1

    loader.snapshot = make_snapshot([a, b])

    after = service.synchronize()

    assert after.statistics()[
        "population_size"
    ] == 2

    assert f"member:{b.twin_id}" in after.graph


def test_deleted_member_is_removed():

    a = make_twin()
    b = make_twin()

    loader = MockLoader(
        make_snapshot([a, b])
    )

    service = SynchronizationService(loader)

    before = service.synchronize()

    assert before.statistics()[
        "population_size"
    ] == 2

    loader.snapshot = make_snapshot([a])

    after = service.synchronize()

    assert after.statistics()[
        "population_size"
    ] == 1

    assert f"member:{b.twin_id}" not in after.graph


def test_deleted_member_edges_are_removed():

    a = make_twin()
    b = make_twin()

    follows = [
        FollowEdge(
            source=a.twin_id,
            target=b.twin_id
        )
    ]

    loader = MockLoader(
        make_snapshot([a, b], follows)
    )

    service = SynchronizationService(loader)

    assert service.synchronize().statistics()[
        "follow_edges"
    ] == 1

    loader.snapshot = make_snapshot([a])

    after = service.synchronize()

    assert after.statistics()["follow_edges"] == 0

    assert f"member:{b.twin_id}" not in after.graph


def test_interest_updates_are_synchronized():

    member = make_twin()

    topic = next(iter(member.interests))

    loader = MockLoader(
        make_snapshot([member])
    )

    service = SynchronizationService(loader)

    before = service.synchronize()

    member.interests[topic] = 0.2

    loader.snapshot = make_snapshot([member])

    after = service.synchronize()

    edge = (
        f"member:{member.twin_id}",
        f"topic:{topic}",
        "interest"
    )

    assert before.graph.edges[edge]["weight"] == 0.8

    assert after.graph.edges[edge]["weight"] == 0.2