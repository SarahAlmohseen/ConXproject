from datetime import datetime, timezone
from uuid import uuid4

from models.member_twin import (
    MemberTwin,
    CommunitySnapshot,
    FollowEdge
)

from engines.community_graph import CommunityGraph


TOPIC = uuid4()


def make_twin():

    return MemberTwin(

        twin_id=uuid4(),

        experience_years=3,

        data_source="synthetic",

        engagement_score=0.5,

        total_interactions=10,

        interests={TOPIC: 0.8},

        skills={TOPIC: 0.9},

        goals={}
    )


def make_snapshot(members, follows=None):

    return CommunitySnapshot(

        data_source="synthetic",

        snapshot_at=datetime.now(timezone.utc),

        population_size=len(members),

        members=members,

        follows=follows or [],

        topics={TOPIC: "Artificial Intelligence"}
    )


def test_member_nodes():

    members = [make_twin(), make_twin()]

    graph = CommunityGraph(
        make_snapshot(members)
    )

    assert graph.statistics()[
        "population_size"
    ] == 2


def test_topic_nodes():

    members = [make_twin(), make_twin()]

    graph = CommunityGraph(
        make_snapshot(members)
    )

    assert graph.statistics()["topic_nodes"] == 1


def test_multiple_knowledge_relationships():

    member = make_twin()

    graph = CommunityGraph(
        make_snapshot([member])
    )

    relations = graph.graph.get_edge_data(

        f"member:{member.twin_id}",

        f"topic:{TOPIC}"
    )

    assert "interest" in relations

    assert "skill" in relations


def test_follow_relationship():

    a = make_twin()
    b = make_twin()

    follows = [
        FollowEdge(
            source=a.twin_id,
            target=b.twin_id
        )
    ]

    graph = CommunityGraph(
        make_snapshot([a, b], follows)
    )

    assert graph.statistics()["follow_edges"] == 1

    assert graph.member_network().has_edge(
        f"member:{a.twin_id}",
        f"member:{b.twin_id}"
    )


def test_empty_community():

    graph = CommunityGraph(
        make_snapshot([])
    )

    assert graph.statistics()["population_size"] == 0

    assert graph.statistics()["total_nodes"] == 0