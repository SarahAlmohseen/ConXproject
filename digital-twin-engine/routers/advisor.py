from fastapi import APIRouter, Depends, HTTPException
from routers.simulation import require_admin
from models.advisor import AdvisorRequest
from services.strategic_advisor import StrategicAdvisor
router=APIRouter(prefix='/advisor',tags=['Generative AI Strategic Advisor'])

@router.post('/recommend')
def recommend(request: AdvisorRequest, admin=Depends(require_admin)):
    service=None
    try:
        service=StrategicAdvisor()
        return service.recommend(request)
    except Exception:
        raise HTTPException(503,'Strategic advisor unavailable') from None
    finally:
        if service is not None and service.verifier is not None:
            service.verifier.close()
