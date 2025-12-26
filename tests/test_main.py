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

def test_get_tools_success():
    """Verify that /tools returns the correct public tool information."""
    response = client.get("/tools")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 2
    
    # Check first tool structure
    tool = data[0]
    assert "id" in tool
    assert "label" in tool
    assert "example" in tool
    # SECURITY CHECK: Ensure system_prompt is NOT present
    assert "system_prompt" not in tool

def test_get_tools_id_check():
    """Verify specific tool IDs are present in the response."""
    response = client.get("/tools")
    ids = [t["id"] for t in response.json()]
    assert "email_rewriter" in ids
    assert "summarizer" in ids

def test_generate_success():
    """Verify that /generate correctly streams chunks from mocked Ollama."""
    mock_chunks = [
        '{"message": {"content": "Hello"}, "done": false}\n',
        '{"message": {"content": " world"}, "done": true}\n'
    ]
    
    with patch("httpx.AsyncClient.stream") as mock_stream:
        # Define an async generator to simulate aiter_lines
        from unittest.mock import MagicMock
        async def mock_aiter_lines():
            for line in mock_chunks:
                yield line

        mock_resp = AsyncMock()
        mock_resp.status_code = 200
        mock_resp.aiter_lines = MagicMock(return_value=mock_aiter_lines())
        mock_stream.return_value.__aenter__.return_value = mock_resp
        
        response = client.post("/generate", json={"tool_id": "summarizer", "user_input": "test"})
        
        assert response.status_code == 200
        # Check the actual content of the stream
        content = b"".join([chunk for chunk in response.iter_bytes()]).decode()
        assert content == "Hello world"

def test_generate_invalid_tool():
    """Verify that /generate returns 404 for an invalid tool_id."""
    response = client.post("/generate", json={"tool_id": "non_existent", "user_input": "test"})
    assert response.status_code == 404
    assert "not found" in response.json()["error"]
