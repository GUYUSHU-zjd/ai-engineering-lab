import torch
import torchvision.utils as vutils
import matplotlib.pyplot as plt
import os
import numpy as np

def save_generated_images(images, epoch, batch_num, config):
    """
    保存生成的图像
    
    Args:
        images: 生成的图像张量
        epoch: 当前轮数
        batch_num: 当前批次编号
        config: 配置对象
    """
    # 确保样本目录存在
    os.makedirs(config.sample_dir, exist_ok=True)
    
    # 取消梯度计算
    with torch.no_grad():
        # 保存图像网格
        image_grid = vutils.make_grid(images[:64], padding=2, normalize=True)
        filename = f"{config.sample_dir}/epoch_{epoch}_batch_{batch_num}.png"
        vutils.save_image(image_grid, filename)
        
        # 同时保存一张包含全部图像的网格
        full_grid = vutils.make_grid(images, nrow=8, padding=2, normalize=True)
        full_filename = f"{config.sample_dir}/full_epoch_{epoch}_batch_{batch_num}.png"
        vutils.save_image(full_grid, full_filename)


def plot_training_losses(gen_losses, disc_losses, config):
    """
    绘制训练损失曲线
    
    Args:
        gen_losses: 生成器损失列表
        disc_losses: 判别器损失列表
        config: 配置对象
    """
    # 确保样本目录存在
    os.makedirs(config.sample_dir, exist_ok=True)
    
    plt.figure(figsize=(10, 5))
    plt.title("Training Loss")
    plt.plot(gen_losses, label="Generator")
    plt.plot(disc_losses, label="Discriminator")
    plt.xlabel("Iterations")
    plt.ylabel("Loss")
    plt.legend()
    plt.grid(True)
    
    # 保存图表
    loss_plot_path = os.path.join(config.sample_dir, "training_loss.png")
    plt.savefig(loss_plot_path)
    plt.close()


def plot_loss_comparison(gen_losses, disc_losses, window_size=100, config=None):
    """
    绘制生成器和判别器损失的对比图（移动平均）
    
    Args:
        gen_losses: 生成器损失列表
        disc_losses: 判别器损失列表
        window_size: 移动平均窗口大小
        config: 配置对象
    """
    # 确保样本目录存在
    if config:
        os.makedirs(config.sample_dir, exist_ok=True)
    
    # 计算移动平均
    def moving_average(data, window):
        if len(data) < window:
            return data
        return [sum(data[i:i+window]) / window for i in range(len(data) - window + 1)]
    
    gen_ma = moving_average(gen_losses, window_size)
    disc_ma = moving_average(disc_losses, window_size)
    
    plt.figure(figsize=(12, 6))
    plt.title(f"Generator vs Discriminator Loss (Moving Average: {window_size})")
    plt.plot(gen_ma, label="Generator (MA)")
    plt.plot(disc_ma, label="Discriminator (MA)")
    plt.xlabel("Iterations")
    plt.ylabel("Loss")
    plt.legend()
    plt.grid(True)
    
    # 保存图表
    if config:
        comparison_plot_path = os.path.join(config.sample_dir, "loss_comparison.png")
        plt.savefig(comparison_plot_path)
    plt.close()


def show_image_grid(image_grid, title="Generated Images"):
    """
    显示图像网格
    
    Args:
        image_grid: 图像网格张量
        title: 图像标题
    """
    plt.figure(figsize=(8, 8))
    plt.axis("off")
    plt.title(title)
    
    # 转换为numpy数组并显示
    if image_grid.is_cuda:
        image_grid = image_grid.cpu()
        
    plt.imshow(np.transpose(image_grid.numpy(), (1, 2, 0)))
    plt.show()