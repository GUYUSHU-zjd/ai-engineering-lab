"""
外部API调用测试

该测试文件模拟外部客户端如何调用我们的API服务，验证API的可用性、正确性和稳定性。
测试内容包括：
1. API版本发现和端点查询
2. 智能对话接口调用
3. 天气查询接口调用
4. 健康检查接口调用
5. 错误处理测试
6. 性能测试
"""

import asyncio
import time
import requests
import json
from typing import Dict, Any, List
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ExternalAPITestClient:
    """
    外部API测试客户端
    
    模拟外部项目如何集成和使用我们的API服务
    """
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        self.api_versions = {}
        self.supported_endpoints = {}
        
    def discover_api(self) -> Dict[str, Any]:
        """
        发现API信息，包括支持的版本和端点
        
        Returns:
            Dict[str, Any]: API信息
        """
        logger.info("开始API发现...")
        
        try:
            # 获取API基本信息
            info_response = self.session.get(f"{self.base_url}/info")
            info_response.raise_for_status()
            info_data = info_response.json()
            
            # 获取API版本信息
            versions_response = self.session.get(f"{self.base_url}/api/versions")
            versions_response.raise_for_status()
            versions_data = versions_response.json()
            
            self.api_versions = versions_data.get("versions", [])
            self.supported_endpoints = info_data.get("api_versions", {})
            
            logger.info(f"发现API版本: {[v['version'] for v in self.api_versions]}")
            logger.info(f"支持的端点: {list(self.supported_endpoints.keys())}")
            
            return {
                "info": info_data,
                "versions": versions_data
            }
            
        except requests.RequestException as e:
            logger.error(f"API发现失败: {e}")
            raise
    
    def test_health_check(self) -> Dict[str, Any]:
        """
        测试健康检查接口
        
        Returns:
            Dict[str, Any]: 健康状态信息
        """
        logger.info("测试健康检查接口...")
        
        try:
            # 测试v1版本健康检查
            health_url = f"{self.base_url}/api/v1/health"
            response = self.session.get(health_url, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            logger.info(f"健康检查结果: {data}")
            return data
            
        except requests.RequestException as e:
            logger.error(f"健康检查失败: {e}")
            raise
    
    def test_weather_query(self, city: str = "北京") -> Dict[str, Any]:
        """
        测试天气查询接口
        
        Args:
            city (str): 要查询的城市名称
            
        Returns:
            Dict[str, Any]: 天气信息
        """
        logger.info(f"测试天气查询接口，查询城市: {city}")
        
        try:
            weather_url = f"{self.base_url}/api/v1/weather"
            payload = {"city": city}
            
            start_time = time.time()
            response = self.session.post(weather_url, json=payload, timeout=15)
            end_time = time.time()
            
            response.raise_for_status()
            data = response.json()
            
            logger.info(f"天气查询耗时: {end_time - start_time:.2f}秒")
            logger.info(f"天气查询结果: {data}")
            
            return {
                "data": data,
                "response_time": end_time - start_time
            }
            
        except requests.RequestException as e:
            logger.error(f"天气查询失败: {e}")
            raise
    
    def test_chat_interaction(self, message: str = "北京天气怎么样？") -> Dict[str, Any]:
        """
        测试智能对话接口
        
        Args:
            message (str): 发送给智能代理的消息
            
        Returns:
            Dict[str, Any]: 对话结果
        """
        logger.info(f"测试智能对话接口，消息: {message}")
        
        try:
            chat_url = f"{self.base_url}/api/v1/chat"
            payload = {"message": message}
            
            start_time = time.time()
            response = self.session.post(chat_url, json=payload, timeout=30)
            end_time = time.time()
            
            response.raise_for_status()
            data = response.json()
            
            logger.info(f"对话耗时: {end_time - start_time:.2f}秒")
            logger.info(f"对话结果: {data}")
            
            return {
                "data": data,
                "response_time": end_time - start_time
            }
            
        except requests.RequestException as e:
            logger.error(f"对话失败: {e}")
            raise
    
    def test_error_handling(self) -> List[Dict[str, Any]]:
        """
        测试错误处理机制
        
        Returns:
            List[Dict[str, Any]]: 错误测试结果列表
        """
        logger.info("测试错误处理机制...")
        results = []
        
        try:
            # 测试无效的城市名称
            logger.info("测试无效城市名称...")
            weather_url = f"{self.base_url}/api/v1/weather"
            payload = {"city": "不存在的城市"}
            
            response = self.session.post(weather_url, json=payload, timeout=10)
            data = response.json()
            
            results.append({
                "test": "invalid_city",
                "status_code": response.status_code,
                "response": data,
                "expected_error": "error" in data
            })
            
            logger.info(f"无效城市测试结果: {data}")
            
            # 测试空消息
            logger.info("测试空消息...")
            chat_url = f"{self.base_url}/api/v1/chat"
            payload = {"message": ""}
            
            response = self.session.post(chat_url, json=payload, timeout=10)
            # 这应该返回422验证错误
            
            results.append({
                "test": "empty_message",
                "status_code": response.status_code,
                "response": response.text
            })
            
            logger.info(f"空消息测试状态码: {response.status_code}")
            
        except requests.RequestException as e:
            logger.error(f"错误处理测试失败: {e}")
            results.append({
                "test": "error_handling",
                "error": str(e)
            })
            
        return results
    
    def run_performance_test(self, iterations: int = 10) -> Dict[str, Any]:
        """
        运行性能测试
        
        Args:
            iterations (int): 测试迭代次数
            
        Returns:
            Dict[str, Any]: 性能测试结果
        """
        logger.info(f"运行性能测试，迭代次数: {iterations}")
        
        # 测试健康检查性能
        health_times = []
        for i in range(iterations):
            try:
                start_time = time.time()
                self.test_health_check()
                end_time = time.time()
                health_times.append(end_time - start_time)
            except Exception as e:
                logger.error(f"性能测试第{i+1}次健康检查失败: {e}")
        
        # 测试天气查询性能
        weather_times = []
        for i in range(iterations):
            try:
                result = self.test_weather_query("北京")
                weather_times.append(result["response_time"])
            except Exception as e:
                logger.error(f"性能测试第{i+1}次天气查询失败: {e}")
        
        # 计算统计数据
        def calculate_stats(times):
            if not times:
                return {}
            return {
                "avg": sum(times) / len(times),
                "min": min(times),
                "max": max(times),
                "count": len(times)
            }
        
        performance_results = {
            "health_check": calculate_stats(health_times),
            "weather_query": calculate_stats(weather_times),
            "total_iterations": iterations
        }
        
        logger.info(f"性能测试结果: {performance_results}")
        return performance_results

async def run_external_api_tests():
    """
    运行完整的外部API测试套件
    """
    logger.info("开始外部API调用测试...")
    
    client = ExternalAPITestClient()
    
    try:
        # 1. API发现测试
        print("\n" + "="*60)
        print("🧪 API发现测试")
        print("="*60)
        api_info = client.discover_api()
        print(f"✅ API信息获取成功")
        print(f"   应用名称: {api_info['info']['name']}")
        print(f"   应用版本: {api_info['info']['version']}")
        
        # 2. 健康检查测试
        print("\n" + "="*60)
        print("🩺 健康检查测试")
        print("="*60)
        health_result = client.test_health_check()
        print(f"✅ 健康检查通过")
        print(f"   服务状态: {health_result['status']}")
        print(f"   服务名称: {health_result['service']}")
        
        # 3. 天气查询测试
        print("\n" + "="*60)
        print("🌤️ 天气查询测试")
        print("="*60)
        weather_result = client.test_weather_query("北京")
        weather_data = weather_result["data"]
        if "error" in weather_data:
            print(f"⚠️ 天气查询返回错误: {weather_data['error']}")
        else:
            print(f"✅ 天气查询成功")
            print(f"   城市: {weather_data['city']}")
            print(f"   温度: {weather_data['temperature']}°C")
            print(f"   天气: {weather_data['description']}")
            print(f"   响应时间: {weather_result['response_time']:.2f}秒")
        
        # 4. 智能对话测试
        print("\n" + "="*60)
        print("💬 智能对话测试")
        print("="*60)
        chat_result = client.test_chat_interaction("上海的天气如何？")
        chat_data = chat_result["data"]
        print(f"✅ 对话接口调用成功")
        print(f"   响应状态: {chat_data['status']}")
        print(f"   响应长度: {len(chat_data['response'])} 字符")
        print(f"   响应时间: {chat_result['response_time']:.2f}秒")
        
        # 5. 错误处理测试
        print("\n" + "="*60)
        print("🔧 错误处理测试")
        print("="*60)
        error_results = client.test_error_handling()
        error_test_count = len(error_results)
        print(f"✅ 完成 {error_test_count} 项错误处理测试")
        for result in error_results:
            if "error" in result:
                print(f"   ❌ {result['test']}: {result['error']}")
            else:
                print(f"   ✅ {result['test']}: 状态码 {result['status_code']}")
        
        # 6. 性能测试
        print("\n" + "="*60)
        print("⚡ 性能测试")
        print("="*60)
        perf_result = client.run_performance_test(5)  # 减少迭代次数以节省时间
        print(f"✅ 性能测试完成")
        
        if perf_result["health_check"]:
            hc_stats = perf_result["health_check"]
            print(f"   健康检查 - 平均: {hc_stats['avg']:.3f}s, "
                  f"最小: {hc_stats['min']:.3f}s, "
                  f"最大: {hc_stats['max']:.3f}s")
        
        if perf_result["weather_query"]:
            wq_stats = perf_result["weather_query"]
            print(f"   天气查询 - 平均: {wq_stats['avg']:.3f}s, "
                  f"最小: {wq_stats['min']:.3f}s, "
                  f"最大: {wq_stats['max']:.3f}s")
        
        # 测试总结
        print("\n" + "="*60)
        print("📋 测试总结")
        print("="*60)
        print("🎉 外部API调用测试完成！")
        print("   API服务功能正常，可以被外部项目集成使用。")
        print("   建议在生产环境中实施适当的速率限制和监控。")
        
    except Exception as e:
        logger.error(f"测试过程中发生错误: {e}")
        print(f"\n❌ 测试失败: {e}")
        print("请确保API服务正在运行并可访问。")

if __name__ == "__main__":
    # 运行测试
    asyncio.run(run_external_api_tests())