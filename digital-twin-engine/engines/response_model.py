from scipy.special import expit

from models.member_twin import MemberTwin
from models.scenario import SimulationScenario


MODEL_VERSION = "1.0-heuristic"


COEFFICIENTS = {

    "event": {
        "intercept": -2.8,
        "affinity": 3.0,
        "engagement": 1.3,
        "goal": 0.8,
        "format": 0.5,
        "time": 0.3
    },

    "book": {
        "intercept": -2.4,
        "affinity": 3.2,
        "engagement": 0.9,
        "goal": 0.7,
        "format": 0.0,
        "time": 0.0
    }
}


class ResponseModel:

    @staticmethod
    def weighted_alignment(
        member_weights,
        scenario_topics
    ):

        denominator = sum(
            scenario_topics.values()
        )

        if denominator == 0:
            return 0.0

        numerator = sum(

            member_weights.get(topic_id, 0.0)
            * relevance

            for topic_id, relevance
            in scenario_topics.items()
        )

        return numerator / denominator

    @staticmethod
    def preference_match(preference, offered):

        if preference == "any" or offered == "any":
            return 0.5

        if preference == offered:
            return 1.0

        return 0.0

    def features(
        self,
        member: MemberTwin,
        scenario: SimulationScenario
    ):

        return {

            "affinity": self.weighted_alignment(
                member.interests,
                scenario.topics
            ),

            "engagement": member.engagement_score,

            "goal": self.weighted_alignment(
                member.goals,
                scenario.topics
            ),

            "format": self.preference_match(
                member.preferred_format,
                scenario.format
            ),

            "time": self.preference_match(
                member.preferred_time,
                scenario.preferred_time
            )
        }

    def predict(
        self,
        member: MemberTwin,
        scenario: SimulationScenario
    ) -> float:

        if member.data_source != scenario.data_source:

            raise ValueError(
                "Member and scenario sources must match"
            )

        features = self.features(member, scenario)

        coefficients = COEFFICIENTS[
            scenario.scenario_type
        ]

        z = coefficients["intercept"]

        for feature, value in features.items():

            z += coefficients[feature] * value

        return float(expit(z))

    def explain(
        self,
        member: MemberTwin,
        scenario: SimulationScenario
    ):

        probability = self.predict(
            member,
            scenario
        )

        features = self.features(
            member,
            scenario
        )

        coefficients = COEFFICIENTS[
            scenario.scenario_type
        ]

        return {

            "model_version": MODEL_VERSION,

            "probability": probability,

            "intercept": coefficients["intercept"],

            "features": features,

            "log_odds_contributions": {

                name: value * coefficients[name]

                for name, value in features.items()
            }
        }