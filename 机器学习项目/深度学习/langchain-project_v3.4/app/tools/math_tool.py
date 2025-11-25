# app/tools/math_tool.py
"""
数学计算工具
为LangChain智能体提供数学计算能力
"""

from langchain.tools import BaseTool
from typing import Type, Union, List
from pydantic import BaseModel, Field
from app.services.math_service import math_service
import json

class MathCalculationInput(BaseModel):
    """数学计算输入参数"""
    calculation_type: str = Field(
        ..., 
        description="计算类型: basic(基础计算), scientific(科学计算), equation(解方程), statistics(统计计算), matrix(矩阵运算), calculus(微积分)"
    )
    expression: str = Field(
        "", 
        description="数学表达式，用于基础计算，例如: '2 + 3 * 4'"
    )
    operation: str = Field(
        "", 
        description="科学计算操作，例如: sin, cos, tan, log, ln, sqrt, pow, factorial, exp, abs, ceil, floor"
    )
    operands: List[Union[int, float]] = Field(
        [], 
        description="科学计算的操作数列表"
    )
    equation: str = Field(
        "", 
        description="方程字符串，例如: 'x**2 - 4 = 0' 或 '2*x + 3 = 7'"
    )
    data: List[Union[int, float]] = Field(
        [], 
        description="数值列表，用于统计计算"
    )
    # 矩阵运算参数
    matrix_a: List[List[Union[int, float]]] = Field(
        [], 
        description="矩阵A，用于矩阵运算"
    )
    matrix_b: List[List[Union[int, float]]] = Field(
        [], 
        description="矩阵B，用于矩阵运算"
    )
    matrix_operation: str = Field(
        "", 
        description="矩阵操作类型: add, subtract, multiply, determinant, transpose"
    )
    # 微积分参数
    calculus_operation: str = Field(
        "", 
        description="微积分操作类型: derivative, integral"
    )
    calculus_expression: str = Field(
        "", 
        description="微积分表达式"
    )
    variable: str = Field(
        "x", 
        description="微积分变量"
    )

class MathTool(BaseTool):
    name: str = "math_calculator"
    description: str = """
    提供数学计算功能的工具，支持以下计算类型：
    1. 基础计算: 支持加减乘除、幂运算等基本数学表达式计算
    2. 科学计算: 支持三角函数(sin,cos,tan)、对数(log,ln)、平方根(sqrt)、幂(pow)、阶乘(factorial)、指数(exp)、绝对值(abs)、向上取整(ceil)、向下取整(floor)等
    3. 解方程: 解一元方程（需要提供方程表达式）
    4. 统计计算: 计算数值列表的均值、中位数、方差、标准差等统计值
    5. 矩阵运算: 支持矩阵加法、减法、乘法、转置、行列式计算
    6. 微积分运算: 支持求导和积分运算
    
    使用示例：
    - 基础计算: {"calculation_type": "basic", "expression": "2 + 3 * 4"}
    - 科学计算: {"calculation_type": "scientific", "operation": "sin", "operands": [30]}
    - 解方程: {"calculation_type": "equation", "equation": "x**2 - 4 = 0"}
    - 统计计算: {"calculation_type": "statistics", "data": [1, 2, 3, 4, 5]}
    - 矩阵运算: {"calculation_type": "matrix", "matrix_operation": "add", "matrix_a": [[1, 2], [3, 4]], "matrix_b": [[5, 6], [7, 8]]}
    - 微积分运算: {"calculation_type": "calculus", "calculus_operation": "derivative", "calculus_expression": "x**2 + 2*x + 1"}
    """
    args_schema: Type[BaseModel] = MathCalculationInput

    def _run(self, calculation_type: str, **kwargs) -> str:
        """同步执行数学计算"""
        try:
            result = self._perform_calculation(calculation_type, **kwargs)
            return self._format_result(result)
        except Exception as e:
            return f"数学计算时出错：{str(e)}"

    async def _arun(self, calculation_type: str, **kwargs) -> str:
        """异步执行数学计算"""
        try:
            result = self._perform_calculation(calculation_type, **kwargs)
            return self._format_result(result)
        except Exception as e:
            return f"数学计算时出错：{str(e)}"
    
    def _perform_calculation(self, calculation_type: str, **kwargs) -> dict:
        """执行具体计算"""
        if calculation_type == "basic":
            expression = kwargs.get("expression", "")
            if not expression:
                return {"error": "基础计算需要提供表达式"}
            return math_service.basic_calculate(expression)
            
        elif calculation_type == "scientific":
            operation = kwargs.get("operation", "")
            operands = kwargs.get("operands", [])
            if not operation:
                return {"error": "科学计算需要提供操作类型"}
            return math_service.scientific_calculate(operation, *operands)
            
        elif calculation_type == "equation":
            equation = kwargs.get("equation", "")
            if not equation:
                return {"error": "解方程需要提供方程表达式"}
            return math_service.solve_equation(equation)
            
        elif calculation_type == "statistics":
            data = kwargs.get("data", [])
            if not data:
                return {"error": "统计计算需要提供数据列表"}
            return math_service.calculate_statistics(data)
            
        elif calculation_type == "matrix":
            matrix_operation = kwargs.get("matrix_operation", "")
            matrix_a = kwargs.get("matrix_a", [])
            matrix_b = kwargs.get("matrix_b", [])
            if not matrix_operation:
                return {"error": "矩阵运算需要提供操作类型"}
            if not matrix_a:
                return {"error": "矩阵运算需要提供矩阵A"}
            return math_service.matrix_operation(matrix_operation, matrix_a, matrix_b)
            
        elif calculation_type == "calculus":
            calculus_operation = kwargs.get("calculus_operation", "")
            calculus_expression = kwargs.get("calculus_expression", "")
            variable = kwargs.get("variable", "x")
            if not calculus_operation:
                return {"error": "微积分运算需要提供操作类型"}
            if not calculus_expression:
                return {"error": "微积分运算需要提供表达式"}
            return math_service.calculus_operation(calculus_operation, calculus_expression, variable)
            
        else:
            return {"error": f"不支持的计算类型: {calculation_type}"}
    
    def _format_result(self, result: dict) -> str:
        """格式化计算结果"""
        if "error" in result:
            return f"计算错误: {result['error']}"
        
        if "result" in result:
            # 基础计算或科学计算结果
            if "expression" in result:
                return f"表达式: {result['expression']}\n结果: {result['result']}"
            elif "operation" in result:
                # 确保arguments字段存在
                arguments = result.get("arguments", [])
                return f"操作: {result['operation']}({', '.join(map(str, arguments))})\n结果: {result['result']}"
        
        elif "solutions" in result:
            # 方程求解结果
            solutions_str = ", ".join(result['solutions'])
            return f"方程: {result['equation']}\n解: {solutions_str}"
        
        elif "mean" in result:
            # 统计计算结果
            return f"""
统计结果:
数据个数: {result['count']}
总和: {result['sum']}
平均值: {result['mean']}
中位数: {result['median']}
最小值: {result['min']}
最大值: {result['max']}
范围: {result['range']}
方差: {result['variance']}
标准差: {result['std_deviation']}
            """.strip()
        
        elif "matrix_operation" in result:
            # 矩阵运算结果
            if result['matrix_operation'] in ['add', 'subtract', 'multiply']:
                return f"""
矩阵运算:
操作: {result['matrix_operation']}
矩阵A: {result['matrix_a']}
矩阵B: {result['matrix_b']}
结果: {result['result']}
                """.strip()
            else:
                return f"""
矩阵运算:
操作: {result['matrix_operation']}
输入矩阵: {result['input_matrix']}
结果: {result['result']}
                """.strip()
        
        elif "calculus_operation" in result:
            # 微积分运算结果
            return f"""
微积分运算:
操作: {result['calculus_operation']}
表达式: {result['calculus_expression']}
变量: {result['variable']}
结果: {result['result']}
            """.strip()
        
        # 其他情况，直接返回JSON格式的结果
        return json.dumps(result, ensure_ascii=False, indent=2)

# 创建工具实例
math_tool = MathTool()