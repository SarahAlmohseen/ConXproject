from uuid import uuid4

import pytest

from engines.response_model import ResponseModel
from models.member_twin import MemberTwin
from models.scenario import SimulationScenario


TOPIC = uuid4()


def make_member(interest, engagement=0.5):

    return MemberTwin(

        twin_id=uuid4(),

        experience_years=3,

        data_source="synthetic",

        engagement_score=engagement,

        total_interactions=10,

        preferred_format="online",

        preferred_time="evening",

        interests={TOPIC: interest},

        skills={},

        goals={}
    )


def make_scenario():

    return SimulationScenario(

        title="AI Workshop",

        scenario_type="event",

        topics={TOPIC: 1.0},

        format="online",

        preferred_time="evening",

        data_source="synthetic"
    )


def test_probability_range():

    model = ResponseModel()

    p = model.predict(
        make_member(0.8),
        make_scenario()
    )

    assert 0 <= p <= 1


def test_higher_interest_increases_probability():

    model = ResponseModel()
    scenario = make_scenario()

    low = model.predict(
        make_member(0.2),
        scenario
    )

    high = model.predict(
        make_member(0.9),
        scenario
    )

    assert high > low


def test_higher_engagement_increases_probability():

    model = ResponseModel()
    scenario = make_scenario()

    low = model.predict(
        make_member(0.8, 0.1),
        scenario
    )

    high = model.predict(
        make_member(0.8, 0.9),
        scenario
    )

    assert high > low


def test_preferred_format():

    model = ResponseModel()

    member = make_member(0.8)

    online = make_scenario()

    physical = online.model_copy(
        update={"format": "in_person"}
    )

    assert model.predict(
        member, online
    ) > model.predict(
        member, physical
    )


def test_explainability():

    model = ResponseModel()

    result = model.explain(
        make_member(0.8),
        make_scenario()
    )

    assert "features" in result

    assert "log_odds_contributions" in result

    assert "model_version" in result


def test_data_source_isolation():

    model = ResponseModel()

    member = make_member(0.8)

    scenario = make_scenario().model_copy(
        update={"data_source": "observed"}
    )

    with pytest.raises(ValueError):
        model.predict(member, scenario)


def test_invalid_interest_weight():

    with pytest.raises(ValueError):

        make_member(1.5)


def test_book_ignores_format():

    model = ResponseModel()
    member = make_member(0.8)

    book = make_scenario().model_copy(
        update={"scenario_type": "book"}
    )

    other_format = book.model_copy(
        update={"format": "in_person"}
    )

    assert model.predict(
        member, book
    ) == model.predict(
        member, other_format
    )