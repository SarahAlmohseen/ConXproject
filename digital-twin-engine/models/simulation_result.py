from pydantic import BaseModel, Field, model_validator
from models.scenario import SimulationScenario
from typing import Literal

class RunRequest(BaseModel):
    scenario: SimulationScenario
    runs: int = Field(default=10000, ge=100, le=20000)
    seed: int = Field(default=42, ge=0, le=4294967295)

class CompareRequest(BaseModel):
    scenarios: list[SimulationScenario] = Field(min_length=2, max_length=5)
    runs: int = Field(default=10000, ge=100, le=20000)
    seed: int = Field(default=42, ge=0, le=4294967295)
    @model_validator(mode='after')
    def comparable(self):
        if len({(s.data_source,s.scenario_type) for s in self.scenarios}) != 1:
            raise ValueError('Compare scenarios of the same source and response type')
        return self
