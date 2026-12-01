from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field
from pydantic import model_validator
from typing import Annotated


Weight = Annotated[
    float,
    Field(ge=0.0, le=1.0)
]


class MemberTwin(BaseModel):

    twin_id: UUID

    experience_years: int = Field(ge=0)

    data_source: Literal["synthetic", "observed"]

    engagement_score: Weight

    total_interactions: int = Field(ge=0)

    preferred_format: str = "any"

    preferred_time: str = "any"

    interests: dict[UUID, Weight] = Field(
        default_factory=dict
    )

    skills: dict[UUID, Weight] = Field(
        default_factory=dict
    )

    goals: dict[UUID, Weight] = Field(
        default_factory=dict
    )


class FollowEdge(BaseModel):

    source: UUID
    target: UUID


class CommunitySnapshot(BaseModel):

    data_source: Literal["synthetic", "observed"]

    snapshot_at: datetime

    population_size: int = Field(ge=0)

    members: list[MemberTwin]

    follows: list[FollowEdge]

    topics: dict[UUID, str]

    @model_validator(mode="after")
    def validate_population(self):

        if self.population_size != len(self.members):
            raise ValueError("Population size mismatch")

        ids = {m.twin_id for m in self.members}

        if len(ids) != len(self.members):
            raise ValueError("Duplicate member twins")

        for member in self.members:
            if member.data_source != self.data_source:
                raise ValueError("Mixed data sources")

        for edge in self.follows:
            if edge.source not in ids or edge.target not in ids:
                raise ValueError("Invalid follow edge")

            if edge.source == edge.target:
                raise ValueError("Self-follow edge")

        return self