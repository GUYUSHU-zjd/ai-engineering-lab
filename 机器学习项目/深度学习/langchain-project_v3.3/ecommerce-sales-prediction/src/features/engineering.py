"""
特征工程模块
负责从清洗后的数据中提取和构建特征，为模型训练做准备
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler


def detect_and_remove_outliers_iqr(df, column):
    """
    使用IQR方法检测和处理异常值
    
    Args:
        df (pd.DataFrame): 数据框
        column (str): 需要检测异常值的列名
        
    Returns:
        pd.DataFrame: 处理异常值后的数据框
    """
    Q1 = df[column].quantile(0.25)
    Q3 = df[column].quantile(0.75)
    IQR = Q3 - Q1
    
    # 定义异常值边界
    lower_bound = Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR
    
    # 统计异常值数量
    outliers = df[(df[column] < lower_bound) | (df[column] > upper_bound)]
    print(f"检测到 {len(outliers)} 个异常值 ({len(outliers)/len(df)*100:.2f}%)")
    
    # 使用边界值替换异常值而不是删除
    df[column] = np.clip(df[column], lower_bound, upper_bound)
    
    return df


def create_time_features(weekly_sales_df):
    """
    创建时间相关特征
    
    Args:
        weekly_sales_df (pd.DataFrame): 每周销售额数据
        
    Returns:
        pd.DataFrame: 添加时间特征后的数据
    """
    df = weekly_sales_df.copy()
    
    # 确保日期列存在
    if 'week_start_date' in df.columns:
        # 创建时间特征
        df['year'] = df['week_start_date'].dt.year
        df['month'] = df['week_start_date'].dt.month
        df['week_of_year'] = df['week_start_date'].dt.isocalendar().week
        df['quarter'] = df['week_start_date'].dt.quarter
        
        # 添加是否为年初/年末的特征
        df['is_year_start'] = (df['week_of_year'] <= 4).astype(int)
        df['is_year_end'] = (df['week_of_year'] >= 48).astype(int)
        
        # 添加是否为季度初/季度末的特征
        df['is_quarter_start'] = (df['week_of_year'].isin([1, 13, 26, 39])).astype(int)
        df['is_quarter_end'] = (df['week_of_year'].isin([12, 25, 38, 51])).astype(int)
        
        # 添加是否为月初/月末的特征（简化处理）
        df['is_month_start'] = (df['week_of_year'] % 4 == 1).astype(int)
        df['is_month_end'] = (df['week_of_year'] % 4 == 0).astype(int)
        
        # 创建周期性特征（使用sin/cos变换）
        df['month_sin'] = np.sin(2 * np.pi * df['month'] / 12)
        df['month_cos'] = np.cos(2 * np.pi * df['month'] / 12)
        df['week_sin'] = np.sin(2 * np.pi * df['week_of_year'] / 52)
        df['week_cos'] = np.cos(2 * np.pi * df['week_of_year'] / 52)
        
        # 添加节假日特征
        # 简化的节假日特征（可以根据实际需要扩展）
        df['is_christmas_season'] = ((df['week_of_year'] >= 50) | (df['week_of_year'] <= 2)).astype(int)
        df['is_summer_season'] = (df['month'].isin([6, 7, 8])).astype(int)
        
    return df


def create_lag_features(weekly_sales_df, lag_weeks=[1, 2, 3, 4]):
    """
    创建滞后特征（历史销售额）
    
    Args:
        weekly_sales_df (pd.DataFrame): 每周销售额数据
        lag_weeks (list): 滞后周数列表
        
    Returns:
        pd.DataFrame: 添加滞后特征后的数据
    """
    df = weekly_sales_df.copy()
    
    # 按日期排序
    df = df.sort_values('week_start_date').reset_index(drop=True)
    
    # 创建滞后特征
    for lag in lag_weeks:
        df[f'sales_lag_{lag}'] = df['weekly_sales'].shift(lag)
        
    return df


def create_rolling_features(weekly_sales_df, windows=[2, 4, 8]):
    """
    创建滚动统计特征
    
    Args:
        weekly_sales_df (pd.DataFrame): 每周销售额数据
        windows (list): 滚动窗口大小列表
        
    Returns:
        pd.DataFrame: 添加滚动统计特征后的数据
    """
    df = weekly_sales_df.copy()
    
    # 按日期排序
    df = df.sort_values('week_start_date').reset_index(drop=True)
    
    # 创建滚动统计特征
    for window in windows:
        df[f'sales_rolling_mean_{window}'] = df['weekly_sales'].rolling(window=window, min_periods=1).mean()
        df[f'sales_rolling_std_{window}'] = df['weekly_sales'].rolling(window=window, min_periods=1).std()
        
        # 添加滚动最大值和最小值特征
        df[f'sales_rolling_max_{window}'] = df['weekly_sales'].rolling(window=window).max()
        df[f'sales_rolling_min_{window}'] = df['weekly_sales'].rolling(window=window).min()
        
        # 添加滚动中位数特征
        df[f'sales_rolling_median_{window}'] = df['weekly_sales'].rolling(window=window).median()
        
    return df


def create_sales_trend_features(weekly_sales_df):
    """
    创建销售趋势特征
    
    Args:
        weekly_sales_df (pd.DataFrame): 每周销售额数据
        
    Returns:
        pd.DataFrame: 添加趋势特征后的数据
    """
    df = weekly_sales_df.copy()
    
    # 按日期排序
    df = df.sort_values('week_start_date').reset_index(drop=True)
    
    # 计算销售额的一阶差分（变化量）
    df['sales_diff'] = df['weekly_sales'].diff()
    
    # 计算销售额的增长率
    df['sales_growth_rate'] = df['weekly_sales'].pct_change()
    
    # 添加移动平均斜率特征
    df['sales_ma_slope_4'] = df['sales_rolling_mean_4'].diff()
    
    # 添加销售额与滚动均值的比值特征
    df['sales_to_ma_ratio_4'] = df['weekly_sales'] / (df['sales_rolling_mean_4'] + 1e-8)  # 避免除以零
    
    # 添加销售额的指数加权移动平均
    df['sales_ewm_4'] = df['weekly_sales'].ewm(span=4).mean()
    
    # 添加指数加权移动平均与当前值的比值
    df['sales_to_ewm_ratio_4'] = df['weekly_sales'] / df['sales_ewm_4']
    
    return df



def engineer_features(weekly_sales_df):
    """
    执行完整的特征工程管道
    
    Args:
        weekly_sales_df (pd.DataFrame): 清洗后的每周销售额数据
        
    Returns:
        pd.DataFrame: 包含所有特征的数据
    """
    print("开始特征工程流程...")
    print(f"输入数据形状: {weekly_sales_df.shape}")
    
    # 1. 异常值检测和处理
    print("1. 检测和处理异常值...")
    weekly_sales_df = detect_and_remove_outliers_iqr(weekly_sales_df, 'weekly_sales')
    
    # 2. 创建时间特征
    print("2. 创建时间特征...")
    df = create_time_features(weekly_sales_df)
    
    # 3. 创建滞后特征
    print("3. 创建滞后特征...")
    df = create_lag_features(df)
    
    # 4. 创建滚动统计特征
    print("4. 创建滚动统计特征...")
    df = create_rolling_features(df)
    
    # 5. 创建趋势特征
    print("5. 创建趋势特征...")
    df = create_sales_trend_features(df)
    
    print(f"特征工程后数据形状: {df.shape}")
    
    # 删除包含NaN的行（由于滞后和滚动统计特征产生）
    # 但要确保保留足够的数据
    original_shape = df.shape[0]
    df = df.dropna().reset_index(drop=True)
    new_shape = df.shape[0]
    
    print(f"删除NaN值前的数据量: {original_shape}")
    print(f"删除NaN值后的数据量: {new_shape}")
    print(f"删除的行数: {original_shape - new_shape}")
    
    # 添加额外检查，确保没有无穷大值
    df = df.replace([np.inf, -np.inf], np.nan)
    df = df.dropna().reset_index(drop=True)
    
    # 不再将year_week列转换为category类型，避免模型过度依赖单一特征
    # 而是使用已有的数值时间特征（year, week_of_year等）
    
    print("特征工程完成!")
    print(f"最终特征数量: {len(df.columns)}")
    print(f"最终数据量: {df.shape[0]}")
    
    # 如果数据量过少，给出警告
    if df.shape[0] < 10:
        print("警告：数据量过少，可能影响模型训练效果")
    
    return df


if __name__ == "__main__":
    # 示例用法
    # engineered_data = engineer_features(weekly_sales_data)
    # print(engineered_data.head())
    pass