"""
特征工程模块
负责从清洗后的数据中提取和构建特征，为模型训练做准备
整合了参考笔记本中的优秀实践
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
    
    # 添加异常值标识列，而非直接删除或替换
    df['is_outlier'] = ((df[column] < lower_bound) | (df[column] > upper_bound)).astype(int)
    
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
        df['day_of_year'] = df['week_start_date'].dt.dayofyear
        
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
        df['day_of_year_sin'] = np.sin(2 * np.pi * df['day_of_year'] / 365)
        df['day_of_year_cos'] = np.cos(2 * np.pi * df['day_of_year'] / 365)
        
        # 添加节假日特征（巴西主要节日）
        brazil_holidays = [
            '01-01',  # 元旦
            '04-21',  # Tiradentes节
            '05-01',  # 劳动节
            '09-07',  # 独立日
            '10-12',  # Nossa Senhora Aparecida节
            '11-02',  # 亡灵节
            '11-15',  # 共和国节
            '12-25'   # 圣诞节
        ]
        
        df['is_brazil_holiday'] = (
            df['week_start_date'].dt.strftime('%m-%d').isin(brazil_holidays)
        ).astype(int)
        
        # 圣诞节购物季
        df['is_christmas_season'] = ((df['week_of_year'] >= 48) | (df['week_of_year'] <= 1)).astype(int)
        
        # 黑色星期五时期
        df['is_black_friday_period'] = (df['week_of_year'].isin([46, 47, 48])).astype(int)
        
        # 夏季时期（南半球夏季）
        df['is_summer'] = (df['month'].isin([12, 1, 2])).astype(int)
        
        # 冬季时期
        df['is_winter'] = (df['month'].isin([6, 7, 8])).astype(int)
        
        # 季节性特征（南半球）
        df['season_spring'] = (df['month'].isin([9, 10, 11])).astype(int)  # 春季
        df['season_summer'] = (df['month'].isin([12, 1, 2])).astype(int)   # 夏季
        df['season_autumn'] = (df['month'].isin([3, 4, 5])).astype(int)    # 秋季
        df['season_winter'] = (df['month'].isin([6, 7, 8])).astype(int)    # 冬季
        
    return df


def create_lag_features(weekly_sales_df, lag_weeks=None):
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
    
    # 根据数据长度动态调整滞后周期
    if lag_weeks is None:
        data_length = len(df)
        if data_length < 20:
            lag_weeks = [1, 2, 3, 4]  # 小数据集使用较小滞后周期
        elif data_length < 50:
            lag_weeks = [1, 2, 3, 4, 8]  # 中等数据集
        else:
            lag_weeks = [1, 2, 3, 4, 8, 12]  # 大数据集使用全部滞后周期
    
    # 创建滞后特征
    for lag in lag_weeks:
        df[f'sales_lag_{lag}'] = df['weekly_sales'].shift(lag)
        
    # 添加滞后比率特征（仅对较小的滞后周期）
    ratio_lags = [lag for lag in lag_weeks if lag <= 4]
    for lag in ratio_lags:
        df[f'sales_lag_ratio_{lag}'] = (
            df['weekly_sales'] / (df[f'sales_lag_{lag}'] + 1e-8)
        )
        
    return df


def create_rolling_features(weekly_sales_df, windows=None):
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
    
    # 根据数据长度动态调整窗口大小
    if windows is None:
        data_length = len(df)
        if data_length < 20:
            windows = [2, 4]  # 小数据集使用较小窗口
        elif data_length < 50:
            windows = [2, 4, 8]  # 中等数据集
        else:
            windows = [2, 4, 8, 12]  # 大数据集使用全部窗口
    
    # 创建滚动统计特征
    for window in windows:
        # 确保窗口大小不超过数据长度
        actual_window = min(window, len(df))
        min_periods = max(1, actual_window // 2)  # 至少需要一半的数据点
        
        df[f'sales_rolling_mean_{window}'] = df['weekly_sales'].rolling(
            window=actual_window, min_periods=min_periods).mean()
        df[f'sales_rolling_std_{window}'] = df['weekly_sales'].rolling(
            window=actual_window, min_periods=min_periods).std()
        
        # 添加滚动最大值和最小值特征
        df[f'sales_rolling_max_{window}'] = df['weekly_sales'].rolling(
            window=actual_window, min_periods=min_periods).max()
        df[f'sales_rolling_min_{window}'] = df['weekly_sales'].rolling(
            window=actual_window, min_periods=min_periods).min()
        
        # 添加滚动中位数特征
        df[f'sales_rolling_median_{window}'] = df['weekly_sales'].rolling(
            window=actual_window, min_periods=min_periods).median()
        
        # 对于较大的窗口，有条件地添加偏度和峰度
        if actual_window >= 4:
            df[f'sales_rolling_skew_{window}'] = df['weekly_sales'].rolling(
                window=actual_window, min_periods=min_periods).skew()
            if actual_window >= 5:
                df[f'sales_rolling_kurt_{window}'] = df['weekly_sales'].rolling(
                    window=actual_window, min_periods=min_periods).kurt()
        
        # 添加滚动变异系数（标准差/均值）
        df[f'sales_rolling_cv_{window}'] = (
            df[f'sales_rolling_std_{window}'] / (df[f'sales_rolling_mean_{window}'] + 1e-8)
        )
        
        # 添加滚动变化率
        df[f'sales_rolling_change_{window}'] = df['weekly_sales'].pct_change(periods=window)
        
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
    
    # 根据数据长度动态调整特征计算
    data_length = len(df)
    
    # 计算销售额的一阶差分（变化量）
    df['sales_diff'] = df['weekly_sales'].diff()
    
    # 计算销售额的二阶差分（仅在数据足够时）
    if data_length > 5:
        df['sales_diff2'] = df['sales_diff'].diff()
    
    # 计算销售额的增长率
    df['sales_growth_rate'] = df['weekly_sales'].pct_change()
    
    # 计算对数收益率
    df['log_return'] = np.log(df['weekly_sales'] / (df['weekly_sales'].shift(1) + 1e-8))
    
    # 添加移动平均斜率特征（根据数据长度动态调整窗口）
    if data_length >= 8:
        df['sales_ma_slope_4'] = df['sales_rolling_mean_4'].diff()
    if data_length >= 16:
        df['sales_ma_slope_8'] = df['sales_rolling_mean_8'].diff()
    
    # 添加销售额与滚动均值的比值特征
    if data_length >= 8:
        df['sales_to_ma_ratio_4'] = df['weekly_sales'] / (df['sales_rolling_mean_4'] + 1e-8)
    if data_length >= 12:
        df['sales_to_ma_ratio_8'] = df['weekly_sales'] / (df['sales_rolling_mean_8'] + 1e-8)
    
    # 添加销售额的指数加权移动平均
    if data_length >= 8:
        df['sales_ewm_4'] = df['weekly_sales'].ewm(span=min(4, data_length//3)).mean()
    if data_length >= 12:
        df['sales_ewm_8'] = df['weekly_sales'].ewm(span=min(8, data_length//2)).mean()
    
    # 添加指数加权移动平均与当前值的比值
    if data_length >= 8:
        df['sales_to_ewm_ratio_4'] = df['weekly_sales'] / (df['sales_ewm_4'] + 1e-8)
    if data_length >= 12:
        df['sales_to_ewm_ratio_8'] = df['weekly_sales'] / (df['sales_ewm_8'] + 1e-8)
    
    # 添加价格动量指标（类似RSI）
    delta = df['weekly_sales'].diff()
    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)
    
    # 根据数据长度动态调整RSI窗口
    rsi_window = min(14, max(5, data_length // 3))
    avg_gain = gain.rolling(window=rsi_window, min_periods=rsi_window//2).mean()
    avg_loss = loss.rolling(window=rsi_window, min_periods=rsi_window//2).mean()
    
    rs = avg_gain / (avg_loss + 1e-8)
    df['rsi'] = 100 - (100 / (1 + rs))
    
    # 添加MACD指标
    if data_length >= 26:
        exp1 = df['weekly_sales'].ewm(span=12).mean()
        exp2 = df['weekly_sales'].ewm(span=26).mean()
        df['macd'] = exp1 - exp2
        df['macd_signal'] = df['macd'].ewm(span=9).mean()
        df['macd_histogram'] = df['macd'] - df['macd_signal']
    
    return df


def create_statistical_features(weekly_sales_df):
    """
    创建统计特征
    
    Args:
        weekly_sales_df (pd.DataFrame): 每周销售额数据
        
    Returns:
        pd.DataFrame: 添加统计特征后的数据
    """
    df = weekly_sales_df.copy()
    
    # 按日期排序
    df = df.sort_values('week_start_date').reset_index(drop=True)
    
    data_length = len(df)
    
    # 添加累积特征
    df['cumulative_sales'] = df['weekly_sales'].cumsum()
    df['cumulative_avg'] = df['cumulative_sales'] / (df.index + 1)
    
    # 添加同比和环比增长（根据数据长度动态调整）
    if data_length > 8:
        df['mom_growth'] = df['weekly_sales'].pct_change(periods=min(4, data_length//4))  # 月度环比
    if data_length > 20:
        df['yoy_growth'] = df['weekly_sales'].pct_change(periods=min(12, data_length//2))  # 年度同比
    
    # 添加过去一段时间的增长趋势
    if data_length > 6:
        trend_window = min(4, data_length//2)
        df['trend_4w'] = df['weekly_sales'].rolling(window=trend_window, min_periods=trend_window//2).apply(
            lambda x: np.polyfit(range(len(x)), x, 1)[0] if len(x) > 1 else 0, 
            raw=False
        )
    
    if data_length > 12:
        trend_window = min(8, data_length//2)
        df['trend_8w'] = df['weekly_sales'].rolling(window=trend_window, min_periods=trend_window//2).apply(
            lambda x: np.polyfit(range(len(x)), x, 1)[0] if len(x) > 1 else 0, 
            raw=False
        )
    
    # 添加波动率特征
    if data_length > 10:
        df['volatility_4w'] = df['weekly_sales'].rolling(window=4, min_periods=2).std()
    if data_length > 20:
        df['volatility_12w'] = df['weekly_sales'].rolling(window=12, min_periods=6).std()
    
    # 添加偏度和峰度
    if data_length > 10:
        df['skewness_8w'] = df['weekly_sales'].rolling(window=8, min_periods=4).skew()
    if data_length > 20:
        df['kurtosis_12w'] = df['weekly_sales'].rolling(window=12, min_periods=6).kurt()
    
    return df


def create_customer_behavior_features(weekly_sales_df):
    """
    创建客户行为特征（参考笔记本中的实践）
    
    Args:
        weekly_sales_df (pd.DataFrame): 每周销售额数据
        
    Returns:
        pd.DataFrame: 添加客户行为特征后的数据
    """
    df = weekly_sales_df.copy()
    
    # 按日期排序
    df = df.sort_values('week_start_date').reset_index(drop=True)
    
    data_length = len(df)
    
    # 客户购买频率特征
    if data_length > 4:
        df['purchase_frequency'] = df['weekly_sales'].rolling(window=min(4, data_length), min_periods=1).count()
    
    if data_length > 12:
        df['purchase_frequency_12w'] = df['weekly_sales'].rolling(window=min(12, data_length), min_periods=1).count()
    
    # 客户购买金额特征
    if data_length > 4:
        df['avg_purchase_amount_4w'] = df['weekly_sales'].rolling(window=min(4, data_length), min_periods=1).mean()
    
    if data_length > 12:
        df['avg_purchase_amount_12w'] = df['weekly_sales'].rolling(window=min(12, data_length), min_periods=1).mean()
    
    # 客户忠诚度特征（基于连续购买周数）
    df['consecutive_purchase_weeks'] = 0
    consecutive_weeks = 0
    
    for i in range(len(df)):
        if df.loc[i, 'weekly_sales'] > 0:
            consecutive_weeks += 1
        else:
            consecutive_weeks = 0
        df.loc[i, 'consecutive_purchase_weeks'] = consecutive_weeks
    
    return df


def create_advanced_time_features(weekly_sales_df):
    """
    创建高级时间特征（参考笔记本中的实践）
    
    Args:
        weekly_sales_df (pd.DataFrame): 每周销售额数据
        
    Returns:
        pd.DataFrame: 添加高级时间特征后的数据
    """
    df = weekly_sales_df.copy()
    
    # 确保日期列存在
    if 'week_start_date' in df.columns:
        # 创建更精细的时间特征
        df['day_of_week'] = df['week_start_date'].dt.dayofweek
        df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
        
        # 工作日特征
        df['is_weekday'] = (df['day_of_week'] < 5).astype(int)
        
        # 特定月份特征
        df['is_january'] = (df['month'] == 1).astype(int)
        df['is_december'] = (df['month'] == 12).astype(int)
        
        # 特定季度特征
        df['is_q1'] = (df['quarter'] == 1).astype(int)
        df['is_q4'] = (df['quarter'] == 4).astype(int)
        
        # 特定星期特征
        df['is_monday'] = (df['day_of_week'] == 0).astype(int)
        df['is_friday'] = (df['day_of_week'] == 4).astype(int)
        
        # 月中特征
        df['is_mid_month'] = ((df['week_of_year'] % 4 == 2) | (df['week_of_year'] % 4 == 3)).astype(int)
        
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
    df = detect_and_remove_outliers_iqr(weekly_sales_df, 'weekly_sales')
    
    # 2. 创建时间特征
    print("2. 创建时间特征...")
    df = create_time_features(df)
    
    # 3. 创建滞后特征
    print("3. 创建滞后特征...")
    df = create_lag_features(df)
    
    # 4. 创建滚动统计特征
    print("4. 创建滚动统计特征...")
    df = create_rolling_features(df)
    
    # 5. 创建趋势特征
    print("5. 创建趋势特征...")
    df = create_sales_trend_features(df)
    
    # 6. 创建统计特征
    print("6. 创建统计特征...")
    df = create_statistical_features(df)
    
    # 7. 创建客户行为特征
    print("7. 创建客户行为特征...")
    df = create_customer_behavior_features(df)
    
    # 8. 创建高级时间特征
    print("8. 创建高级时间特征...")
    df = create_advanced_time_features(df)
    
    print(f"特征工程后数据形状: {df.shape}")
    
    # 删除包含NaN的行，但使用更宽松的策略
    original_shape = df.shape[0]
    
    # 先处理无穷大值
    df = df.replace([np.inf, -np.inf], np.nan)
    
    # 根据数据量采用不同的处理策略
    if original_shape < 30:
        # 对于小数据集，只删除完全为空的行
        df = df.dropna(how='all').reset_index(drop=True)
        # 对于关键特征缺失的行也删除
        critical_columns = ['weekly_sales', 'week_start_date']
        df = df.dropna(subset=critical_columns).reset_index(drop=True)
    else:
        # 对于大数据集，可以更严格地删除缺失值
        df = df.dropna().reset_index(drop=True)
    
    new_shape = df.shape[0]
    
    print(f"删除NaN值前的数据量: {original_shape}")
    print(f"删除NaN值后的数据量: {new_shape}")
    print(f"删除的行数: {original_shape - new_shape}")
    
    # 不再将year_week列转换为category类型，避免模型过度依赖单一特征
    # 而是使用已有的数值时间特征（year, week_of_year等）
    
    print("特征工程完成!")
    print(f"最终特征数量: {len(df.columns)}")
    print(f"最终数据量: {df.shape[0]}")
    
    # 如果数据量过少，给出警告
    if df.shape[0] < 5:
        print("警告：数据量过少，可能影响模型训练效果")
    elif df.shape[0] < 10:
        print("提示：数据量较少，建议增加更多历史数据以提高模型效果")
    
    return df


if __name__ == "__main__":
    # 示例用法
    # engineered_data = engineer_features(weekly_sales_data)
    # print(engineered_data.head())
    pass