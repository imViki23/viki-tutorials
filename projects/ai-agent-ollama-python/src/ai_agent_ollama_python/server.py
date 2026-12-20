import json
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException, Response, status
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import agent

app = FastAPI(title="AI Agent Ollama API", version="1.0.0")

STATIC_DIR = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class AskRequest(BaseModel):
    prompt: str = Field(..., min_length=1, description="User prompt to send to Ollama")


class AskResponse(BaseModel):
    reply: str


@app.get("/", include_in_schema=False)
def ui() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.post("/v1/ask", response_model=AskResponse)
def ask(payload: AskRequest) -> AskResponse:
    try:
        reply = agent.run(prompt=payload.prompt) or "No response from agent"
        return AskResponse(reply=reply)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/v1/ask/stream")
def ask_stream(payload: AskRequest) -> StreamingResponse:
    def event_generator():
        try:
            for token in agent.stream(prompt=payload.prompt):
                yield json.dumps({"token": token}) + "\n"
            yield json.dumps({"done": True}) + "\n"
        except Exception as exc:
            yield json.dumps({"error": str(exc)}) + "\n"

    return StreamingResponse(
        event_generator(),
        media_type="application/x-ndjson",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.delete("/v1/conversation/clear", status_code=status.HTTP_204_NO_CONTENT)
def clear(keep_system: bool = True) -> Response:
    try:
        agent.clear_conversation()
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


def serve() -> None:
    uvicorn.run(app, host="127.0.0.1", port=8000)
