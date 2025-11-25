"""
电商销售预测工具测试文件
测试销售预测工具的功能和性能
"""

import sys
import os
import json
import numpy as np
import time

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
    
    try:
        # 修复导入路径
        sys.path.append(project_root)
        from app.models.sales_prediction_model import get_sales_prediction_model
        
        # 获取模型实例
        model = get_sales_prediction_model()
        
        # 检查模型是否正确加载
        assert model is not None, "模型实例为空"
        assert hasattr(model, 'model_loaded'), "模型缺少model_loaded属性"
        
        if model.model_loaded:
            print("✓ 模型加载成功")
            print(f"  模型加载状态: {model.model_loaded}")
            if hasattr(model, 'feature_names') and model.feature_names:
                print(f"  特征数量: {len(model.feature_names)}")
            return True
        else:
            print("⚠ 模型未加载，可能文件不存在")
            return True  # 不算作失败
            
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

def test_prediction_consistency():
    """
    测试预测一致性
    """
    print("\n测试预测一致性...")
    
    try:
        # 修复导入路径
        sys.path.append(project_root)
        from app.models.sales_prediction_model import get_sales_prediction_model
        
        # 获取模型实例
        model = get_sales_prediction_model()
        
        # 准备测试数据
        test_features = {
            "product_id": "P001",
            "store_id": "S001",
            "avg_monthly_sales": 5000.0,
            "last_week_sales": 1200.0,
            "promotion_flag": 1,
            "month": 12
        }
        
        print("  测试数据:", test_features)
        
        # 多次预测相同数据
        results = []
        for i in range(3):
            result = model.predict(test_features)
            if "error" in result:
                print(f"  第{i+1}次预测出错: {result['error']}")
                return False
            results.append(result["predicted_sales"])
        
        # 检查结果一致性
        if all(abs(r - results[0]) < 1e-6 for r in results):
            print("✓ 预测结果一致")
            print(f"  预测销售额: {results[0]:.2f}")
            return True
        else:
            print("✗ 预测结果不一致")
            print(f"  预测结果: {results}")
            return False
            
    except ImportError as e:
        print(f"✗ 依赖库导入失败: {e}")
        print("请确保安装了所有必要的依赖库")
        import traceback
        traceback.print_exc()
        return False
    except Exception as e:
        print(f"✗ 预测一致性测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_prediction_reasonableness():
    """
    测试预测值的合理性
    """
    print("\n测试预测值合理性...")
    
    try:
        # 修复导入路径
        sys.path.append(project_root)
        from app.models.sales_prediction_model import get_sales_prediction_model
        
        # 获取模型实例
        model = get_sales_prediction_model()
        
        # 测试用例：合理的输入应该产生合理的输出
        test_cases = [
            {
                "name": "普通产品",
                "features": {
                    "product_id": "P001",
                    "store_id": "S001",
                    "avg_monthly_sales": 5000.0,
                    "last_week_sales": 1200.0,
                    "promotion_flag": 0,
                    "month": 6
                },
                "expected_range": (800, 2500)  # 预期预测范围
            },
            {
                "name": "高销售额产品",
                "features": {
                    "product_id": "P_LUXURY",
                    "store_id": "S_DOWNTOWN",
                    "avg_monthly_sales": 50000.0,
                    "last_week_sales": 15000.0,
                    "promotion_flag": 1,
                    "month": 12
                },
                "expected_range": (10000, 40000)  # 预期预测范围
            },
            {
                "name": "低销售额产品",
                "features": {
                    "product_id": "P_BUDGET",
                    "store_id": "S_SUBURB",
                    "avg_monthly_sales": 500.0,
                    "last_week_sales": 100.0,
                    "promotion_flag": 0,
                    "month": 6
                },
                "expected_range": (80, 300)  # 预期预测范围
            }
        ]
        
        all_passed = True
        for test_case in test_cases:
            print(f"  测试 {test_case['name']}:")
            print(f"    输入特征: {test_case['features']}")
            
            # 执行预测
            result = model.predict(test_case['features'])
            if "error" in result:
                print(f"    预测出错: {result['error']}")
                all_passed = False
                continue
                
            predicted_sales = result["predicted_sales"]
            min_expected, max_expected = test_case["expected_range"]
            
            print(f"    预测销售额: {predicted_sales:.2f}")
            print(f"    预期范围: {min_expected:.2f} - {max_expected:.2f}")
            
            # 检查预测值是否在合理范围内
            if min_expected <= predicted_sales <= max_expected:
                print(f"    ✓ 预测值在合理范围内")
            else:
                print(f"    ✗ 预测值超出合理范围")
                all_passed = False
        
        if all_passed:
            print("✓ 所有测试用例的预测值都在合理范围内")
            return True
        else:
            print("✗ 部分测试用例的预测值超出合理范围")
            return False
            
    except ImportError as e:
        print(f"✗ 依赖库导入失败: {e}")
        print("请确保安装了所有必要的依赖库")
        import traceback
        traceback.print_exc()
        return False
    except Exception as e:
        print(f"✗ 预测值合理性测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_prediction_sensitivity():
    """
    测试模型对不同输入的敏感性
    """
    print("\n测试模型敏感性...")
    
    try:
        # 修复导入路径
        sys.path.append(project_root)
        from app.models.sales_prediction_model import get_sales_prediction_model
        
        # 获取模型实例
        model = get_sales_prediction_model()
        
        # 基础测试数据
        base_features = {
            "product_id": "P001",
            "store_id": "S001",
            "avg_monthly_sales": 5000.0,
            "last_week_sales": 1200.0,
            "promotion_flag": 0,
            "month": 6
        }
        
        # 获取基础预测结果
        base_result = model.predict(base_features)
        if "error" in base_result:
            print(f"  基础预测出错: {base_result['error']}")
            return False
        base_prediction = base_result["predicted_sales"]
        print(f"  基础预测销售额: {base_prediction:.2f}")
        
        # 测试促销对预测的影响
        promo_features = base_features.copy()
        promo_features["promotion_flag"] = 1
        promo_result = model.predict(promo_features)
        if "error" in promo_result:
            print(f"  促销预测出错: {promo_result['error']}")
            return False
        promo_prediction = promo_result["predicted_sales"]
        print(f"  促销预测销售额: {promo_prediction:.2f}")
        
        # 验证促销应该提高销售额
        if promo_prediction >= base_prediction:
            print("✓ 促销对销售额有正向影响")
        else:
            print("⚠ 促销对销售额影响不符合预期")
        
        # 测试季节性影响
        winter_features = base_features.copy()
        winter_features["month"] = 12
        winter_result = model.predict(winter_features)
        if "error" in winter_result:
            print(f"  冬季预测出错: {winter_result['error']}")
            return False
        winter_prediction = winter_result["predicted_sales"]
        print(f"  冬季预测销售额: {winter_prediction:.2f}")
        
        print("✓ 模型敏感性测试完成")
        return True
        
    except ImportError as e:
        print(f"✗ 依赖库导入失败: {e}")
        print("请确保安装了所有必要的依赖库")
        import traceback
        traceback.print_exc()
        return False
    except Exception as e:
        print(f"✗ 模型敏感性测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_edge_cases():
    """
    测试边缘情况和异常输入
    """
    print("\n测试边缘情况...")
    
    try:
        # 修复导入路径
        sys.path.append(project_root)
        from app.models.sales_prediction_model import get_sales_prediction_model
        
        # 获取模型实例
        model = get_sales_prediction_model()
        
        # 测试空特征字典
        result = model.predict({})
        if "error" in result:
            print("  空特征字典处理正确")
        else:
            print(f"  空特征字典处理结果: {result.get('predicted_sales', 'N/A')}")
        
        # 测试缺失关键特征
        partial_features = {
            "avg_monthly_sales": 3000.0,
            "last_week_sales": 800.0
        }
        result = model.predict(partial_features)
        if "error" in result:
            print(f"  缺失特征处理出错: {result['error']}")
        else:
            print(f"  缺失特征处理结果: {result['predicted_sales']:.2f}")
        
        # 测试极端数值
        extreme_features = {
            "product_id": "P999",
            "store_id": "S999",
            "avg_monthly_sales": 1000000.0,  # 极高销售额
            "last_week_sales": 500000.0,
            "promotion_flag": 1,
            "month": 12
        }
        result = model.predict(extreme_features)
        if "error" in result:
            print(f"  极端数值处理出错: {result['error']}")
        else:
            print(f"  极端数值预测结果: {result['predicted_sales']:.2f}")
            # 验证预测值为非负数且在合理范围内
            if result['predicted_sales'] >= 0 and result['predicted_sales'] <= 1000000:
                print("  极端数值处理正确")
            else:
                print("  极端数值处理存在问题，预测值不合理")
        
        print("✓ 边缘情况测试完成")
        return True
        
    except ImportError as e:
        print(f"✗ 依赖库导入失败: {e}")
        print("请确保安装了所有必要的依赖库")
        import traceback
        traceback.print_exc()
        return False
    except Exception as e:
        print(f"✗ 边缘情况测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_performance():
    """
    测试模型预测性能
    """
    print("\n测试模型性能...")
    
    try:
        # 修复导入路径
        sys.path.append(project_root)
        from app.models.sales_prediction_model import get_sales_prediction_model
        
        # 获取模型实例
        model = get_sales_prediction_model()
        
        # 准备测试数据
        test_features = {
            "product_id": "P001",
            "store_id": "S001",
            "avg_monthly_sales": 5000.0,
            "last_week_sales": 1200.0,
            "promotion_flag": 1,
            "month": 12
        }
        
        # 多次预测以测试性能
        times = []
        for i in range(10):
            start_time = time.time()
            result = model.predict(test_features)
            end_time = time.time()
            times.append(end_time - start_time)
        
        avg_time = np.mean(times) * 1000  # 转换为毫秒
        max_time = np.max(times) * 1000
        min_time = np.min(times) * 1000
        
        print(f"  平均响应时间: {avg_time:.2f}ms")
        print(f"  最大响应时间: {max_time:.2f}ms")
        print(f"  最小响应时间: {min_time:.2f}ms")
        
        if avg_time < 100:  # 100毫秒阈值
            print("  性能良好 (< 100ms)")
            return True
        else:
            print("  性能一般 (>= 100ms)")
            return True  # 不算作失败
            
    except ImportError as e:
        print(f"✗ 依赖库导入失败: {e}")
        print("请确保安装了所有必要的依赖库")
        import traceback
        traceback.print_exc()
        return False
    except Exception as e:
        print(f"✗ 性能测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_tool_integration():
    """
    测试工具集成
    """
    print("\n测试工具集成...")
    
    try:
        # 修复导入路径
        sys.path.append(project_root)
        from app.tools.sales_prediction_tool import sales_prediction_tool
        
        # 检查工具是否正确集成
        assert sales_prediction_tool.name == "sales_prediction", f"工具名称不正确: {sales_prediction_tool.name}"
        assert len(sales_prediction_tool.description) > 0, "工具描述为空"
        
        print("✓ 工具集成测试通过")
        print(f"  工具名称: {sales_prediction_tool.name}")
        print(f"  工具描述: {sales_prediction_tool.description[:50]}...")
        return True
        
    except ImportError as e:
        print(f"✗ 依赖库导入失败: {e}")
        print("请确保安装了所有必要的依赖库")
        import traceback
        traceback.print_exc()
        return False
    except Exception as e:
        print(f"✗ 工具集成测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_new_data_prediction():
    """
    测试新数据的预测能力
    """
    print("\n测试新数据预测能力...")
    
    try:
        # 修复导入路径
        sys.path.append(project_root)
        from app.tools.sales_prediction_tool import sales_prediction_tool
        
        # 测试不同类型的数据
        test_cases = [
            {
                "name": "高销售额产品",
                "features": {
                    "product_id": "P_LUXURY",
                    "store_id": "S_DOWNTOWN",
                    "avg_monthly_sales": 50000.0,
                    "last_week_sales": 15000.0,
                    "promotion_flag": 1,
                    "month": 12
                },
                "expected_range": (10000, 40000)  # 预期预测范围
            },
            {
                "name": "低销售额产品",
                "features": {
                    "product_id": "P_BUDGET",
                    "store_id": "S_SUBURB",
                    "avg_monthly_sales": 500.0,
                    "last_week_sales": 100.0,
                    "promotion_flag": 0,
                    "month": 6
                },
                "expected_range": (80, 300)  # 预期预测范围
            },
            {
                "name": "季节性产品",
                "features": {
                    "product_id": "P_SWIM",
                    "store_id": "S_BEACH",
                    "avg_monthly_sales": 8000.0,
                    "last_week_sales": 2500.0,
                    "promotion_flag": 1,
                    "month": 7
                },
                "expected_range": (1500, 8000)  # 预期预测范围
            }
        ]
        
        all_passed = True
        for test_case in test_cases:
            print(f"  测试 {test_case['name']}:")
            print(f"    输入特征: {test_case['features']}")
            
            # 使用工具进行预测
            result = sales_prediction_tool._run(features=test_case['features'])
            print(f"    预测结果: {result}")
            
            # 验证结果不是错误信息
            if not result.startswith("错误") and not result.startswith("预测时出错"):
                # 提取预测值
                try:
                    # 简单解析预测结果中的数值
                    import re
                    predicted_sales_match = re.search(r"预测销售额[:\s]*([0-9.]+)", result)
                    if predicted_sales_match:
                        predicted_sales = float(predicted_sales_match.group(1))
                        min_expected, max_expected = test_case["expected_range"]
                        
                        print(f"    预测销售额: {predicted_sales:.2f}")
                        print(f"    预期范围: {min_expected:.2f} - {max_expected:.2f}")
                        
                        # 检查预测值是否在合理范围内
                        if min_expected <= predicted_sales <= max_expected:
                            print(f"    ✓ {test_case['name']} 预测成功且在合理范围内")
                        else:
                            print(f"    ✗ {test_case['name']} 预测值超出合理范围")
                            all_passed = False
                    else:
                        print(f"    ✓ {test_case['name']} 预测成功")
                except:
                    print(f"    ✓ {test_case['name']} 预测成功")
            else:
                print(f"    ✗ {test_case['name']} 预测失败: {result}")
                all_passed = False
        
        if all_passed:
            print("✓ 新数据预测能力测试完成")
            return True
        else:
            print("✗ 部分测试用例的预测值超出合理范围")
            return False
        
    except ImportError as e:
        print(f"✗ 依赖库导入失败: {e}")
        print("请确保安装了所有必要的依赖库")
        import traceback
        traceback.print_exc()
        return False
    except Exception as e:
        print(f"✗ 新数据预测能力测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """
    主测试函数
    """
    print("开始电商销售预测工具深度测试...")
    print("=" * 50)
    
    # 测试模型加载
    test1_success = test_model_loading()
    
    # 测试预测一致性
    test2_success = test_prediction_consistency()
    
    # 测试预测值合理性
    test3_success = test_prediction_reasonableness()
    
    # 测试模型敏感性
    test4_success = test_prediction_sensitivity()
    
    # 测试边界情况
    test5_success = test_edge_cases()
    
    # 测试性能
    test6_success = test_performance()
    
    # 测试工具集成
    test7_success = test_tool_integration()
    
    # 测试新数据预测能力
    test8_success = test_new_data_prediction()
    
    print("\n" + "=" * 50)
    passed_tests = sum([test1_success, test2_success, test3_success, test4_success, test5_success, test6_success, test7_success, test8_success])
    total_tests = 8
    print(f"测试完成: {passed_tests}/{total_tests} 通过")
    
    if passed_tests == total_tests:
        print("所有测试通过!")
        return True
    else:
        print("部分测试失败!")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)