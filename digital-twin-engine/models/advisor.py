from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class StrictModel(BaseModel):
    model_config = ConfigDict(extra='forbid')

class Candidate(StrictModel):
    title: str
    author: str  # empty for events
    description: str
    topic_ids: list[str]
    rationale: str

class CandidateBatch(StrictModel):
    candidates: list[Candidate]

class AdvisorRequest(StrictModel):
    data_source: Literal['synthetic','observed'] = 'synthetic'
    horizon_weeks: int = Field(4, ge=1, le=12)
    kind: Literal['event','book','both'] = 'both'
    candidates_per_kind: int = Field(3, ge=1, le=5)
    format: Literal['online','in_person','hybrid'] = 'hybrid'
    preferred_time: Literal['morning','afternoon','evening','any'] = 'evening'
    capacity: int = Field(100, ge=1, le=10000)
    max_capacity: int = Field(150, ge=1, le=10000)
    risk_tolerance: float = Field(.05, gt=0, le=1)
    runs: int = Field(10000, ge=100, le=20000)
    seed: int = Field(42, ge=0, le=4294967295)
