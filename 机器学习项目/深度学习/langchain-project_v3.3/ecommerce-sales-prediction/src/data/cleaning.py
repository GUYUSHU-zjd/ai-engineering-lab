"""
数据清洗和预处理模块
负责加载、清洗和预处理电商数据集，为后续的特征工程和建模做准备
"""

import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# 设置显示选项
pd.set_option('display.max_columns', None)


def load_data(data_path):
    """
    加载所有相关数据集
    
    Args:
        data_path (str): 数据文件所在目录路径
        
    Returns:
        dict: 包含所有数据集的字典
    """
    datasets = {}
    
    # 加载客户数据
    datasets['customers'] = pd.read_csv(f'{data_path}/olist_customers_dataset.csv')
    
    # 加载地理位置数据
    datasets['geolocation'] = pd.read_csv(f'{data_path}/olist_geolocation_dataset.csv')
    
    # 加载订单项数据
    datasets['order_items'] = pd.read_csv(f'{data_path}/olist_order_items_dataset.csv')
    
    # 加载订单支付数据
    datasets['order_payments'] = pd.read_csv(f'{data_path}/olist_order_payments_dataset.csv')
    
    # 加载订单评论数据
    datasets['order_reviews'] = pd.read_csv(f'{data_path}/olist_order_reviews_dataset.csv')
    
    # 加载订单数据
    datasets['orders'] = pd.read_csv(f'{data_path}/olist_orders_dataset.csv')
    
    # 加载产品数据
    datasets['products'] = pd.read_csv(f'{data_path}/olist_products_dataset.csv')
    
    # 加载卖家数据
    datasets['sellers'] = pd.read_csv(f'{data_path}/olist_sellers_dataset.csv')
    
    # 加载产品类别翻译数据
    datasets['category_translation'] = pd.read_csv(f'{data_path}/product_category_name_translation.csv')
    
    return datasets


def clean_orders_data(orders_df):
    """
    清洗订单数据
    
    Args:
        orders_df (pd.DataFrame): 原始订单数据
        
    Returns:
        pd.DataFrame: 清洗后的订单数据
    """
    # 转换时间字段为datetime类型
    time_columns = ['order_purchase_timestamp', 'order_approved_at', 
                   'order_delivered_carrier_date', 'order_delivered_customer_date', 
                   'order_estimated_delivery_date']
    
    for col in time_columns:
        orders_df[col] = pd.to_datetime(orders_df[col])
    
    # 过滤掉状态为'unavailable'和'canceled'的订单
    orders_df = orders_df[~orders_df['order_status'].isin(['unavailable', 'canceled'])]
    
    return orders_df


def clean_order_items_data(order_items_df):
    """
    清洗订单项数据
    
    Args:
        order_items_df (pd.DataFrame): 原始订单项数据
        
    Returns:
        pd.DataFrame: 清洗后的订单项数据
    """
    # 转换shipping_limit_date为datetime类型
    order_items_df['shipping_limit_date'] = pd.to_datetime(order_items_df['shipping_limit_date'])
    
    return order_items_df


def clean_products_data(products_df):
    """
    清洗产品数据
    
    Args:
        products_df (pd.DataFrame): 原始产品数据
        
    Returns:
        pd.DataFrame: 清洗后的产品数据
    """
    # 填充缺失的产品类别名称
    products_df['product_category_name'].fillna('unknown', inplace=True)
    
    # 填充缺失的数值型特征为0
    numeric_columns = ['product_name_lenght', 'product_description_lenght', 
                      'product_photos_qty', 'product_weight_g', 
                      'product_length_cm', 'product_height_cm', 'product_width_cm']
    
    for col in numeric_columns:
        products_df[col].fillna(0, inplace=True)
        
    return products_df


def clean_order_reviews_data(order_reviews_df):
    """
    清洗订单评论数据
    
    Args:
        order_reviews_df (pd.DataFrame): 原始订单评论数据
        
    Returns:
        pd.DataFrame: 清洗后的订单评论数据
    """
    # 转换时间字段为datetime类型
    time_columns = ['review_creation_date', 'review_answer_timestamp']
    for col in time_columns:
        order_reviews_df[col] = pd.to_datetime(order_reviews_df[col])
    
    # 填充缺失的评论分数
    order_reviews_df['review_score'].fillna(0, inplace=True)
    
    return order_reviews_df


def clean_order_payments_data(order_payments_df):
    """
    清洗订单支付数据
    
    Args:
        order_payments_df (pd.DataFrame): 原始订单支付数据
        
    Returns:
        pd.DataFrame: 清洗后的订单支付数据
    """
    # 填充缺失值
    order_payments_df = order_payments_df.dropna(subset=['order_id', 'payment_value'])
    
    # 确保支付金额非负
    order_payments_df['payment_value'] = order_payments_df['payment_value'].apply(lambda x: max(0, x))
    
    return order_payments_df


def merge_datasets(datasets):
    """
    合并数据集以创建用于分析的主数据集
    
    Args:
        datasets (dict): 包含所有数据集的字典
        
    Returns:
        pd.DataFrame: 合并后的主数据集
    """
    # 先清洗需要清洗的数据集
    if 'order_reviews' in datasets:
        datasets['order_reviews'] = clean_order_reviews_data(datasets['order_reviews'])
        
    if 'order_payments' in datasets:
        datasets['order_payments'] = clean_order_payments_data(datasets['order_payments'])
    
    # 合并订单和订单项数据
    df = datasets['orders'].merge(datasets['order_items'], on='order_id', how='inner')
    
    # 合并产品数据
    df = df.merge(datasets['products'], on='product_id', how='left')
    
    # 合并客户数据
    df = df.merge(datasets['customers'], on='customer_id', how='left')
    
    # 合并支付数据以获取订单总金额
    payment_values = datasets['order_payments'].groupby('order_id')['payment_value'].sum().reset_index()
    df = df.merge(payment_values, on='order_id', how='left')
    
    return df


def create_weekly_sales(df):
    """
    创建每周销售额数据
    
    Args:
        df (pd.DataFrame): 合并后的主数据集
        
    Returns:
        pd.DataFrame: 每周销售额数据
    """
    # 提取购买日期的年和周信息
    df['order_purchase_year'] = df['order_purchase_timestamp'].dt.year
    df['order_purchase_week'] = df['order_purchase_timestamp'].dt.isocalendar().week
    
    # 计算每周销售额
    weekly_sales = df.groupby(['order_purchase_year', 'order_purchase_week'])['payment_value'].sum().reset_index()
    weekly_sales.rename(columns={'payment_value': 'weekly_sales'}, inplace=True)
    
    # 创建日期字段
    weekly_sales['year_week'] = weekly_sales['order_purchase_year'].astype(str) + '-W' + \
                               weekly_sales['order_purchase_week'].astype(str).str.zfill(2)
    
    # 转换为日期格式
    weekly_sales['week_start_date'] = pd.to_datetime(weekly_sales['year_week'] + '-1', format='%Y-W%U-%w')
    
    # 按时间排序
    weekly_sales = weekly_sales.sort_values('week_start_date').reset_index(drop=True)
    
    # 将year_week转换为category类型以供后续处理
    weekly_sales['year_week'] = weekly_sales['year_week'].astype('category')
    
    return weekly_sales


def clean_data_pipeline(data_path):
    """
    执行完整的数据清洗管道
    
    Args:
        data_path (str): 数据文件所在目录路径
        
    Returns:
        pd.DataFrame: 清洗后的每周销售额数据
    """
    print("开始数据清洗流程...")
    
    # 1. 加载数据
    print("1. 加载数据...")
    datasets = load_data(data_path)
    print(f"已加载 {len(datasets)} 个数据集")
    
    # 2. 清洗各个数据集
    print("2. 清洗订单数据...")
    datasets['orders'] = clean_orders_data(datasets['orders'])
    
    print("3. 清洗订单项数据...")
    datasets['order_items'] = clean_order_items_data(datasets['order_items'])
    
    print("4. 清洗产品数据...")
    datasets['products'] = clean_products_data(datasets['products'])
    
    # 3. 合并数据集
    print("5. 合并数据集...")
    merged_df = merge_datasets(datasets)
    
    # 4. 创建每周销售额数据
    print("6. 创建每周销售额数据...")
    weekly_sales_df = create_weekly_sales(merged_df)
    
    print("数据清洗完成!")
    return weekly_sales_df


if __name__ == "__main__":
    # 示例用法
    # weekly_sales_data = clean_data_pipeline('../../data')
    # print(weekly_sales_data.head())
    pass