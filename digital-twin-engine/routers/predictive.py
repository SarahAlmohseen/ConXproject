from typing import Annotated, Literal
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from routers.simulation import require_admin
from services.predictive_service import PredictiveService

router=APIRouter(prefix='/predictive',tags=['Predictive Community Intelligence'])
Admin=Annotated[str,Depends(require_admin)]
class AnalysisRequest(BaseModel):
    data_source: Literal['synthetic','observed']='synthetic'
    horizon_weeks: int=Field(default=4,ge=1,le=12)
    limit: int=Field(default=10,ge=1,le=35)
    history_days: int=Field(default=180,ge=35,le=365)

@router.post('/analyze')
def analyze(request: AnalysisRequest, admin: Admin):
    try:
        return PredictiveService().analyze(request.data_source,request.horizon_weeks,request.limit,request.history_days)
    except Exception:
        raise HTTPException(503,'Predictive service unavailable') from None

@router.post('/capture')
def capture(admin: Admin, data_source: Literal['synthetic','observed']=Query('observed')):
    try:
        return PredictiveService().capture(data_source)
    except Exception:
        raise HTTPException(503,'Snapshot capture unavailable') from None
