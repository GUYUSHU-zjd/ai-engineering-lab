#!/usr/bin/env python3
"""
训练DCGAN模型生成动漫头像
支持从检查点恢复训练，支持自动查找最新的检查点
"""

import sys
import os
import argparse
import torch
import numpy as np
import random
import io
import glob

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

def find_latest_checkpoint(checkpoint_dir):
    """
    查找最新的检查点文件
    
    Args:
        checkpoint_dir: 检查点目录路径
        
    Returns:
        str: 最新检查点文件路径，如果没有找到则返回None
    """
    if not os.path.exists(checkpoint_dir):
        print(f"检查点目录不存在: {checkpoint_dir}")
        return None
    
    # 查找所有检查点文件
    checkpoint_files = glob.glob(os.path.join(checkpoint_dir, "checkpoint_epoch_*.pth"))
    
    if not checkpoint_files:
        print(f"在目录 {checkpoint_dir} 中未找到检查点文件")
        return None
    
    # 按照修改时间排序，获取最新的文件
    latest_checkpoint = max(checkpoint_files, key=os.path.getmtime)
    print(f"找到最新的检查点文件: {latest_checkpoint}")
    return latest_checkpoint

def safe_torch_save(obj, path):
    """
    安全地保存PyTorch对象，解决Windows平台上的路径问题
    
    Args:
        obj: 要保存的对象
        path: 保存路径
    """
    try:
        # 使用多种方法确保路径兼容性
        # 1. 转换为绝对路径
        abs_path = os.path.abspath(path)
        
        # 2. 规范化路径
        normalized_path = os.path.normpath(abs_path)
        
        # 3. 确保父目录存在
        parent_dir = os.path.dirname(normalized_path)
        os.makedirs(parent_dir, exist_ok=True)
        
        # 4. 使用内存缓冲区进行保存（避免直接文件路径问题）
        buffer = io.BytesIO()
        torch.save(obj, buffer)
        
        # 5. 将缓冲区内容写入文件
        buffer.seek(0)
        with open(normalized_path, 'wb') as f:
            f.write(buffer.read())
        
        return True
    except Exception as e:
        print(f"保存失败: {e}")
        import traceback
        traceback.print_exc()
        return False

# 添加项目路径
project_root, src_path = add_project_root_to_path()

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

def main(checkpoint_path=None, auto_resume=False):
    print("开始模型训练...")
    
    # 加载配置
    config = Config()
    
    # 设置随机种子
    set_random_seed(config.seed)
    
    print(f"训练配置:")
    print(f"  - 训练轮数: {config.num_epochs}")
    print(f"  - 检查点间隔: {config.checkpoint_interval}")
    print(f"  - 批次大小: {config.batch_size}")
    print(f"  - 设备: {config.device}")
    print(f"  - 学习率调度器: {getattr(config, 'lr_scheduler', 'exponential')}")
    
    # 获取数据加载器
    try:
        dataloader = get_data_loader(config)
        print(f"成功加载数据集，共有 {len(dataloader.dataset)} 张图像")
    except Exception as e:
        print(f"数据加载失败: {e}")
        return 1
    
    # 创建训练器
    trainer = DCGANTrainer(config)
    
    # 处理检查点恢复逻辑
    start_epoch = 0
    # 处理自动恢复训练的逻辑
    if auto_resume:
        print("自动恢复训练模式...")
        latest_checkpoint = find_latest_checkpoint(config.checkpoint_dir)
        if latest_checkpoint and os.path.exists(latest_checkpoint):
            try:
                start_epoch = trainer.load_checkpoint(latest_checkpoint)
                print(f"成功从检查点恢复训练，从 epoch {start_epoch+1} 开始")
            except Exception as e:
                print(f"加载检查点失败: {e}")
                print("从头开始训练")
        else:
            print("未找到可用的检查点，从头开始训练")
    elif checkpoint_path is not None:
        # 用户明确指定了检查点参数
        if checkpoint_path:  # 提供了具体的检查点路径
            if os.path.exists(checkpoint_path):
                print(f"从检查点恢复训练: {checkpoint_path}")
                try:
                    start_epoch = trainer.load_checkpoint(checkpoint_path)
                    print(f"成功从检查点恢复训练，从 epoch {start_epoch+1} 开始")
                except Exception as e:
                    print(f"加载检查点失败: {e}")
                    print("从头开始训练")
            else:
                print(f"指定的检查点文件不存在: {checkpoint_path}")
        else:
            # 自动查找最新的检查点
            print("自动查找最新的检查点...")
            latest_checkpoint = find_latest_checkpoint(config.checkpoint_dir)
            if latest_checkpoint and os.path.exists(latest_checkpoint):
                try:
                    start_epoch = trainer.load_checkpoint(latest_checkpoint)
                    print(f"成功从检查点恢复训练，从 epoch {start_epoch+1} 开始")
                except Exception as e:
                    print(f"加载检查点失败: {e}")
                    print("从头开始训练")
            else:
                print("未找到可用的检查点，从头开始训练")
    else:
        # 没有指定检查点参数，从头开始训练
        print("从头开始训练...")
    
    # 开始训练
    try:
        print("\n开始训练...")
        # 传递起始epoch参数，确保训练从正确的epoch开始
        trainer.train(dataloader, start_epoch=start_epoch)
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
    parser = argparse.ArgumentParser(description='训练DCGAN模型')
    parser.add_argument('--checkpoint', type=str, nargs='?', const='', help='检查点文件路径，如果不提供具体路径则自动查找最新的检查点')
    parser.add_argument('--auto-resume', action='store_true', help='自动从最新的检查点恢复训练')
    
    args = parser.parse_args()
    
    sys.exit(main(args.checkpoint, args.auto_resume))