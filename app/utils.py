import json
import os
from typing import List
from app.models import ToolConfig

# Path to the configuration file relative to this script
CONFIG_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "config", "functionalities.json"))

def load_config() -> List[ToolConfig]:
    """
    Reads the functionalities.json file and returns a list of ToolConfig objects.
    
    Raises:
        FileNotFoundError: If the configuration file is missing.
        ValueError: If the JSON is malformed or invalid.
    """
    if not os.path.exists(CONFIG_PATH):
        raise FileNotFoundError(f"Configuration file not found at: {CONFIG_PATH}")
    
    try:
        with open(CONFIG_PATH, "r") as f:
            data = json.load(f)
            
        if not isinstance(data, list):
            raise ValueError("Configuration file must be a JSON list.")
            
        return [ToolConfig(**item) for item in data]
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to decode JSON: {e}")
    except Exception as e:
        raise ValueError(f"Error loading configuration: {e}")
