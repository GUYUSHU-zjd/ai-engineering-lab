"""
模型路径配置文件
用于集中管理所有预训练模型的路径配置
"""

import os

# 获取项目根目录
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 预训练模型路径配置
PRETRAINED_MODELS = {
    'lenet-5bt': {
        'path': os.path.join(PROJECT_ROOT, 'models', 'pretrained', 'lenet-5bt', 'optimized_lenet_best.pkl'),
        'description': '基于LeNet架构优化的手写数字识别模型',
        'input_shape': '28x28 grayscale image',
        'output_classes': 10,
        'classes': [str(i) for i in range(10)]
    }
}