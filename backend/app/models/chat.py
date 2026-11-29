"""Chat 相关 ORM 模型（预留）"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey

from app.core.database import Base


class Session(Base):
    """会话表"""

    __tablename__ = "t_session"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("t_user.id"), index=True, nullable=False)
    title = Column(String(128), default="新会话")
    created_at = Column(DateTime, default=datetime.utcnow)


class Message(Base):
    """消息表"""

    __tablename__ = "t_message"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("t_session.id"), index=True, nullable=False)
    role = Column(String(16), nullable=False, comment="user/assistant/system")
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
