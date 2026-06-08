# app/test/test_deep_learning_models.py
"""
深度学习模型专项测试
"""

import asyncio
import sys
import os
import tempfile
import numpy as np
from PIL import Image

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

class DeepLearningModelTest:
    """深度学习模型测试类"""
    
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
    
    async def test_digit_recognition_model_loading(self):
        """测试手写数字识别模型加载"""
        self.print_header("手写数字识别模型加载测试")
        
        try:
            from app.models.digit_recognition_model import get_digit_recognition_model
            
            # 测试模型加载
            model = get_digit_recognition_model()
            
            # 检查模型是否正确加载
            if model is not None and hasattr(model, 'model') and model.model is not None:
                # 检查模型是否实际加载了权重文件
                if hasattr(model, 'model_loaded') and model.model_loaded:
                    self.print_result("模型加载", True)
                    return True
                else:
                    # 模型结构存在但权重文件未加载
                    self.print_result("模型加载", False, "模型结构存在但权重文件未加载")
                    return False
            else:
                self.print_result("模型加载", False, "模型未正确初始化")
                return False
                
        except FileNotFoundError as e:
            self.print_result("模型加载", False, f"模型文件未找到: {str(e)}")
            print("   解决方案: 请确保模型文件已放置在正确路径")
            return False
        except Exception as e:
            self.print_result("模型加载", False, f"异常: {str(e)}")
            return False
    
    async def test_digit_recognition_model_structure(self):
        """测试手写数字识别模型结构"""
        self.print_header("手写数字识别模型结构测试")
        
        # 先检查模型是否能加载
        model_loaded = await self.test_digit_recognition_model_loading()
        if not model_loaded:
            # 即使模型文件不存在，我们仍然可以测试模型结构
            try:
                from app.models.digit_recognition_model import get_digit_recognition_model
                model = get_digit_recognition_model()
                
                # 检查模型关键组件
                required_components = ['conv1', 'pool1', 'conv2', 'pool2', 'fc1', 'fc2', 'fc3']
                missing_components = []
                
                for component in required_components:
                    if not hasattr(model.model, component):
                        missing_components.append(component)
                
                if len(missing_components) == 0:
                    self.print_result("模型结构完整性", True)
                    return True
                else:
                    self.print_result("模型结构完整性", False, f"缺少组件: {missing_components}")
                    return False
            except Exception as e:
                self.print_result("模型结构完整性", False, f"异常: {str(e)}")
                return False
        else:
            # 模型已成功加载，直接测试结构
            try:
                from app.models.digit_recognition_model import get_digit_recognition_model
                
                model = get_digit_recognition_model()
                
                # 检查模型关键组件
                required_components = ['conv1', 'pool1', 'conv2', 'pool2', 'fc1', 'fc2', 'fc3']
                missing_components = []
                
                for component in required_components:
                    if not hasattr(model.model, component):
                        missing_components.append(component)
                
                if len(missing_components) == 0:
                    self.print_result("模型结构完整性", True)
                    return True
                else:
                    self.print_result("模型结构完整性", False, f"缺少组件: {missing_components}")
                    return False
            except Exception as e:
                self.print_result("模型结构完整性", False, f"异常: {str(e)}")
                return False
    
    async def test_digit_recognition_image_preprocessing(self):
        """测试手写数字识别图像预处理"""
        self.print_header("手写数字识别图像预处理测试")
        
        try:
            from app.models.digit_recognition_model import get_digit_recognition_model
            
            model = get_digit_recognition_model()
            
            # 测试各种尺寸的图像
            test_cases = [
                ("标准28x28图像", (28, 28)),
                ("较大图像", (56, 56)),
                ("较小图像", (14, 14)),
                ("非正方形图像", (30, 40)),
            ]
            
            for description, size in test_cases:
                with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp_file:
                    # 创建测试图像
                    image = Image.new('L', size, color=128)  # 灰度图像
                    image.save(tmp_file.name)
                    tmp_file_path = tmp_file.name
                
                try:
                    # 测试预处理
                    tensor = model.preprocess_image(tmp_file_path)
                    
                    # 检查输出维度
                    if tensor.shape == (1, 1, 28, 28):
                        self.print_result(f"图像预处理 - {description}", True)
                    else:
                        self.print_result(f"图像预处理 - {description}", False, f"输出形状不正确: {tensor.shape}")
                except Exception as e:
                    self.print_result(f"图像预处理 - {description}", False, f"异常: {str(e)}")
                finally:
                    # 清理临时文件
                    if os.path.exists(tmp_file_path):
                        os.unlink(tmp_file_path)
            
        except Exception as e:
            self.print_result("图像预处理功能", False, f"异常: {str(e)}")
    
    async def test_digit_recognition_prediction_accuracy(self):
        """测试手写数字识别预测准确性"""
        self.print_header("手写数字识别预测准确性测试")
        
        try:
            from app.models.digit_recognition_model import get_digit_recognition_model
            
            model = get_digit_recognition_model()
            
            # 检查模型是否已加载权重文件
            if not (hasattr(model, 'model_loaded') and model.model_loaded):
                self.print_result("预测准确性测试", False, "模型权重文件未加载，无法进行预测测试")
                return
            
            # 测试预测输出格式
            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp_file:
                # 创建测试图像
                image = Image.new('L', (28, 28), color=0)
                image.save(tmp_file.name)
                tmp_file_path = tmp_file.name
            
            try:
                # 执行预测
                result = model.predict(tmp_file_path)
                
                # 检查是否有错误
                if "error" in result:
                    self.print_result("预测准确性测试", False, f"预测出错: {result['error']}")
                    return
                
                # 检查输出格式
                expected_keys = ['predicted_digit', 'confidence', 'probabilities']
                missing_keys = [key for key in expected_keys if key not in result]
                
                if len(missing_keys) == 0:
                    # 检查值的范围
                    if (0 <= result['predicted_digit'] <= 9 and 
                        0.0 <= result['confidence'] <= 1.0 and
                        len(result['probabilities']) == 10):
                        self.print_result("预测输出格式和范围", True)
                    else:
                        self.print_result("预测输出格式和范围", False, "输出值超出预期范围")
                else:
                    self.print_result("预测输出格式和范围", False, f"缺少键: {missing_keys}")
                    
            except Exception as e:
                self.print_result("预测输出格式和范围", False, f"异常: {str(e)}")
            finally:
                # 清理临时文件
                if os.path.exists(tmp_file_path):
                    os.unlink(tmp_file_path)
                
        except Exception as e:
            self.print_result("预测准确性测试", False, f"异常: {str(e)}")
    
    async def test_digit_recognition_tool_integration(self):
        """测试手写数字识别工具集成"""
        self.print_header("手写数字识别工具集成测试")
        
        try:
            from app.tools.digit_recognition_tool import digit_recognition_tool
            
            # 检查工具属性
            required_attributes = ['name', 'description', 'args_schema']
            missing_attributes = []
            
            for attr in required_attributes:
                if not hasattr(digit_recognition_tool, attr):
                    missing_attributes.append(attr)
            
            if len(missing_attributes) == 0:
                self.print_result("工具属性完整性", True)
            else:
                self.print_result("工具属性完整性", False, f"缺少属性: {missing_attributes}")
                
        except Exception as e:
            self.print_result("工具属性完整性", False, f"异常: {str(e)}")
        
        # 测试工具执行方法
        try:
            from app.tools.digit_recognition_tool import digit_recognition_tool
            
            # 测试不存在的文件
            result = await digit_recognition_tool._arun("/nonexistent/file.png")
            if "错误" in result or "error" in result:
                self.print_result("工具错误处理", True)
            else:
                self.print_result("工具错误处理", False, "未正确处理错误输入")
                
        except Exception as e:
            self.print_result("工具错误处理", False, f"异常: {str(e)}")
    
    async def test_digit_recognition_agent_integration(self):
        """测试手写数字识别智能体集成"""
        self.print_header("手写数字识别智能体集成测试")
        
        try:
            from app.agents.weather_agent_graph import tools
            from app.tools.digit_recognition_tool import digit_recognition_tool
            
            # 检查工具是否在工具列表中
            if digit_recognition_tool in tools:
                self.print_result("智能体工具集成", True)
            else:
                self.print_result("智能体工具集成", False, "工具未正确集成到智能体中")
                
        except Exception as e:
            self.print_result("智能体工具集成", False, f"异常: {str(e)}")
    
    async def test_digit_recognition_api_endpoints(self):
        """测试手写数字识别API端点"""
        self.print_header("手写数字识别API端点测试")
        
        try:
            from app.api.model_endpoints import model_info_endpoint
            
            # 测试模型信息端点
            result = await model_info_endpoint()
            
            # 检查返回内容
            if hasattr(result, 'body'):
                body = result.body.decode('utf-8') if isinstance(result.body, bytes) else str(result.body)
                if '"model_name"' in body and '"LeNet-5bt"' in body:
                    self.print_result("模型信息API端点", True)
                else:
                    self.print_result("模型信息API端点", False, "返回内容不正确")
            else:
                self.print_result("模型信息API端点", False, "返回格式不正确")
                
        except Exception as e:
            self.print_result("模型信息API端点", False, f"异常: {str(e)}")
    
    def print_summary(self):
        """打印测试总结"""
        print("\n" + "="*60)
        print("📊 深度学习模型专项测试总结")
        print("="*60)
        print(f"总测试数: {self.results['total']}")
        print(f"通过测试: {self.results['passed']}")
        print(f"失败测试: {self.results['failed']}")
        print(f"通过率: {self.results['passed']/self.results['total']*100:.1f}%" if self.results['total'] > 0 else "通过率: 0%")
        
        # 检查是否存在模型文件
        try:
            from models.configs.model_paths import PRETRAINED_MODELS
            model_config = PRETRAINED_MODELS.get('lenet-5bt')
            if model_config:
                model_path = model_config['path']
                if not os.path.exists(model_path):
                    print(f"\n⚠️  注意: 模型文件不存在于路径: {model_path}")
                    print("   请将模型文件放置在正确位置以启用完整功能")
        except ImportError:
            print("\n⚠️  注意: 无法导入模型路径配置")
        
        if self.results['failed'] == 0:
            print("\n🎉 所有测试通过！深度学习模型功能正常。")
        else:
            print("\n⚠️  部分测试失败，请检查深度学习模型实现。")
            if self.results['failed'] == self.results['total']:
                print("💡 提示: 如果所有测试都失败，请检查模型文件是否已正确放置。")
    
    async def run_all_tests(self):
        """运行所有测试"""
        print("开始深度学习模型专项测试")
        
        await self.test_digit_recognition_model_structure()
        await self.test_digit_recognition_image_preprocessing()
        await self.test_digit_recognition_prediction_accuracy()
        await self.test_digit_recognition_tool_integration()
        await self.test_digit_recognition_agent_integration()
        await self.test_digit_recognition_api_endpoints()
        
        self.print_summary()

if __name__ == "__main__":
    tester = DeepLearningModelTest()
    asyncio.run(tester.run_all_tests())