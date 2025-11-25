"""
电商销售预测工具测试文件
用于测试销售预测工具的功能
"""

import sys
import os
import json

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

def check_dependencies():
    """
    检查必要的依赖是否已安装
    """
    dependencies = []
    missing_deps = []
    
    # 检查基础依赖
    try:
        import json
        dependencies.append(("json", "built-in"))
    except ImportError:
        missing_deps.append("json")
    
    # 检查机器学习相关依赖
    ml_deps = ["joblib", "pandas", "numpy"]
    for dep in ml_deps:
        try:
            if dep == "joblib":
                import joblib
                dependencies.append(("joblib", joblib.__version__))
            elif dep == "pandas":
                import pandas
                dependencies.append(("pandas", pandas.__version__))
            elif dep == "numpy":
                import numpy
                dependencies.append(("numpy", numpy.__version__))
        except ImportError:
            missing_deps.append(dep)
    
    return dependencies, missing_deps

def test_model_loading():
    """
    测试模型加载功能
    """
    print("测试模型加载功能...")
    
    # 检查依赖
    dependencies, missing_deps = check_dependencies()
    
    if missing_deps:
        print(f"警告: 缺少以下依赖库: {', '.join(missing_deps)}")
        print("请运行: pip install " + " ".join(missing_deps))
        return False
    
    print("已安装的依赖库:")
    for dep, version in dependencies:
        print(f"  {dep}: {version}")
    
    try:
        # 修复导入路径
        sys.path.append(project_root)
        from app.models.sales_prediction_model import get_sales_prediction_model
        
        # 获取模型实例
        model = get_sales_prediction_model()
        
        if model.model_loaded:
            print("✓ 模型加载成功")
            print(f"  特征数量: {len(model.feature_names) if model.feature_names else '未知'}")
            return True
        else:
            print("✗ 模型加载失败")
            return False
            
    except ImportError as e:
        print(f"✗ 依赖库导入失败: {e}")
        print("请确保安装了所有必要的依赖库")
        import traceback
        traceback.print_exc()
        return False
    except Exception as e:
        print(f"✗ 模型加载测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_prediction_with_sample_data():
    """
    使用示例数据测试预测功能
    """
    print("\n测试预测功能...")
    
    try:
        # 修复导入路径
        sys.path.append(project_root)
        from app.tools.sales_prediction_tool import sales_prediction_tool
        
        # 创建示例特征数据
        sample_features = {
            "product_id": "P001",
            "store_id": "S001",
            "avg_monthly_sales": 5000.0,
            "last_week_sales": 1200.0,
            "promotion_flag": 1,
            "month": 12
        }
        
        # 调用工具进行预测
        result = sales_prediction_tool._run(features=sample_features)
        
        print("✓ 预测功能测试成功")
        print(f"  预测结果: {result}")
        return True
        
    except ImportError as e:
        print(f"✗ 依赖库导入失败: {e}")
        print("请确保安装了所有必要的依赖库")
        import traceback
        traceback.print_exc()
        return False
    except Exception as e:
        print(f"✗ 预测功能测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_tool_description():
    """
    测试工具描述信息
    """
    print("\n测试工具描述信息...")
    
    try:
        # 修复导入路径
        sys.path.append(project_root)
        from app.tools.sales_prediction_tool import sales_prediction_tool
        
        # 检查工具名称和描述
        assert hasattr(sales_prediction_tool, 'name'), "工具缺少name属性"
        assert hasattr(sales_prediction_tool, 'description'), "工具缺少description属性"
        assert hasattr(sales_prediction_tool, 'args_schema'), "工具缺少args_schema属性"
        
        print("✓ 工具描述信息测试成功")
        print(f"  工具名称: {sales_prediction_tool.name}")
        print(f"  工具描述长度: {len(sales_prediction_tool.description)} 字符")
        return True
        
    except ImportError as e:
        print(f"✗ 依赖库导入失败: {e}")
        print("请确保安装了所有必要的依赖库")
        import traceback
        traceback.print_exc()
        return False
    except Exception as e:
        print(f"✗ 工具描述信息测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_error_handling():
    """
    测试错误处理机制
    """
    print("\n测试错误处理机制...")
    
    try:
        # 修复导入路径
        sys.path.append(project_root)
        from app.tools.sales_prediction_tool import sales_prediction_tool
        
        # 测试空特征字典
        result = sales_prediction_tool._run(features={})
        print("  空特征字典测试结果:", result)
        
        # 测试无效特征
        result = sales_prediction_tool._run(features={"invalid_feature": "invalid_value"})
        print("  无效特征测试结果:", result)
        
        print("✓ 错误处理机制测试完成")
        return True
        
    except ImportError as e:
        print(f"✗ 依赖库导入失败: {e}")
        print("请确保安装了所有必要的依赖库")
        import traceback
        traceback.print_exc()
        return False
    except Exception as e:
        print(f"✗ 错误处理机制测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """
    主测试函数
    """
    print("开始电商销售预测工具测试...")
    print("=" * 50)
    
    # 测试模型加载
    test1_success = test_model_loading()
    
    # 测试预测功能
    test2_success = test_prediction_with_sample_data()
    
    # 测试工具描述信息
    test3_success = test_tool_description()
    
    # 测试错误处理机制
    test4_success = test_error_handling()
    
    print("\n" + "=" * 50)
    if all([test1_success, test2_success, test3_success, test4_success]):
        print("所有测试通过!")
        return True
    else:
        print("部分测试失败!")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)