#!/usr/bin/env python3
"""
使用训练好的DCGAN模型生成动漫头像
"""

import sys
import os
import torch
import torchvision.utils as vutils
import matplotlib.pyplot as plt
import torchvision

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
from src.models.dcgan import Generator

def generate_images(num_images=64, checkpoint_path=None):
    """
    生成动漫头像图像
    
    Args:
        num_images (int): 生成图像的数量
        checkpoint_path (str): 模型检查点路径
    """
    # 加载配置
    config = Config()
    
    # 创建生成器
    generator = Generator(config.latent_dim, config.ngf, config.nc).to(config.device)
    
    # 加载检查点
    if checkpoint_path:
        try:
            checkpoint = torch.load(checkpoint_path, map_location=config.device)
            generator.load_state_dict(checkpoint['generator_state_dict'])
            print(f"成功加载检查点: {checkpoint_path}")
        except Exception as e:
            print(f"加载检查点失败: {e}")
            print("将使用随机初始化的模型生成图像")
    else:
        print("未指定检查点路径，将使用随机初始化的模型生成图像")
    
    # 设置为评估模式
    generator.eval()
    
    # 生成随机噪声
    noise = torch.randn(num_images, config.latent_dim, 1, 1, device=config.device)
    
    # 生成图像
    with torch.no_grad():
        fake_images = generator(noise)
    
    # 保存图像
    output_path = f"{config.sample_dir}/generated_images.png"
    vutils.save_image(fake_images, output_path, normalize=True, nrow=8)
    print(f"生成的图像已保存到: {output_path}")
    
    # 显示图像
    show_images(fake_images, num_images)

def show_images(images, num_images):
    """
    显示生成的图像
    
    Args:
        images (torch.Tensor): 图像张量
        num_images (int): 图像数量
    """
    # 创建图像网格
    image_grid = torchvision.utils.make_grid(images[:num_images], nrow=8, padding=2, normalize=True)
    
    # 显示图像
    fig = plt.figure(figsize=(10, 10))
    plt.axis("off")
    plt.title(f"Generated Anime Faces ({num_images} images)")
    plt.imshow(image_grid.cpu().permute(1, 2, 0))
    plt.show()

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='使用DCGAN生成动漫头像')
    parser.add_argument('--num_images', type=int, default=64, help='生成图像的数量 (默认: 64)')
    parser.add_argument('--checkpoint', type=str, help='模型检查点路径')
    
    args = parser.parse_args()
    
    generate_images(args.num_images, args.checkpoint)

if __name__ == "__main__":
    main()