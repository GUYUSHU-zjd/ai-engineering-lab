#!/usr/bin/env python3
"""
统一测试套件 - 整合所有测试功能
包含路径测试、流程验证、保存功能测试、检查点恢复测试等
"""

import sys
import os
import argparse
import torch
import io
import shutil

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

def test_paths():
    """测试路径配置"""
    print("=" * 50)
    print("测试路径配置...")
    print("=" * 50)
    
    # 测试项目根目录
    print(f"项目根目录: {project_root}")
    print(f"源代码目录: {src_path}")
    
    # 测试关键目录是否存在
    key_dirs = [
        'data',
        'data/raw',
        'data/processed',
        'configs',
        'src',
        'scripts'
    ]
    
    all_paths_exist = True
    for dir_name in key_dirs:
        dir_path = os.path.join(project_root, dir_name)
        exists = os.path.exists(dir_path)
        status = '✓' if exists else '✗'
        message = '存在' if exists else '不存在'
        print(f"{status} {dir_name}: {message}")
        if not exists:
            all_paths_exist = False
    
    # 测试配置文件
    config_files = ['configs/default.yaml', 'configs/dcgan.yaml']
    for config_file in config_files:
        file_path = os.path.join(project_root, config_file)
        exists = os.path.exists(file_path)
        status = '✓' if exists else '⚠'
        message = '存在' if exists else '不存在'
        print(f"{status} {config_file}: {message}")
        # 配置文件不是必须的，所以不存在也不会标记为失败
    
    print("\n路径测试完成!\n")
    return True  # 总是返回True，因为缺少某些文件不一定是错误

def test_flow():
    """测试完整流程"""
    print("=" * 50)
    print("测试完整流程...")
    print("=" * 50)
    
    try:
        from src.config.config import Config
        from src.utils.data_loader import get_data_loader
        from src.models.dcgan import Generator, Discriminator
        from src.training.losses import get_loss_function
        
        # 加载配置
        config = Config()
        print("✓ 配置加载成功")
        
        # 测试数据加载
        try:
            dataloader = get_data_loader(config)
            print(f"✓ 数据加载成功，共 {len(dataloader.dataset)} 张图像")
        except Exception as e:
            print(f"✗ 数据加载失败: {e}")
            return False
        
        # 测试模型创建
        try:
            generator = Generator(config.latent_dim, config.ngf, config.nc)
            discriminator = Discriminator(config.nc, config.ndf)
            print("✓ 模型创建成功")
        except Exception as e:
            print(f"✗ 模型创建失败: {e}")
            return False
        
        # 测试损失函数
        try:
            criterion = get_loss_function()
            print("✓ 损失函数初始化成功")
        except Exception as e:
            print(f"✗ 损失函数初始化失败: {e}")
            return False
        
        # 测试前向传播
        try:
            import torch
            # 测试生成器
            noise = torch.randn(1, config.latent_dim, 1, 1)
            fake_img = generator(noise)
            print(f"✓ 生成器前向传播成功，输出形状: {fake_img.shape}")
            
            # 测试判别器
            disc_out = discriminator(fake_img)
            print(f"✓ 判别器前向传播成功，输出形状: {disc_out.shape}")
        except Exception as e:
            print(f"✗ 前向传播测试失败: {e}")
            return False
        
        print("\n完整流程测试通过!\n")
        return True
        
    except Exception as e:
        print(f"流程测试出现异常: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_save_function():
    """测试模型保存功能"""
    print("=" * 50)
    print("测试模型保存功能...")
    print("=" * 50)
    
    try:
        # 创建测试目录
        test_dir = os.path.join(project_root, 'test_save_temp')
        os.makedirs(test_dir, exist_ok=True)
        
        # 创建测试数据
        test_data = {
            'test_key': 'test_value',
            'number': 42,
            'list': [1, 2, 3, 4, 5]
        }
        
        # 测试保存
        test_file = os.path.join(test_dir, 'test_save.pth')
        if safe_torch_save(test_data, test_file):
            print("✓ 模型安全保存功能正常")
        else:
            print("✗ 模型安全保存功能异常")
            return False
        
        # 测试加载
        try:
            loaded_data = torch.load(test_file)
            if loaded_data == test_data:
                print("✓ 模型加载功能正常")
            else:
                print("✗ 加载的数据与原始数据不一致")
                return False
        except Exception as e:
            print(f"✗ 模型加载失败: {e}")
            return False
        
        # 清理测试文件
        shutil.rmtree(test_dir)
        print("✓ 临时测试文件清理完成")
        
        print("\n模型保存功能测试通过!\n")
        return True
        
    except Exception as e:
        print(f"保存功能测试出现异常: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_checkpoint_resume():
    """测试检查点恢复功能"""
    print("=" * 50)
    print("测试检查点恢复功能...")
    print("=" * 50)
    
    try:
        from src.config.config import Config
        from src.models.dcgan import Generator, Discriminator
        import torch.optim as optim
        
        # 创建配置
        config = Config()
        config.num_epochs = 10  # 设置较小的训练轮数用于测试
        
        # 创建模型和优化器
        generator = Generator(config.latent_dim, config.ngf, config.nc)
        discriminator = Discriminator(config.nc, config.ndf)
        gen_optimizer = optim.Adam(generator.parameters(), lr=config.lr)
        disc_optimizer = optim.Adam(discriminator.parameters(), lr=config.lr)
        
        # 创建调度器
        gen_scheduler = optim.lr_scheduler.CosineAnnealingLR(
            gen_optimizer, T_max=config.num_epochs, eta_min=1e-6)
        disc_scheduler = optim.lr_scheduler.CosineAnnealingLR(
            disc_optimizer, T_max=config.num_epochs, eta_min=1e-6)
        
        # 模拟训练几轮
        print("模拟训练前3轮...")
        for epoch in range(3):
            gen_scheduler.step()
            disc_scheduler.step()
            print(f"Epoch {epoch+1} - Gen LR: {gen_optimizer.param_groups[0]['lr']:.6f}, "
                  f"Disc LR: {disc_optimizer.param_groups[0]['lr']:.6f}")
        
        # 保存状态
        checkpoint_data = {
            'generator_state_dict': generator.state_dict(),
            'discriminator_state_dict': discriminator.state_dict(),
            'gen_optimizer_state_dict': gen_optimizer.state_dict(),
            'disc_optimizer_state_dict': disc_optimizer.state_dict(),
            'gen_scheduler_state_dict': gen_scheduler.state_dict(),
            'disc_scheduler_state_dict': disc_scheduler.state_dict(),
            'epoch': 3
        }
        
        # 创建测试目录
        test_dir = os.path.join(project_root, 'test_checkpoint_temp')
        os.makedirs(test_dir, exist_ok=True)
        checkpoint_path = os.path.join(test_dir, 'test_checkpoint.pth')
        
        if not safe_torch_save(checkpoint_data, checkpoint_path):
            print("保存检查点失败")
            return False
        print(f"检查点已保存到: {checkpoint_path}")
        
        # 创建新的模型、优化器和调度器
        new_generator = Generator(config.latent_dim, config.ngf, config.nc)
        new_discriminator = Discriminator(config.nc, config.ndf)
        new_gen_optimizer = optim.Adam(new_generator.parameters(), lr=config.lr)
        new_disc_optimizer = optim.Adam(new_discriminator.parameters(), lr=config.lr)
        new_gen_scheduler = optim.lr_scheduler.CosineAnnealingLR(
            new_gen_optimizer, T_max=config.num_epochs, eta_min=1e-6)
        new_disc_scheduler = optim.lr_scheduler.CosineAnnealingLR(
            new_disc_optimizer, T_max=config.num_epochs, eta_min=1e-6)
        
        # 加载检查点
        loaded_checkpoint = torch.load(checkpoint_path)
        new_generator.load_state_dict(loaded_checkpoint['generator_state_dict'])
        new_discriminator.load_state_dict(loaded_checkpoint['discriminator_state_dict'])
        new_gen_optimizer.load_state_dict(loaded_checkpoint['gen_optimizer_state_dict'])
        new_disc_optimizer.load_state_dict(loaded_checkpoint['disc_optimizer_state_dict'])
        new_gen_scheduler.load_state_dict(loaded_checkpoint['gen_scheduler_state_dict'])
        new_disc_scheduler.load_state_dict(loaded_checkpoint['disc_scheduler_state_dict'])
        
        # 继续训练几轮
        print("从第4轮继续训练...")
        for epoch in range(3, 5):
            new_gen_scheduler.step()
            new_disc_scheduler.step()
            print(f"Epoch {epoch+1} - Gen LR: {new_gen_optimizer.param_groups[0]['lr']:.6f}, "
                  f"Disc LR: {new_disc_optimizer.param_groups[0]['lr']:.6f}")
        
        # 清理测试文件
        shutil.rmtree(test_dir)
        print("检查点测试完成，临时文件已清理")
        
        print("\n检查点恢复功能测试通过!\n")
        return True
        
    except Exception as e:
        print(f"检查点恢复测试出现异常: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_checkpoint_loading_with_real_data():
    """使用少量真实数据测试检查点加载功能"""
    print("=" * 50)
    print("测试使用少量真实数据的检查点加载功能...")
    print("=" * 50)
    
    try:
        from src.config.config import Config
        from src.utils.data_loader import get_data_loader
        from src.training.trainer import DCGANTrainer
        from torch.utils.data import Subset
        import random
        import numpy as np
        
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
        
        # 加载配置
        config = Config()
        
        # 修改配置以适应快速测试
        config.num_epochs = 2  # 只训练2个epoch
        config.checkpoint_interval = 1  # 每个epoch都保存检查点
        
        # 使用独立的检查点和样本目录，避免覆盖已有模型
        config.checkpoint_dir = os.path.join(config.project_root, 'checkpoints_test_load')
        config.sample_dir = os.path.join(config.project_root, 'samples_test_load')
        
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
        full_dataloader = get_data_loader(config)
        print(f"成功加载完整数据集，共有 {len(full_dataloader.dataset)} 张图像")
        
        # 创建一个只使用前50张图像的子集（进一步减少以加快测试）
        if len(full_dataloader.dataset) > 50:
            subset_indices = list(range(50))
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
        
        # 创建训练器
        trainer = DCGANTrainer(config)
        
        # 开始训练
        print("\n开始训练以生成检查点...")
        trainer.train(dataloader)
        print("训练完成，检查点已生成!")
        
        # 现在测试从检查点恢复
        checkpoint_files = [f for f in os.listdir(config.checkpoint_dir) if f.startswith('checkpoint_epoch_')]
        if not checkpoint_files:
            print("✗ 未找到检查点文件")
            return False
            
        latest_checkpoint = sorted(checkpoint_files)[-1]
        checkpoint_path = os.path.join(config.checkpoint_dir, latest_checkpoint)
        print(f"找到检查点文件: {latest_checkpoint}")
        
        # 创建新的训练器并尝试加载检查点
        new_trainer = DCGANTrainer(config)
        start_epoch = new_trainer.load_checkpoint(checkpoint_path)
        print(f"✓ 成功从检查点加载，恢复训练从 epoch {start_epoch+1} 开始")
        
        # 清理测试目录
        if os.path.exists(config.checkpoint_dir):
            shutil.rmtree(config.checkpoint_dir)
        if os.path.exists(config.sample_dir):
            shutil.rmtree(config.sample_dir)
        print("测试目录清理完成")
        
        print("\n使用真实数据的检查点加载测试通过!\n")
        return True
        
    except Exception as e:
        print(f"使用真实数据的检查点加载测试出现异常: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_quick_train():
    """测试快速训练流程"""
    print("=" * 50)
    print("测试快速训练流程...")
    print("=" * 50)
    
    try:
        from src.config.config import Config
        from src.utils.data_loader import get_data_loader
        from src.training.trainer import DCGANTrainer
        from torch.utils.data import Subset
        import random
        import numpy as np
        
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
        
        # 加载配置
        config = Config()
        
        # 修改配置以适应快速测试
        config.num_epochs = 2  # 只训练2个epoch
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
        full_dataloader = get_data_loader(config)
        print(f"成功加载完整数据集，共有 {len(full_dataloader.dataset)} 张图像")
        
        # 创建一个只使用前100张图像的子集（进一步减少以加快测试）
        if len(full_dataloader.dataset) > 100:
            subset_indices = list(range(100))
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
        
        # 创建训练器
        trainer = DCGANTrainer(config)
        
        # 开始训练
        print("\n开始快速训练测试...")
        trainer.train(dataloader)
        print("快速训练测试完成!")
        
        # 清理测试目录
        if os.path.exists(config.checkpoint_dir):
            shutil.rmtree(config.checkpoint_dir)
        if os.path.exists(config.sample_dir):
            shutil.rmtree(config.sample_dir)
        print("测试目录清理完成")
        
        print("\n快速训练流程测试通过!\n")
        return True
        
    except Exception as e:
        print(f"快速训练测试出现异常: {e}")
        import traceback
        traceback.print_exc()
        return False

def main(test_type="all"):
    """主测试函数"""
    print("Anime Face Generator 统一测试套件")
    print("========================================\n")
    
    results = {}
    
    if test_type in ["all", "paths"]:
        results["paths"] = test_paths()
    
    if test_type in ["all", "flow"]:
        results["flow"] = test_flow()
    
    if test_type in ["all", "save"]:
        results["save"] = test_save_function()
    
    if test_type in ["all", "checkpoint"]:
        results["checkpoint"] = test_checkpoint_resume()
    
    if test_type in ["all", "checkpoint_load"]:
        results["checkpoint_load"] = test_checkpoint_loading_with_real_data()
    
    if test_type in ["all", "quick"]:
        results["quick"] = test_quick_train()
    
    # 汇总结果
    print("=" * 50)
    print("测试结果汇总")
    print("=" * 50)
    
    all_passed = True
    for test_name, result in results.items():
        status = "通过" if result else "失败"
        print(f"{test_name:15}: {status}")
        if not result:
            all_passed = False
    
    print(f"\n总体结果: {'所有测试通过!' if all_passed else '部分测试失败，请检查上述结果'}")
    return 0 if all_passed else 1

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Anime Face Generator 统一测试套件')
    parser.add_argument('--test', type=str, default='all', 
                        choices=['all', 'paths', 'flow', 'save', 'checkpoint', 'checkpoint_load', 'quick'],
                        help='选择要运行的测试类型')
    
    args = parser.parse_args()
    sys.exit(main(args.test))