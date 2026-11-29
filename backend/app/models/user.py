"""User ORM 模型"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime

from app.core.database import Base


class User(Base):
    """用户表"""

    __tablename__ = "t_user"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(64), unique=True, index=True, nullable=False, comment="用户名")
    password = Column(String(255), nullable=False, comment="bcrypt 密码")
    nickname = Column(String(64), default="", comment="昵称")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
