from datetime import datetime
from uuid import UUID
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field, AwareDatetime, HttpUrl
from models.simulation_result import RunRequest, CompareRequest
from routers.simulation import require_admin
from services.decision_service import DecisionService

router=APIRouter(prefix='/decision',tags=['Decision Lifecycle'])
Admin=Annotated[str,Depends(require_admin)]

class RunDecisionRequest(RunRequest):
    risk_tolerance: float=Field(default=0.05,gt=0,le=1)
    max_capacity: int|None=Field(default=None,ge=1)

class CompareDecisionRequest(CompareRequest):
    risk_tolerance: float=Field(default=0.05,gt=0,le=1)
    max_capacity: int|None=Field(default=None,ge=1)

class CapacityRequest(BaseModel):
    capacity: int=Field(ge=1,le=1000000)
    risk_tolerance: float=Field(default=0.05,gt=0,le=1)

class PublishRequest(BaseModel):
    description: str=Field(min_length=1,max_length=5000)
    start_at: AwareDatetime|None=None
    end_at: AwareDatetime|None=None
    location: str|None=Field(default=None,max_length=500)
    external_url: HttpUrl|None=None
    demo: bool=False


def execute(fn):
    try:
        return fn(DecisionService())
    except ValueError as e:
        raise HTTPException(422,str(e)) from None
    except Exception as e:
        # Only expose known domain errors, never raw database details.
        for message in ('Community changed; simulate again','Only simulated scenarios can be approved','Only approved scenarios can be published','Synthetic scenario requires explicit demo publishing','Future event start and end required','Concrete event format required','Location required','Event time differs from simulated time','Published scenario required','Description required'):
            if message in str(e):
                raise HTTPException(409,message) from None
        if 'Scenario not found' in str(e):
            raise HTTPException(404,'Scenario not found') from None
        if 'Administrator required' in str(e):
            raise HTTPException(403,'Administrator required') from None
        raise HTTPException(503,'Decision service unavailable') from None

@router.post('/simulate-and-save')
def run(request: RunDecisionRequest,admin: Admin):
    return execute(lambda svc:svc.run_and_save(admin,[request.scenario],request.runs,request.seed,request.risk_tolerance,request.max_capacity))

@router.post('/compare-and-save')
def compare(request: CompareDecisionRequest,admin: Admin):
    return execute(lambda svc:svc.run_and_save(admin,request.scenarios,request.runs,request.seed,request.risk_tolerance,request.max_capacity))

@router.get('/scenarios')
def history(admin: Admin,limit: int=Query(default=50,ge=1,le=100)):
    return execute(lambda svc:svc.rpc('list_lifecycle_scenarios',p_auth=admin,p_limit=limit))

@router.get('/scenarios/{scenario_id}')
def detail(scenario_id: UUID,admin: Admin):
    return execute(lambda svc:svc.get(admin,scenario_id))

@router.post('/scenarios/{scenario_id}/capacity')
def capacity(scenario_id: UUID,request: CapacityRequest,admin: Admin):
    return execute(lambda svc:svc.plan(admin,scenario_id,request.capacity,request.risk_tolerance))

@router.post('/scenarios/{scenario_id}/apply-capacity')
def revise(scenario_id: UUID,request: CapacityRequest,admin: Admin):
    return execute(lambda svc:svc.plan(admin,scenario_id,request.capacity,request.risk_tolerance,True))

@router.post('/scenarios/{scenario_id}/approve')
def approve(scenario_id: UUID,admin: Admin):
    return execute(lambda svc:svc.rpc('approve_lifecycle_scenario',p_auth=admin,p_id=str(scenario_id)))

@router.post('/scenarios/{scenario_id}/publish')
def publish(scenario_id: UUID,request: PublishRequest,admin: Admin):
    return execute(lambda svc:svc.rpc('publish_lifecycle_scenario',p_auth=admin,p_id=str(scenario_id),p_description=request.description,p_start=request.start_at.isoformat() if request.start_at else None,p_end=request.end_at.isoformat() if request.end_at else None,p_location=request.location,p_external_url=str(request.external_url) if request.external_url else None,p_demo=request.demo))

@router.get('/scenarios/{scenario_id}/feedback')
def feedback(scenario_id: UUID,admin: Admin):
    return execute(lambda svc:svc.rpc('lifecycle_feedback',p_auth=admin,p_id=str(scenario_id)))
