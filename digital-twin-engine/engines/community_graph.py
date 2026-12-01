import networkx as nx

from models.member_twin import CommunitySnapshot


class CommunityGraph:

    def __init__(self, snapshot: CommunitySnapshot):

        self.snapshot = snapshot
        self.graph = nx.MultiDiGraph()
        self.build()

    def build(self):

        self.graph.clear()

        self.graph.graph["data_source"] = (
            self.snapshot.data_source
        )

        self.graph.graph["snapshot_at"] = (
            self.snapshot.snapshot_at.isoformat()
        )

        # Add member twin nodes.

        for member in self.snapshot.members:

            member_id = f"member:{member.twin_id}"

            self.graph.add_node(
                member_id,
                node_type="member",
                engagement=member.engagement_score,
                data_source=member.data_source
            )

            relations = {
                "interest": member.interests,
                "skill": member.skills,
                "goal": member.goals
            }

            for relation, topics in relations.items():

                for topic_id, weight in topics.items():

                    topic_node = f"topic:{topic_id}"

                    self.graph.add_node(
                        topic_node,
                        node_type="topic",
                        label=self.snapshot.topics.get(
                            topic_id,
                            str(topic_id)
                        )
                    )

                    self.graph.add_edge(
                        member_id,
                        topic_node,
                        key=relation,
                        relation=relation,
                        weight=weight
                    )

        # Add directed social connections.

        for edge in self.snapshot.follows:

            source = f"member:{edge.source}"
            target = f"member:{edge.target}"

            if source in self.graph and target in self.graph:

                self.graph.add_edge(
                    source,
                    target,
                    key="follows",
                    relation="follows",
                    weight=1.0
                )

        return self.graph

    def member_network(self):

        network = nx.DiGraph()

        for node, attributes in self.graph.nodes(
            data=True
        ):

            if attributes["node_type"] == "member":
                network.add_node(node, **attributes)

        for source, target, attributes in self.graph.edges(
            data=True
        ):

            if attributes["relation"] == "follows":
                network.add_edge(source, target)

        return network

    def statistics(self):

        member_count = sum(
            1
            for _, data in self.graph.nodes(data=True)
            if data["node_type"] == "member"
        )

        topic_count = sum(
            1
            for _, data in self.graph.nodes(data=True)
            if data["node_type"] == "topic"
        )

        social = self.member_network()

        return {
            "data_source": self.snapshot.data_source,
            "population_size": member_count,
            "topic_nodes": topic_count,
            "total_nodes": self.graph.number_of_nodes(),
            "total_edges": self.graph.number_of_edges(),
            "follow_edges": social.number_of_edges(),
            "social_density": nx.density(social),
            "snapshot_at": (
                self.snapshot.snapshot_at.isoformat()
            )
        }