"""
模型服务核心实现
提供统一的模型管理功能
"""
import logging
from typing import Optional, Dict, Any, List

logger = logging.getLogger(__name__)

class ModelManager:
    """统一模型管理器"""
    
    _instance = None
    
    def __init__(self):
        self.models: Dict[str, Any] = {}
        self.model_loaders: Dict[str, callable] = {}
    
    @classmethod
    def get_instance(cls):
        """获取模型管理器单例实例"""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance
    
    def register_model_loader(self, model_name: str, loader: callable) -> None:
        """
        注册模型加载器
        
        Args:
            model_name: 模型名称
            loader: 模型加载函数
        """
        self.model_loaders[model_name] = loader
        logger.info(f"模型加载器已注册: {model_name}")
    
    def load_model(self, model_name: str) -> bool:
        """
        加载模型
        
        Args:
            model_name: 模型名称
            
        Returns:
            bool: 加载成功返回True
        """
        if model_name in self.models:
            logger.info(f"模型已加载: {model_name}")
            return True
            
        if model_name not in self.model_loaders:
            logger.error(f"未找到模型加载器: {model_name}")
            return False
            
        try:
            model = self.model_loaders[model_name]()
            self.models[model_name] = model
            logger.info(f"模型加载成功: {model_name}")
            return True
        except Exception as e:
            logger.error(f"模型加载失败: {model_name}, 错误: {str(e)}")
            return False
    
    def get_model(self, model_name: str) -> Optional[Any]:
        """
        获取模型实例
        
        Args:
            model_name: 模型名称
            
        Returns:
            模型实例或None
        """
        if model_name not in self.models:
            # 尝试自动加载模型
            if not self.load_model(model_name):
                return None
                
        return self.models.get(model_name)
    
    def unload_model(self, model_name: str) -> bool:
        """
        卸载模型
        
        Args:
            model_name: 模型名称
            
        Returns:
            bool: 卸载成功返回True
        """
        if model_name in self.models:
            # 如果模型有清理方法，则调用它
            model = self.models[model_name]
            if hasattr(model, 'cleanup'):
                try:
                    model.cleanup()
                except Exception as e:
                    logger.warning(f"模型清理失败: {model_name}, 错误: {str(e)}")
            
            del self.models[model_name]
            logger.info(f"模型已卸载: {model_name}")
            return True
        return False
    
    def list_models(self) -> List[str]:
        """
        列出所有已加载的模型
        
        Returns:
            模型名称列表
        """
        return list(self.models.keys())
    
    def list_available_models(self) -> List[str]:
        """
        列出所有可用的模型
        
        Returns:
            可用模型名称列表
        """
        return list(self.model_loaders.keys())

# 初始化模型管理器
model_manager = ModelManager.get_instance()

# 注册现有的模型加载器
from .digit_recognition_model import get_digit_recognition_model
from .sales_prediction_model import get_sales_prediction_model

model_manager.register_model_loader("digit_recognition", get_digit_recognition_model)
model_manager.register_model_loader("sales_prediction", get_sales_prediction_model)