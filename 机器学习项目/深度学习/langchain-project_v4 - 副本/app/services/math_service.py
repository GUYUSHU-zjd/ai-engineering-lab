# app/services/math_service.py
"""
数学计算服务
提供各种数学计算功能，包括基础运算、科学计算、代数计算等
"""

import math
import re
from typing import Union, Dict, Any, List
import logging

# 尝试导入sympy用于符号计算（可选）
try:
    import sympy as sp
    SYMPY_AVAILABLE = True
except ImportError:
    SYMPY_AVAILABLE = False
    sp = None

logger = logging.getLogger(__name__)

class MathService:
    """数学计算服务"""
    
    def __init__(self):
        logger.info("数学计算服务初始化完成")
    
    def basic_calculate(self, expression: str) -> Dict[str, Any]:
        """
        基础数学表达式计算
        
        Args:
            expression (str): 数学表达式字符串
            
        Returns:
            Dict[str, Any]: 计算结果或错误信息
        """
        try:
            # 清理表达式，只保留数字、运算符和小数点
            cleaned_expr = re.sub(r'[^0-9+\-*/().%^ ]', '', expression)
            
            # 替换一些常见的数学表达式
            cleaned_expr = cleaned_expr.replace('^', '**')  # 幂运算
            
            # 安全计算（只允许数字和基本运算符）
            allowed_chars = set('0123456789+-*/.() ')
            if not all(c in allowed_chars for c in cleaned_expr):
                return {"error": "表达式包含不允许的字符"}

            # 安全沙箱：禁用所有内置函数，仅允许纯数学运算
            import math as _math
            safe_namespace = {
                "__builtins__": None,
                "abs": abs, "round": round,
                "min": min, "max": max, "pow": pow,
                "int": int, "float": float,
            }
            result = eval(cleaned_expr, safe_namespace, {})
            
            return {
                "expression": expression,
                "result": float(result),  # 确保结果是浮点数
                "cleaned_expression": cleaned_expr
            }
            
        except ZeroDivisionError:
            return {"error": "除零错误"}
        except Exception as e:
            return {"error": f"计算错误: {str(e)}"}
    
    def scientific_calculate(self, operation: str, *args) -> Dict[str, Any]:
        """
        科学计算函数
        
        Args:
            operation (str): 操作类型
            *args: 操作数
            
        Returns:
            Dict[str, Any]: 计算结果或错误信息
        """
        try:
            # 确保参数是数字
            num_args = [float(arg) for arg in args]
            
            if operation == "sin":
                if len(num_args) != 1:
                    return {"error": "sin函数需要1个参数"}
                result = math.sin(math.radians(num_args[0]))
                
            elif operation == "cos":
                if len(num_args) != 1:
                    return {"error": "cos函数需要1个参数"}
                result = math.cos(math.radians(num_args[0]))
                
            elif operation == "tan":
                if len(num_args) != 1:
                    return {"error": "tan函数需要1个参数"}
                result = math.tan(math.radians(num_args[0]))
                
            elif operation == "log":
                if len(num_args) != 1:
                    return {"error": "log函数需要1个参数"}
                if num_args[0] <= 0:
                    return {"error": "log函数的参数必须大于0"}
                result = math.log10(num_args[0])
                
            elif operation == "ln":
                if len(num_args) != 1:
                    return {"error": "ln函数需要1个参数"}
                if num_args[0] <= 0:
                    return {"error": "ln函数的参数必须大于0"}
                result = math.log(num_args[0])
                
            elif operation == "sqrt":
                if len(num_args) != 1:
                    return {"error": "sqrt函数需要1个参数"}
                if num_args[0] < 0:
                    return {"error": "sqrt函数的参数不能为负数"}
                result = math.sqrt(num_args[0])
                
            elif operation == "pow":
                if len(num_args) != 2:
                    return {"error": "pow函数需要2个参数"}
                result = math.pow(num_args[0], num_args[1])
                
            elif operation == "factorial":
                if len(num_args) != 1:
                    return {"error": "factorial函数需要1个参数"}
                if num_args[0] < 0 or not num_args[0].is_integer():
                    return {"error": "factorial函数的参数必须是非负整数"}
                result = math.factorial(int(num_args[0]))
                
            # 新增科学计算功能
            elif operation == "exp":
                if len(num_args) != 1:
                    return {"error": "exp函数需要1个参数"}
                result = math.exp(num_args[0])
                
            elif operation == "abs":
                if len(num_args) != 1:
                    return {"error": "abs函数需要1个参数"}
                result = abs(num_args[0])
                
            elif operation == "ceil":
                if len(num_args) != 1:
                    return {"error": "ceil函数需要1个参数"}
                result = float(math.ceil(num_args[0]))  # 确保结果是浮点数
                
            elif operation == "floor":
                if len(num_args) != 1:
                    return {"error": "floor函数需要1个参数"}
                result = float(math.floor(num_args[0]))  # 确保结果是浮点数
                
            else:
                return {"error": f"不支持的操作: {operation}"}
            
            return {
                "operation": operation,
                "arguments": num_args,
                "result": result
            }
            
        except Exception as e:
            return {"error": f"计算错误: {str(e)}"}
    
    def solve_equation(self, equation: str) -> Dict[str, Any]:
        """
        解方程（需要sympy库）
        
        Args:
            equation (str): 方程字符串
            
        Returns:
            Dict[str, Any]: 解或错误信息
        """
        if not SYMPY_AVAILABLE:
            return {"error": "需要安装sympy库才能解方程"}
        
        try:
            # 解析方程
            x = sp.Symbol('x')
            # 将等式转换为标准形式 (左边 - 右边 = 0)
            if '=' in equation:
                left, right = equation.split('=')
                eq = sp.Eq(sp.sympify(left), sp.sympify(right))
            else:
                eq = sp.sympify(equation)
            
            # 解方程
            solutions = sp.solve(eq, x)
            
            return {
                "equation": equation,
                "solutions": [str(sol) for sol in solutions]
            }
            
        except Exception as e:
            return {"error": f"解方程错误: {str(e)}"}
    
    def calculate_statistics(self, data: list) -> Dict[str, Any]:
        """
        统计计算
        
        Args:
            data (list): 数值列表
            
        Returns:
            Dict[str, Any]: 统计结果或错误信息
        """
        try:
            if not data:
                return {"error": "数据列表不能为空"}
            
            # 转换为浮点数
            numbers = [float(x) for x in data]
            
            # 计算统计值
            count = len(numbers)
            total = sum(numbers)
            mean = total / count
            sorted_numbers = sorted(numbers)
            
            # 中位数
            if count % 2 == 0:
                median = (sorted_numbers[count//2 - 1] + sorted_numbers[count//2]) / 2
            else:
                median = sorted_numbers[count//2]
            
            # 方差和标准差
            variance = sum((x - mean) ** 2 for x in numbers) / count
            std_dev = math.sqrt(variance)
            
            # 最值
            min_val = min(numbers)
            max_val = max(numbers)
            
            # 新增统计功能：范围
            range_val = max_val - min_val
            
            return {
                "count": count,
                "sum": total,
                "mean": mean,
                "median": median,
                "min": min_val,
                "max": max_val,
                "range": range_val,
                "variance": variance,
                "std_deviation": std_dev
            }
            
        except Exception as e:
            return {"error": f"统计计算错误: {str(e)}"}
    
    # 新增功能：矩阵运算
    def matrix_operation(self, operation: str, matrix_a: List[List[float]], matrix_b: List[List[float]] = None) -> Dict[str, Any]:
        """
        矩阵运算
        
        Args:
            operation (str): 操作类型 ('add', 'subtract', 'multiply', 'determinant', 'transpose')
            matrix_a (List[List[float]]): 矩阵A
            matrix_b (List[List[float]], optional): 矩阵B，某些操作需要
            
        Returns:
            Dict[str, Any]: 运算结果或错误信息
        """
        if not SYMPY_AVAILABLE:
            return {"error": "需要安装sympy库才能进行矩阵运算"}
        
        try:
            # 转换为sympy矩阵
            mat_a = sp.Matrix(matrix_a)
            
            if operation == "transpose":
                result = mat_a.T
                return {
                    "operation": "transpose",
                    "input_matrix": matrix_a,
                    "result": [[float(result[i, j]) for j in range(result.cols)] for i in range(result.rows)],
                    "arguments": []  # 添加缺失的arguments字段
                }
            
            elif operation == "determinant":
                if mat_a.rows != mat_a.cols:
                    return {"error": "计算行列式需要方阵"}
                result = mat_a.det()
                return {
                    "operation": "determinant",
                    "input_matrix": matrix_a,
                    "result": float(result),
                    "arguments": []  # 添加缺失的arguments字段
                }
            
            elif operation in ["add", "subtract", "multiply"]:
                if matrix_b is None:
                    return {"error": "矩阵运算需要提供第二个矩阵"}
                
                mat_b = sp.Matrix(matrix_b)
                
                if operation == "add":
                    if mat_a.shape != mat_b.shape:
                        return {"error": "矩阵加法需要两个矩阵具有相同的维度"}
                    result = mat_a + mat_b
                elif operation == "subtract":
                    if mat_a.shape != mat_b.shape:
                        return {"error": "矩阵减法需要两个矩阵具有相同的维度"}
                    result = mat_a - mat_b
                elif operation == "multiply":
                    if mat_a.cols != mat_b.rows:
                        return {"error": "矩阵乘法需要第一个矩阵的列数等于第二个矩阵的行数"}
                    result = mat_a * mat_b
                
                return {
                    "operation": operation,
                    "matrix_a": matrix_a,
                    "matrix_b": matrix_b,
                    "result": [[float(result[i, j]) for j in range(result.cols)] for i in range(result.rows)],
                    "arguments": []  # 添加缺失的arguments字段
                }
            
            else:
                return {"error": f"不支持的矩阵操作: {operation}"}
                
        except Exception as e:
            return {"error": f"矩阵运算错误: {str(e)}"}
    
    # 新增功能：微积分运算
    def calculus_operation(self, operation: str, expression: str, variable: str = 'x') -> Dict[str, Any]:
        """
        微积分运算
        
        Args:
            operation (str): 操作类型 ('derivative', 'integral')
            expression (str): 表达式
            variable (str): 变量，默认为'x'
            
        Returns:
            Dict[str, Any]: 运算结果或错误信息
        """
        if not SYMPY_AVAILABLE:
            return {"error": "需要安装sympy库才能进行微积分运算"}
        
        try:
            # 定义变量
            var = sp.Symbol(variable)
            
            # 解析表达式
            expr = sp.sympify(expression)
            
            if operation == "derivative":
                # 求导
                result = sp.diff(expr, var)
                return {
                    "operation": "derivative",
                    "expression": str(expr),
                    "variable": variable,
                    "result": str(result),
                    "arguments": []  # 添加缺失的arguments字段
                }
            
            elif operation == "integral":
                # 求积分
                result = sp.integrate(expr, var)
                return {
                    "operation": "integral",
                    "expression": str(expr),
                    "variable": variable,
                    "result": str(result),
                    "arguments": []  # 添加缺失的arguments字段
                }
            
            else:
                return {"error": f"不支持的微积分操作: {operation}"}
                
        except Exception as e:
            return {"error": f"微积分运算错误: {str(e)}"}

# 创建全局实例
math_service = MathService()