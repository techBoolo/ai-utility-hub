from typing import Dict, Any
from app.utils import load_config

def format_ollama_request(tool_id: str, user_input: str) -> Dict[str, Any]:
    """
    Constructs the payload for the Ollama Chat API based on the selected tool.
    
    Args:
        tool_id: The ID of the AI tool to use.
        user_input: The text provided by the user.
        
    Returns:
        Dict[str, Any]: The payload for the Ollama API.
        
    Raises:
        ValueError: If the tool_id is not found in the configuration.
    """
    tools = load_config()
    tool = next((t for t in tools if t.id == tool_id), None)
    
    if not tool:
        raise ValueError(f"Tool with ID '{tool_id}' not found.")
    
    return {
        "model": "llama3.1",
        "messages": [
            {"role": "system", "content": tool.system_prompt},
            {"role": "user", "content": user_input}
        ],
        "stream": True
    }
