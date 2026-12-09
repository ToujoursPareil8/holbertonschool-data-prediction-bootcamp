"""Tests de POST /predict : cas nominal, validation (422) et indisponibilité de MongoDB (503)."""
from datetime import datetime

import pytest
from fastapi.testclient import TestClient
from pymongo.errors import ServerSelectionTimeoutError

from backend.main import ATTRACTIONS, app, get_logs_collection

CONDITIONS = {"day_of_week": "Saturday", "hour": 14, "weather": "Sunny", "is_school_holiday": 1}


class FakeCollection:
    """Collection en mémoire : aucun MongoDB requis pour ces tests."""

    def __init__(self):
        self.documents = []

    def insert_one(self, document):
        self.documents.append(document)


class DownCollection:
    def insert_one(self, document):
        raise ServerSelectionTimeoutError("mongodb://secret_user:secret_pwd@mongo:27017 injoignable")


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def use(collection):
    app.dependency_overrides[get_logs_collection] = lambda: collection
    return collection


def test_valid_request_returns_contract_and_logs_one_document(client):
    logs = use(FakeCollection())
    response = client.post("/predict", json=CONDITIONS)

    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"predictions", "model_name", "model_version"}
    assert [p["attraction_id"] for p in body["predictions"]] == ATTRACTIONS

    assert len(logs.documents) == 1
    doc = logs.documents[0]
    assert doc["input"] == CONDITIONS
    assert doc["predictions"] == body["predictions"]
    assert doc["model_name"] == body["model_name"] and doc["model_version"] == body["model_version"]
    assert isinstance(doc["timestamp_utc"], datetime) and doc["timestamp_utc"].tzinfo is not None
    assert doc["timestamp_utc"].utcoffset().total_seconds() == 0


@pytest.mark.parametrize("override", [{"hour": 99}, {"hour": 8}, {"weather": "Snow"},
                                      {"day_of_week": "Funday"}, {"is_school_holiday": 2}])
def test_invalid_request_returns_422_and_is_not_logged(client, override):
    logs = use(FakeCollection())
    response = client.post("/predict", json={**CONDITIONS, **override})
    assert response.status_code == 422
    assert logs.documents == []


def test_missing_field_returns_422_and_is_not_logged(client):
    logs = use(FakeCollection())
    assert client.post("/predict", json={"hour": 14}).status_code == 422
    assert logs.documents == []


def test_mongodb_down_returns_503_without_leaking_secrets(client):
    use(DownCollection())
    response = client.post("/predict", json=CONDITIONS)

    assert response.status_code == 503
    assert "predictions" not in response.json()          # aucune fausse réussite
    assert response.json()["detail"]
    assert "secret" not in response.text and "mongodb://" not in response.text
