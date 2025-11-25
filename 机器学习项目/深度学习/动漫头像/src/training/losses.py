import torch
import torch.nn as nn

def get_loss_function():
    """
    获取损失函数
    
    Returns:
        BCELoss: 二元交叉熵损失函数
    """
    return nn.BCELoss()

def discriminator_loss(real_output, fake_output, criterion, label_smoothing=0.0):
    """
    计算判别器损失
    
    Args:
        real_output: 真实图像的判别器输出
        fake_output: 生成图像的判别器输出
        criterion: 损失函数
        label_smoothing: 标签平滑参数
        
    Returns:
        torch.Tensor: 判别器总损失
    """
    # 使用标签平滑的真实标签 (希望判别器对真实图像输出接近1)
    real_labels = torch.ones_like(real_output) * (1.0 - label_smoothing)
    real_loss = criterion(real_output, real_labels)
    
    # 使用标签平滑的假标签 (希望判别器对生成图像输出接近0)
    fake_labels = torch.zeros_like(fake_output) + label_smoothing
    fake_loss = criterion(fake_output, fake_labels)
    
    # 总损失
    total_loss = real_loss + fake_loss
    
    return total_loss

def generator_loss(fake_output, criterion):
    """
    计算生成器损失
    
    Args:
        fake_output: 生成图像的判别器输出
        criterion: 损失函数
        
    Returns:
        torch.Tensor: 生成器损失
    """
    # 生成图像的损失 (希望判别器对生成图像输出1)
    real_labels = torch.ones_like(fake_output)
    gen_loss = criterion(fake_output, real_labels)
    
    return gen_loss