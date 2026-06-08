"""全局配置 —— 从 .env 文件加载环境变量。

使用 pydantic-settings 提供类型安全的环境变量读取。
所有敏感信息（API Key）和基础设施地址统一在这里管理。

使用方式:
    from core.settings import settings
    api_key = settings.deepseek_api_key
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """全局配置，从 .env 文件加载。

    优先级：环境变量 > .env 文件 > 默认值
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── LLM API Keys ──
    deepseek_api_key: str = ""
    openai_api_key: str = ""

    # ── 向量数据库（Qdrant） ──
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: str = ""

    # ── 缓存（Redis） ──
    redis_url: str = "redis://localhost:6379/0"

    # ── 服务 ──
    host: str = "0.0.0.0"
    port: int = 8100
    log_level: str = "INFO"

    # ── 嵌入 ──
    embedding_device: str = "cpu"

    @property
    def project_root(self) -> Path:
        """项目根目录（.env 文件所在位置）"""
        return Path(__file__).parent.parent

    @property
    def domains_dir(self) -> Path:
        return self.project_root / "domains"


@lru_cache
def get_settings() -> Settings:
    """获取全局配置单例（缓存，避免重复读取 .env）"""
    return Settings()


# 模块级单例
settings = get_settings()
