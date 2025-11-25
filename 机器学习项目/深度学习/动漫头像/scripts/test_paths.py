#!/usr/bin/env python3
"""
诊断脚本 - 用于找出路径和权限问题的根本原因
"""

import sys
import os
import tempfile

def diagnose_path_issue():
    """诊断路径问题"""
    print("=" * 60)
    print("开始诊断路径问题...")
    print("=" * 60)
    
    # 获取项目根目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    
    print(f"脚本目录: {script_dir}")
    print(f"项目根目录: {project_root}")
    
    # 构造检查点目录路径
    checkpoint_dir = os.path.join(project_root, 'checkpoints')
    print(f"检查点目录路径: {checkpoint_dir}")
    print(f"检查点目录路径(规范化): {os.path.normpath(checkpoint_dir)}")
    
    # 检查各种路径属性
    print("\n--- 路径属性检查 ---")
    print(f"项目根目录是否存在: {os.path.exists(project_root)}")
    print(f"项目根目录是否为目录: {os.path.isdir(project_root)}")
    print(f"检查点目录是否存在: {os.path.exists(checkpoint_dir)}")
    print(f"检查点目录是否为目录: {os.path.isdir(checkpoint_dir)}")
    
    # 检查权限
    print("\n--- 权限检查 ---")
    print(f"项目根目录是否可读: {os.access(project_root, os.R_OK)}")
    print(f"项目根目录是否可写: {os.access(project_root, os.W_OK)}")
    print(f"项目根目录是否可执行: {os.access(project_root, os.X_OK)}")
    
    if os.path.exists(checkpoint_dir):
        print(f"检查点目录是否可读: {os.access(checkpoint_dir, os.R_OK)}")
        print(f"检查点目录是否可写: {os.access(checkpoint_dir, os.W_OK)}")
        print(f"检查点目录是否可执行: {os.access(checkpoint_dir, os.X_OK)}")
    
    # 尝试创建目录
    print("\n--- 目录创建测试 ---")
    try:
        print(f"尝试创建目录: {checkpoint_dir}")
        os.makedirs(checkpoint_dir, exist_ok=True)
        print("目录创建成功")
        print(f"检查点目录是否存在: {os.path.exists(checkpoint_dir)}")
        print(f"检查点目录是否为目录: {os.path.isdir(checkpoint_dir)}")
    except Exception as e:
        print(f"目录创建失败: {e}")
        return False
    
    # 尝试写入文件
    print("\n--- 文件写入测试 ---")
    test_file = os.path.join(checkpoint_dir, "test_write.txt")
    try:
        print(f"尝试写入文件: {test_file}")
        with open(test_file, 'w') as f:
            f.write("测试内容")
        print("文件写入成功")
        
        # 检查文件是否存在
        print(f"测试文件是否存在: {os.path.exists(test_file)}")
        
        # 删除测试文件
        os.remove(test_file)
        print("测试文件删除成功")
    except Exception as e:
        print(f"文件写入失败: {e}")
        return False
    
    # 使用tempfile测试
    print("\n--- Tempfile模块测试 ---")
    try:
        with tempfile.TemporaryDirectory(dir=project_root) as temp_dir:
            print(f"Tempfile目录创建成功: {temp_dir}")
            temp_file = os.path.join(temp_dir, "temp_test.txt")
            with open(temp_file, 'w') as f:
                f.write("temp test")
            print("Tempfile文件写入成功")
    except Exception as e:
        print(f"Tempfile测试失败: {e}")
        return False
    
    print("\n--- 父目录权限检查 ---")
    parent_dir = os.path.dirname(project_root)
    print(f"父目录: {parent_dir}")
    print(f"父目录是否存在: {os.path.exists(parent_dir)}")
    print(f"父目录是否可读: {os.access(parent_dir, os.R_OK)}")
    print(f"父目录是否可写: {os.access(parent_dir, os.W_OK)}")
    print(f"父目录是否可执行: {os.access(parent_dir, os.X_OK)}")
    
    print("\n--- 路径编码检查 ---")
    print(f"项目根目录编码: {repr(project_root)}")
    print(f"检查点目录编码: {repr(checkpoint_dir)}")
    print(f"测试文件编码: {repr(test_file)}")
    
    # 检查特殊字符
    special_chars = ['\\', '/', ':', '*', '?', '"', '<', '>', '|']
    for char in special_chars:
        if char in project_root:
            print(f"警告: 项目路径包含特殊字符 '{char}'")
    
    # 检查路径长度
    print(f"\n--- 路径长度检查 ---")
    print(f"项目根目录路径长度: {len(project_root)}")
    print(f"检查点目录路径长度: {len(checkpoint_dir)}")
    
    if len(project_root) > 200:
        print("警告: 项目路径可能过长，可能导致某些系统出现问题")
    
    print("\n" + "=" * 60)
    print("诊断完成")
    print("=" * 60)
    
    return True

def safe_torch_save(obj, path):
    """
    安全地保存PyTorch对象，解决Windows平台上的路径问题
    
    Args:
        obj: 要保存的对象
        path: 保存路径
    """
    try:
        # 规范化路径
        normalized_path = os.path.normpath(path)
        
        # 确保父目录存在
        parent_dir = os.path.dirname(normalized_path)
        if not os.path.exists(parent_dir):
            os.makedirs(parent_dir, exist_ok=True)
        
        # 使用字符串路径而不是Path对象
        import torch
        torch.save(obj, normalized_path)
        return True
    except Exception as e:
        print(f"保存失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_torch_save():
    """测试PyTorch保存功能"""
    print("\n--- PyTorch保存测试 ---")
    
    try:
        import torch
        import os
        
        # 获取项目路径
        script_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(script_dir)
        checkpoint_dir = os.path.join(project_root, 'checkpoints')
        
        # 确保目录存在
        os.makedirs(checkpoint_dir, exist_ok=True)
        
        # 创建测试数据
        test_data = {'test': 'data'}
        test_path = os.path.join(checkpoint_dir, 'torch_test.pth')
        
        print(f"尝试使用torch.save保存到: {test_path}")
        # 使用安全的保存方法
        if safe_torch_save(test_data, test_path):
            print("torch.save 成功")
        else:
            print("torch.save 失败")
            return False
        
        # 检查文件是否存在
        if os.path.exists(test_path):
            print("保存的文件存在")
            # 尝试加载
            loaded_data = torch.load(test_path)
            print(f"加载的数据: {loaded_data}")
            # 清理测试文件
            os.remove(test_path)
            print("测试文件清理完成")
        else:
            print("错误: 保存的文件不存在")
            return False
            
    except Exception as e:
        print(f"PyTorch保存测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False
        
    return True

if __name__ == "__main__":
    print("运行路径诊断测试...")
    success1 = diagnose_path_issue()
    success2 = test_torch_save()
    
    if success1 and success2:
        print("\n所有测试通过!")
        sys.exit(0)
    else:
        print("\n测试失败!")
        sys.exit(1)
#!/usr/bin/env python3
"""
测试项目路径配置是否正确
"""

import sys
import os
import torch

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

def test_directory_structure():
    """测试目录结构"""
    print("=== 测试目录结构 ===")
    
    # 获取项目根目录
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.join(current_dir, '..')
    project_root = os.path.abspath(project_root)
    
    print(f"项目根目录: {project_root}")
    
    # 定义期望的目录结构
    expected_dirs = {
        'data': os.path.join(project_root, 'data'),
        'data/raw': os.path.join(project_root, 'data', 'raw'),
        'data/processed': os.path.join(project_root, 'data', 'processed'),
        'data/processed/images': os.path.join(project_root, 'data', 'processed', 'images'),
        'src': os.path.join(project_root, 'src'),
        'scripts': os.path.join(project_root, 'scripts'),
        'samples': os.path.join(project_root, 'samples'),
        'checkpoints': os.path.join(project_root, 'checkpoints'),
        'src/config': os.path.join(project_root, 'src', 'config'),
        'src/models': os.path.join(project_root, 'src', 'models'),
        'src/training': os.path.join(project_root, 'src', 'training'),
        'src/utils': os.path.join(project_root, 'src', 'utils')
    }
    
    # 检查目录是否存在
    all_dirs_exist = True
    for dir_name, dir_path in expected_dirs.items():
        exists = os.path.exists(dir_path) and os.path.isdir(dir_path)
        status = "✓" if exists else "✗"
        print(f"  {status} {dir_name}: {dir_path}")
        if not exists:
            all_dirs_exist = False
    
    return all_dirs_exist

def test_config_paths():
    """测试配置中的路径"""
    print("\n=== 测试配置路径 ===")
    
    try:
        from src.config.config import Config
        config = Config()
        
        print(f"项目根目录: {config.project_root}")
        print(f"数据路径: {config.data_path}")
        print(f"样本目录: {config.sample_dir}")
        print(f"检查点目录: {config.checkpoint_dir}")
        
        # 检查路径是否存在
        paths_to_check = {
            'project_root': config.project_root,
            'data_path': config.data_path,
            'sample_dir': config.sample_dir,
            'checkpoint_dir': config.checkpoint_dir
        }
        
        all_paths_valid = True
        for path_name, path in paths_to_check.items():
            exists = os.path.exists(path)
            status = "✓" if exists else "✗"
            print(f"  {status} {path_name}: {path} (存在: {exists})")
            if not exists:
                all_paths_valid = False
                
        return all_paths_valid
    except Exception as e:
        print(f"✗ 配置路径测试失败: {e}")
        return False

def test_directory_permissions():
    """测试目录权限"""
    print("\n=== 测试目录权限 ===")
    
    try:
        from src.config.config import Config
        config = Config()
        
        # 测试检查点目录的写入权限
        checkpoint_dir = config.checkpoint_dir
        test_file = os.path.join(checkpoint_dir, '.permission_test')
        
        # 确保目录存在
        os.makedirs(checkpoint_dir, exist_ok=True)
        
        # 尝试创建测试文件
        with open(test_file, 'w') as f:
            f.write('test')
        
        # 删除测试文件
        os.remove(test_file)
        
        print(f"✓ 检查点目录可写: {checkpoint_dir}")
        return True
    except Exception as e:
        print(f"✗ 目录权限测试失败: {e}")
        return False

def test_path_consistency():
    """测试路径一致性"""
    print("\n=== 测试路径一致性 ===")
    
    try:
        from src.config.config import Config
        config = Config()
        
        # 获取通过不同方式计算的项目根目录
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root_from_script = os.path.join(current_dir, '..')
        project_root_from_script = os.path.abspath(project_root_from_script)
        
        project_root_from_config = config.project_root
        
        print(f"从脚本计算的项目根目录: {project_root_from_script}")
        print(f"从配置获取的项目根目录: {project_root_from_config}")
        
        is_consistent = project_root_from_script == project_root_from_config
        status = "✓" if is_consistent else "✗"
        print(f"  {status} 路径一致性: {is_consistent}")
        
        return is_consistent
    except Exception as e:
        print(f"✗ 路径一致性测试失败: {e}")
        return False

def main():
    print("开始测试项目路径配置...\n")
    
    # 测试目录结构
    dir_structure_ok = test_directory_structure()
    
    # 测试配置路径
    config_paths_ok = test_config_paths()
    
    # 测试目录权限
    permissions_ok = test_directory_permissions()
    
    # 测试路径一致性
    consistency_ok = test_path_consistency()
    
    print("\n=== 测试结果汇总 ===")
    all_tests_passed = dir_structure_ok and config_paths_ok and permissions_ok and consistency_ok
    
    print(f"目录结构测试: {'通过' if dir_structure_ok else '失败'}")
    print(f"配置路径测试: {'通过' if config_paths_ok else '失败'}")
    print(f"目录权限测试: {'通过' if permissions_ok else '失败'}")
    print(f"路径一致性测试: {'通过' if consistency_ok else '失败'}")
    
    if all_tests_passed:
        print("\n🎉 所有路径测试通过！")
        return 0
    else:
        print("\n❌ 部分测试失败，请检查上述错误信息。")
        return 1

if __name__ == "__main__":
    sys.exit(main())