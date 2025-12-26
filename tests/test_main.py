import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch
from app.main import app

client = TestClient(app)

def test_health_check_success():
    """Verify health check returns 200 and 'connected' when Ollama is up."""
    with patch("httpx.AsyncClient.get", new_callable=AsyncMock) as mock_get:
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {"models": []}
        
        response = client.get("/health")
        
        assert response.status_code == 200
        assert response.json() == {"status": "ok", "ollama": "connected"}

def test_health_check_ollama_down():
    """Verify health check returns 503 when Ollama is unreachable."""
    import httpx
    with patch("httpx.AsyncClient.get", side_effect=httpx.ConnectError("Connection refused")):
        response = client.get("/health")
        
        assert response.status_code == 503
        assert response.json()["status"] == "error"
        assert "Ollama service unreachable" in response.json()["message"]

def test_health_check_ollama_timeout():
    """Verify health check returns 503 on timeout."""
    import httpx
    with patch("httpx.AsyncClient.get", side_effect=httpx.TimeoutException("Timeout")):
        response = client.get("/health")
        
        assert response.status_code == 503
        assert response.json()["status"] == "error"
        assert "Ollama service unreachable" in response.json()["message"]

def test_health_check_ollama_error_status():
    """Verify health check returns 503 when Ollama returns a non-200 status."""
    with patch("httpx.AsyncClient.get", new_callable=AsyncMock) as mock_get:
        mock_get.return_value.status_code = 500
        
        response = client.get("/health")
        
        assert response.status_code == 503
        assert response.json()["status"] == "error"
        assert "Ollama returned status code: 500" in response.json()["message"]
