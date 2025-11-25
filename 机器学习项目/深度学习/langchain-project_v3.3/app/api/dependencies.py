from fastapi import Depends, HTTPException
from typing import Dict, Any
from app.core.security import verify_api_key, get_current_user
from app.core.config import settings

class ServiceManager:
    """服务管理器 - 单例模式管理服务实例"""
    
    _instances: Dict[str, Any] = {}
    
    @classmethod
    def get_llm_service(cls):
        """获取LLM服务实例"""
        if 'llm_service' not in cls._instances:
            try:
                from app.services.llm_service import LLMService
                cls._instances['llm_service'] = LLMService(
                    api_key=settings.ZHIPUAI_API_KEY,
                    base_url=settings.ZHIPUAI_BASE_URL,
                    model=settings.ZHIPUAI_MODEL,
                    timeout=settings.ZHIPUAI_TIMEOUT
                )
            except ImportError as e:
                raise RuntimeError(f"无法导入LLMService: {e}")
        return cls._instances['llm_service']
    
    @classmethod
    def get_weather_service(cls):
        """获取天气服务实例"""
        if 'weather_service' not in cls._instances:
            try:
                from app.services.weather_service import WeatherService
                cls._instances['weather_service'] = WeatherService(
                    api_key=settings.QWEATHER_API_KEY,
                    api_host=settings.QWEATHER_API_HOST
                )
            except ImportError as e:
                raise RuntimeError(f"无法导入WeatherService: {e}")
        return cls._instances['weather_service']
    
    @classmethod
    def get_search_service(cls):
        """获取搜索服务实例"""
        if 'search_service' not in cls._instances:
            try:
                from app.services.search_service import SearchService
                cls._instances['search_service'] = SearchService(
                    api_key=settings.BOCHAI_API_KEY,
                    api_url=settings.BOCHAI_API_URL
                )
            except ImportError as e:
                raise RuntimeError(f"无法导入SearchService: {e}")
        return cls._instances['search_service']

# 依赖项函数
def get_llm_service():
    return ServiceManager.get_llm_service()

def get_weather_service():
    return ServiceManager.get_weather_service()

def get_search_service():
    return ServiceManager.get_search_service()

# 依赖项组合
ServiceDependencies = {
    "llm_service": Depends(get_llm_service),
    "weather_service": Depends(get_weather_service), 
    "search_service": Depends(get_search_service),
}

# 认证依赖项
AuthDependencies = {
    "current_user": Depends(get_current_user),  # JWT认证
    "api_key_verified": Depends(verify_api_key),  # API密钥认证
}