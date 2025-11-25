#!/usr/bin/env python3
"""
预处理动漫头像数据集
"""

import os
import sys
from PIL import Image
import argparse

# 添加src目录到Python路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(project_root, 'src'))

def resize_and_crop(image_path, size=64):
    """
    调整图像大小并居中裁剪
    
    Args:
        image_path (str): 图像路径
        size (int): 目标尺寸
        
    Returns:
        PIL.Image: 处理后的图像
    """
    image = Image.open(image_path)
    
    # 转换为RGB格式（如果是RGBA或其他格式）
    if image.mode != 'RGB':
        image = image.convert('RGB')
    
    # 获取图像尺寸
    width, height = image.size
    
    # 计算裁剪区域，保持正方形
    new_size = min(width, height)
    left = (width - new_size) // 2
    top = (height - new_size) // 2
    right = left + new_size
    bottom = top + new_size
    
    # 裁剪为正方形
    image = image.crop((left, top, right, bottom))
    
    # 调整大小
    image = image.resize((size, size), Image.LANCZOS)
    
    return image

def preprocess_dataset(input_dir, output_dir, size=64):
    """
    预处理整个数据集
    
    Args:
        input_dir (str): 输入目录
        output_dir (str): 输出目录
        size (int): 目标尺寸
    """
    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)
    
    # 支持的图像格式
    supported_formats = ('.jpg', '.jpeg', '.png', '.bmp', '.tiff')
    
    # 获取所有图像文件
    image_files = [f for f in os.listdir(input_dir) 
                   if f.lower().endswith(supported_formats)]
    
    print(f"找到 {len(image_files)} 个图像文件")
    
    # 处理每个图像
    for i, filename in enumerate(image_files):
        try:
            input_path = os.path.join(input_dir, filename)
            output_path = os.path.join(output_dir, filename)
            
            # 处理图像
            processed_image = resize_and_crop(input_path, size)
            
            # 保存图像
            processed_image.save(output_path)
            
            if (i + 1) % 100 == 0:
                print(f"已处理 {i + 1}/{len(image_files)} 张图像")
                
        except Exception as e:
            print(f"处理图像 {filename} 时出错: {e}")
    
    print(f"预处理完成，共处理 {len(image_files)} 张图像")

def main():
    parser = argparse.ArgumentParser(description='预处理动漫头像数据集')
    # 使用基于项目根目录的默认路径
    default_input_dir = os.path.join(project_root, 'data', 'raw', 'images')
    default_output_dir = os.path.join(project_root, 'data', 'processed', 'images')
    
    parser.add_argument('--input_dir', type=str, default=default_input_dir, help='输入图像目录')
    parser.add_argument('--output_dir', type=str, default=default_output_dir, help='输出图像目录')
    parser.add_argument('--size', type=int, default=64, help='目标图像尺寸 (默认: 64)')
    
    args = parser.parse_args()
    
    print(f"项目根目录: {project_root}")
    print(f"输入目录: {args.input_dir}")
    print(f"输出目录: {args.output_dir}")
    
    if not os.path.exists(args.input_dir):
        print(f"错误: 输入目录 {args.input_dir} 不存在")
        return 1
    
    preprocess_dataset(args.input_dir, args.output_dir, args.size)
    
    return 0

if __name__ == "__main__":
    sys.exit(main())