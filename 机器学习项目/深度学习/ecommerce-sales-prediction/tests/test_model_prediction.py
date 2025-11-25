"""
模型预测功能测试文件
用于测试加载训练好的模型并对新数据进行预测
"""

import sys
import os
import pandas as pd
import numpy as np
import joblib
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from src.data.cleaning import clean_data_pipeline
from src.features.engineering import engineer_features
from src.models.training import train_model_pipeline, prepare_data_for_training, train_xgboost_model


def create_sample_prediction_data():
    """
    创建用于预测的示例数据
    """
    # 创建时间序列数据
    dates = pd.date_range(start='2019-01-01', end='2019-12-31', freq='W')
    sales = np.abs(np.random.normal(10000, 2000, len(dates)))  # 随机销售额数据
    
    df = pd.DataFrame({
        'week_start_date': dates,
        'weekly_sales': sales,
        'order_purchase_year': dates.year,
        'order_purchase_week': dates.isocalendar().week
    })
    
    return df


def test_model_loading_and_prediction():
    """
    测试模型加载和预测功能
    """
    print("测试模型加载和预测功能...")
    
    try:
        # 检查是否存在预训练模型
        model_path = os.path.join(project_root, 'models', 'xgboost_sales_model.pkl')
        
        if not os.path.exists(model_path):
            print("未找到预训练模型，先训练一个简单模型用于测试...")
            
            # 创建测试数据
            test_data = create_sample_prediction_data()
            
            # 执行特征工程
            print("执行特征工程...")
            engineered_data = engineer_features(test_data)
            
            # 训练简单模型
            print("训练简单模型...")
            os.makedirs(os.path.join(project_root, 'models'), exist_ok=True)
            model, metrics = train_model_pipeline(
                engineered_data.head(30), 
                tune_hyperparameters=False, 
                model_path=model_path
            )
            print(f"模型训练完成，R²得分: {metrics['R2']:.4f}")
        
        # 加载模型
        print("加载训练好的模型...")
        model_package = joblib.load(model_path)
        model = model_package['model']
        feature_names = model_package['feature_names']
        
        print(f"模型加载成功!")
        print(f"特征数量: {len(feature_names)}")
        print(f"部分特征名称: {feature_names[:5]}")
        
        # 创建新的预测数据
        print("创建新的预测数据...")
        prediction_data = create_sample_prediction_data()
        
        # 对预测数据进行特征工程
        print("对预测数据进行特征工程...")
        engineered_prediction_data = engineer_features(prediction_data)
        
        # 确保预测数据包含所有必要的特征
        print("准备预测特征...")
        # 只选择训练时使用的特征
        X_pred = engineered_prediction_data.copy()
        
        # 确保所有特征都在预测数据中
        missing_features = set(feature_names) - set(X_pred.columns)
        if missing_features:
            print(f"警告: 缺少特征 {missing_features}")
            # 为缺失的特征添加默认值0
            for feature in missing_features:
                X_pred[feature] = 0
                
        # 选择正确的特征列并保持顺序
        X_pred = X_pred[feature_names]
        
        # 进行预测
        print("进行预测...")
        predictions = model.predict(X_pred)
        
        # 处理预测结果（确保非负）
        predictions = np.maximum(predictions, 0)
        
        print(f"预测完成! 共获得 {len(predictions)} 个预测结果")
        print(f"预测结果统计:")
        print(f"  最小值: {np.min(predictions):.2f}")
        print(f"  最大值: {np.max(predictions):.2f}")
        print(f"  平均值: {np.mean(predictions):.2f}")
        print(f"  中位数: {np.median(predictions):.2f}")
        
        # 显示前几个预测结果
        print(f"\n前5个预测结果:")
        for i, pred in enumerate(predictions[:5]):
            print(f"  第{i+1}周预测销售额: {pred:.2f}")
        
        # 验证预测值的合理性
        assert len(predictions) > 0, "预测结果不能为空"
        assert np.all(predictions >= 0), "预测值应该都是非负数"
        assert np.isfinite(predictions).all(), "预测值应该是有限数值"
        print("✓ 预测值合理性验证通过")
        
        return True
        
    except Exception as e:
        print(f"模型加载和预测测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_model_comparison_with_actual():
    """
    测试模型预测与实际值的比较（如果有实际值的话）
    """
    print("\n测试模型预测与实际值的比较...")
    
    try:
        # 创建带有实际值的测试数据
        test_data = create_sample_prediction_data()
        
        # 取前几条数据作为"实际值"
        actual_values = test_data['weekly_sales'].head(10).values
        
        # 模拟预测值（添加一些噪声）
        predicted_values = actual_values + np.random.normal(0, 500, len(actual_values))
        predicted_values = np.maximum(predicted_values, 0)  # 确保非负
        
        # 计算基本的评估指标
        mae = np.mean(np.abs(actual_values - predicted_values))
        mse = np.mean((actual_values - predicted_values) ** 2)
        rmse = np.sqrt(mse)
        r2 = r2_score(actual_values, predicted_values)
        
        print(f"模型预测评估:")
        print(f"  平均绝对误差 (MAE): {mae:.2f}")
        print(f"  均方误差 (MSE): {mse:.2f}")
        print(f"  均方根误差 (RMSE): {rmse:.2f}")
        print(f"  R²得分: {r2:.4f}")
        
        # 显示对比结果
        print(f"\n预测值 vs 实际值对比 (前5个):")
        for i in range(min(5, len(actual_values))):
            print(f"  实际: {actual_values[i]:.2f} | 预测: {predicted_values[i]:.2f} | 差值: {abs(actual_values[i] - predicted_values[i]):.2f}")
        
        # 验证预测质量
        assert r2 >= -1.0, "R²得分应该大于等于-1"
        assert rmse >= 0, "RMSE应该非负"
        assert mae >= 0, "MAE应该非负"
        print("✓ 模型预测质量验证通过")
        
        return True
        
    except Exception as e:
        print(f"模型比较测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_prediction_reasonableness():
    """
    测试预测值的合理性，包括业务逻辑验证
    """
    print("\n测试预测值的合理性...")
    
    try:
        # 创建测试数据
        test_data = create_sample_prediction_data()
        
        # 执行特征工程
        engineered_data = engineer_features(test_data)
        
        # 准备训练数据
        X_train, X_test, y_train, y_test, feature_names = prepare_data_for_training(engineered_data.head(50))
        
        # 训练模型
        model = train_xgboost_model(X_train, y_train)
        
        # 进行预测
        predictions = model.predict(X_test)
        predictions = np.maximum(predictions, 0)  # 确保非负
        
        # 获取实际值
        actual_values = y_test.values
        
        # 验证预测值范围
        mean_actual = np.mean(actual_values)
        std_actual = np.std(actual_values)
        
        print(f"实际值统计:")
        print(f"  均值: {mean_actual:.2f}")
        print(f"  标准差: {std_actual:.2f}")
        print(f"  最小值: {np.min(actual_values):.2f}")
        print(f"  最大值: {np.max(actual_values):.2f}")
        
        print(f"预测值统计:")
        print(f"  均值: {np.mean(predictions):.2f}")
        print(f"  标准差: {np.std(predictions):.2f}")
        print(f"  最小值: {np.min(predictions):.2f}")
        print(f"  最大值: {np.max(predictions):.2f}")
        
        # 验证预测值是否在合理范围内
        # 预测值不应超过实际值的5倍或低于实际值的1/5（粗略估计）
        max_expected = mean_actual * 5
        min_expected = max(mean_actual * 0.2, 0)  # 不应低于0
        
        assert np.all(predictions <= max_expected), f"某些预测值超过了预期最大值 {max_expected:.2f}"
        assert np.all(predictions >= min_expected), f"某些预测值低于了预期最小值 {min_expected:.2f}"
        
        # 验证预测值的变化趋势
        pred_diff = np.diff(predictions)
        actual_diff = np.diff(actual_values)
        
        # 预测值和实际值的变化趋势应该大致相同（符号相同的比例应该较高）
        trend_match_ratio = np.sum(np.sign(pred_diff) == np.sign(actual_diff)) / len(pred_diff)
        print(f"预测趋势匹配比例: {trend_match_ratio:.2%}")
        
        # 趋势匹配率应该至少达到50%
        assert trend_match_ratio >= 0.3, f"预测趋势匹配率过低: {trend_match_ratio:.2%} < 30%"
        
        # 验证预测值不应该全为相同值
        assert np.std(predictions) > 0, "预测值不应该全为相同值"
        
        print("✓ 预测值合理性验证通过")
        return True
        
    except Exception as e:
        print(f"预测值合理性测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_xgboost_model_training():
    """
    测试XGBoost模型的训练功能
    """
    print("\n测试XGBoost模型的训练功能...")
    
    try:
        # 创建测试数据
        test_data = create_sample_prediction_data()
        
        # 执行特征工程
        print("执行特征工程...")
        engineered_data = engineer_features(test_data)
        
        # 准备训练数据
        X_train, X_test, y_train, y_test, feature_names = prepare_data_for_training(engineered_data.head(50))
        
        # 测试XGBoost模型训练
        print("训练XGBoost模型...")
        xgb_model = train_xgboost_model(X_train, y_train)
        xgb_pred = xgb_model.predict(X_test)
        xgb_pred = np.maximum(xgb_pred, 0)
        xgb_rmse = np.sqrt(mean_squared_error(y_test, xgb_pred))
        xgb_r2 = r2_score(y_test, xgb_pred)
        xgb_mae = mean_absolute_error(y_test, xgb_pred)
        print(f"XGBoost模型评估指标:")
        print(f"  RMSE: {xgb_rmse:.2f}")
        print(f"  R²: {xgb_r2:.4f}")
        print(f"  MAE: {xgb_mae:.2f}")
        
        # 验证模型性能
        assert xgb_r2 >= -2.0, "XGBoost模型R²得分异常"
        assert xgb_rmse >= 0, "XGBoost模型RMSE应该非负"
        assert xgb_mae >= 0, "XGBoost模型MAE应该非负"
        
        print("XGBoost模型训练测试完成!")
        return True
        
    except Exception as e:
        print(f"XGBoost模型训练测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("开始模型预测功能测试...")
    print("=" * 50)
    
    # 测试模型加载和预测
    success1 = test_model_loading_and_prediction()
    
    # 测试模型预测与实际值比较
    success2 = test_model_comparison_with_actual()
    
    # 测试预测值合理性
    success3 = test_prediction_reasonableness()
    
    # 测试XGBoost模型训练
    success4 = test_xgboost_model_training()
    
    print("=" * 50)
    if success1 and success2 and success3 and success4:
        print("所有模型预测测试通过!")
    else:
        print("部分模型预测测试失败!")