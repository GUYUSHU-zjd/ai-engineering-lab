#!/usr/bin/env python3
"""
快速训练测试脚本 - 使用少量数据测试完整训练流程
"""

import sys
import os
import torch
import numpy as np
import random
from torch.utils.data import Subset

def add_project_root_to_path():
    """添加项目根目录到sys.path"""
    # 获取当前文件的绝对路径
    current_file = os.path.abspath(__file__)
    # 获取当前文件所在目录
    current_dir = os.path.dirname(current_file)
    # 获取项目根目录 (假设 scripts 在项目根目录下)
    project_root = os.path.dirname(current_dir)
    # 构建 src 目录路径
    src_path = os.path.join(project_root, 'src')
    
    # 规范化路径，解决跨平台路径分隔符问题
    project_root = os.path.normpath(project_root)
    src_path = os.path.normpath(src_path)
    
    # 添加路径到 sys.path
    for path in [project_root, src_path]:
        if path not in sys.path:
            sys.path.insert(0, path)
    return project_root, src_path

# 添加项目路径
project_root, src_path = add_project_root_to_path()
print(f"项目根目录: {project_root}")
print(f"源代码目录: {src_path}")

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
    print("开始快速训练测试...")
    print("使用少量数据(前500张图像)验证完整训练流程")
    
    # 加载配置
    config = Config()
    
    # 修改配置以适应快速测试
    config.num_epochs = 3  # 只训练3个epoch
    config.checkpoint_interval = 1  # 每个epoch都保存检查点
    
    # 使用独立的检查点和样本目录，避免覆盖已有模型
    config.checkpoint_dir = os.path.join(config.project_root, 'checkpoints_test')
    config.sample_dir = os.path.join(config.project_root, 'samples_test')
    
    print(f"训练配置:")
    print(f"  - 训练轮数: {config.num_epochs}")
    print(f"  - 检查点间隔: {config.checkpoint_interval}")
    print(f"  - 批次大小: {config.batch_size}")
    print(f"  - 设备: {config.device}")
    print(f"  - 检查点目录: {config.checkpoint_dir}")
    print(f"  - 样本目录: {config.sample_dir}")
    
    # 设置随机种子
    set_random_seed(config.seed)
    
    # 获取数据加载器
    try:
        full_dataloader = get_data_loader(config)
        print(f"成功加载完整数据集，共有 {len(full_dataloader.dataset)} 张图像")
        
        # 创建一个只使用前500张图像的子集
        if len(full_dataloader.dataset) > 500:
            subset_indices = list(range(500))
            subset_dataset = Subset(full_dataloader.dataset, subset_indices)
            from torch.utils.data import DataLoader
            dataloader = DataLoader(
                subset_dataset, 
                batch_size=config.batch_size, 
                shuffle=True, 
                num_workers=config.num_workers,
                pin_memory=True
            )
            print(f"使用数据子集，共 {len(subset_dataset)} 张图像")
        else:
            dataloader = full_dataloader
            print(f"使用完整数据集进行测试")
            
    except Exception as e:
        print(f"数据加载失败: {e}")
        return 1
    
    # 创建训练器
    trainer = DCGANTrainer(config)
    
    # 开始训练
    try:
        print("\n开始训练...")
        trainer.train(dataloader)
        print("训练完成!")
        return 0
    except KeyboardInterrupt:
        print("\n训练被用户中断")
        return 1
    except Exception as e:
        print(f"训练过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())