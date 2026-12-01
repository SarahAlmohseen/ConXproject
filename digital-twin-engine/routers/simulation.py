from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from models.simulation_result import RunRequest, CompareRequest
from services.simulation_service import SimulationService

router = APIRouter(prefix='/simulations',tags=['Simulation'])
bearer = HTTPBearer(auto_error=False)

def require_admin(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)):
    if credentials is None:
        raise HTTPException(401,'Bearer token required')
    from services.supabase_client import supabase
    try:
        user = supabase.auth.get_user(credentials.credentials).user
    except Exception:
        raise HTTPException(401,'Unable to validate access token') from None
    if user is None:
        raise HTTPException(401,'Invalid user')
    try:
        rows = supabase.table('profiles').select('role').eq('auth_user_id',str(user.id)).limit(1).execute().data
    except Exception:
        raise HTTPException(503,'Authorization service unavailable') from None
    if not rows or rows[0]['role'] != 'admin':
        raise HTTPException(403,'Administrator required')
    return str(user.id)

@router.post('/run')
def run(request: RunRequest, admin=Depends(require_admin)):
    try:
        return SimulationService().run(request)
    except ValueError as exc:
        raise HTTPException(422,str(exc)) from None
    except Exception:
        raise HTTPException(503,'Simulation unavailable') from None

@router.post('/compare')
def compare(request: CompareRequest, admin=Depends(require_admin)):
    try:
        return SimulationService().compare(request)
    except ValueError as exc:
        raise HTTPException(422,str(exc)) from None
    except Exception:
        raise HTTPException(503,'Simulation unavailable') from None
