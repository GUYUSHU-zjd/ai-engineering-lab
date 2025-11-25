#!/usr/bin/env python3
"""
测试新的PyTorch保存方案
"""

import sys
import os
import io
import torch

def test_new_save_method():
    """测试新的保存方法"""
    print("=" * 60)
    print("测试新的PyTorch保存方案...")
    print("=" * 60)
    
    # 获取项目根目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    checkpoint_dir = os.path.join(project_root, 'checkpoints')
    
    print(f"项目根目录: {project_root}")
    print(f"检查点目录: {checkpoint_dir}")
    
    # 确保目录存在
    os.makedirs(checkpoint_dir, exist_ok=True)
    
    # 创建测试数据
    test_data = {
        'model_state': {'layer1': torch.randn(10, 10), 'layer2': torch.randn(5, 5)},
        'epoch': 10,
        'loss': 0.5
    }
    
    # 测试路径
    test_path = os.path.join(checkpoint_dir, 'new_save_test.pth')
    print(f"测试路径: {test_path}")
    
    try:
        print("\n使用新的保存方法...")
        # 使用内存缓冲区进行保存
        buffer = io.BytesIO()
        torch.save(test_data, buffer)
        
        # 将缓冲区内容写入文件
        buffer.seek(0)
        with open(test_path, 'wb') as f:
            f.write(buffer.read())
        
        print("保存成功!")
        
        # 验证文件是否存在
        if os.path.exists(test_path):
            print("文件存在验证通过")
            
            # 尝试加载文件
            print("尝试加载保存的文件...")
            loaded_data = torch.load(test_path)
            print(f"加载成功，数据键: {list(loaded_data.keys())}")
            
            # 清理测试文件
            os.remove(test_path)
            print("测试文件清理完成")
        else:
            print("错误: 文件不存在")
            
    except Exception as e:
        print(f"新的保存方法失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n" + "=" * 60)
    print("新的保存方案测试完成")
    print("=" * 60)
    return True

def test_original_safe_save():
    """测试原始的安全保存方法"""
    print("\n--- 测试原始安全保存方法 ---")
    
    # 获取项目根目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    checkpoint_dir = os.path.join(project_root, 'checkpoints')
    
    # 确保目录存在
    os.makedirs(checkpoint_dir, exist_ok=True)
    
    # 创建测试数据
    test_data = {'test': 'data'}
    
    # 测试路径
    test_path = os.path.join(checkpoint_dir, 'original_safe_test.pth')
    print(f"测试路径: {test_path}")
    
    try:
        # 使用原始的安全保存方法
        abs_path = os.path.abspath(test_path)
        normalized_path = os.path.normpath(abs_path)
        parent_dir = os.path.dirname(normalized_path)
        os.makedirs(parent_dir, exist_ok=True)
        
        # 使用内存缓冲区
        buffer = io.BytesIO()
        torch.save(test_data, buffer)
        
        # 写入文件
        buffer.seek(0)
        with open(normalized_path, 'wb') as f:
            f.write(buffer.read())
        
        print("原始安全保存方法成功!")
        
        # 清理
        if os.path.exists(normalized_path):
            os.remove(normalized_path)
            print("测试文件清理完成")
            
    except Exception as e:
        print(f"原始安全保存方法失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    print("运行PyTorch保存方案测试...")
    
    success1 = test_new_save_method()
    success2 = test_original_safe_save()
    
    if success1 and success2:
        print("\n🎉 所有保存方案测试通过!")
        sys.exit(0)
    else:
        print("\n❌ 保存方案测试失败!")
        sys.exit(1)