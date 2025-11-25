#!/usr/bin/env python3
"""
训练DCGAN模型生成动漫头像
"""

import sys
import os
import torch
import numpy as np
import random

def add_project_root_to_path():
    """添加项目根目录到sys.path"""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.join(current_dir, '..')
    src_path = os.path.join(project_root, 'src')
    
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
    if src_path not in sys.path:
        sys.path.insert(0, src_path)

# 添加项目路径
add_project_root_to_path()

# 导入项目模块
from src.config.config import Config
from src.utils.data_loader import get_data_loader
from src.training.trainer import DCGANTrainer

def set_random_seed(seed):
    """设置随机种子以确保实验可复现"""
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False

def main():
    # 加载配置
    config = Config()
    
    # 设置随机种子
    set_random_seed(config.seed)
    
    # 获取数据加载器
    try:
        dataloader = get_data_loader(config)
        print(f"成功加载数据集，共有 {len(dataloader.dataset)} 张图像")
    except Exception as e:
        print(f"数据加载失败: {e}")
        return 1
    
    # 创建训练器
    trainer = DCGANTrainer(config)
    
    # 开始训练
    try:
        trainer.train(dataloader)
    except KeyboardInterrupt:
        print("\n训练被用户中断")
    except Exception as e:
        print(f"训练过程中发生错误: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())