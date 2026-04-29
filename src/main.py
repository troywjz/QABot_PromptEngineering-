"""FastAPI service entry."""
import os
import sys
from contextlib import asynccontextmanager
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
from src.services.conversation import conversation_manager


def get_int_env(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default
    return int(value)


_HOST = os.getenv("SERVER_HOST", "0.0.0.0")
_PORT = get_int_env("SERVER_PORT", 8000)


@asynccontextmanager
async def lifespan(app: FastAPI):
    import logging
    logger = logging.getLogger("uvicorn")
    logger.info(f"本地访问:  http://127.0.0.1:{_PORT}")
    logger.info(f"局域网访问: http://{_HOST}:{_PORT}")
    yield


app = FastAPI(
    title="教育知识问答机器人",
    description="学生提问，AI返回答案、解析、涉及章节和知识点",
    version="1.0.0",
    lifespan=lifespan,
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
        result = qa_service.ask(request.question, session_id=request.session_id)
        return ChatResponse(code=0, message="success", data=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


async def stream_generator(question: str, session_id: str = None):
    """Generate an SSE response for a user question."""
    import json as json_module

    try:
        for token in qa_service.stream_ask(question, session_id=session_id):
            encoded = json_module.dumps(token)
            yield f"data: {encoded}\n\n"
        yield "data: [DONE]\n\n"
    except Exception as e:
        yield f"data: [ERROR] {str(e)}\n\n"


@app.post("/api/chat/stream")
async def chat_stream(request: ChatRequest):
    """Handle a streaming user question."""
    return StreamingResponse(
        stream_generator(request.question, session_id=request.session_id),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@app.post("/api/session/new")
async def create_session():
    """创建新的会话"""
    session_id = conversation_manager.create_session()
    return {"code": 0, "message": "success", "data": {"session_id": session_id}}


@app.get("/api/session/{session_id}/history")
async def get_session_history(session_id: str):
    """获取会话历史"""
    session = conversation_manager.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    return {
        "code": 0,
        "message": "success",
        "data": {
            "session_id": session_id,
            "messages": session.get_history(max_turns=50),
            "created_at": session.created_at,
            "last_active": session.last_active,
        },
    }


@app.delete("/api/session/{session_id}")
async def delete_session(session_id: str):
    """删除会话"""
    conversation_manager.delete_session(session_id)
    return {"code": 0, "message": "success"}


@app.get("/api/session/stats")
async def session_stats():
    """获取会话统计"""
    return {"code": 0, "message": "success", "data": conversation_manager.get_stats()}


@app.get("/api/health")
async def health():
    """Health check."""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.main:app",
        host=_HOST,
        port=_PORT,
        reload=False,
    )
