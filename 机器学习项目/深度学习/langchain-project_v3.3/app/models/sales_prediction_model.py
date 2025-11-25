"""
电商销售预测模型服务
基于XGBoost模型实现，本地调用模式
"""

import os
import logging
from typing import Dict, Any

# 使用统一的路径处理模块
from app.core.paths import get_project_root

# 导入模型路径配置
try:
    from models.configs.model_paths import PRETRAINED_MODELS
except ImportError:
    # 如果导入失败，使用相对路径导入
    from models.configs.model_paths import PRETRAINED_MODELS

logger = logging.getLogger(__name__)

class SalesPredictionModel:
    """电商销售预测模型服务类（本地模式）"""
    
    _instance = None
    
    def __init__(self):
        """初始化模型"""
        self.model = None
        self.model_loaded = False
        self.feature_names = None
        
        # 加载预训练模型
        model_config = PRETRAINED_MODELS.get('xgboost-sales-prediction')
        if model_config:
            model_path = model_config['path']
        else:
            raise ValueError("未找到XGBoost销售预测模型配置")
        
        if os.path.exists(model_path):
            try:
                # 导入joblib
                import joblib
                
                # 加载模型
                model_package = joblib.load(model_path)
                self.model = model_package['model']
                self.feature_names = model_package.get('feature_names', None)
                self.model_loaded = True
                logger.info(f"成功加载模型: {model_path}")
            except ImportError as e:
                logger.error(f"缺少必要的依赖库: {str(e)}")
                raise ImportError("请安装必要的依赖库: pip install joblib")
            except Exception as e:
                logger.error(f"加载模型失败: {str(e)}")
                raise
        else:
            logger.warning(f"模型文件不存在: {model_path}")
            self.model_loaded = False
    
    def predict(self, input_features: Dict[str, Any]) -> Dict[str, Any]:
        """
        对输入特征进行销售预测
        
        Args:
            input_features (dict): 输入特征数据
            
        Returns:
            dict: 预测结果
        """
        # 检查模型是否已加载
        if not self.model_loaded:
            model_config = PRETRAINED_MODELS.get('xgboost-sales-prediction')
            model_path = model_config['path'] if model_config else "未知路径"
            return {
                "error": f"模型文件未找到，请确保模型文件位于以下路径: {model_path}"
            }
        
        try:
            # 导入必要的库
            import pandas as pd
            import numpy as np
            
            # 创建DataFrame
            df = pd.DataFrame([input_features])
            
            # 如果模型保存了特征名称，则使用这些特征
            if self.feature_names:
                # 确保特征顺序与训练时一致
                # 对于缺失的特征，使用默认值0填充
                for feature in self.feature_names:
                    if feature not in df.columns:
                        df[feature] = 0
                X = df[self.feature_names]
            else:
                # 否则使用所有输入特征
                X = df
            
            # 模型预测
            prediction = self.model.predict(X)
            
            # 返回结果
            result = {
                "predicted_sales": float(prediction[0]),
                "features_used": len(X.columns)
            }
            
            return result
            
        except ImportError as e:
            logger.error(f"缺少必要的数据处理库: {str(e)}")
            return {
                "error": "请安装必要的依赖库: pip install pandas numpy"
            }
        except Exception as e:
            logger.error(f"模型预测失败: {str(e)}")
            return {
                "error": f"预测失败: {str(e)}"
            }

def get_sales_prediction_model():
    """获取电商销售预测模型实例（单例模式）"""
    if SalesPredictionModel._instance is None:
        SalesPredictionModel._instance = SalesPredictionModel()
    return SalesPredictionModel._instance