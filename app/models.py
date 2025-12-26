from pydantic import BaseModel

class ToolConfig(BaseModel):
    """
    Internal model representing a tool's full configuration, 
    including the sensitive system prompt.
    """
    id: str
    label: str
    system_prompt: str
    example: str

class ToolPublic(BaseModel):
    """
    Public model representing tool information sent to the UI.
    Excludes the system prompt.
    """
    id: str
    label: str
    example: str
