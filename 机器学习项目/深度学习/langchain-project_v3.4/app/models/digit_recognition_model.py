"""
手写数字识别模型服务
基于LeNet-5bt模型实现
"""

import os
import sys
import torch
import torch.nn as nn
from torch.nn import Conv2d, Linear, ReLU, MaxPool2d, Dropout
from PIL import Image
import numpy as np
from torchvision import transforms
import logging

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# 导入模型路径配置
try:
    from models.configs.model_paths import PRETRAINED_MODELS
except ImportError as e:
    # 如果导入失败，使用相对路径导入
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    from models.configs.model_paths import PRETRAINED_MODELS

logger = logging.getLogger(__name__)

class LeNet5BT(nn.Module):
    """LeNet-5BT模型实现"""
    def __init__(self):
        super(LeNet5BT, self).__init__()
        # 卷积层1: 输入1通道，输出32通道，5x5卷积核，padding=2保持尺寸
        self.conv1 = Conv2d(in_channels=1, out_channels=32, kernel_size=5, stride=1, padding=2)
        # 池化层1: 2x2最大池化，步长2
        self.pool1 = MaxPool2d(kernel_size=2, stride=2)
        # 卷积层2: 输入32通道，输出64通道，5x5卷积核
        self.conv2 = Conv2d(in_channels=32, out_channels=64, kernel_size=5, stride=1, padding=0)
        # 池化层2: 2x2最大池化，步长2
        self.pool2 = MaxPool2d(kernel_size=2, stride=2)
        # 全连接层 - 修正维度: 64*5*5=1600
        self.fc1 = Linear(64 * 5 * 5, 512)  # 64*5*5=1600
        self.fc2 = Linear(512, 128)
        self.fc3 = Linear(128, 10)
        # 激活函数和正则化
        self.relu = ReLU()
        self.dropout = Dropout(0.5)
        
    def forward(self, x):
        # 第一层: 卷积 -> 激活 -> 池化
        x = self.relu(self.conv1(x))
        x = self.pool1(x)
        # 第二层: 卷积 -> 激活 -> 池化
        x = self.relu(self.conv2(x))
        x = self.pool2(x)
        # 展平
        x = x.view(x.size(0), -1)
        # 全连接层
        x = self.relu(self.fc1(x))
        x = self.dropout(x)  # 只在训练时生效
        x = self.relu(self.fc2(x))
        x = self.fc3(x)
        return x

class DigitRecognitionModel:
    """手写数字识别模型服务类"""
    
    def __init__(self, model_path=None):
        """初始化模型"""
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = LeNet5BT().to(self.device)
        self.model.eval()
        self.model_loaded = False
        
        # 定义图像预处理
        self.transform = transforms.Compose([
            transforms.ToTensor(),
            transforms.Normalize((0.1307,), (0.3081,))  # MNIST标准化的均值和标准差
        ])
        
        # 加载预训练模型
        if model_path is None:
            # 默认使用LeNet-5bt最佳模型
            model_config = PRETRAINED_MODELS.get('lenet-5bt')
            if model_config:
                model_path = model_config['path']
            else:
                raise ValueError("未找到LeNet-5bt模型配置")
        
        if os.path.exists(model_path):
            try:
                self.model.load_state_dict(torch.load(model_path, map_location=self.device))
                self.model_loaded = True
                logger.info(f"成功加载模型: {model_path}")
            except Exception as e:
                logger.error(f"加载模型失败: {str(e)}")
                raise
        else:
            logger.warning(f"模型文件不存在: {model_path}")
            # 不再抛出异常，而是设置标志位
            self.model_loaded = False
    
    def preprocess_image(self, image_path):
        """
        预处理图像以适应模型输入要求
        
        Args:
            image_path (str): 图像文件路径
            
        Returns:
            torch.Tensor: 预处理后的图像张量
        """
        try:
            # 打开图像并转换为灰度图
            image = Image.open(image_path).convert('L')
            
            # 调整图像大小为28x28
            image = image.resize((28, 28))
            
            # 转换为numpy数组并归一化到0-1范围
            image_array = np.array(image) / 255.0
            
            # 反转图像（MNIST数据集中的数字是白色背景黑色数字）
            # 如果图像中数字是黑色背景白色数字，则需要反转
            if np.mean(image_array) > 0.5:
                image_array = 1.0 - image_array
            
            # 转换为PIL图像
            image = Image.fromarray((image_array * 255).astype(np.uint8), mode='L')
            
            # 应用变换
            tensor_image = self.transform(image)
            
            # 添加批次维度
            tensor_image = tensor_image.unsqueeze(0)
            
            return tensor_image.to(self.device)
            
        except Exception as e:
            logger.error(f"图像预处理失败: {str(e)}")
            raise
    
    def predict(self, image_path):
        """
        对图像进行预测
        
        Args:
            image_path (str): 图像文件路径
            
        Returns:
            dict: 预测结果，包含预测数字和置信度
        """
        # 检查模型是否已加载
        if not self.model_loaded:
            model_config = PRETRAINED_MODELS.get('lenet-5bt')
            model_path = model_config['path'] if model_config else "未知路径"
            return {
                "error": f"模型文件未找到，请确保模型文件位于以下路径: {model_path}"
            }
        
        try:
            # 预处理图像
            tensor_image = self.preprocess_image(image_path)
            
            # 模型推理
            with torch.no_grad():
                output = self.model(tensor_image)
                probabilities = torch.nn.functional.softmax(output, dim=1)
                confidence, predicted = torch.max(probabilities, 1)
            
            # 返回结果
            result = {
                "predicted_digit": predicted.item(),
                "confidence": confidence.item(),
                "probabilities": probabilities.cpu().numpy().flatten().tolist()
            }
            
            return result
            
        except Exception as e:
            logger.error(f"模型预测失败: {str(e)}")
            return {
                "error": f"预测失败: {str(e)}"
            }

# 创建全局实例
digit_recognition_model = None

def get_digit_recognition_model():
    """获取手写数字识别模型实例（单例模式）"""
    global digit_recognition_model
    if digit_recognition_model is None:
        digit_recognition_model = DigitRecognitionModel()
    return digit_recognition_model