import os
from pydantic_settings import BaseSettings
from pydantic import Field, field_validator
from typing import Optional
import logging

# 计算项目根目录（config.py 位于 app/core/，向上两级）
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class Settings(BaseSettings):
    """应用配置设置 - Pydantic V2兼容版本"""
    
    # 应用配置
    APP_NAME: str = "智能天气助手"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = Field(default=False, env="DEBUG")
    
    # API版本配置
    API_VERSION: str = "v1"
    API_VERSION_PREFIX: str = "/api/v1"
    
    # 和风天气配置
    QWEATHER_API_KEY: str = Field(..., description="和风天气API密钥")
    QWEATHER_API_HOST: str = Field(..., description="和风天气API主机")
    
    # 智谱AI配置
    ZHIPUAI_API_KEY: str = Field(..., description="智谱AI API密钥")
    ZHIPUAI_BASE_URL: str = Field("https://open.bigmodel.cn/api/paas/v4", description="智谱AI基础URL")
    ZHIPUAI_MODEL: str = Field("glm-4.5-air", description="智谱AI模型名称")
    ZHIPUAI_TIMEOUT: int = Field(30, description="API请求超时时间")
    ZHIPUAI_MAX_RETRIES: int = Field(3, description="最大重试次数")
    
    # 博查AI搜索配置（可选）
    BOCHAI_API_KEY: Optional[str] = Field(None, description="博查AI搜索API密钥")
    BOCHAI_API_URL: str = Field("https://api.bochaai.com/v1/web-search", description="博查AI搜索URL")
    
    # API配置
    API_PREFIX: str = "/api"
    API_HOST: str = Field("0.0.0.0", env="API_HOST")
    API_PORT: int = Field(8000, env="API_PORT")
    
    # 缓存配置
    WEATHER_CACHE_TTL: int = Field(600, description="天气缓存TTL（秒）")
    SEARCH_CACHE_TTL: int = Field(300, description="搜索缓存TTL（秒）")

    # RAG 文档问答配置
    RAG_CHUNK_SIZE: int = Field(500, description="文档切分块大小")
    RAG_CHUNK_OVERLAP: int = Field(50, description="文档切分重叠大小")
    RAG_TOP_K: int = Field(5, description="检索返回片段数")

    # 安全配置
    SECRET_KEY: str = Field("change-me-in-production", description="JWT签名密钥")
    ALGORITHM: str = Field("HS256", description="JWT签名算法")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(30, description="JWT过期时间（分钟）")
    GLOBAL_API_KEY: Optional[str] = Field(None, description="全局API密钥，为空则跳过验证")
    
    @field_validator("QWEATHER_API_KEY", "ZHIPUAI_API_KEY")
    @classmethod
    def validate_required_api_keys(cls, v: str) -> str:
        """验证必需的API密钥格式"""
        if not v or len(v.strip()) < 10:
            raise ValueError("API密钥不能为空且长度至少10位")
        return v.strip()
    
    @field_validator("BOCHAI_API_KEY")
    @classmethod
    def validate_optional_api_key(cls, v: Optional[str]) -> Optional[str]:
        """验证可选的API密钥格式"""
        if v is not None and len(v.strip()) < 10:
            raise ValueError("如果提供搜索API密钥，长度至少10位")
        return v.strip() if v else None
    
    @field_validator("ZHIPUAI_TIMEOUT", "WEATHER_CACHE_TTL", "SEARCH_CACHE_TTL")
    @classmethod
    def validate_positive_numbers(cls, v: int) -> int:
        """验证正整数字段"""
        if v <= 0:
            raise ValueError("必须为正整数")
        return v

    class Config:
        env_file = os.path.join(_PROJECT_ROOT, ".env")
        env_file_encoding = "utf-8"
        case_sensitive = False

# 全局配置实例
settings = Settings()

# 日志（basicConfig 应在应用入口统一配置，此处仅创建 logger）
logger = logging.getLogger(__name__)