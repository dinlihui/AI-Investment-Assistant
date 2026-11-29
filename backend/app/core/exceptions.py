"""统一异常与响应"""
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException


class BizException(Exception):
    """业务异常"""

    def __init__(self, code: int = 400, message: str = "业务异常"):
        self.code = code
        self.message = message
        super().__init__(message)


class UnauthorizedException(BizException):
    """未授权"""

    def __init__(self, message: str = "未登录或 token 已过期"):
        super().__init__(code=401, message=message)


class ForbiddenException(BizException):
    """禁止访问"""

    def __init__(self, message: str = "无权限"):
        super().__init__(code=403, message=message)


class NotFoundException(BizException):
    """资源不存在"""

    def __init__(self, message: str = "资源不存在"):
        super().__init__(code=404, message=message)


def register_exception_handlers(app: FastAPI):
    """注册全局异常处理器"""

    @app.exception_handler(BizException)
    async def biz_handler(request: Request, exc: BizException):
        return JSONResponse(status_code=200, content={"code": exc.code, "message": exc.message, "data": None})

    @app.exception_handler(StarletteHTTPException)
    async def http_handler(request: Request, exc: StarletteHTTPException):
        return JSONResponse(status_code=200, content={"code": exc.status_code, "message": exc.detail, "data": None})

    @app.exception_handler(RequestValidationError)
    async def validation_handler(request: Request, exc: RequestValidationError):
        return JSONResponse(status_code=200, content={"code": 422, "message": "参数校验失败", "data": exc.errors()})

    @app.exception_handler(Exception)
    async def unknown_handler(request: Request, exc: Exception):
        return JSONResponse(status_code=200, content={"code": 500, "message": f"服务器内部错误: {str(exc)}", "data": None})
