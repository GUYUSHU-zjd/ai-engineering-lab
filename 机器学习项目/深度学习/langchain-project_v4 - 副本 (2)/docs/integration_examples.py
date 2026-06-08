"""
API 集成示例代码

本文件提供了多种编程语言的API集成示例，展示如何在其他项目中调用本系统的API服务。
"""

import requests
import json
from typing import Dict, Any, Optional

class WeatherAgentClient:
    """
    智能天气助手 API 客户端
    
    该客户端提供了对智能天气助手 API 的完整封装，支持所有核心功能：
    1. 智能对话（聊天）
    2. 直接天气查询
    3. 健康检查
    4. 数学计算
    """
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        初始化客户端
        
        Args:
            base_url (str): API服务的基础URL
        """
        self.base_url = base_url.rstrip('/')
        self.api_version = "v1"
        self.api_prefix = f"/api/{self.api_version}"
        
    def chat(self, message: str, timeout: int = 30) -> str:
        """
        与智能代理对话
        
        Args:
            message (str): 用户发送的消息
            timeout (int): 请求超时时间（秒）
            
        Returns:
            str: 智能代理的回复
            
        Raises:
            requests.RequestException: 网络请求异常
            ValueError: 响应格式错误
        """
        url = f"{self.base_url}{self.api_prefix}/chat"
        payload = {"message": message}
        
        try:
            response = requests.post(url, json=payload, timeout=timeout)
            response.raise_for_status()
            data = response.json()
            
            if "response" not in data:
                raise ValueError("Invalid response format")
                
            return data["response"]
            
        except requests.RequestException as e:
            raise requests.RequestException(f"Failed to send chat request: {str(e)}")
        except json.JSONDecodeError:
            raise ValueError("Invalid JSON response")
            
    def get_weather(self, city: str, timeout: int = 30) -> Dict[str, Any]:
        """
        获取指定城市的天气信息
        
        Args:
            city (str): 城市名称
            timeout (int): 请求超时时间（秒）
            
        Returns:
            Dict[str, Any]: 天气信息字典
            
        Raises:
            requests.RequestException: 网络请求异常
            ValueError: 响应格式错误
        """
        url = f"{self.base_url}{self.api_prefix}/weather"
        payload = {"city": city}
        
        try:
            response = requests.post(url, json=payload, timeout=timeout)
            response.raise_for_status()
            data = response.json()
            
            return data
            
        except requests.RequestException as e:
            raise requests.RequestException(f"Failed to get weather data: {str(e)}")
        except json.JSONDecodeError:
            raise ValueError("Invalid JSON response")
            
    def health_check(self) -> Dict[str, Any]:
        """
        检查API服务健康状态
        
        Returns:
            Dict[str, Any]: 健康状态信息
            
        Raises:
            requests.RequestException: 网络请求异常
            ValueError: 响应格式错误
        """
        url = f"{self.base_url}{self.api_prefix}/health"
        
        try:
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()
            
            return data
            
        except requests.RequestException as e:
            raise requests.RequestException(f"Failed to check health status: {str(e)}")
        except json.JSONDecodeError:
            raise ValueError("Invalid JSON response")
            
    def get_api_info(self) -> Dict[str, Any]:
        """
        获取API基本信息
        
        Returns:
            Dict[str, Any]: API信息
            
        Raises:
            requests.RequestException: 网络请求异常
        """
        url = f"{self.base_url}/info"
        
        try:
            response = requests.get(url)
            response.raise_for_status()
            return response.json()
            
        except requests.RequestException as e:
            raise requests.RequestException(f"Failed to get API info: {str(e)}")


# 使用示例
if __name__ == "__main__":
    # 创建客户端实例
    client = WeatherAgentClient("http://localhost:8000")
    
    # 示例1: 智能对话
    print("=== 智能对话示例 ===")
    try:
        response = client.chat("北京天气怎么样？")
        print(f"智能代理回复: {response}")
    except Exception as e:
        print(f"对话失败: {e}")
    
    # 示例2: 直接天气查询
    print("\n=== 天气查询示例 ===")
    try:
        weather = client.get_weather("上海")
        if weather.get("error"):
            print(f"查询失败: {weather['error']}")
        else:
            print(f"城市: {weather['city']}")
            print(f"温度: {weather['temperature']}°C")
            print(f"天气: {weather['description']}")
            print(f"湿度: {weather['humidity']}%")
            print(f"风力: {weather['wind']}")
    except Exception as e:
        print(f"天气查询失败: {e}")
    
    # 示例3: 健康检查
    print("\n=== 健康检查示例 ===")
    try:
        health = client.health_check()
        print(f"服务状态: {health['status']}")
        print(f"服务名称: {health['service']}")
    except Exception as e:
        print(f"健康检查失败: {e}")
    
    # 示例4: API信息查询
    print("\n=== API信息示例 ===")
    try:
        info = client.get_api_info()
        print(f"API名称: {info['name']}")
        print(f"API版本: {info['version']}")
        print(f"支持的版本: {list(info['api_versions'].keys())}")
    except Exception as e:
        print(f"获取API信息失败: {e}")
    
    # 示例5: 数学计算（通过智能对话）
    print("\n=== 数学计算示例 ===")
    try:
        # 智能代理可以自动识别并处理数学计算请求
        response = client.chat("请计算 2 的 3 次方是多少？")
        print(f"数学计算结果: {response}")
        
        # 更复杂的数学问题
        response = client.chat("计算 1, 2, 3, 4, 5 的平均值")
        print(f"统计计算结果: {response}")
    except Exception as e:
        print(f"数学计算失败: {e}")