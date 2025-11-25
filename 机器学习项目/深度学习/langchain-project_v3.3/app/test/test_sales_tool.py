"""
测试销售预测工具的脚本
"""

import sys
import os

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

def test_sales_prediction_tool():
    """测试销售预测工具"""
    print("开始测试销售预测工具...")
    
    try:
        # 导入销售预测工具
        from app.tools.sales_prediction_tool import sales_prediction_tool
        
        # 准备测试数据
        test_features = {
            "product_id": "P001",
            "store_id": "S001",
            "avg_monthly_sales": 5000.0,
            "last_week_sales": 1200.0,
            "promotion_flag": 1,
            "month": 12
        }
        
        print("测试数据:", test_features)
        
        # 调用工具进行预测
        print("\n调用销售预测工具...")
        result = sales_prediction_tool._run(features=test_features)
        
        print("\n预测结果:")
        print(result)
        
        print("\n测试完成!")
        return True
        
    except Exception as e:
        print(f"测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_model_service():
    """测试模型服务"""
    print("\n开始测试模型服务...")
    
    try:
        # 导入模型服务
        from app.models.sales_prediction_model import get_sales_prediction_model
        
        # 获取模型实例
        model = get_sales_prediction_model()
        
        print(f"模型服务信息:")
        print(f"  模型加载状态: {model.model_loaded}")
        if model.model_loaded:
            print(f"  特征数量: {len(model.feature_names) if model.feature_names else '未知'}")
        
        # 测试预测
        test_features = {
            "product_id": "P002",
            "store_id": "S002",
            "avg_monthly_sales": 3000.0,
            "last_week_sales": 800.0,
            "promotion_flag": 0,
            "month": 6
        }
        
        print(f"\n测试数据: {test_features}")
        
        result = model.predict(test_features)
        print(f"\n预测结果: {result}")
        
        print("\n模型服务测试完成!")
        return True
        
    except Exception as e:
        print(f"模型服务测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("电商销售预测工具完整测试")
    print("=" * 50)
    
    # 测试工具
    tool_success = test_sales_prediction_tool()
    
    # 测试模型服务
    model_success = test_model_service()
    
    print("\n" + "=" * 50)
    if tool_success and model_success:
        print("所有测试通过!")
        return True
    else:
        print("部分测试失败!")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)