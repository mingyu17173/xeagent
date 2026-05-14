# apps/utils/config.py
import os
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional


class Settings(BaseSettings):
    """
    应用配置类
    优先从环境变量读取，其次从 .env 文件读取，最后使用默认值
    """

    # --- 基础配置 ---
    APP_NAME: str = "Office Agent"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    APP_ENV: str = "development"

    # --- 服务器配置 ---
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # --- 安全配置 ---
    # 密钥必须通过环境变量设置，生产环境不要硬编码
    SECRET_KEY: str = "change-me-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # --- 数据库配置 ---
    DATABASE_URL: str = "sqlite:///./test.db"

    # --- Redis 配置 (用于记忆存储/缓存) ---
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[str] = None

    # --- LLM / AI 配置 ---
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4o"
    OPENAI_BASE_URL: Optional[str] = None

    # --- Token 控制配置 ---
    COMPRESS_THRESHOLD: int = 8000
    PRESERVE_COUNT: int = 5

    # --- SMTP/IMAP 邮件配置 ---
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    EMAIL_SENDER: str = "agent@example.com"
    IMAP_HOST: str = "imap.gmail.com"
    IMAP_USER: Optional[str] = None
    IMAP_PASSWORD: Optional[str] = None

    # --- 日志配置 ---
    LOG_LEVEL: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True
    )


# 使用 lru_cache 确保只实例化一次，实现单例模式
@lru_cache()
def get_settings() -> Settings:
    return Settings()


# 导出全局 settings 对象，方便其他模块直接 import
settings = get_settings()
