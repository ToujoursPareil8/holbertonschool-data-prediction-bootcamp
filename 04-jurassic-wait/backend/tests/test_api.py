"""Tests HTTP de l'API : /health, cas nominal comparé à l'artefact réel, validation (422)
et modèle indisponible. MongoDB n'est pas requis (journal remplacé par une collection factice)."""
import math

import joblib
import pandas as pd
import pytest
from fastapi.testclient import TestClient

import backend.main as main
from backend.main import ATTRACTIONS, MODEL_PATH, app, get_logs_collection

CONDITIONS = {"day_of_week": "Saturday", "hour": 14, "weather": "Sunny", "is_school_holiday": 1}


class FakeCollection:
    def insert_one(self, document):
        pass


@pytest.fixture
def client():
    app.dependency_overrides[get_logs_collection] = lambda: FakeCollection()
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture(scope="module")
def artefact():
    # Artefact produit par notre propre notebook (tâche 3) : chargement de confiance.
    return joblib.load(MODEL_PATH)


def test_health_ok_with_model_version(client, artefact):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "model_version": artefact["model_version"]}


def test_predict_matches_saved_pipeline(client, artefact):
    response = client.post("/predict", json=CONDITIONS)
    assert response.status_code == 200
    body = response.json()

    assert set(body) == {"predictions", "model_name", "model_version"}
    assert body["model_name"] == artefact["model_name"]
    assert body["model_version"] == artefact["model_version"]

    predictions = body["predictions"]
    assert len(predictions) == 3
    assert {p["attraction_id"] for p in predictions} == set(ATTRACTIONS)
    assert all(set(p) == {"attraction_id", "predicted_wait_time"} for p in predictions)

    rows = pd.DataFrame(
        [{"attraction_id": p["attraction_id"], **CONDITIONS} for p in predictions],
        columns=artefact["feature_columns"],
    )
    expected = artefact["pipeline"].predict(rows)
    for item, value in zip(predictions, expected):
        wait = item["predicted_wait_time"]
        assert isinstance(wait, (int, float)) and math.isfinite(wait) and wait >= 0
        assert math.isclose(wait, float(value), rel_tol=1e-6, abs_tol=0.01)


def test_feature_columns_contract(artefact):
    assert list(artefact["feature_columns"]) == [
        "attraction_id", "day_of_week", "hour", "weather", "is_school_holiday"
    ]


@pytest.mark.parametrize(
    "payload",
    [
        {**CONDITIONS, "hour": 99},
        {**CONDITIONS, "hour": 8},
        {**CONDITIONS, "weather": "Snowy"},
        {**CONDITIONS, "day_of_week": "Funday"},
        {**CONDITIONS, "is_school_holiday": 2},
        {**CONDITIONS, "unused_field": "unexpected"},
        {"hour": 14, "weather": "Sunny", "is_school_holiday": 1},
    ],
)
def test_invalid_input_returns_422_without_calling_model(client, monkeypatch, payload):
    calls = []
    pipeline = client.app.state.artefact["pipeline"]
    monkeypatch.setattr(pipeline, "predict", lambda *a, **k: calls.append(1))

    response = client.post("/predict", json=payload)

    assert response.status_code == 422
    assert calls == []


@pytest.fixture
def client_without_model(monkeypatch, tmp_path):
    monkeypatch.setattr(main, "MODEL_PATH", tmp_path / "absent.joblib")
    app.dependency_overrides[get_logs_collection] = lambda: FakeCollection()
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_model_unavailable_is_not_reported_ok(client_without_model, tmp_path):
    health = client_without_model.get("/health")
    assert health.status_code == 503
    assert health.json().get("status") != "ok"

    predict = client_without_model.post("/predict", json=CONDITIONS)
    assert predict.status_code == 503
    assert "predictions" not in predict.json()
    # Aucune trace technique ni chemin local exposé au client.
    assert "Traceback" not in predict.text and str(tmp_path) not in health.text + predict.text


def test_cors_allows_local_frontend_only(client):
    allowed = client.options(
        "/predict",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert allowed.status_code == 200
    assert allowed.headers["access-control-allow-origin"] == "http://localhost:5173"

    refused = client.options(
        "/predict",
        headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "POST"},
    )
    assert "access-control-allow-origin" not in refused.headers

    post = client.post("/predict", json=CONDITIONS, headers={"Origin": "http://127.0.0.1:5173"})
    assert post.headers["access-control-allow-origin"] == "http://127.0.0.1:5173"
