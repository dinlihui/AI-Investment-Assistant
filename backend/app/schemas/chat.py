"""聊天相关 Schema"""
from pydantic import BaseModel, Field
from typing import List, Optional


class ChatMessage(BaseModel):
    """单条消息"""
    role: str = Field(..., description="user/assistant/system")
    content: str


class ChatRequest(BaseModel):
    """聊天请求"""
    content: Optional[str] = Field(default=None, description="用户输入（旧字段）")
    prompt: Optional[str] = Field(default=None, description="用户输入（TDesign Chat 字段）")
    session_id: Optional[str] = Field(default=None, description="会话 ID")
    history: Optional[List[ChatMessage]] = Field(default=None, description="历史消息")


class ChatResponse(BaseModel):
    """聊天响应"""
    role: str = "assistant"
    content: str
