from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class SimulationScenario(BaseModel):

    title: str = Field(
        min_length=1,
        max_length=200
    )

    scenario_type: Literal["event", "book"]

    topics: dict[UUID, float]

    format: Literal[
        "online", "in_person", "hybrid", "any"
    ] = "any"

    preferred_time: Literal[
        "morning", "afternoon", "evening", "any"
    ] = "any"

    data_source: Literal[
        "synthetic", "observed"
    ] = "synthetic"

    capacity: int | None = Field(
        default=None,
        gt=0
    )

    @field_validator("topics")
    @classmethod
    def validate_topics(cls, topics):

        if not topics:
            raise ValueError(
                "At least one topic is required"
            )

        if any(
            not 0 < weight <= 1
            for weight in topics.values()
        ):
            raise ValueError(
                "Topic weights must be between 0 and 1"
            )

        return topics