"""应用配置 - 基于 pydantic-settings 从环境变量加载"""
from typing import List
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """全局配置类"""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # 基础信息
    APP_NAME: str = "Investment Agent API"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # 安全
    SECRET_KEY: str = "dev-secret-key"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24h

    # CORS
    CORS_ORIGINS: List[str] = Field(default_factory=lambda: ["http://localhost:5173"])

    # MySQL
    MYSQL_HOST: str = "localhost"
    MYSQL_PORT: int = 3306
    MYSQL_USER: str = "root"
    MYSQL_PASSWORD: str = "520198"
    MYSQL_DATABASE: str = "investment_agent"

    # DeepSeek 大模型
    DEEPSEEK_API_KEY: str = ""
    DEEPSEEK_BASE_URL: str = "https://api.deepseek.com"
    DEEPSEEK_MODEL: str = "deepseek-chat"
    DEEPSEEK_TIMEOUT: int = 120
    DEEPSEEK_SYSTEM_PROMPT: str = (
        "你是一名专业、审慎的投资顾问助手。"
        "请用简体中文回答，先给结论再给理由，条理清晰。"
        "涉及具体标的时务必提示风险，不承诺收益。"
        "回答末尾附一句：以上内容仅供参考，不构成投资建议。"
    )

    @property
    def DATABASE_URL(self) -> str:
        """拼接 SQLAlchemy MySQL URL"""
        return (
            f"mysql+pymysql://{self.MYSQL_USER}:{self.MYSQL_PASSWORD}"
            f"@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DATABASE}"
            f"?charset=utf8mb4"
        )


settings = Settings()
