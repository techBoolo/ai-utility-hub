from fastapi import FastAPI, Response, status
import httpx
import logging
from typing import List
from .utils import load_config
from .models import ToolPublic

app = FastAPI(title="Modular AI Utility Hub - Backend")

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

OLLAMA_BASE_URL = "http://localhost:11434"

@app.get("/health")
async def health_check(response: Response):
    """
    Checks the health of the FastAPI service and connection to the local Ollama service.
    """
    try:
        async with httpx.AsyncClient() as client:
            # Check Ollama connectivity by listing tags
            ollama_resp = await client.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=2.0)
            
            if ollama_resp.status_code == 200:
                return {
                    "status": "ok",
                    "ollama": "connected"
                }
            else:
                response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
                return {
                    "status": "error",
                    "message": f"Ollama returned status code: {ollama_resp.status_code}"
                }
    except (httpx.ConnectError, httpx.TimeoutException):
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {
            "status": "error",
            "message": "Ollama service unreachable"
        }
    except Exception as e:
        logger.error(f"Unexpected error in health check: {e}")
        response.status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
        return {
            "status": "error",
            "message": "Internal server error"
        }

@app.get("/tools", response_model=List[ToolPublic])
async def get_tools():
    """
    Returns a list of available AI tools with public info only.
    """
    try:
        tools = load_config()
        # Convert ToolConfig to ToolPublic automatically via Pydantic model validation
        return [ToolPublic(id=t.id, label=t.label, example=t.example) for t in tools]
    except Exception as e:
        logger.error(f"Error loading tools: {e}")
        return []

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
