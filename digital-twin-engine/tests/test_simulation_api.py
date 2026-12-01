from fastapi import FastAPI
from fastapi.testclient import TestClient
from routers.simulation import router


def test_missing_token():
    app=FastAPI()
    app.include_router(router)
    response=TestClient(app).post('/simulations/run',json={'scenario':{'title':'Test','scenario_type':'event','topics':{'00000000-0000-0000-0000-000000000001':1}},'runs':100})
    assert response.status_code==401
