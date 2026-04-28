"""多轮对话管理"""
import uuid
from datetime import datetime
from typing import Optional
from dataclasses import dataclass, field


@dataclass
class Message:
    """单条消息"""
    role: str  # user, assistant
    content: str
    timestamp: str = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now().isoformat()


@dataclass
class Conversation:
    """单次会话"""
    session_id: str
    messages: list[Message] = field(default_factory=list)
    created_at: str = None
    last_active: str = None

    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()
        self.last_active = self.created_at

    def add_user_message(self, content: str):
        """添加用户消息"""
        self.messages.append(Message(role="user", content=content))
        self.last_active = datetime.now().isoformat()

    def add_assistant_message(self, content: str):
        """添加助手消息"""
        self.messages.append(Message(role="assistant", content=content))
        self.last_active = datetime.now().isoformat()

    def get_history(self, max_turns: int = 5) -> list[dict]:
        """获取最近 N 轮对话历史"""
        recent = self.messages[-max_turns * 2:] if len(self.messages) > max_turns * 2 else self.messages
        return [{"role": m.role, "content": m.content} for m in recent]

    def clear(self):
        """清空会话"""
        self.messages.clear()
        self.last_active = datetime.now().isoformat()


class ConversationManager:
    """会话管理器"""

    def __init__(self, max_sessions: int = 1000, session_timeout_minutes: int = 30):
        self.sessions: dict[str, Conversation] = {}
        self.max_sessions = max_sessions
        self.session_timeout_minutes = session_timeout_minutes

    def create_session(self) -> str:
        """创建新会话"""
        session_id = str(uuid.uuid4())[:8]
        self.sessions[session_id] = Conversation(session_id=session_id)
        self._cleanup_old_sessions()
        return session_id

    def get_session(self, session_id: str) -> Optional[Conversation]:
        """获取会话"""
        return self.sessions.get(session_id)

    def delete_session(self, session_id: str):
        """删除会话"""
        if session_id in self.sessions:
            del self.sessions[session_id]

    def _cleanup_old_sessions(self):
        """清理过期会话"""
        from datetime import timedelta
        cutoff = datetime.now() - timedelta(minutes=self.session_timeout_minutes)
        expired = [
            sid for sid, conv in self.sessions.items()
            if datetime.fromisoformat(conv.last_active) < cutoff
        ]
        for sid in expired:
            del self.sessions[sid]

    def get_stats(self) -> dict:
        """获取会话统计"""
        return {
            "active_sessions": len(self.sessions),
            "max_sessions": self.max_sessions,
            "total_messages": sum(len(c.messages) for c in self.sessions.values()),
        }


# 全局会话管理器
conversation_manager = ConversationManager()
