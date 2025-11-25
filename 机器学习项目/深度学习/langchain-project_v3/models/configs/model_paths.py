"""
模型路径配置文件
用于集中管理所有预训练模型的路径配置
"""

import os

# 获取项目根目录
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 预训练模型配置（可以是本地路径或API端点）
PRETRAINED_MODELS = {
    'lenet-5bt': {
        'path': os.path.join(PROJECT_ROOT, 'models', 'pretrained', 'lenet-5bt', 'optimized_lenet_best.pkl'),
        'description': '基于LeNet架构优化的手写数字识别模型',
        'input_shape': '28x28 grayscale image',
        'output_classes': 10,
        'classes': [str(i) for i in range(10)]
    },
    'xgboost-sales-prediction': {
        'path': os.path.join(PROJECT_ROOT, 'models', 'pretrained', 'xgboost-sales-prediction', 'xgboost_sales_model.pkl'),
        'description': '基于XGBoost的电商销售预测模型',
        'input_features': '产品特征、店铺特征、销售历史、促销信息等',
        'output_type': '连续值销售额预测'
    }
}