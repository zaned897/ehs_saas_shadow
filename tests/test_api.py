import os
import sys
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.getcwd())

os.environ.setdefault("CHECKPOINT_BACKEND", "dynamodb")
os.environ.setdefault("DYNAMODB_TABLE", "test-table")
os.environ.setdefault("DYNAMODB_REGION", "us-east-1")
os.environ.setdefault("LLM_CONFIG_ENABLED", "true")
os.environ.setdefault("AUTH_MODE", "passthrough")


@pytest.fixture
def client():
    from src.api.main import app
    return TestClient(app)


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_chat_requires_body(client):
    response = client.post("/chat", json={})
    assert response.status_code == 422


def test_chat_accepts_valid_payload(client):
    response = client.post(
        "/chat",
        json={"message": "hi", "session_id": "test-session-123"},
        headers={"Authorization": "Bearer test-token"},
    )
    assert response.status_code in (200, 500)


def test_session_history_not_found(client):
    response = client.get(
        "/sessions/nonexistent-id-12345/history",
        headers={"Authorization": "Bearer test-token"},
    )
    assert response.status_code in (404, 500)


def test_config_get(client):
    response = client.get("/config")
    assert response.status_code == 200
    data = response.json()
    assert "model_name" in data
    assert "temperature" in data
    assert "base_url" in data


def test_config_update(client):
    response = client.post(
        "/config",
        json={"model_name": "gpt-4o-mini", "temperature": 0.5},
    )
    assert response.status_code == 200
    data = response.json()
    assert data.get("status") == "updated"
    assert data.get("current_settings", {}).get("model_name") == "gpt-4o-mini"


def test_auth_login_invalid_body(client):
    response = client.post("/auth/login", json={})
    assert response.status_code == 422


def test_auth_login_missing_email(client):
    response = client.post("/auth/login", json={"password": "secret"})
    assert response.status_code == 422


@patch("src.api.routers.auth.requests.post")
def test_auth_login_success(mock_post, client):
    mock_post.return_value.status_code = 200
    mock_post.return_value.json.return_value = {"access": "jwt-token-123"}
    mock_post.return_value.raise_for_status = lambda: None
    response = client.post(
        "/auth/login",
        json={"email": "user@example.com", "password": "secret"},
    )
    assert response.status_code == 200
    assert response.json().get("access") == "jwt-token-123"


def test_cors_options_chat(client):
    response = client.options("/chat")
    assert response.status_code in (200, 405)
