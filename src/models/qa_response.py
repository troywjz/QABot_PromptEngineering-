"""问答响应数据模型"""
from pydantic import BaseModel, Field
from typing import Optional


class QAResponse(BaseModel):
    """问答机器人响应模型"""

    answer: str = Field(description="直接答案")
    analysis: str = Field(description="详细解析")
    chapter: str = Field(description="涉及章节")
    knowledge_point: str = Field(description="知识点名称")

    class Config:
        json_schema_extra = {
            "example": {
                "answer": "牛顿第一定律表明，一切物体在不受外力作用时，保持静止或匀速直线运动状态。",
                "analysis": "这是经典力学的基础定律，由牛顿在1687年提出。定律揭示了力与运动状态变化的关系，即力不是维持运动的原因，而是改变运动状态的原因。",
                "chapter": "第四章 力和运动",
                "knowledge_point": "牛顿第一定律（惯性定律）",
            }
        }


class ChatRequest(BaseModel):
    """用户请求模型"""

    question: str = Field(description="用户问题", min_length=1, max_length=1000)
    session_id: Optional[str] = Field(default=None, description="会话 ID，用于多轮对话")


class ChatResponse(BaseModel):
    """通用聊天响应"""

    code: int = Field(description="状态码，0表示成功")
    message: str = Field(description="响应消息")
    data: Optional[QAResponse] = Field(description="问答数据")
