# app/test/test_math_tool.py
"""
数学工具测试
"""

import asyncio
import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

class MathToolTest:
    """数学工具测试类"""
    
    def __init__(self):
        self.results = {"passed": 0, "failed": 0, "total": 0}
    
    def print_header(self, text):
        """打印测试阶段标题"""
        print("\n" + "="*60)
        print(f"🧪 {text}")
        print("="*60)
    
    def print_result(self, test_name, success, details=""):
        """打印测试结果"""
        self.results["total"] += 1
        if success:
            self.results["passed"] += 1
            status = "✅ 通过"
        else:
            self.results["failed"] += 1
            status = "❌ 失败"
        
        print(f"{status}: {test_name}")
        if details and not success:
            print(f"   详情: {details}")
    
    async def test_math_service(self):
        """测试数学服务"""
        self.print_header("数学服务测试")
        
        try:
            from app.services.math_service import math_service
            
            # 测试基础计算
            result = math_service.basic_calculate("2 + 3 * 4")
            if "result" in result and result["result"] == 14:
                self.print_result("基础计算功能", True)
            else:
                self.print_result("基础计算功能", False, f"期望14，得到{result}")
            
            # 测试科学计算
            result = math_service.scientific_calculate("sin", 30)
            if "result" in result:
                self.print_result("科学计算功能", True)
            else:
                self.print_result("科学计算功能", False, f"计算失败: {result}")
            
            # 测试统计计算
            result = math_service.calculate_statistics([1, 2, 3, 4, 5])
            if "mean" in result and result["mean"] == 3.0:
                self.print_result("统计计算功能", True)
            else:
                self.print_result("统计计算功能", False, f"计算失败: {result}")
                
        except Exception as e:
            self.print_result("数学服务测试", False, f"异常: {str(e)}")
    
    async def test_math_tool(self):
        """测试数学工具"""
        self.print_header("数学工具测试")
        
        try:
            from app.tools.math_tool import math_tool
            
            # 测试基础计算
            result = await math_tool._arun(
                calculation_type="basic",
                expression="2 + 3 * 4"
            )
            if "结果: 14" in result:
                self.print_result("数学工具基础计算", True)
            else:
                self.print_result("数学工具基础计算", False, f"结果不正确: {result}")
            
            # 测试科学计算
            result = await math_tool._arun(
                calculation_type="scientific",
                operation="sin",
                operands=[30]
            )
            if "结果:" in result and "error" not in result:
                self.print_result("数学工具科学计算", True)
            else:
                self.print_result("数学工具科学计算", False, f"计算失败: {result}")
            
            # 测试统计计算
            result = await math_tool._arun(
                calculation_type="statistics",
                data=[1, 2, 3, 4, 5]
            )
            if "平均值:" in result and "error" not in result:
                self.print_result("数学工具统计计算", True)
            else:
                self.print_result("数学工具统计计算", False, f"计算失败: {result}")
                
        except Exception as e:
            self.print_result("数学工具测试", False, f"异常: {str(e)}")
    
    async def test_agent_integration(self):
        """测试智能体集成"""
        self.print_header("智能体集成测试")
        
        try:
            from app.agents.weather_agent_graph import graph_agent
            
            # 测试智能体是否能处理数学问题
            response = await graph_agent.run("计算 2 + 3 * 4 等于多少？")
            if "14" in response or ("计算" in response and "结果" in response):
                self.print_result("智能体数学计算集成", True)
            else:
                self.print_result("智能体数学计算集成", False, f"响应不正确: {response}")
                
        except Exception as e:
            self.print_result("智能体集成测试", False, f"异常: {str(e)}")
    
    def print_summary(self):
        """打印测试总结"""
        print("\n" + "="*60)
        print("📊 数学工具测试总结")
        print("="*60)
        print(f"总测试数: {self.results['total']}")
        print(f"通过测试: {self.results['passed']}")
        print(f"失败测试: {self.results['failed']}")
        print(f"通过率: {self.results['passed']/self.results['total']*100:.1f}%" if self.results['total'] > 0 else "通过率: 0%")
        
        if self.results['failed'] == 0:
            print("\n🎉 所有测试通过！数学工具功能正常。")
        else:
            print("\n⚠️  部分测试失败，请检查数学工具实现。")
    
    async def run_all_tests(self):
        """运行所有测试"""
        print("开始数学工具测试")
        
        await self.test_math_service()
        await self.test_math_tool()
        await self.test_agent_integration()
        
        self.print_summary()

if __name__ == "__main__":
    tester = MathToolTest()
    asyncio.run(tester.run_all_tests())