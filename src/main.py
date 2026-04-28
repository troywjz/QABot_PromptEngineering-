"""FastAPI service entry."""
import os
import sys
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None


project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

if load_dotenv is not None:
    load_dotenv(project_root / ".env")

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse

from src.models.qa_response import ChatRequest, ChatResponse
from src.services.qa_service import QAService


def get_int_env(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default
    return int(value)


app = FastAPI(
    title="教育知识问答机器人",
    description="学生提问，AI返回答案、解析、涉及章节和知识点",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

qa_service = QAService()


@app.get("/")
async def root():
    """Return the frontend page."""
    return FileResponse(str(project_root / "templates" / "index.html"))


@app.get("/api/config")
async def get_frontend_config():
    """Return frontend runtime config."""
    return {"typewriter_speed": get_int_env("TYPEWRITER_SPEED", 10)}


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Handle a non-streaming user question."""
    try:
        result = qa_service.ask(request.question)
        return ChatResponse(code=0, message="success", data=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


async def stream_generator(question: str):
    """Generate an SSE response for a user question."""
    import json as json_module

    try:
        for token in qa_service.stream_ask(question):
            encoded = json_module.dumps(token)
            yield f"data: {encoded}\n\n"
        yield "data: [DONE]\n\n"
    except Exception as e:
        yield f"data: [ERROR] {str(e)}\n\n"


@app.post("/api/chat/stream")
async def chat_stream(request: ChatRequest):
    """Handle a streaming user question."""
    return StreamingResponse(
        stream_generator(request.question),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@app.get("/api/health")
async def health():
    """Health check."""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.main:app",
        host=os.getenv("SERVER_HOST", "0.0.0.0"),
        port=get_int_env("SERVER_PORT", 8000),
        reload=False,
    )
