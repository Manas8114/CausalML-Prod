import pytest
from fastapi.testclient import TestClient
from causalml_prod.service.app import app
import os

@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c

def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_identify(client):
    graph_gml = ""
    with open("tests/fixtures/confounder_dag.gml", "r") as f:
        graph_gml = f.read()
        
    response = client.post("/identify", json={"graph_gml": graph_gml})
    assert response.status_code == 200
    assert "backdoor_variables" in response.json()
    assert "Z" in response.json()["backdoor_variables"]

def test_estimate(client):
    response = client.post("/estimate", json={
        "data_path": "data/synthetic/dataset_robust.csv",
        "treatment": "T",
        "outcome": "Y",
        "adjustment_set": ["Z"]
    })
    assert response.status_code == 200
    data = response.json()
    assert "ate" in data
    assert "ci_low" in data
    assert "ci_high" in data
    assert 3.5 <= data["ate"] <= 4.5

def test_predict_cate(client):
    response = client.post("/predict_cate", json={
        "covariates": {"Z": 1.5, "N": 0.0}
    })
    assert response.status_code == 200
    assert "cate" in response.json()
    assert isinstance(response.json()["cate"], float)
