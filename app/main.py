import logging
import json
import httpx
import os
import sys
from typing import List

# Ensure the project root is in sys.path for absolute imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from fastapi import FastAPI, Response, status, Header
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from app.utils import load_config
from app.models import ToolPublic
from app.logic import format_ollama_request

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

class GenerateRequest(BaseModel):
    tool_id: str
    user_input: str

@app.post("/generate")
async def generate_response(request: GenerateRequest):
    """
    Proxies a streaming request to Ollama and yields tokens back to the client.
    """
    try:
        payload = format_ollama_request(request.tool_id, request.user_input)
        
        async def ollama_stream():
            async with httpx.AsyncClient() as client:
                async with client.stream(
                    "POST", 
                    f"{OLLAMA_BASE_URL}/api/chat", 
                    json=payload,
                    timeout=None
                ) as response:
                    if response.status_code != 200:
                        yield json.dumps({"error": f"Ollama error: {response.status_code}"})
                        return

                    async for line in response.aiter_lines():
                        if not line:
                            continue
                        try:
                            chunk = json.loads(line)
                            if "message" in chunk and "content" in chunk["message"]:
                                yield chunk["message"]["content"]
                            if chunk.get("done"):
                                break
                        except json.JSONDecodeError:
                            continue

        return StreamingResponse(ollama_stream(), media_type="text/event-stream")

    except ValueError as e:
        return Response(content=json.dumps({"error": str(e)}), status_code=404)
    except Exception as e:
        logger.error(f"Generation error: {e}")
        return Response(content=json.dumps({"error": "Failed to generate response"}), status_code=500)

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
