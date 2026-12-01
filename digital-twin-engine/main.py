from fastapi import FastAPI, HTTPException
from config import settings
from services.supabase_client import supabase


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Community Digital Twin Simulation Engine"
)


@app.get("/")
def root():
    return {
        "system": settings.app_name,
        "version": settings.app_version,
        "status": "running"
    }


@app.get("/health")
@app.get("/health")
def health_check():

    try:
        supabase.table("topics") \
            .select("id") \
            .limit(1) \
            .execute()

        return {
            "engine": "online",
            "database": "connected",
            "status": "healthy"
        }

    except Exception as e:

        print("ERROR TYPE:", type(e).__name__)
        print("DATABASE ERROR:", str(e))

        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )

from routers.simulation import router as simulation_router
from routers.decision import router as decision_router
from routers.predictive import router as predictive_router
from routers.advisor import router as advisor_router

app.include_router(simulation_router)
app.include_router(decision_router)
app.include_router(predictive_router)
app.include_router(advisor_router)