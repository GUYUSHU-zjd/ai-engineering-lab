# This file is intentionally left empty for now.
# We need to see its content to fix the issue.
"""
特征工程模块测试文件
用于测试特征工程功能是否正常工作
"""

import sys
import os
import pandas as pd
import numpy as np

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from src.features.engineering import (
    create_time_features,
    create_lag_features,
    create_rolling_features,
    create_sales_trend_features,
    engineer_features
)


def create_sample_data():
    """创建示例数据用于测试"""
    # 创建时间序列数据
    dates = pd.date_range(start='2017-01-01', end='2018-12-31', freq='W')
    sales = np.random.normal(10000, 2000, len(dates))  # 随机销售额数据
    
    # 确保销售额为正数
    sales = np.abs(sales)
    
    df = pd.DataFrame({
        'week_start_date': dates,
        'weekly_sales': sales
    })
    
    return df


def test_time_features():
    """测试时间特征创建功能"""
    print("测试时间特征创建功能...")
    
    try:
        # 创建示例数据
        sample_data = create_sample_data()
        
        # 创建时间特征
        result = create_time_features(sample_data)
        
        # 检查是否添加了时间特征
        expected_columns = ['year', 'month', 'week_of_year', 'quarter', 
                           'month_sin', 'month_cos', 'week_sin', 'week_cos']
        
        for col in expected_columns:
            assert col in result.columns, f"缺少时间特征列: {col}"
            
        print("时间特征创建测试通过!")
        return True
    except Exception as e:
        print(f"时间特征创建测试失败: {e}")
        return False


def test_lag_features():
    """测试滞后特征创建功能"""
    print("测试滞后特征创建功能...")
    
    try:
        # 创建示例数据
        sample_data = create_sample_data()
        
        # 创建滞后特征
        result = create_lag_features(sample_data, lag_weeks=[1, 2, 3])
        
        # 检查是否添加了滞后特征
        expected_columns = ['sales_lag_1', 'sales_lag_2', 'sales_lag_3']
        
        for col in expected_columns:
            assert col in result.columns, f"缺少滞后特征列: {col}"
            
        print("滞后特征创建测试通过!")
        return True
    except Exception as e:
        print(f"滞后特征创建测试失败: {e}")
        return False


def test_rolling_features():
    """测试滚动统计特征创建功能"""
    print("测试滚动统计特征创建功能...")
    
    try:
        # 创建示例数据
        sample_data = create_sample_data()
        
        # 创建滚动统计特征
        result = create_rolling_features(sample_data, windows=[2, 4])
        
        # 检查是否添加了滚动统计特征
        expected_columns = ['sales_rolling_mean_2', 'sales_rolling_std_2',
                           'sales_rolling_mean_4', 'sales_rolling_std_4']
        
        for col in expected_columns:
            assert col in result.columns, f"缺少滚动统计特征列: {col}"
            
        print("滚动统计特征创建测试通过!")
        return True
    except Exception as e:
        print(f"滚动统计特征创建测试失败: {e}")
        return False


def test_trend_features():
    """测试趋势特征创建功能"""
    print("测试趋势特征创建功能...")
    
    try:
        # 创建示例数据
        sample_data = create_sample_data()
        
        # 先创建滚动特征（趋势特征依赖于滚动特征）
        # 使用更大的窗口以满足趋势特征的需求
        sample_data_with_rolling = create_rolling_features(sample_data, windows=[2, 4, 8])
        
        # 创建趋势特征
        result = create_sales_trend_features(sample_data_with_rolling)
        
        # 检查是否添加了趋势特征
        expected_columns = ['sales_diff', 'sales_growth_rate']
        
        for col in expected_columns:
            assert col in result.columns, f"缺少趋势特征列: {col}"
            
        # 验证趋势特征的数据质量
        # 销售额差值 (diff) 的第一行为 NaN 是正常的
        assert pd.isna(result['sales_diff'].iloc[0]), "sales_diff 第一行应为 NaN"
        assert not pd.isna(result['sales_diff'].iloc[1:]).any(), "sales_diff 后续行不应包含 NaN"
        
        # 销售额增长率 (growth_rate) 的第一行为 NaN 或 inf 是正常的
        assert pd.isna(result['sales_growth_rate'].iloc[0]) or np.isinf(result['sales_growth_rate'].iloc[0]), "sales_growth_rate 第一行应为 NaN 或 inf"
        assert not pd.isna(result['sales_growth_rate'].iloc[1:]).any(), "sales_growth_rate 后续行不应包含 NaN"
        assert not np.isinf(result['sales_growth_rate'].iloc[1:]).any(), "sales_growth_rate 后续行不应包含 inf"
        
        print("趋势特征创建测试通过!")
        return True
    except Exception as e:
        print(f"趋势特征创建测试失败: {e}")
        return False


def test_feature_engineering_pipeline():
    """测试完整的特征工程管道"""
    print("测试完整的特征工程管道...")
    
    try:
        # 创建示例数据
        sample_data = create_sample_data()
        
        # 执行完整的特征工程管道
        result = engineer_features(sample_data)
        
        # 检查结果
        assert len(result) > 0, "结果数据为空"
        assert 'weekly_sales' in result.columns, "缺少销售额列"
        assert len(result.columns) > 5, "特征数量不足"
        
        print(f"特征工程管道测试通过! 生成了 {len(result.columns)} 个特征")
        print("前5行数据:")
        print(result.head())
        return True
    except Exception as e:
        print(f"特征工程管道测试失败: {e}")
        return False


if __name__ == "__main__":
    print("开始特征工程测试...")
    
    # 运行各项测试
    tests = [
        test_time_features,
        test_lag_features,
        test_rolling_features,
        test_trend_features,
        test_feature_engineering_pipeline
    ]
    
    results = []
    for test in tests:
        results.append(test())
        print()
    
    # 统计测试结果
    passed = sum(results)
    total = len(results)
    
    print(f"测试完成: {passed}/{total} 通过")
    
    if passed == total:
        print("所有测试通过!")
    else:
        print("部分测试失败!")