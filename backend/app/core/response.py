"""统一响应工具"""
from typing import Any, Optional


def ok(data: Any = None, message: str = "success") -> dict:
    """成功响应"""
    return {"code": 0, "message": message, "data": data}


def fail(code: int, message: str, data: Optional[Any] = None) -> dict:
    """失败响应"""
    return {"code": code, "message": message, "data": data}
