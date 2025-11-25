#!/usr/bin/env python3
"""
详细诊断脚本 - 深入分析PyTorch保存问题
"""

import sys
import os
import tempfile
import torch

def detailed_diagnosis():
    """详细诊断PyTorch保存问题"""
    print("=" * 80)
    print("开始详细诊断PyTorch保存问题...")
    print("=" * 80)
    
    # 获取项目根目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    checkpoint_dir = os.path.join(project_root, 'checkpoints')
    
    print(f"脚本目录: {script_dir}")
    print(f"项目根目录: {project_root}")
    print(f"检查点目录: {checkpoint_dir}")
    
    # 1. 检查目录状态
    print("\n--- 步骤1: 目录状态检查 ---")
    print(f"项目根目录是否存在: {os.path.exists(project_root)}")
    print(f"检查点目录是否存在: {os.path.exists(checkpoint_dir)}")
    
    if not os.path.exists(checkpoint_dir):
        print("创建检查点目录...")
        os.makedirs(checkpoint_dir, exist_ok=True)
        print(f"检查点目录创建后是否存在: {os.path.exists(checkpoint_dir)}")
    
    # 2. 测试常规文件操作
    print("\n--- 步骤2: 常规文件操作测试 ---")
    test_file = os.path.join(checkpoint_dir, "normal_file_test.txt")
    try:
        with open(test_file, 'w') as f:
            f.write("test")
        print("常规文件写入成功")
        
        if os.path.exists(test_file):
            print("文件存在性验证通过")
            os.remove(test_file)
            print("测试文件清理完成")
        else:
            print("警告: 文件写入后不存在")
    except Exception as e:
        print(f"常规文件操作失败: {e}")
    
    # 3. PyTorch保存测试的不同方法
    print("\n--- 步骤3: PyTorch保存方法测试 ---")
    test_data = {'test_key': 'test_value', 'number': 42}
    
    # 方法1: 直接使用原始路径
    print("\n方法1: 直接使用原始路径")
    test_path_1 = os.path.join(checkpoint_dir, "torch_test_1.pth")
    print(f"测试路径: {test_path_1}")
    try:
        torch.save(test_data, test_path_1)
        print("方法1成功")
        if os.path.exists(test_path_1):
            os.remove(test_path_1)
    except Exception as e:
        print(f"方法1失败: {e}")
    
    # 方法2: 使用规范化路径
    print("\n方法2: 使用规范化路径")
    normalized_path = os.path.normpath(test_path_1)
    print(f"规范化路径: {normalized_path}")
    try:
        torch.save(test_data, normalized_path)
        print("方法2成功")
        if os.path.exists(normalized_path):
            os.remove(normalized_path)
    except Exception as e:
        print(f"方法2失败: {e}")
    
    # 方法3: 使用字符串表示的规范化路径
    print("\n方法3: 使用字符串表示的规范化路径")
    str_normalized_path = str(os.path.normpath(test_path_1))
    print(f"字符串规范化路径: {str_normalized_path}")
    try:
        torch.save(test_data, str_normalized_path)
        print("方法3成功")
        if os.path.exists(str_normalized_path):
            os.remove(str_normalized_path)
    except Exception as e:
        print(f"方法3失败: {e}")
    
    # 方法4: 分步创建目录和保存
    print("\n方法4: 分步创建目录和保存")
    test_path_4 = os.path.join(checkpoint_dir, "torch_test_4.pth")
    try:
        # 确保父目录存在
        parent_dir = os.path.dirname(test_path_4)
        print(f"父目录: {parent_dir}")
        print(f"父目录是否存在: {os.path.exists(parent_dir)}")
        
        if not os.path.exists(parent_dir):
            print("手动创建父目录")
            os.makedirs(parent_dir, exist_ok=True)
        
        print("保存模型...")
        torch.save(test_data, test_path_4)
        print("方法4成功")
        if os.path.exists(test_path_4):
            os.remove(test_path_4)
    except Exception as e:
        print(f"方法4失败: {e}")
        import traceback
        traceback.print_exc()
    
    # 方法5: 使用tempfile测试
    print("\n方法5: 使用tempfile测试")
    try:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = os.path.join(temp_dir, "torch_temp_test.pth")
            print(f"临时路径: {temp_path}")
            torch.save(test_data, temp_path)
            print("方法5成功")
    except Exception as e:
        print(f"方法5失败: {e}")
        import traceback
        traceback.print_exc()
    
    # 4. 权限测试
    print("\n--- 步骤4: 权限详细测试 ---")
    print(f"检查点目录权限: {oct(os.stat(checkpoint_dir).st_mode)[-3:]}")
    
    # 5. 字符编码测试
    print("\n--- 步骤5: 路径字符编码测试 ---")
    try:
        # 测试ASCII路径
        with tempfile.TemporaryDirectory() as temp_dir:
            ascii_path = os.path.join(temp_dir, "ascii_test.pth")
            torch.save(test_data, ascii_path)
            print("ASCII路径测试成功")
    except Exception as e:
        print(f"ASCII路径测试失败: {e}")
    
    print("\n" + "=" * 80)
    print("详细诊断完成")
    print("=" * 80)

def test_absolute_paths():
    """测试绝对路径"""
    print("\n--- 绝对路径测试 ---")
    
    # 获取项目根目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    checkpoint_dir = os.path.join(project_root, 'checkpoints')
    
    # 确保目录存在
    os.makedirs(checkpoint_dir, exist_ok=True)
    
    # 使用绝对路径
    abs_test_path = os.path.abspath(os.path.join(checkpoint_dir, "abs_test.pth"))
    print(f"绝对路径: {abs_test_path}")
    
    test_data = {'test': 'absolute_path'}
    try:
        torch.save(test_data, abs_test_path)
        print("绝对路径保存成功")
        if os.path.exists(abs_test_path):
            loaded = torch.load(abs_test_path)
            print(f"加载数据: {loaded}")
            os.remove(abs_test_path)
            print("清理完成")
    except Exception as e:
        print(f"绝对路径测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("运行详细诊断测试...")
    detailed_diagnosis()
    test_absolute_paths()
    
    print("\n所有测试完成!")
#!/usr/bin/env python3
"""
测试整个DCGAN训练流程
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
from src.models.dcgan import Generator, Discriminator
from src.training.losses import get_loss_function

def test_config_loading():
    """测试配置加载"""
    print("测试1: 配置加载...")
    try:
        config = Config()
        print(f"  ✓ 配置加载成功")
        print(f"  ✓ 数据路径: {config.data_path}")
        print(f"  ✓ 检查点目录: {config.checkpoint_dir}")
        print(f"  ✓ 样本目录: {config.sample_dir}")
        print(f"  ✓ 设备: {config.device}")
        print(f"  ✓ 训练轮数: {config.num_epochs}")
        print(f"  ✓ 检查点间隔: {config.checkpoint_interval}")
        return True, config
    except Exception as e:
        print(f"  ✗ 配置加载失败: {e}")
        return False, None

def test_data_loading(config):
    """测试数据加载"""
    print("\n测试2: 数据加载...")
    try:
        dataloader = get_data_loader(config)
        print(f"  ✓ 数据加载成功")
        print(f"  ✓ 数据集大小: {len(dataloader.dataset)} 张图像")
        print(f"  ✓ 批次大小: {config.batch_size}")
        print(f"  ✓ 数据形状: {next(iter(dataloader))[0].shape}")
        return True
    except Exception as e:
        print(f"  ✗ 数据加载失败: {e}")
        return False

def test_model_creation(config):
    """测试模型创建"""
    print("\n测试3: 模型创建...")
    try:
        generator = Generator(config.latent_dim, config.ngf, config.nc)
        discriminator = Discriminator(config.nc, config.ndf)
        
        # 测试设备迁移
        generator.to(config.device)
        discriminator.to(config.device)
        
        # 测试前向传播
        batch_size = 4
        noise = torch.randn(batch_size, config.latent_dim, 1, 1, device=config.device)
        fake_data = generator(noise)
        disc_output = discriminator(fake_data)
        
        print(f"  ✓ 生成器创建成功")
        print(f"  ✓ 判别器创建成功")
        print(f"  ✓ 生成器输出形状: {fake_data.shape}")
        print(f"  ✓ 判别器输出形状: {disc_output.shape}")
        return True
    except Exception as e:
        print(f"  ✗ 模型创建失败: {e}")
        return False

def test_loss_functions():
    """测试损失函数"""
    print("\n测试4: 损失函数...")
    try:
        criterion = get_loss_function()
        print(f"  ✓ 损失函数创建成功: {type(criterion).__name__}")
        return True
    except Exception as e:
        print(f"  ✗ 损失函数创建失败: {e}")
        return False

def test_directory_creation(config):
    """测试目录创建"""
    print("\n测试5: 目录创建...")
    try:
        os.makedirs(config.sample_dir, exist_ok=True)
        os.makedirs(config.checkpoint_dir, exist_ok=True)
        print(f"  ✓ 样本目录创建成功: {config.sample_dir}")
        print(f"  ✓ 检查点目录创建成功: {config.checkpoint_dir}")
        return True
    except Exception as e:
        print(f"  ✗ 目录创建失败: {e}")
        return False

def main():
    print("开始测试DCGAN训练流程...\n")
    
    # 测试配置加载
    success, config = test_config_loading()
    if not success:
        return 1
    
    # 测试数据加载
    success = test_data_loading(config)
    if not success:
        return 1
    
    # 测试模型创建
    success = test_model_creation(config)
    if not success:
        return 1
    
    # 测试损失函数
    success = test_loss_functions()
    if not success:
        return 1
    
    # 测试目录创建
    success = test_directory_creation(config)
    if not success:
        return 1
    
    print("\n🎉 所有测试通过！训练流程准备就绪。")
    return 0

if __name__ == "__main__":
    sys.exit(main())