"""
数据清洗模块测试文件
用于测试数据清洗功能是否正常工作
"""

import sys
import os

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from src.data.cleaning import clean_data_pipeline


def test_data_loading():
    """测试数据加载功能"""
    print("测试数据加载功能...")
    
    # 执行数据清洗管道
    try:
        weekly_sales_data = clean_data_pipeline('../data')
        print("数据清洗管道执行成功!")
        print(f"清洗后的数据形状: {weekly_sales_data.shape}")
        print("前5行数据:")
        print(weekly_sales_data.head())
        print("\n数据列名:")
        print(weekly_sales_data.columns.tolist())
        return True
    except Exception as e:
        print(f"数据清洗过程中出现错误: {e}")
        return False


def test_data_quality():
    """测试清洗后数据的质量"""
    print("\n测试数据质量...")
    
    try:
        weekly_sales_data = clean_data_pipeline('../data')
        
        # 检查是否有缺失值
        missing_values = weekly_sales_data.isnull().sum().sum()
        print(f"缺失值数量: {missing_values}")
        
        # 检查数据形状
        print(f"数据形状: {weekly_sales_data.shape}")
        
        # 检查销售额列是否存在负值
        negative_sales = (weekly_sales_data['weekly_sales'] < 0).sum()
        print(f"负销售额记录数: {negative_sales}")
        
        # 检查日期范围
        if 'week_start_date' in weekly_sales_data.columns:
            min_date = weekly_sales_data['week_start_date'].min()
            max_date = weekly_sales_data['week_start_date'].max()
            print(f"数据时间范围: {min_date} 到 {max_date}")
        
        return True
    except Exception as e:
        print(f"数据质量测试过程中出现错误: {e}")
        return False


if __name__ == "__main__":
    print("开始数据清洗测试...")
    
    # 运行测试
    success1 = test_data_loading()
    success2 = test_data_quality()
    
    if success1 and success2:
        print("\n所有测试通过!")
    else:
        print("\n部分测试失败!")