import pytest
from app.logic import format_ollama_request

def test_format_ollama_request_success():
    """Verify that a valid tool_id returns the correct payload structure."""
    tool_id = "summarizer"
    user_input = "Please summarize this text."
    
    payload = format_ollama_request(tool_id, user_input)
    
    assert payload["model"] == "llama3.1"
    assert payload["stream"] is True
    assert len(payload["messages"]) == 2
    assert payload["messages"][0]["role"] == "system"
    assert "condensing information" in payload["messages"][0]["content"]
    assert payload["messages"][1]["role"] == "user"
    assert payload["messages"][1]["content"] == user_input

def test_format_ollama_request_invalid_id():
    """Verify that an invalid tool_id raises a ValueError."""
    with pytest.raises(ValueError, match="Tool with ID 'invalid_id' not found"):
        format_ollama_request("invalid_id", "some input")

def test_format_ollama_request_empty_input():
    """Verify that the logic handles empty input (even if UI prevents it)."""
    tool_id = "email_rewriter"
    user_input = ""
    
    payload = format_ollama_request(tool_id, user_input)
    assert payload["messages"][1]["content"] == ""
