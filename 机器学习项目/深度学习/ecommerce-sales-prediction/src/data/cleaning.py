"""
数据清洗和预处理模块
负责加载、清洗和预处理电商数据集，为后续的特征工程和建模做准备
参考了多个优秀笔记本的最佳实践，包括数据质量检查、缺失值处理和异常值检测等
"""

import pandas as pd
import numpy as np
import warnings
import re
import matplotlib.pyplot as plt
import seaborn as sns
import os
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
    
    # 转换为绝对路径
    data_path = os.path.abspath(data_path)
    
    # 检查数据目录是否存在
    if not os.path.exists(data_path):
        # 尝试从当前文件位置构建路径（适用于项目结构固定的情况）
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        alternative_path = os.path.join(project_root, data_path)
        if os.path.exists(alternative_path):
            data_path = alternative_path
        else:
            raise FileNotFoundError(f"数据目录不存在: {data_path}\n请检查路径是否正确，或确认数据文件是否已下载。")
    
    # 检查必要的数据文件是否存在
    required_files = [
        'olist_customers_dataset.csv',
        'olist_geolocation_dataset.csv',
        'olist_order_items_dataset.csv',
        'olist_order_payments_dataset.csv',
        'olist_order_reviews_dataset.csv',
        'olist_orders_dataset.csv',
        'olist_products_dataset.csv',
        'olist_sellers_dataset.csv',
        'product_category_name_translation.csv'
    ]
    
    for file_name in required_files:
        file_path = os.path.join(data_path, file_name)
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"数据文件不存在: {file_path}")
    
    # 加载客户数据
    datasets['customers'] = pd.read_csv(os.path.join(data_path, 'olist_customers_dataset.csv'))
    
    # 加载地理位置数据
    datasets['geolocation'] = pd.read_csv(os.path.join(data_path, 'olist_geolocation_dataset.csv'))
    
    # 加载订单项数据
    datasets['order_items'] = pd.read_csv(os.path.join(data_path, 'olist_order_items_dataset.csv'))
    
    # 加载订单支付数据
    datasets['order_payments'] = pd.read_csv(os.path.join(data_path, 'olist_order_payments_dataset.csv'))
    
    # 加载订单评论数据
    datasets['order_reviews'] = pd.read_csv(os.path.join(data_path, 'olist_order_reviews_dataset.csv'))
    
    # 加载订单数据
    datasets['orders'] = pd.read_csv(os.path.join(data_path, 'olist_orders_dataset.csv'))
    
    # 加载产品数据
    datasets['products'] = pd.read_csv(os.path.join(data_path, 'olist_products_dataset.csv'))
    
    # 加载卖家数据
    datasets['sellers'] = pd.read_csv(os.path.join(data_path, 'olist_sellers_dataset.csv'))
    
    # 加载产品类别翻译数据
    datasets['category_translation'] = pd.read_csv(os.path.join(data_path, 'product_category_name_translation.csv'))
    
    return datasets


def validate_primary_key(data, key):
    """
    验证数据主键的唯一性
    
    Args:
        data (pd.DataFrame): 数据框
        key (str or list): 主键列名
        
    Returns:
        bool: 主键是否唯一
    """
    # 确保key是列表格式以便统一处理
    if isinstance(key, str):
        key = [key]
    
    # 检查列是否存在
    missing_cols = [col for col in key if col not in data.columns]
    if missing_cols:
        print(f"错误: 以下列在数据中不存在: {missing_cols}")
        return False
    
    result = data.duplicated(subset=key)
    if result.any():
        print(f"警告: 主键 {key} 不唯一，存在 {result.sum()} 个重复值")
        return False
    else:
        print(f"主键 {key} 验证通过，唯一性检查通过")
        return True


def check_missing_values(data):
    """
    检查数据中的缺失值
    
    Args:
        data (pd.DataFrame): 数据框
        
    Returns:
        pd.Series: 每列的缺失值数量
    """
    if isinstance(data, pd.DataFrame):
        missing_counts = data.isna().sum()
        missing_percent = (missing_counts / len(data)) * 100
        missing_info = pd.DataFrame({
            'Missing_Count': missing_counts,
            'Missing_Percent': missing_percent
        })
        return missing_info[missing_info['Missing_Count'] > 0]
    else:
        print("输入不是有效的数据框")
        return None


def plot_numeric_distributions(data, columns=None):
    """
    绘制数值型数据的分布图
    
    Args:
        data (pd.DataFrame): 数据框
        columns (list): 要绘制的列名列表，如果为None则绘制所有数值型列
    """
    if columns is None:
        numeric_data = data.select_dtypes(include=[np.number])
    else:
        numeric_data = data[columns]
    
    if numeric_data.empty:
        print("没有数值型数据可绘制")
        return
    
    n_cols = min(5, len(numeric_data.columns))
    n_rows = (len(numeric_data.columns) + n_cols - 1) // n_cols
    
    fig, axes = plt.subplots(n_rows, n_cols, figsize=(5*n_cols, 4*n_rows))
    axes = axes.flatten() if n_rows * n_cols > 1 else [axes]
    
    for i, col in enumerate(numeric_data.columns):
        if i < len(axes):
            axes[i].hist(numeric_data[col].dropna(), bins=50, color='steelblue', edgecolor='none')
            axes[i].set_title(f'{col}\n(缺失: {data[col].isna().sum()} 个值)', fontsize=10)
            axes[i].set_xlabel(col)
            axes[i].set_ylabel('频数')
    
    # 隐藏多余的子图
    for i in range(len(numeric_data.columns), len(axes)):
        axes[i].set_visible(False)
    
    plt.tight_layout()
    plt.show()


def plot_outliers_boxplot(data, columns=None):
    """
    使用箱线图检测数值型数据的异常值
    
    Args:
        data (pd.DataFrame): 数据框
        columns (list): 要绘制的列名列表，如果为None则绘制所有数值型列
    """
    if columns is None:
        numeric_data = data.select_dtypes(include=[np.number])
    else:
        numeric_data = data[columns]
    
    if numeric_data.empty:
        print("没有数值型数据可绘制")
        return
    
    n_cols = min(4, len(numeric_data.columns))
    n_rows = (len(numeric_data.columns) + n_cols - 1) // n_cols
    
    fig, axes = plt.subplots(n_rows, n_cols, figsize=(5*n_cols, 4*n_rows))
    axes = axes.flatten() if n_rows * n_cols > 1 else [axes]
    
    for i, col in enumerate(numeric_data.columns):
        if i < len(axes):
            axes[i].boxplot(numeric_data[col].dropna())
            axes[i].set_title(f'{col}', fontsize=10)
            axes[i].set_ylabel('值')
    
    # 隐藏多余的子图
    for i in range(len(numeric_data.columns), len(axes)):
        axes[i].set_visible(False)
    
    plt.tight_layout()
    plt.show()


def clean_text(text):
    """
    清理文本数据，处理巴西葡萄牙语中的特殊字符
    
    Args:
        text (str): 待清理的文本
        
    Returns:
        str: 清理后的文本
    """
    if pd.isna(text):
        return text
    
    # 转换为字符串
    text = str(text)
    
    # 替换巴西葡萄牙语特殊字符
    text = re.sub(r'ç', 'c', text)
    text = re.sub(r'[áãâ]', 'a', text)
    text = re.sub(r'[éê]', 'e', text)
    text = re.sub(r'[í]', 'i', text)
    text = re.sub(r'[óõô]', 'o', text)
    text = re.sub(r'[úü]', 'u', text)
    
    # 移除非字母和空格的字符
    text = re.sub(r'[^a-zA-Z\s]', '', text)
    
    # 去除首尾空格
    text = text.strip()
    
    return text


def clean_orders_data(orders_df):
    """
    清洗订单数据
    
    Args:
        orders_df (pd.DataFrame): 原始订单数据
        
    Returns:
        pd.DataFrame: 清洗后的订单数据
    """
    print("清洗订单数据...")
    
    # 验证主键唯一性
    validate_primary_key(orders_df, 'order_id')
    
    # 检查缺失值
    missing_info = check_missing_values(orders_df)
    if missing_info is not None and not missing_info.empty:
        print("订单数据缺失值情况:")
        print(missing_info)
    
    # 转换时间字段为datetime类型
    time_columns = ['order_purchase_timestamp', 'order_approved_at', 
                   'order_delivered_carrier_date', 'order_delivered_customer_date', 
                   'order_estimated_delivery_date']
    
    for col in time_columns:
        # 使用errors='coerce'处理无效日期，转换为NaT
        orders_df[col] = pd.to_datetime(orders_df[col], errors='coerce')
    
    # 检查时间字段异常值
    print("订单时间字段范围:")
    for col in time_columns:
        if orders_df[col].notna().any():
            print(f"  {col}: {orders_df[col].min()} 到 {orders_df[col].max()}")
    
    # 过滤掉状态为'unavailable'和'canceled'的订单
    original_count = len(orders_df)
    orders_df = orders_df[~orders_df['order_status'].isin(['unavailable', 'canceled'])]
    filtered_count = len(orders_df)
    print(f"过滤掉 {original_count - filtered_count} 个不可用或已取消的订单")
    
    return orders_df


def clean_order_items_data(order_items_df):
    """
    清洗订单项数据
    
    Args:
        order_items_df (pd.DataFrame): 原始订单项数据
        
    Returns:
        pd.DataFrame: 清洗后的订单项数据
    """
    print("清洗订单项数据...")
    
    # 验证主键唯一性
    validate_primary_key(order_items_df, ['order_id', 'order_item_id'])
    
    # 检查缺失值
    missing_info = check_missing_values(order_items_df)
    if missing_info is not None and not missing_info.empty:
        print("订单项数据缺失值情况:")
        print(missing_info)
    
    # 转换shipping_limit_date为datetime类型
    order_items_df['shipping_limit_date'] = pd.to_datetime(
        order_items_df['shipping_limit_date'], errors='coerce')
    
    return order_items_df


def clean_products_data(products_df):
    """
    清洗产品数据
    
    Args:
        products_df (pd.DataFrame): 原始产品数据
        
    Returns:
        pd.DataFrame: 清洗后的产品数据
    """
    print("清洗产品数据...")
    
    # 验证主键唯一性
    validate_primary_key(products_df, 'product_id')
    
    # 检查缺失值
    missing_info = check_missing_values(products_df)
    if missing_info is not None and not missing_info.empty:
        print("产品数据缺失值情况:")
        print(missing_info)
    
    # 填充缺失的产品类别名称
    products_df['product_category_name'].fillna('unknown', inplace=True)
    
    # 填充缺失的数值型特征为0
    numeric_columns = ['product_name_lenght', 'product_description_lenght', 
                      'product_photos_qty', 'product_weight_g', 
                      'product_length_cm', 'product_height_cm', 'product_width_cm']
    
    for col in numeric_columns:
        products_df[col].fillna(0, inplace=True)
        
    # 清理产品类别名称文本
    products_df['product_category_name'] = products_df['product_category_name'].apply(clean_text)
        
    return products_df


def clean_order_reviews_data(order_reviews_df):
    """
    清洗订单评论数据
    
    Args:
        order_reviews_df (pd.DataFrame): 原始订单评论数据
        
    Returns:
        pd.DataFrame: 清洗后的订单评论数据
    """
    print("清洗订单评论数据...")
    
    # 检查缺失值
    missing_info = check_missing_values(order_reviews_df)
    if missing_info is not None and not missing_info.empty:
        print("订单评论数据缺失值情况:")
        print(missing_info)
    
    # 转换时间字段为datetime类型
    time_columns = ['review_creation_date', 'review_answer_timestamp']
    for col in time_columns:
        order_reviews_df[col] = pd.to_datetime(order_reviews_df[col], errors='coerce')
    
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
    print("清洗订单支付数据...")
    
    # 检查缺失值
    missing_info = check_missing_values(order_payments_df)
    if missing_info is not None and not missing_info.empty:
        print("订单支付数据缺失值情况:")
        print(missing_info)
    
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
    print("合并数据集...")
    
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
    
    print(f"合并后数据形状: {df.shape}")
    return df


def create_weekly_sales(df):
    """
    创建每周销售额数据
    
    Args:
        df (pd.DataFrame): 合并后的主数据集
        
    Returns:
        pd.DataFrame: 每周销售额数据
    """
    print("创建每周销售额数据...")
    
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
    
    print(f"每周销售额数据形状: {weekly_sales.shape}")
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