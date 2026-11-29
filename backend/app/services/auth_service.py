"""认证服务 - 基于 MySQL + SQLAlchemy"""
from fastapi import Request
from sqlalchemy.orm import Session

from app.core.database import SessionLocal, get_db
from app.core.security import verify_password, create_access_token, decode_access_token
from app.core.exceptions import UnauthorizedException
from app.schemas.user import UserInfo
from app.models.user import User


class AuthService:
    """认证逻辑"""

    @staticmethod
    async def login(username: str, password: str) -> str:
        """校验用户名密码并返回 JWT"""
        db: Session = SessionLocal()
        try:
            user = db.query(User).filter(User.username == username).first()
            if not user or not verify_password(password, user.password):
                raise UnauthorizedException("用户名或密码错误")
            token = create_access_token(sub=str(user.id))
            return token
        finally:
            db.close()

    @staticmethod
    def get_current_user(request: Request) -> UserInfo:
        """从 Authorization Header 解析用户"""
        auth = request.headers.get("Authorization", "")
        if not auth.startswith("Bearer "):
            raise UnauthorizedException()
        token = auth[7:]
        sub = decode_access_token(token)
        if not sub:
            raise UnauthorizedException()

        db: Session = SessionLocal()
        try:
            user = db.query(User).filter(User.id == int(sub)).first()
            if not user:
                raise UnauthorizedException("用户不存在")
            return UserInfo(id=str(user.id), username=user.username, nickname=user.nickname or "")
        finally:
            db.close()
