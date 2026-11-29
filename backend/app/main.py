"""FastAPI 应用入口"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.core.exceptions import register_exception_handlers
from app.core.database import init_db
from app.api.v1 import router as v1_router

# 导入所有 model，确保 Base.metadata 包含全部表
import app.models.user   # noqa: F401
import app.models.chat   # noqa: F401


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期 - 启动时初始化数据库"""
    print("[init] 正在初始化数据库...")
    init_db()
    print("[init] 数据库初始化完成")
    yield


# 创建 FastAPI 实例
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    description="投资建议 Agent 后端服务",
    lifespan=lifespan,
)

# 注册 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册异常处理器
register_exception_handlers(app)

# 挂载路由
app.include_router(v1_router, prefix="/api/v1")


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "ok", "version": settings.APP_VERSION}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )
