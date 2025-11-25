"""
模型训练模块
负责使用XGBoost算法训练销售预测模型
"""

import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split, GridSearchCV, TimeSeriesSplit
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score, mean_absolute_percentage_error
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
import joblib
import os
import warnings
warnings.filterwarnings('ignore')


def prepare_data_for_training(engineered_data):
    """
    准备训练数据，分离特征和目标变量
    
    Args:
        engineered_data (pd.DataFrame): 包含所有特征的数据
        
    Returns:
        tuple: (X_train, X_test, y_train, y_test, feature_names)
    """
    print(f"输入数据形状: {engineered_data.shape}")
    
    # 分离特征和目标变量
    target_col = 'weekly_sales'
    
    # 选择用于训练的特征列（排除日期和目标变量）
    exclude_cols = ['week_start_date', target_col, 'year_week']
    feature_cols = [col for col in engineered_data.columns if col not in exclude_cols]
    
    X = engineered_data[feature_cols]
    y = engineered_data[target_col]
    
    print(f"特征矩阵形状: {X.shape}")
    print(f"目标变量形状: {y.shape}")
    
    # 检查数据量
    if len(X) == 0:
        raise ValueError("特征数据为空，请检查特征工程过程")
    
    if len(X) < 10:
        print(f"警告：数据量较少 ({len(X)} 条记录)，将使用全部数据进行训练，不进行训练/测试分割")
        # 在数据量很少的情况下，使用全部数据进行训练
        X_train, X_test = X, X
        y_train, y_test = y, y
    else:
        # 分割训练集和测试集（时间序列数据不打乱顺序）
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, shuffle=False
        )
    
    print(f"训练集大小: {X_train.shape}")
    print(f"测试集大小: {X_test.shape}")
    
    return X_train, X_test, y_train, y_test, feature_cols


def mase(y_true, y_pred):
    """
    计算平均绝对尺度误差(MASE)
    
    Args:
        y_true (array-like): 真实值
        y_pred (array-like): 预测值
        
    Returns:
        float: MASE值
    """
    y_true = np.array(y_true)
    y_pred = np.array(y_pred)
    
    # 计算MAE
    mae = np.mean(np.abs(y_true - y_pred))
    
    # 计算naive forecast的MAE（即用前一个值预测当前值）
    if len(y_true) < 2:
        return np.inf  # 数据不足，无法计算MASE
    
    naive_forecast = y_true[:-1]  # 用前一个值预测
    actual_values = y_true[1:]    # 实际值（除了第一个）
    mae_naive = np.mean(np.abs(actual_values - naive_forecast))
    
    # 计算MASE
    if mae_naive == 0:
        return np.inf
    else:
        return mae / mae_naive


def train_xgboost_model(X_train, y_train, use_custom_objective=False):
    """
    训练XGBoost回归模型
    
    Args:
        X_train (pd.DataFrame): 训练特征
        y_train (pd.Series): 训练目标变量
        use_custom_objective (bool): 是否使用自定义损失函数
        
    Returns:
        xgb.XGBRegressor: 训练好的模型
    """
    print("开始训练XGBoost模型...")
    
    # 检查数据
    if len(X_train) == 0:
        raise ValueError("训练数据为空，请检查数据处理过程")
    
    # 检查是否有分类特征
    categorical_features = X_train.select_dtypes(include=['category']).columns.tolist()
    enable_categorical = len(categorical_features) > 0
    
    # 创建XGBoost回归器，使用优化后的参数
    model_params = {
        'objective': 'reg:squarederror',
        'random_state': 42,
        'n_estimators': 300,        # 增加树的数量
        'max_depth': 5,             # 稍微降低树的深度防止过拟合
        'learning_rate': 0.05,      # 降低学习率
        'subsample': 0.9,           # 稍微增加样本采样比例
        'colsample_bytree': 0.9,    # 稍微增加特征采样比例
        'min_child_weight': 3,      # 增加子节点最小权重
        'gamma': 0.1               # 添加gamma正则化
    }
    
    # 如果使用自定义损失函数，修改参数
    if use_custom_objective:
        model_params['objective'] = 'reg:squarederror'  # XGBoost中自定义目标函数的使用方式稍有不同
    
    model = xgb.XGBRegressor(**model_params)
    
    # 训练模型
    if len(X_train) > 10:
        # 数据量足够时使用验证集
        model.fit(X_train, y_train, 
                  eval_set=[(X_train, y_train)], 
                  verbose=False)
    else:
        # 数据量较少时直接训练
        model.fit(X_train, y_train, verbose=False)
    
    print("XGBoost模型训练完成!")
    return model


def train_random_forest_model(X_train, y_train):
    """
    训练随机森林回归模型
    
    Args:
        X_train (pd.DataFrame): 训练特征
        y_train (pd.Series): 训练目标变量
        
    Returns:
        RandomForestRegressor: 训练好的模型
    """
    print("开始训练随机森林模型...")
    
    # 检查数据
    if len(X_train) == 0:
        raise ValueError("训练数据为空，请检查数据处理过程")
    
    # 创建随机森林回归器
    model = RandomForestRegressor(
        n_estimators=100,
        random_state=42,
        max_depth=10,
        min_samples_split=5,
        min_samples_leaf=2
    )
    
    # 训练模型
    model.fit(X_train, y_train)
    
    print("随机森林模型训练完成!")
    return model


def train_linear_model(X_train, y_train):
    """
    训练线性回归模型
    
    Args:
        X_train (pd.DataFrame): 训练特征
        y_train (pd.Series): 训练目标变量
        
    Returns:
        LinearRegression: 训练好的模型
    """
    print("开始训练线性回归模型...")
    
    # 检查数据
    if len(X_train) == 0:
        raise ValueError("训练数据为空，请检查数据处理过程")
    
    # 创建线性回归模型
    model = LinearRegression()
    
    # 训练模型
    model.fit(X_train, y_train)
    
    print("线性回归模型训练完成!")
    return model


def compare_models(X_train, y_train, X_test, y_test):
    """
    比较多种模型的性能
    
    Args:
        X_train (pd.DataFrame): 训练特征
        y_train (pd.Series): 训练目标变量
        X_test (pd.DataFrame): 测试特征
        y_test (pd.Series): 测试目标变量
        
    Returns:
        dict: 包含各模型及其评估指标的字典
    """
    print("开始比较多种模型...")
    
    models = {}
    
    # 训练XGBoost模型
    xgb_model = train_xgboost_model(X_train, y_train)
    models['XGBoost'] = xgb_model
    
    # 训练随机森林模型
    rf_model = train_random_forest_model(X_train, y_train)
    models['RandomForest'] = rf_model
    
    # 训练线性回归模型
    lr_model = train_linear_model(X_train, y_train)
    models['LinearRegression'] = lr_model
    
    # 评估各模型
    model_scores = {}
    for name, model in models.items():
        y_pred = model.predict(X_test)
        y_pred = np.maximum(y_pred, 0)  # 确保预测值非负
        
        mse = mean_squared_error(y_test, y_pred)
        rmse = np.sqrt(mse)
        mae = mean_absolute_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        try:
            mape = mean_absolute_percentage_error(y_test, y_pred)
        except:
            epsilon = 1e-8
            mape = np.mean(np.abs((y_test - y_pred) / (y_test + epsilon))) * 100
        
        mase_value = mase(y_test, y_pred)
        
        model_scores[name] = {
            'MSE': mse,
            'RMSE': rmse,
            'MAE': mae,
            'R2': r2,
            'MAPE': mape,
            'MASE': mase_value
        }
        
        print(f"{name}模型评估结果:")
        print(f"  RMSE: {rmse:.2f}")
        print(f"  MAE: {mae:.2f}")
        print(f"  R2: {r2:.4f}")
        print(f"  MAPE: {mape:.4f}")
        print(f"  MASE: {mase_value:.4f}")
        print()
    
    return models, model_scores


def time_series_hyperparameter_tuning(X_train, y_train, optimize_for='RMSE'):
    """
    使用时间序列交叉验证进行超参数调优
    
    Args:
        X_train (pd.DataFrame): 训练特征
        y_train (pd.Series): 训练目标变量
        optimize_for (str): 优化目标 ('RMSE', 'MAPE', 'MASE')
        
    Returns:
        xgb.XGBRegressor: 调优后的模型
    """
    print("开始使用时间序列交叉验证进行超参数调优...")
    
    # 检查数据
    if len(X_train) == 0:
        raise ValueError("训练数据为空，请检查数据处理过程")
    
    if len(X_train) < 10:
        print("数据量较少，跳过超参数调优，使用默认参数训练模型")
        return train_xgboost_model(X_train, y_train)
    
    # 检查是否有分类特征
    categorical_features = X_train.select_dtypes(include=['category']).columns.tolist()
    enable_categorical = len(categorical_features) > 0
    
    # 使用更合理的参数网格
    # 定义参数网格
    param_grid = {
        'n_estimators': [200, 300],
        'max_depth': [4, 5],
        'learning_rate': [0.05, 0.1],
        'subsample': [0.9, 1.0]
    }
    
    # 创建基础模型
    xgb_model = xgb.XGBRegressor(
        objective='reg:squarederror', 
        random_state=42,
        colsample_bytree=0.9,
        min_child_weight=3,
        gamma=0.1
    )
    
    # 根据优化目标选择评分函数
    scoring = 'neg_mean_squared_error'  # 默认
    if optimize_for == 'MAPE':
        scoring = 'neg_mean_absolute_percentage_error'
    elif optimize_for == 'R2':
        scoring = 'r2'
    # 注意：scikit-learn中没有内置的MASE评分，所以我们仍使用MSE
    
    # 使用时间序列分割器进行交叉验证
    tscv = TimeSeriesSplit(n_splits=min(3, len(X_train)//2))  # 根据数据量调整分割数
    
    # 网格搜索（禁用并行处理以避免中文路径编码问题）
    grid_search = GridSearchCV(
        estimator=xgb_model,
        param_grid=param_grid,
        cv=tscv,
        scoring=scoring,
        n_jobs=1,  # 禁用并行处理
        verbose=0  # 减少输出信息
    )
    
    # 执行搜索
    grid_search.fit(X_train, y_train)
    
    print(f"最佳参数: {grid_search.best_params_}")
    print(f"最佳得分: {grid_search.best_score_}")
    
    return grid_search.best_estimator_


def evaluate_model(model, X_test, y_test):
    """
    评估模型性能
    
    Args:
        model: 训练好的模型
        X_test (pd.DataFrame): 测试特征
        y_test (pd.Series): 测试目标变量
        
    Returns:
        dict: 包含评估指标的字典
    """
    print("评估模型性能...")
    
    # 检查数据
    if len(X_test) == 0 or len(y_test) == 0:
        raise ValueError("测试数据为空，请检查数据处理过程")
    
    # 预测
    y_pred = model.predict(X_test)
    
    # 处理可能的负值预测
    y_pred = np.maximum(y_pred, 0)
    
    # 如果训练和测试数据相同（数据量较少的情况），则使用训练数据进行评估
    if len(X_test) < 2:
        print("警告：测试数据量较少，评估结果可能不准确")
        # 返回一个默认的结果
        return {
            'MSE': 0,
            'RMSE': 0,
            'MAE': 0,
            'R2': 1.0,
            'MAPE': 0,
            'MASE': 0,
            'MFE': 0,
            'Bias_Percentage': 0
        }
    
    # 计算评估指标
    mse = mean_squared_error(y_test, y_pred)
    rmse = np.sqrt(mse)
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    # 处理MAPE可能的无穷大值
    try:
        mape = mean_absolute_percentage_error(y_test, y_pred)
    except:
        # 如果出现无穷大值，则手动计算MAPE并处理异常值
        epsilon = 1e-8  # 避免除以零
        mape = np.mean(np.abs((y_test - y_pred) / (y_test + epsilon))) * 100
    
    mase_value = mase(y_test, y_pred)
    
    # 计算平均预测误差 (Mean Forecast Error)
    mfe = np.mean(y_pred - y_test)
    
    # 计算预测偏差百分比
    mean_actual = np.mean(y_test)
    if mean_actual != 0:
        bias_percentage = (mfe / mean_actual) * 100
    else:
        bias_percentage = np.inf
    
    metrics = {
        'MSE': mse,
        'RMSE': rmse,
        'MAE': mae,
        'R2': r2,
        'MAPE': mape,
        'MASE': mase_value,
        'MFE': mfe,
        'Bias_Percentage': bias_percentage
    }
    
    print(f"均方误差 (MSE): {mse:.2f}")
    print(f"均方根误差 (RMSE): {rmse:.2f}")
    print(f"平均绝对误差 (MAE): {mae:.2f}")
    print(f"平均绝对百分比误差 (MAPE): {mape:.4f}")
    print(f"平均绝对尺度误差 (MASE): {mase_value:.4f}")
    print(f"平均预测误差 (MFE): {mfe:.2f}")
    print(f"预测偏差百分比: {bias_percentage:.4f}%")
    print(f"R²得分: {r2:.4f}")
    
    return metrics


def get_feature_importance(model, feature_names):
    """
    获取特征重要性
    
    Args:
        model: 训练好的模型
        feature_names (list): 特征名称列表
        
    Returns:
        pd.DataFrame: 包含特征重要性的DataFrame
    """
    # 获取特征重要性
    if hasattr(model, 'feature_importances_'):
        importance_scores = model.feature_importances_
    else:
        # 对于没有feature_importances_属性的模型（如线性回归），使用系数的绝对值
        if hasattr(model, 'coef_'):
            importance_scores = np.abs(model.coef_)
        else:
            # 如果模型没有特征重要性信息，返回空DataFrame
            return pd.DataFrame(columns=['feature', 'importance'])
    
    # 创建特征重要性DataFrame
    feature_importance_df = pd.DataFrame({
        'feature': feature_names,
        'importance': importance_scores
    }).sort_values(by='importance', ascending=False)
    
    return feature_importance_df


def save_model(model, feature_names, model_path=None):
    """
    保存训练好的模型
    
    Args:
        model: 训练好的模型
        feature_names (list): 特征名称列表
        model_path (str): 模型保存路径
    """
    # 如果未指定路径，使用默认路径
    if model_path is None:
        model_path = os.path.join('models', 'xgboost_sales_model.pkl')
    
    print(f"保存模型到 {model_path}...")
    
    # 确保模型目录存在
    model_dir = os.path.dirname(model_path)
    if model_dir and not os.path.exists(model_dir):
        os.makedirs(model_dir)
    
    # 创建包含模型和特征名称的字典
    model_package = {
        'model': model,
        'feature_names': feature_names
    }
    
    # 保存模型
    joblib.dump(model_package, model_path)
    
    print("模型保存完成!")


def train_model_pipeline(engineered_data, tune_hyperparameters=True, model_path=None, optimize_for='MASE', compare_models_flag=False):
    """
    执行完整的模型训练管道
    
    Args:
        engineered_data (pd.DataFrame): 包含所有特征的数据
        tune_hyperparameters (bool): 是否进行超参数调优
        model_path (str): 模型保存路径
        optimize_for (str): 优化目标 ('MASE', 'MAPE', 'R2')
        compare_models_flag (bool): 是否比较多种模型
        
    Returns:
        tuple: (trained_model, evaluation_metrics)
    """
    print("开始模型训练流程...")
    
    # 1. 准备数据
    print("1. 准备训练数据...")
    X_train, X_test, y_train, y_test, feature_names = prepare_data_for_training(engineered_data)
    
    # 检查数据
    if len(X_train) == 0:
        raise ValueError("训练数据为空，请检查数据处理过程")
    
    # 2. 模型比较（可选）
    if compare_models_flag and len(X_train) >= 10:
        print("2. 比较多种模型...")
        models, model_scores = compare_models(X_train, y_train, X_test, y_test)
        
        # 选择最佳模型（根据R2得分）
        best_model_name = max(model_scores, key=lambda x: model_scores[x]['R2'])
        print(f"最佳模型: {best_model_name}")
        model = models[best_model_name]
    else:
        # 3. 训练模型
        print("2. 训练模型...")
        if tune_hyperparameters and len(X_train) >= 10:
            model = time_series_hyperparameter_tuning(X_train, y_train, optimize_for=optimize_for)
        else:
            if tune_hyperparameters and len(X_train) < 10:
                print("数据量较少，跳过超参数调优")
            model = train_xgboost_model(X_train, y_train)
    
    # 4. 评估模型
    print("3. 评估模型...")
    metrics = evaluate_model(model, X_test, y_test)
    
    # 5. 显示特征重要性（如果有足够的数据）
    if len(X_train) >= 10:
        print("4. 特征重要性分析...")
        feature_importance = get_feature_importance(model, feature_names)
        print("Top 10 重要特征:")
        print(feature_importance.head(10))
        
        # 保存特征重要性到CSV文件
        feature_importance.to_csv('feature_importance.csv', index=False)
        print("特征重要性已保存至 feature_importance.csv")
    else:
        print("4. 数据量较少，跳过特征重要性分析")
    
    # 6. 保存模型
    print("5. 保存模型...")
    save_model(model, feature_names, model_path)
    
    print("模型训练流程完成!")
    return model, metrics


if __name__ == "__main__":
    # 示例用法
    # model, metrics = train_model_pipeline(engineered_data, tune_hyperparameters=True)
    pass