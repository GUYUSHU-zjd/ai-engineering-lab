import logging
import asyncio
from typing import Dict, Optional
import httpx
from app.core.config import settings

logger = logging.getLogger(__name__)

class WeatherService:
    """异步天气服务，支持缓存和更好的错误处理"""
    
    def __init__(self):
        self.api_key = settings.QWEATHER_API_KEY
        self.api_host = settings.QWEATHER_API_HOST
        self.cache: Dict[str, Dict] = {}
        self.cache_ttl = settings.WEATHER_CACHE_TTL
        logger.info("天气服务初始化完成")
    
    async def get_city_info(self, city_name: str) -> Dict:
        """异步获取城市信息"""
        cache_key = f"city_{city_name}"
        if cache_key in self.cache:
            logger.debug(f"城市信息缓存命中: {city_name}")
            return self.cache[cache_key]
        
        url = f"https://{self.api_host}/geo/v2/city/lookup"
        params = {
            "location": city_name,
            "key": self.api_key
        }
        
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url, params=params)
                response.raise_for_status()
                data = response.json()
            
            if data.get("code") == "200" and data.get("location"):
                location = data["location"][0]
                result = {
                    "id": location["id"],
                    "name": location["name"],
                    "adm2": location["adm2"],
                    "adm1": location["adm1"],
                    "lon": location["lon"],
                    "lat": location["lat"]
                }
                # 缓存结果
                self.cache[cache_key] = result
                logger.info(f"成功获取城市信息: {city_name} -> {result['name']}")
                return result
            else:
                error_msg = data.get('message', '未知错误')
                logger.warning(f"城市查询失败: {city_name} - {error_msg}")
                return {"error": f"未找到城市: {city_name}"}
                
        except httpx.TimeoutException:
            logger.error(f"城市查询超时: {city_name}")
            return {"error": "网络请求超时，请稍后重试"}
        except httpx.RequestError as e:
            logger.error(f"城市查询网络错误: {city_name} - {str(e)}")
            return {"error": "网络连接错误，请检查网络设置"}
        except Exception as e:
            logger.error(f"城市查询异常: {city_name} - {str(e)}")
            return {"error": "查询城市信息时出现异常"}
    
    async def get_current_weather(self, city_id: str) -> Dict:
        """异步获取实时天气信息"""
        cache_key = f"weather_{city_id}"
        if cache_key in self.cache:
            logger.debug(f"天气信息缓存命中: {city_id}")
            return self.cache[cache_key]
        
        url = f"https://{self.api_host}/v7/weather/now"
        params = {
            "location": city_id,
            "key": self.api_key
        }
        
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url, params=params)
                response.raise_for_status()
                data = response.json()
            
            if data.get("code") == "200":
                now = data["now"]
                result = {
                    "temperature": now["temp"],
                    "description": now["text"],
                    "humidity": now["humidity"],
                    "wind": f"{now['windDir']} {now['windScale']}级",
                    "windSpeed": now.get("windSpeed", "N/A"),
                    "pressure": now["pressure"],
                    "visibility": now["vis"],
                    "feelsLike": now.get("feelsLike", "N/A"),
                    "dew": now.get("dew", "N/A")
                }
                # 缓存结果
                self.cache[cache_key] = result
                logger.info(f"成功获取天气信息: {city_id}")
                return result
            else:
                error_msg = data.get('message', '未知错误')
                logger.warning(f"天气查询失败: {city_id} - {error_msg}")
                return {"error": "获取天气信息失败"}
                
        except httpx.TimeoutException:
            logger.error(f"天气查询超时: {city_id}")
            return {"error": "网络请求超时，请稍后重试"}
        except httpx.RequestError as e:
            logger.error(f"天气查询网络错误: {city_id} - {str(e)}")
            return {"error": "网络连接错误，请检查网络设置"}
        except Exception as e:
            logger.error(f"天气查询异常: {city_id} - {str(e)}")
            return {"error": "查询天气信息时出现异常"}

# 延迟实例化
def get_weather_service() -> WeatherService:
    return WeatherService()

# 创建全局实例
weather_service = get_weather_service()