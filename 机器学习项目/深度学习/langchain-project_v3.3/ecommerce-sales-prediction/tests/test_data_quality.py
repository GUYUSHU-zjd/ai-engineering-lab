"""
数据质量评估测试文件
用于详细评估清洗后数据的质量指标
"""

import sys
import os
import pandas as pd
import numpy as np

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from src.data.cleaning import clean_data_pipeline, load_data, clean_orders_data, \
                              clean_order_items_data, clean_products_data, merge_datasets, create_weekly_sales


def test_comprehensive_data_quality():
    """
    综合测试清洗后数据的质量
    包括完整性、一致性、准确性等多个维度的检查
    """
    print("=" * 50)
    print("综合数据质量测试")
    print("=" * 50)
    
    try:
        # 执行完整数据清洗流程
        print("1. 执行数据清洗流程...")
        weekly_sales_data = clean_data_pipeline('./data')
        
        # 1. 基本信息检查
        print("\n2. 基本信息检查:")
        print(f"   - 数据形状: {weekly_sales_data.shape}")
        print(f"   - 列名: {list(weekly_sales_data.columns)}")
        
        # 2. 完整性检查
        print("\n3. 数据完整性检查:")
        missing_values = weekly_sales_data.isnull().sum()
        total_missing = missing_values.sum()
        print(f"   - 总缺失值数量: {total_missing}")
        
        if total_missing > 0:
            print("   - 各列缺失值详情:")
            for col, missing_count in missing_values.items():
                if missing_count > 0:
                    print(f"     * {col}: {missing_count}")
        else:
            print("   - 无缺失值")
            
        # 3. 准确性检查
        print("\n4. 数据准确性检查:")
        # 检查销售额是否非负
        negative_sales = (weekly_sales_data['weekly_sales'] < 0).sum()
        print(f"   - 负销售额记录数: {negative_sales}")
        
        # 检查日期列
        if 'week_start_date' in weekly_sales_data.columns:
            print(f"   - 日期范围: {weekly_sales_data['week_start_date'].min()} 到 {weekly_sales_data['week_start_date'].max()}")
            
        # 检查年份和周数组合
        if 'order_purchase_year' in weekly_sales_data.columns and 'order_purchase_week' in weekly_sales_data.columns:
            year_week_combinations = weekly_sales_data[['order_purchase_year', 'order_purchase_week']].drop_duplicates()
            print(f"   - 唯一年周组合数: {len(year_week_combinations)}")
            
        # 4. 一致性检查
        print("\n5. 数据一致性检查:")
        # 检查重复行
        duplicates = weekly_sales_data.duplicated().sum()
        print(f"   - 重复行数: {duplicates}")
        
        # 5. 统计信息
        print("\n6. 销售额统计信息:")
        sales_stats = weekly_sales_data['weekly_sales'].describe()
        for stat_name, stat_value in sales_stats.items():
            print(f"   - {stat_name}: {stat_value:.2f}")
            
        # 6. 时间连续性检查
        print("\n7. 时间连续性检查:")
        if 'week_start_date' in weekly_sales_data.columns:
            date_range = pd.date_range(
                start=weekly_sales_data['week_start_date'].min(), 
                end=weekly_sales_data['week_start_date'].max(), 
                freq='W-MON'
            )
            actual_dates = set(weekly_sales_data['week_start_date'])
            missing_dates = set(date_range) - actual_dates
            extra_dates = actual_dates - set(date_range)
            
            print(f"   - 缺失的周数: {len(missing_dates)}")
            print(f"   - 额外的周数: {len(extra_dates)}")
            
        return True
        
    except Exception as e:
        print(f"综合数据质量测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_individual_dataset_quality():
    """
    测试各个原始数据集在清洗过程中的质量
    """
    print("\n" + "=" * 50)
    print("各数据集清洗质量测试")
    print("=" * 50)
    
    try:
        # 加载原始数据
        print("1. 加载原始数据...")
        datasets = load_data('./data')
        print(f"   - 成功加载 {len(datasets)} 个数据集")
        
        # 检查订单数据清洗
        print("\n2. 订单数据清洗检查:")
        original_orders = datasets['orders'].copy()
        cleaned_orders = clean_orders_data(original_orders)
        print(f"   - 原始订单数据形状: {original_orders.shape}")
        print(f"   - 清洗后订单数据形状: {cleaned_orders.shape}")
        
        # 检查过滤掉的状态
        unavailable_count = (original_orders['order_status'] == 'unavailable').sum()
        canceled_count = (original_orders['order_status'] == 'canceled').sum()
        print(f"   - 被过滤的'unavailable'订单数: {unavailable_count}")
        print(f"   - 被过滤的'canceled'订单数: {canceled_count}")
        
        # 检查时间字段转换
        time_columns = ['order_purchase_timestamp', 'order_approved_at', 
                       'order_delivered_carrier_date', 'order_delivered_customer_date', 
                       'order_estimated_delivery_date']
        datetime_converted = sum(pd.api.types.is_datetime64_any_dtype(cleaned_orders[col]) for col in time_columns)
        print(f"   - 成功转换为datetime类型的字段数: {datetime_converted}/{len(time_columns)}")
        
        # 检查订单项数据清洗
        print("\n3. 订单项数据清洗检查:")
        original_items = datasets['order_items'].copy()
        cleaned_items = clean_order_items_data(original_items)
        print(f"   - 原始订单项数据形状: {original_items.shape}")
        print(f"   - 清洗后订单项数据形状: {cleaned_items.shape}")
        
        # 检查shipping_limit_date转换
        is_datetime = pd.api.types.is_datetime64_any_dtype(cleaned_items['shipping_limit_date'])
        print(f"   - shipping_limit_date转换为datetime: {'是' if is_datetime else '否'}")
        
        # 检查产品数据清洗
        print("\n4. 产品数据清洗检查:")
        original_products = datasets['products'].copy()
        cleaned_products = clean_products_data(original_products)
        print(f"   - 原始产品数据形状: {original_products.shape}")
        print(f"   - 清洗后产品数据形状: {cleaned_products.shape}")
        
        # 检查缺失值填充
        unknown_categories = (cleaned_products['product_category_name'] == 'unknown').sum()
        print(f"   - 填充为'unknown'的产品类别数: {unknown_categories}")
        
        # 检查数值型字段填充
        numeric_columns = ['product_name_lenght', 'product_description_lenght', 
                          'product_photos_qty', 'product_weight_g', 
                          'product_length_cm', 'product_height_cm', 'product_width_cm']
        zero_filled_count = 0
        for col in numeric_columns:
            zero_count = (cleaned_products[col] == 0).sum()
            if zero_count > 0:
                zero_filled_count += 1
                print(f"   - {col}列填充了{zero_count}个零值")
                
        print(f"   - 总共填充零值的数值列数: {zero_filled_count}")
        
        return True
        
    except Exception as e:
        print(f"各数据集清洗质量测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_merged_data_quality():
    """
    测试合并后数据的质量
    """
    print("\n" + "=" * 50)
    print("合并数据质量测试")
    print("=" * 50)
    
    try:
        # 执行数据加载和清洗步骤
        print("1. 执行数据加载和清洗...")
        datasets = load_data('./data')
        datasets['orders'] = clean_orders_data(datasets['orders'])
        datasets['order_items'] = clean_order_items_data(datasets['order_items'])
        datasets['products'] = clean_products_data(datasets['products'])
        
        # 合并数据
        print("\n2. 合并数据集...")
        merged_df = merge_datasets(datasets)
        print(f"   - 合并后数据形状: {merged_df.shape}")
        
        # 检查关键字段的存在性
        key_columns = ['order_id', 'order_item_id', 'product_id', 'customer_id', 'payment_value']
        missing_columns = [col for col in key_columns if col not in merged_df.columns]
        if missing_columns:
            print(f"   - 缺失的关键字段: {missing_columns}")
        else:
            print("   - 所有关键字段都存在")
            
        # 检查订单ID的唯一性
        total_orders = len(merged_df)
        unique_orders = merged_df['order_id'].nunique()
        print(f"   - 总订单项数: {total_orders}")
        print(f"   - 唯一订单数: {unique_orders}")
        
        # 检查销售额统计
        if 'payment_value' in merged_df.columns:
            total_sales = merged_df['payment_value'].sum()
            avg_sales_per_item = merged_df['payment_value'].mean()
            print(f"   - 总销售额: {total_sales:.2f}")
            print(f"   - 平均每项销售额: {avg_sales_per_item:.2f}")
            
        return True
        
    except Exception as e:
        print(f"合并数据质量测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("开始数据质量评估测试...")
    
    # 运行各项测试
    success1 = test_comprehensive_data_quality()
    success2 = test_individual_dataset_quality()
    success3 = test_merged_data_quality()
    
    print("\n" + "=" * 50)
    if success1 and success2 and success3:
        print("所有数据质量测试通过!")
    else:
        print("部分数据质量测试失败!")
    print("=" * 50)