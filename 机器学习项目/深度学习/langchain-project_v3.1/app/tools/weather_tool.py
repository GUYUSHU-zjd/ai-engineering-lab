# app/tools/weather_tool.py
from langchain.tools import BaseTool
from typing import Optional, Type
from pydantic import BaseModel, Field

# 使用相对导入
from ..services.weather_service import weather_service

class WeatherQueryInput(BaseModel):
    """天气查询输入参数"""
    city_name: str = Field(..., description="城市名称，如：北京、上海、广州")

class WeatherTool(BaseTool):
    name: str = "weather_query"  # 添加类型注解
    description: str = "查询指定城市的实时天气情况，包括温度、天气状况、湿度、风力等信息"  # 添加类型注解
    args_schema: Type[BaseModel] = WeatherQueryInput

    def _run(self, city_name: str) -> str:
        """同步执行天气查询"""
        try:
            # 获取城市信息
            import asyncio
            import sys
            
            # 检查是否已有事件循环在运行
            try:
                # 如果在Jupyter或已有事件循环的环境中
                loop = asyncio.get_running_loop()
                # 在已运行的事件循环中提交任务
                city_info = loop.run_until_complete(weather_service.get_city_info(city_name))
            except RuntimeError:
                # 没有运行中的事件循环，创建新事件循环
                city_info = asyncio.run(weather_service.get_city_info(city_name))
                
            if "error" in city_info:
                return f"获取城市信息失败: {city_info['error']}"
            
            # 获取实时天气
            try:
                # 如果在Jupyter或已有事件循环的环境中
                loop = asyncio.get_running_loop()
                # 在已运行的事件循环中提交任务
                weather_data = loop.run_until_complete(weather_service.get_current_weather(city_info["id"]))
            except RuntimeError:
                # 没有运行中的事件循环，创建新事件循环
                weather_data = asyncio.run(weather_service.get_current_weather(city_info["id"]))
                
            if "error" in weather_data:
                return f"获取天气信息失败: {weather_data['error']}"
            
            # 格式化返回结果
            result = f"""
🌍 城市：{city_info['name']} ({city_info['adm2']}, {city_info['adm1']})
🌡️ 温度：{weather_data['temperature']}°C (体感: {weather_data['feelsLike']}°C)
🌤️ 天气：{weather_data['description']}
💧 湿度：{weather_data['humidity']}%
🌬️ 风力：{weather_data['wind']} (风速: {weather_data['windSpeed']}km/h)
📊 气压：{weather_data['pressure']} hPa
👁️ 能见度：{weather_data['visibility']} km
💦 露点：{weather_data['dew']}°C
            """
            return result.strip()
            
        except Exception as e:
            return f"查询天气时出错：{str(e)}"

    async def _arun(self, city_name: str) -> str:
        """异步执行天气查询"""
        try:
            # 获取城市信息
            city_info = await weather_service.get_city_info(city_name)
            if "error" in city_info:
                return f"获取城市信息失败: {city_info['error']}"
            
            # 获取实时天气
            weather_data = await weather_service.get_current_weather(city_info["id"])
            if "error" in weather_data:
                return f"获取天气信息失败: {weather_data['error']}"
            
            # 格式化返回结果
            result = f"""
🌍 城市：{city_info['name']} ({city_info['adm2']}, {city_info['adm1']})
🌡️ 温度：{weather_data['temperature']}°C (体感: {weather_data['feelsLike']}°C)
🌤️ 天气：{weather_data['description']}
💧 湿度：{weather_data['humidity']}%
🌬️ 风力：{weather_data['wind']} (风速: {weather_data['windSpeed']}km/h)
📊 气压：{weather_data['pressure']} hPa
👁️ 能见度：{weather_data['visibility']} km
💦 露点：{weather_data['dew']}°C
            """
            return result.strip()
            
        except Exception as e:
            return f"查询天气时出错：{str(e)}"

# 创建工具实例
weather_tool = WeatherTool()