"""
电商销量预测主程序
整合数据清洗、特征工程和模型训练的完整流程
"""

import sys
import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from src.data.cleaning import clean_data_pipeline
from src.features.engineering import engineer_features
from src.models.training import train_model_pipeline


def plot_feature_importance(feature_importance_df, top_n=15):
    """
    绘制特征重要性图表
    
    Args:
        feature_importance_df (pd.DataFrame): 特征重要性数据
        top_n (int): 显示前N个重要特征
    """
    plt.figure(figsize=(10, 8))
    top_features = feature_importance_df.head(top_n)
    sns.barplot(data=top_features, y='feature', x='importance', palette='viridis')
    plt.title(f'Top {top_n} Feature Importances')
    plt.xlabel('Importance')
    plt.ylabel('Features')
    plt.tight_layout()
    plt.savefig('feature_importance.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"特征重要性图表已保存至 feature_importance.png")


def analyze_outliers(weekly_sales_data):
    """
    分析异常值对MAPE的影响
    
    Args:
        weekly_sales_data (pd.DataFrame): 周销售数据
    """
    print("\n异常值分析:")
    print("-" * 30)
    
    # 检查是否有标记的异常值
    if 'is_outlier' in weekly_sales_data.columns:
        outliers = weekly_sales_data[weekly_sales_data['is_outlier'] == 1]
        normal_data = weekly_sales_data[weekly_sales_data['is_outlier'] == 0]
        
        if len(outliers) > 0:
            print(f"异常值数量: {len(outliers)} ({len(outliers)/len(weekly_sales_data)*100:.2f}%)")
            print(f"异常值销售额范围: {outliers['weekly_sales'].min():.2f} - {outliers['weekly_sales'].max():.2f}")
            print(f"正常值销售额范围: {normal_data['weekly_sales'].min():.2f} - {normal_data['weekly_sales'].max():.2f}")
            
            # 计算异常值对MAPE的潜在影响
            mean_outliers = outliers['weekly_sales'].mean()
            mean_normal = normal_data['weekly_sales'].mean()
            
            if mean_normal > 0:
                ratio = mean_outliers / mean_normal
                print(f"异常值平均销售额是正常值的 {ratio:.2f} 倍")
        else:
            print("未检测到异常值")
    else:
        print("未进行异常值检测")


def main():
    """
    主函数：执行完整的电商销量预测流程
    """
    print("=" * 50)
    print("电商销量预测项目")
    print("=" * 50)
    
    try:
        # 1. 数据清洗
        print("\n步骤1: 数据清洗")
        print("-" * 30)
        weekly_sales_data = clean_data_pipeline('./data')
        print(f"清洗后数据形状: {weekly_sales_data.shape}")
        
        # 检查数据
        if weekly_sales_data.empty:
            print("错误：清洗后的数据为空，请检查数据源")
            return
        
        # 2. 特征工程
        print("\n步骤2: 特征工程")
        print("-" * 30)
        engineered_data = engineer_features(weekly_sales_data)
        print(f"特征工程后数据形状: {engineered_data.shape}")
        print(f"总特征数量: {len(engineered_data.columns)}")
        
        # 分析异常值
        analyze_outliers(weekly_sales_data)
        
        # 检查数据
        if engineered_data.empty:
            print("错误：特征工程后的数据为空，请检查特征工程过程")
            return
            
        if len(engineered_data) < 5:
            print("警告：数据量过少，可能影响模型训练效果")
        
        # 3. 模型训练
        print("\n步骤3: 模型训练")
        print("-" * 30)
        print("正在训练模型，请稍候...")
        
        model, metrics = train_model_pipeline(
            engineered_data, 
            tune_hyperparameters=True, 
            model_path='models/xgboost_sales_model.pkl'
        )
        
        # 4. 输出最终结果
        print("\n" + "=" * 50)
        print("项目执行完成")
        print("=" * 50)
        print(f"最终模型R2得分: {metrics['R2']:.4f}")
        print(f"最终模型RMSE: {metrics['RMSE']:.2f}")
        print(f"最终模型MAPE: {metrics['MAPE']:.4f}")
        print(f"最终模型MASE: {metrics['MASE']:.4f}")
        print("模型已保存至 models/xgboost_sales_model.pkl")
        
        # 5. 性能提升评估
        # 根据项目规范设定合理的目标：R2>0.9，MAPE<30%
        baseline_r2 = 0.9
        baseline_mape = 30.0
        
        if metrics['R2'] > baseline_r2:
            print(f"\n已达到R2目标 ({baseline_r2})")
        else:
            gap = baseline_r2 - metrics['R2']
            print(f"\n距离R2目标还有 {gap:.4f} 的提升空间")
        
        if metrics['MAPE'] < baseline_mape:
            print(f"已达到MAPE目标 ({baseline_mape})")
        else:
            gap = metrics['MAPE'] - baseline_mape
            print(f"距离MAPE目标还有 {gap:.4f} 的优化空间")
            
    except Exception as e:
        print(f"\n程序执行过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
        raise


if __name__ == "__main__":
    main()