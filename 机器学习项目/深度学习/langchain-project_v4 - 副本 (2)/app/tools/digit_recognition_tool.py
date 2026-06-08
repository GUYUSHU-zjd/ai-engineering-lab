# app/tools/digit_recognition_tool.py
"""
手写数字识别工具
为LangChain智能体提供手写数字识别能力
"""

import os
import sys
from typing import Type
from pydantic import BaseModel, Field
from langchain.tools import BaseTool
import logging

logger = logging.getLogger(__name__)

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# 导入模型
try:
    from app.models.digit_recognition_model import get_digit_recognition_model
except ImportError as e:
    logger.error(f"导入模型失败: {e}")
    get_digit_recognition_model = None

class DigitRecognitionInput(BaseModel):
    """手写数字识别输入参数"""
    image_path: str = Field(
        ..., 
        description="手写数字图像文件的路径"
    )

class DigitRecognitionTool(BaseTool):
    name: str = "digit_recognition"
    description: str = """
    手写数字识别工具，基于LeNet-5bt深度学习模型
    可以识别手写数字图像中的数字（0-9）
    
    输入参数:
    - image_path: 手写数字图像文件的路径
    
    返回结果包含:
    - predicted_digit: 识别出的数字（0-9）
    - confidence: 识别置信度（0-1之间）
    - probabilities: 所有数字的预测概率列表
    
    注意：如果模型文件未加载，此工具将不可用。
    
    使用示例:
    {"image_path": "/path/to/digit_image.png"}
    """
    args_schema: Type[BaseModel] = DigitRecognitionInput

    def _run(self, image_path: str) -> str:
        """同步执行手写数字识别"""
        try:
            # 检查模型是否可用
            if get_digit_recognition_model is None:
                return "手写数字识别功能当前不可用：模型模块未正确加载。您可以询问其他问题。"
            
            # 获取模型实例
            model = get_digit_recognition_model()
            
            # 检查模型是否已加载
            if not (hasattr(model, 'model_loaded') and model.model_loaded):
                return "手写数字识别功能当前不可用：模型文件未找到或未正确加载。请确保模型文件位于 models/pretrained/lenet-5bt/ 目录下。"
            
            # 检查文件是否存在
            if not os.path.exists(image_path):
                return f"错误: 图像文件不存在 - {image_path}"
            
            # 执行预测
            result = model.predict(image_path)
            
            # 检查是否有错误
            if "error" in result:
                return result["error"]
            
            # 格式化结果
            return f"""
手写数字识别结果:
识别数字: {result['predicted_digit']}
置信度: {result['confidence']:.4f}
详细概率分布: {', '.join([f'{i}:{p:.4f}' for i, p in enumerate(result['probabilities'])])}
            """.strip()
            
        except Exception as e:
            logger.error(f"手写数字识别出错: {e}")
            return f"手写数字识别时出错：{str(e)}"

    async def _arun(self, image_path: str) -> str:
        """异步执行手写数字识别"""
        return self._run(image_path)

# 创建工具实例
digit_recognition_tool = DigitRecognitionTool()