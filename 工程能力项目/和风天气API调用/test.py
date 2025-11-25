import asyncio
import aiohttp
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class AsyncWeatherClient:
    def __init__(self):
        self.api_key = os.getenv("QWEATHER_API_KEY")
        self.api_host = os.getenv("QWEATHER_API_HOST")
        # 创建一个共享的会话对象
        self.session = None
    
    async def create_session(self):
        """创建aiohttp会话"""
        if self.session is None:
            self.session = aiohttp.ClientSession()
    
    async def close_session(self):
        """关闭aiohttp会话"""
        if self.session:
            await self.session.close()
    
    async def get_current_weather(self, city_id):
        """异步获取指定城市ID的实时天气信息"""
        if not self.session:
            await self.create_session()
            
        url = f"https://{self.api_host}/v7/weather/now"
        params = {
            "location": city_id,
            "key": self.api_key
        }
        
        try:
            async with self.session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=10)) as response:
                if response.status == 200:
                    data = await response.json()
                    
                    if data.get("code") == "200":
                        now = data["now"]
                        return {
                            "temperature": now["temp"],
                            "description": now["text"],
                            "humidity": now["humidity"],
                            "wind": f"{now['windDir']} {now['windScale']}级",
                            "pressure": now["pressure"],
                            "feelsLike": now.get("feelsLike", "N/A")
                        }
                    else:
                        print(f"查询失败: {data.get('code')} - {data.get('message', '未知错误')}")
                        return None
                else:
                    print(f"HTTP错误: {response.status}")
                    return None
                    
        except asyncio.TimeoutError:
            print("请求超时，请重试")
            return None
        except Exception as e:
            print(f"发生错误: {e}")
            return None

async def display_weather_async(city_name, city_id, weather_data):
    """显示天气信息"""
    print(f"\n=== 实时天气信息 (城市: {city_name}, ID: {city_id}) ===")
    print(f"🌡️  温度: {weather_data['temperature']}°C")
    print(f"🤔 体感: {weather_data['feelsLike']}°C") 
    print(f"☁️  天气: {weather_data['description']}")
    print(f"💧 湿度: {weather_data['humidity']}%")
    print(f"🌬️  风力: {weather_data['wind']}")
    print(f"📏 气压: {weather_data['pressure']} hPa")

async def main():
    """主函数 - 异步测试多个城市天气"""
    # 城市ID列表
    cities = {
        "北京": "101010100",
        "上海": "101020100",
        "广州": "101280101",
        "深圳": "101280601"
    }
    
    client = AsyncWeatherClient()
    await client.create_session()
    
    print("正在并发查询多个城市实时天气...")
    
    # 并发执行多个API调用
    tasks = [client.get_current_weather(city_id) for city_id in cities.values()]
    results = await asyncio.gather(*tasks)
    
    # 显示结果
    for i, (city_name, city_id) in enumerate(cities.items()):
        if results[i]:
            await display_weather_async(city_name, city_id, results[i])
        else:
            print(f"{city_name}天气查询失败")
    
    await client.close_session()

# 程序入口点
if __name__ == "__main__":
    asyncio.run(main())