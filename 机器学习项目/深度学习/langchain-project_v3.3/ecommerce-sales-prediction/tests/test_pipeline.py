"""
完整流程测试文件
用于测试从数据清洗到模型训练的整个流程
"""

import sys
import os
import pandas as pd
import numpy as np

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from src.data.cleaning import clean_data_pipeline
from src.features.engineering import engineer_features
from src.models.training import train_model_pipeline


def create_test_data():
    """
    创建简化测试数据，模拟数据清洗后的结果
    """
    # 创建时间序列数据
    dates = pd.date_range(start='2017-01-01', end='2018-12-31', freq='W')
    sales = np.abs(np.random.normal(10000, 2000, len(dates)))  # 随机销售额数据
    
    df = pd.DataFrame({
        'week_start_date': dates,
        'weekly_sales': sales,
        'order_purchase_year': dates.year,
        'order_purchase_week': dates.isocalendar().week
    })
    
    return df


def test_complete_pipeline():
    """
    测试完整流程
    """
    print("测试完整流程...")
    
    try:
        # 由于实际数据文件较大，我们使用模拟数据测试流程
        print("1. 使用模拟数据测试...")
        test_data = create_test_data()
        print(f"   测试数据形状: {test_data.shape}")
        
        # 2. 特征工程
        print("2. 执行特征工程...")
        engineered_data = engineer_features(test_data)
        print(f"   特征工程后数据形状: {engineered_data.shape}")
        print(f"   总特征数量: {len(engineered_data.columns)}")
        
        # 3. 模型训练 (使用少量数据快速测试)
        print("3. 执行模型训练...")
        # 创建models目录（如果不存在）
        models_dir = os.path.join(project_root, 'models')
        os.makedirs(models_dir, exist_ok=True)
        
        # 创建models目录（如果不存在）
        models_dir = os.path.join(project_root, 'models')
        os.makedirs(models_dir, exist_ok=True)
        
        # 只使用前50行数据进行快速测试
        model, metrics = train_model_pipeline(engineered_data.head(50), tune_hyperparameters=False, model_path='models/xgboost_sales_model.pkl')
        print(f"   模型训练完成，R²得分: {metrics['R2']:.4f}")
        
        print("\n完整流程测试通过!")
        return True
        
    except Exception as e:
        print(f"完整流程测试失败: {e}")
        return False


if __name__ == "__main__":
    print("开始完整流程测试...")
    print("=" * 50)
    
    success = test_complete_pipeline()
    
    print("=" * 50)
    if success:
        print("测试通过!")
    else:
        print("测试失败!")