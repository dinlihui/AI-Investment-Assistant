"""认证相关接口"""
from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm

from app.core.response import ok
from app.services.auth_service import AuthService
from app.schemas.user import LoginRequest, LoginResponse, UserInfo

router = APIRouter()


@router.post("/login", summary="账号密码登录")
async def login(req: LoginRequest):
    """用户名密码登录，返回 token"""
    token = await AuthService.login(req.username, req.password)
    return ok(LoginResponse(access_token=token, token_type="bearer").model_dump())


@router.post("/register", summary="注册（预留）")
async def register(req: LoginRequest):
    """注册接口 - 占位"""
    return ok({"message": "注册功能待扩展"})


@router.get("/me", summary="获取当前用户信息")
async def me(user: UserInfo = Depends(AuthService.get_current_user)):
    """从 token 解析当前用户"""
    return ok(user.model_dump())
