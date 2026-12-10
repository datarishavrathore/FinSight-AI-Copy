import pytest
from app.finance import calculate
from app.retrieval import fuse
from app.graph import verify
from app.main import app
from fastapi.testclient import TestClient

def test_growth():
    assert calculate("growth_pct","120","100")=="20.00"
def test_zero():
    with pytest.raises(ValueError):
        calculate("ratio","1","0")
def test_fusion():
    assert fuse([["a","b"],["b","c"]])[0]=="b"
def test_bad_quote():
    assert verify({"draft":{"claims":[{"source_id":1,"quote":"fake","statement":"fake"}]},"evidence":[{"text":"real"}]})["answer"]["claims"]==[]
def test_auth(monkeypatch):
    monkeypatch.setenv("FINSIGHT_API_KEY","secret")
    assert TestClient(app).post("/calculate",json={"operation":"ratio","numerator":"1","denominator":"2"}).status_code==401
def test_calculation_api(monkeypatch):
    monkeypatch.setenv("FINSIGHT_API_KEY","secret")
    r=TestClient(app).post("/calculate",headers={"X-API-Key":"secret"},json={"operation":"ratio","numerator":"1","denominator":"2"})
    assert r.json()=={"value":"0.5000"}
