# app/tools/weather_tool.py
from langchain.tools import BaseTool
from typing import Optional, Type
from pydantic import BaseModel, Field
from ..services.weather_service import weather_service
import logging
import asyncio

logger = logging.getLogger(__name__)

class WeatherQueryInput(BaseModel):
    """天气查询输入参数"""
    city: str = Field(..., description="城市名称，例如：北京、上海、广州")

class WeatherTool(BaseTool):
    name: str = "get_weather"
    description: str = "查询指定城市的实时天气信息。如果未配置QWEATHER_API_KEY，此工具将不可用。"
    args_schema: Type[BaseModel] = WeatherQueryInput

    def _run(self, city: str) -> str:
        """同步执行天气查询"""
        try:
            if not weather_service.api_key:
                return "天气查询功能当前不可用：未配置QWEATHER_API_KEY。您可以询问其他问题，我会尽力回答。"

            # 兼容已有事件循环的情况（LangGraph 在 async 上下文中调用 _run）
            try:
                loop = asyncio.get_running_loop()
            except RuntimeError:
                result = asyncio.run(self._async_get_weather(city))
            else:
                # 已有运行中的事件循环，创建 future 并等待
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as pool:
                    future = pool.submit(asyncio.run, self._async_get_weather(city))
                    result = future.result(timeout=15)
            return result

        except Exception as e:
            logger.error(f"天气查询出错: {e}")
            return f"天气查询时出错：{str(e)}"

    async def _arun(self, city: str) -> str:
        """异步执行天气查询"""
        return await self._async_get_weather(city)
    
    async def _async_get_weather(self, city: str) -> str:
        """异步获取天气信息的内部方法"""
        try:
            # 检查API密钥是否配置
            if not weather_service.api_key:
                return "天气查询功能当前不可用：未配置QWEATHER_API_KEY。您可以询问其他问题，我会尽力回答。"
            
            # 第一步：获取城市信息
            city_info = await weather_service.get_city_info(city)
            
            if "error" in city_info:
                return f"天气查询失败: {city_info['error']}"
            
            city_id = city_info['id']
            city_name = city_info['name']
            
            # 第二步：获取实时天气
            weather_data = await weather_service.get_current_weather(city_id)
            
            if "error" in weather_data:
                return f"天气查询失败: {weather_data['error']}"
            
            # 格式化天气信息
            weather_info = f"📍 {city_name} 实时天气\n\n"
            weather_info += f"🌡️ 温度: {weather_data.get('temperature', 'N/A')}°C\n"
            weather_info += f"☁️ 天气: {weather_data.get('description', 'N/A')}\n"
            weather_info += f"💧 湿度: {weather_data.get('humidity', 'N/A')}%\n"
            weather_info += f"💨 风向: {weather_data.get('wind', 'N/A')}\n"
            weather_info += f"💨 风速: {weather_data.get('windSpeed', 'N/A')} km/h\n"
            weather_info += f"🌪️ 气压: {weather_data.get('pressure', 'N/A')} hPa\n"
            weather_info += f"👁️ 能见度: {weather_data.get('visibility', 'N/A')} km\n"
            
            if weather_data.get('feelsLike') != 'N/A':
                weather_info += f"🌡️ 体感温度: {weather_data['feelsLike']}°C\n"
            
            return weather_info
            
        except Exception as e:
            logger.error(f"天气查询出错: {e}")
            return f"天气查询时出错：{str(e)}"

# 创建工具实例
weather_tool = WeatherTool()