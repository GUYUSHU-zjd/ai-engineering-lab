"""
电商销售预测工具
为LangChain智能体提供销售预测能力（本地调用模式）
"""

from typing import Type, Dict, Any
from pydantic import BaseModel, Field
from langchain.tools import BaseTool

# 导入模型
from app.models.sales_prediction_model import get_sales_prediction_model

class SalesPredictionInput(BaseModel):
    """电商销售预测输入参数"""
    features: Dict[str, Any] = Field(..., description="特征字典，包含模型所需的所有特征")

class SalesPredictionTool(BaseTool):
    name: str = "sales_prediction"
    description: str = """
    电商销售预测工具，基于XGBoost机器学习模型
    可以预测下周的销售额
    
    输入参数:
    - features: 特征字典，包含模型所需的所有特征
    
    返回结果包含:
    - predicted_sales: 预测的销售额
    - features_used: 使用的特征数量
    
    使用示例:
    {
        "features": {
            "product_id": "P001",
            "store_id": "S001", 
            "avg_monthly_sales": 5000.0,
            "last_week_sales": 1200.0,
            "promotion_flag": 1,
            "month": 12
        }
    }
    """
    args_schema: Type[BaseModel] = SalesPredictionInput

    def _run(self, features: Dict[str, Any]) -> str:
        """同步执行销售预测"""
        try:
            # 获取模型实例
            model = get_sales_prediction_model()
            
            # 检查模型是否已加载
            if not (hasattr(model, 'model_loaded') and model.model_loaded):
                return "错误: 模型未加载，请检查模型文件是否存在"
            
            # 执行预测
            result = model.predict(features)
            
            # 检查是否有错误
            if "error" in result:
                return f"错误: {result['error']}"
            
            # 格式化结果
            return f"""
电商销售预测结果:
预测销售额: {result['predicted_sales']:.2f}
使用的特征数量: {result['features_used']}
            """.strip()
            
        except Exception as e:
            return f"销售预测时出错：{str(e)}"

    async def _arun(self, features: Dict[str, Any]) -> str:
        """异步执行销售预测"""
        return self._run(features)

# 创建工具实例
sales_prediction_tool = SalesPredictionTool()