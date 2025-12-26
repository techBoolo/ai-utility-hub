import pytest
import os
import json
from app.utils import load_config, CONFIG_PATH
from app.models import ToolConfig

def test_load_config_success():
    """Verify that the existing config file loads correctly."""
    tools = load_config()
    assert len(tools) >= 2
    assert all(isinstance(t, ToolConfig) for t in tools)
    
    tool_ids = [t.id for t in tools]
    assert "email_rewriter" in tool_ids
    assert "summarizer" in tool_ids

def test_load_config_file_not_found(tmp_path, monkeypatch):
    """Verify that missing file raises FileNotFoundError."""
    monkeypatch.setattr("app.utils.CONFIG_PATH", "/tmp/non_existent_config.json")
    with pytest.raises(FileNotFoundError):
        load_config()

def test_load_config_invalid_json(tmp_path, monkeypatch):
    """Verify that malformed JSON raises ValueError."""
    bad_file = tmp_path / "bad.json"
    bad_file.write_text("invalid{json")
    
    monkeypatch.setattr("app.utils.CONFIG_PATH", str(bad_file))
    with pytest.raises(ValueError, match="Failed to decode JSON"):
        load_config()

def test_load_config_invalid_schema(tmp_path, monkeypatch):
    """Verify that mismatched data raises ValueError/ValidationError."""
    invalid_schema = tmp_path / "invalid_schema.json"
    invalid_schema.write_text(json.dumps([{"id": "test"}])) # Missing required fields
    
    monkeypatch.setattr("app.utils.CONFIG_PATH", str(invalid_schema))
    with pytest.raises(ValueError):
        load_config()
