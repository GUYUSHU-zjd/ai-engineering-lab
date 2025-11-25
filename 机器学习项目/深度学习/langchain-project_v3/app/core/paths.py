"""
项目路径处理模块
提供统一的路径计算和管理功能
"""

import os
import sys
from typing import Optional

# 项目根目录
PROJECT_ROOT: Optional[str] = None

def get_project_root() -> str:
    """
    获取项目根目录路径
    
    Returns:
        str: 项目根目录的绝对路径
    """
    global PROJECT_ROOT
    
    if PROJECT_ROOT is not None:
        return PROJECT_ROOT
    
    # 尝试多种方式获取项目根目录
    # 方法1: 通过当前文件位置计算
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        # app/core/paths.py -> 项目根目录
        PROJECT_ROOT = os.path.dirname(os.path.dirname(current_dir))
        return PROJECT_ROOT
    except Exception:
        pass
    
    # 方法2: 通过工作目录计算
    try:
        current_dir = os.getcwd()
        # 检查当前目录是否为项目根目录
        if os.path.exists(os.path.join(current_dir, 'app')) and \
           os.path.exists(os.path.join(current_dir, 'models')):
            PROJECT_ROOT = current_dir
            return PROJECT_ROOT
    except Exception:
        pass
    
    # 默认返回当前工作目录
    PROJECT_ROOT = os.getcwd()
    return PROJECT_ROOT

def add_project_root_to_path() -> None:
    """
    将项目根目录添加到Python路径中
    """
    project_root = get_project_root()
    if project_root not in sys.path:
        sys.path.insert(0, project_root)

def get_model_path(model_name: str) -> str:
    """
    获取指定模型的路径
    
    Args:
        model_name (str): 模型名称
        
    Returns:
        str: 模型文件的绝对路径
    """
    project_root = get_project_root()
    return os.path.join(project_root, 'models', 'pretrained', model_name)

# 初始化时自动添加项目根目录到路径
add_project_root_to_path()