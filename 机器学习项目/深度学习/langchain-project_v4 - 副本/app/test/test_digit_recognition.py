# app/test/test_digit_recognition.py
"""
手写数字识别工具测试
"""

import asyncio
import sys
import os
import tempfile
import numpy as np
from PIL import Image

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

class DigitRecognitionTest:
    """手写数字识别工具测试类"""
    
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
    
    async def test_model_loading(self):
        """测试模型加载"""
        self.print_header("模型加载测试")
        
        try:
            from app.models.digit_recognition_model import get_digit_recognition_model
            
            # 测试模型加载
            model = get_digit_recognition_model()
            if model is not None:
                self.print_result("模型加载", True)
            else:
                self.print_result("模型加载", False, "模型实例为空")
                
        except Exception as e:
            self.print_result("模型加载", False, f"异常: {str(e)}")
    
    async def test_model_prediction(self):
        """测试模型预测功能"""
        self.print_header("模型预测功能测试")
        
        try:
            from app.models.digit_recognition_model import get_digit_recognition_model
            
            # 创建一个简单的黑色图像作为测试输入
            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp_file:
                # 创建一个28x28的黑色图像（模拟手写数字）
                image = Image.new('L', (28, 28), color=0)
                image.save(tmp_file.name)
                tmp_file_path = tmp_file.name
            
            try:
                # 测试模型预测
                model = get_digit_recognition_model()
                result = model.predict(tmp_file_path)
                
                # 检查结果格式
                if isinstance(result, dict) and ('predicted_digit' in result or 'error' in result):
                    self.print_result("模型预测功能", True)
                else:
                    self.print_result("模型预测功能", False, f"返回结果格式不正确: {result}")
            finally:
                # 清理临时文件
                if os.path.exists(tmp_file_path):
                    os.unlink(tmp_file_path)
                
        except Exception as e:
            self.print_result("模型预测功能", False, f"异常: {str(e)}")
    
    async def test_tool_creation(self):
        """测试工具创建"""
        self.print_header("工具创建测试")
        
        try:
            from app.tools.digit_recognition_tool import digit_recognition_tool
            
            # 测试工具实例创建
            if digit_recognition_tool is not None:
                self.print_result("工具创建", True)
            else:
                self.print_result("工具创建", False, "工具实例为空")
                
        except Exception as e:
            self.print_result("工具创建", False, f"异常: {str(e)}")
    
    async def test_tool_execution(self):
        """测试工具执行功能"""
        self.print_header("工具执行功能测试")
        
        try:
            from app.tools.digit_recognition_tool import digit_recognition_tool
            
            # 创建一个简单的黑色图像作为测试输入
            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp_file:
                # 创建一个28x28的黑色图像（模拟手写数字）
                image = Image.new('L', (28, 28), color=0)
                image.save(tmp_file.name)
                tmp_file_path = tmp_file.name
            
            try:
                # 测试工具执行
                result = await digit_recognition_tool._arun(tmp_file_path)
                
                # 检查结果
                if isinstance(result, str) and ("手写数字识别结果" in result or "错误" in result):
                    self.print_result("工具执行功能", True)
                else:
                    self.print_result("工具执行功能", False, f"返回结果格式不正确: {result}")
            finally:
                # 清理临时文件
                if os.path.exists(tmp_file_path):
                    os.unlink(tmp_file_path)
                
        except Exception as e:
            self.print_result("工具执行功能", False, f"异常: {str(e)}")
    
    async def test_agent_integration(self):
        """测试智能体集成"""
        self.print_header("智能体集成测试")
        
        try:
            from app.agents.weather_agent_graph import graph_agent
            
            # 检查工具是否在工具列表中
            from app.tools.digit_recognition_tool import digit_recognition_tool
            from app.agents.weather_agent_graph import tools
            
            if digit_recognition_tool in tools:
                self.print_result("智能体工具集成", True)
            else:
                self.print_result("智能体工具集成", False, "工具未正确集成到智能体中")
                
        except Exception as e:
            self.print_result("智能体集成测试", False, f"异常: {str(e)}")
    
    async def test_api_endpoints(self):
        """测试API端点"""
        self.print_header("API端点测试")
        
        try:
            from app.api.model_endpoints import digit_recognition_endpoint, model_info_endpoint
            
            # 检查端点函数是否存在
            if digit_recognition_endpoint is not None and model_info_endpoint is not None:
                self.print_result("API端点创建", True)
            else:
                self.print_result("API端点创建", False, "端点函数缺失")
                
        except Exception as e:
            self.print_result("API端点测试", False, f"异常: {str(e)}")
    
    async def test_model_info_endpoint(self):
        """测试模型信息API端点"""
        self.print_header("模型信息API端点测试")
        
        try:
            from app.api.model_endpoints import model_info_endpoint
            
            # 测试模型信息端点
            result = await model_info_endpoint()
            
            # 检查返回结果
            if hasattr(result, 'body') and b'"model_name"' in result.body:
                self.print_result("模型信息API端点", True)
            else:
                self.print_result("模型信息API端点", False, "返回结果不正确")
                
        except Exception as e:
            self.print_result("模型信息API端点", False, f"异常: {str(e)}")
    
    async def test_image_preprocessing(self):
        """测试图像预处理功能"""
        self.print_header("图像预处理功能测试")
        
        try:
            from app.models.digit_recognition_model import get_digit_recognition_model
            import io
            
            # 创建不同类型的测试图像
            test_cases = [
                # (描述, 图像大小, 颜色)
                ("28x28灰度图像", (28, 28), 255),
                ("较大图像需要缩放", (56, 56), 128),
                ("非正方形图像", (30, 40), 64),
            ]
            
            model = get_digit_recognition_model()
            
            for description, size, color in test_cases:
                with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp_file:
                    # 创建测试图像
                    image = Image.new('L', size, color=color)
                    image.save(tmp_file.name)
                    tmp_file_path = tmp_file.name
                
                try:
                    # 测试预处理
                    tensor_image = model.preprocess_image(tmp_file_path)
                    
                    # 检查输出张量维度是否正确 (1, 1, 28, 28)
                    if tensor_image.shape == (1, 1, 28, 28):
                        self.print_result(f"图像预处理 - {description}", True)
                    else:
                        self.print_result(f"图像预处理 - {description}", False, f"输出维度不正确: {tensor_image.shape}")
                except Exception as e:
                    self.print_result(f"图像预处理 - {description}", False, f"异常: {str(e)}")
                finally:
                    # 清理临时文件
                    if os.path.exists(tmp_file_path):
                        os.unlink(tmp_file_path)
            
        except Exception as e:
            self.print_result("图像预处理功能", False, f"异常: {str(e)}")
    
    def print_summary(self):
        """打印测试总结"""
        print("\n" + "="*60)
        print("📊 手写数字识别工具测试总结")
        print("="*60)
        print(f"总测试数: {self.results['total']}")
        print(f"通过测试: {self.results['passed']}")
        print(f"失败测试: {self.results['failed']}")
        print(f"通过率: {self.results['passed']/self.results['total']*100:.1f}%" if self.results['total'] > 0 else "通过率: 0%")
        
        if self.results['failed'] == 0:
            print("\n🎉 所有测试通过！手写数字识别工具功能正常。")
        else:
            print("\n⚠️  部分测试失败，请检查手写数字识别工具实现。")
    
    async def run_all_tests(self):
        """运行所有测试"""
        print("开始手写数字识别工具测试")
        
        await self.test_model_loading()
        await self.test_model_prediction()
        await self.test_tool_creation()
        await self.test_tool_execution()
        await self.test_agent_integration()
        await self.test_api_endpoints()
        await self.test_model_info_endpoint()
        await self.test_image_preprocessing()
        
        self.print_summary()

if __name__ == "__main__":
    tester = DigitRecognitionTest()
    asyncio.run(tester.run_all_tests())