from fastapi import FastAPI
from fastapi.testclient import TestClient
from routers.decision import router


def test_decision_history_requires_token():
    app=FastAPI()
    app.include_router(router)
    assert TestClient(app).get('/decision/scenarios').status_code==401


def test_decision_publish_requires_token():
    app=FastAPI()
    app.include_router(router)
    assert TestClient(app).post('/decision/scenarios/00000000-0000-0000-0000-000000000001/publish',json={'description':'Demo'}).status_code==401
