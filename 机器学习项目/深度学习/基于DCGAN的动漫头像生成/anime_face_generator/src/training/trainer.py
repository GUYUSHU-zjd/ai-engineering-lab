import torch
import torch.optim as optim
import os
import io
import sys
from tqdm import tqdm
import numpy as np
from pathlib import Path

# 添加项目根目录到路径中（使用更可靠的路径处理）
project_root = Path(__file__).parent.parent.parent.absolute()
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

# 使用绝对导入
from src.models.dcgan import Generator, Discriminator
from src.training.losses import get_loss_function, discriminator_loss, generator_loss
from src.utils.visualization import save_generated_images, plot_training_losses, plot_loss_comparison

def ensure_directory_exists(path):
    """
    确保目录存在并且可写
    
    Args:
        path: 目录路径
    """
    try:
        # 使用exist_ok=True确保目录存在
        os.makedirs(path, exist_ok=True)
        # 测试目录是否可写
        test_file = os.path.join(path, '.write_test')
        with open(test_file, 'w') as f:
            f.write('test')
        os.remove(test_file)
        return True
    except Exception as e:
        print(f"无法创建或写入目录 {path}: {e}")
        return False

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

class DCGANTrainer:
    def __init__(self, config):
        self.config = config
        
        # 创建生成器和判别器
        self.generator = Generator(config.latent_dim, config.ngf, config.nc).to(config.device)
        self.discriminator = Discriminator(config.nc, config.ndf).to(config.device)
        
        # 初始化权重
        self.generator.apply(self._weights_init)
        self.discriminator.apply(self._weights_init)
        
        # 定义优化器
        self.gen_optimizer = optim.Adam(self.generator.parameters(), 
                                       lr=config.lr, 
                                       betas=(config.beta1, 0.999))
        self.disc_optimizer = optim.Adam(self.discriminator.parameters(), 
                                        lr=config.lr, 
                                        betas=(config.beta1, 0.999))
        
        # 添加学习率调度器
        # 根据配置选择学习率调度器类型
        if hasattr(config, 'lr_scheduler') and config.lr_scheduler == 'cosine':
            self.gen_scheduler = optim.lr_scheduler.CosineAnnealingLR(
                self.gen_optimizer, 
                T_max=config.num_epochs, 
                eta_min=getattr(config, 'eta_min', 1e-6)
            )
            self.disc_scheduler = optim.lr_scheduler.CosineAnnealingLR(
                self.disc_optimizer, 
                T_max=config.num_epochs, 
                eta_min=getattr(config, 'eta_min', 1e-6)
            )
        else:
            # 默认使用指数衰减
            self.gen_scheduler = optim.lr_scheduler.ExponentialLR(self.gen_optimizer, gamma=config.lr_decay)
            self.disc_scheduler = optim.lr_scheduler.ExponentialLR(self.disc_optimizer, gamma=config.lr_decay)
        
        # 损失函数
        self.criterion = get_loss_function()
        
        # 固定噪声向量，用于可视化训练过程
        self.fixed_noise = torch.randn(64, config.latent_dim, 1, 1, device=config.device)
        
        # 记录损失
        self.gen_losses = []
        self.disc_losses = []
        
        # 用于监控最佳模型的变量
        self.best_gen_loss = float('inf')
        self.best_disc_loss = float('inf')
        self.best_generator_state = None
        self.best_discriminator_state = None
        
    def _weights_init(self, m):
        """
        权重初始化
        """
        classname = m.__class__.__name__
        if classname.find('Conv') != -1:
            torch.nn.init.normal_(m.weight.data, 0.0, 0.02)
        elif classname.find('BatchNorm') != -1:
            torch.nn.init.normal_(m.weight.data, 1.0, 0.02)
            torch.nn.init.constant_(m.bias.data, 0)
    
    def train_epoch(self, dataloader, epoch):
        """
        训练一个epoch
        
        Args:
            dataloader: 数据加载器
            epoch: 当前轮数
            
        Returns:
            float: 平均生成器损失
            float: 平均判别器损失
        """
        total_gen_loss = 0
        total_disc_loss = 0
        
        progress_bar = tqdm(enumerate(dataloader), total=len(dataloader))
        
        for i, (data, _) in progress_bar:
            # 将数据移到设备上
            real_data = data.to(self.config.device)
            batch_size = real_data.size(0)
            
            # 添加噪声到真实数据（数据增强）
            if self.config.noise_std > 0:
                real_data = real_data + torch.randn_like(real_data) * self.config.noise_std
            
            # ---------------------
            #  训练判别器
            # ---------------------
            self.discriminator.zero_grad()
            
            # 真实数据
            real_output = self.discriminator(real_data)
            
            # 生成假数据
            noise = torch.randn(batch_size, self.config.latent_dim, 1, 1, device=self.config.device)
            fake_data = self.generator(noise)
            fake_output = self.discriminator(fake_data.detach())
            
            # 计算判别器损失（使用标签平滑）
            disc_loss = discriminator_loss(real_output, fake_output, self.criterion, self.config.label_smoothing)
            disc_loss.backward()
            self.disc_optimizer.step()
            
            # ---------------------
            #  训练生成器
            # ---------------------
            self.generator.zero_grad()
            
            # 生成新假数据并计算损失
            fake_output = self.discriminator(fake_data)
            gen_loss = generator_loss(fake_output, self.criterion)
            gen_loss.backward()
            self.gen_optimizer.step()
            
            # 记录损失
            total_gen_loss += gen_loss.item()
            total_disc_loss += disc_loss.item()
            
            # 更新进度条
            progress_bar.set_description(f"[{epoch}/{self.config.num_epochs}][{i}/{len(dataloader)}] "
                                        f"Loss_D: {disc_loss.item():.4f} Loss_G: {gen_loss.item():.4f}")
            
            # 保存样本图像
            if i % self.config.sample_interval == 0:
                with torch.no_grad():
                    fake_data = self.generator(self.fixed_noise)
                    save_generated_images(fake_data, epoch, i, self.config)
            
            # 记录损失用于可视化
            self.gen_losses.append(gen_loss.item())
            self.disc_losses.append(disc_loss.item())
        
        avg_gen_loss = total_gen_loss / len(dataloader)
        avg_disc_loss = total_disc_loss / len(dataloader)
        
        # 更新学习率
        self.gen_scheduler.step()
        self.disc_scheduler.step()
        
        return avg_gen_loss, avg_disc_loss
    
    def train(self, dataloader, start_epoch=0):
        """
        训练模型
        
        Args:
            dataloader: 数据加载器
            start_epoch: 起始epoch（用于恢复训练）
        """
        # 打印调试信息
        print(f"Checkpoint dir from config: {self.config.checkpoint_dir}")
        print(f"Checkpoint dir exists: {os.path.exists(self.config.checkpoint_dir)}")
        
        # 确保必要的目录存在且可写
        if not ensure_directory_exists(self.config.checkpoint_dir):
            raise RuntimeError(f"无法创建或写入检查点目录: {self.config.checkpoint_dir}")
        if not ensure_directory_exists(self.config.sample_dir):
            raise RuntimeError(f"无法创建或写入样本目录: {self.config.sample_dir}")
        print("Directories ensured")
        
        print("开始训练...")
        print(f"从 epoch {start_epoch+1} 开始训练")
        
        # 如果从检查点恢复训练，我们需要手动更新调度器到正确状态
        if start_epoch > 0:
            print(f"手动更新调度器到第 {start_epoch} 轮状态...")
            for _ in range(start_epoch):
                self.gen_scheduler.step()
                self.disc_scheduler.step()
            print(f"调度器学习率 - 生成器: {self.gen_optimizer.param_groups[0]['lr']:.6f}, "
                  f"判别器: {self.disc_optimizer.param_groups[0]['lr']:.6f}")
        
        for epoch in range(start_epoch+1, self.config.num_epochs + 1):
            avg_gen_loss, avg_disc_loss = self.train_epoch(dataloader, epoch)
            
            print(f"Epoch [{epoch}/{self.config.num_epochs}] "
                  f"Average Generator Loss: {avg_gen_loss:.4f} "
                  f"Average Discriminator Loss: {avg_disc_loss:.4f} "
                  f"Gen LR: {self.gen_optimizer.param_groups[0]['lr']:.6f} "
                  f"Disc LR: {self.disc_optimizer.param_groups[0]['lr']:.6f}")
            
            # 检查是否为最佳模型
            if avg_gen_loss < self.best_gen_loss:
                self.best_gen_loss = avg_gen_loss
                self.best_generator_state = self.generator.state_dict().copy()
                print(f"发现新的最佳生成器! 平均损失: {avg_gen_loss:.4f}")
                
            if avg_disc_loss < self.best_disc_loss:
                self.best_disc_loss = avg_disc_loss
                self.best_discriminator_state = self.discriminator.state_dict().copy()
                print(f"发现新的最佳判别器! 平均损失: {avg_disc_loss:.4f}")
            
            # 保存模型检查点
            if epoch % self.config.checkpoint_interval == 0:
                self.save_checkpoint(epoch)
        
        # 保存最佳模型
        self.save_best_model()
        
        # 绘制损失曲线
        plot_training_losses(self.gen_losses, self.disc_losses, self.config)
        plot_loss_comparison(self.gen_losses, self.disc_losses, window_size=100, config=self.config)
        
        print("训练完成!")
    
    def save_best_model(self):
        """
        保存最佳模型
        """
        if self.best_generator_state is not None and self.best_discriminator_state is not None:
            try:
                # 确保检查点目录存在且可写
                print(f"Ensuring checkpoint directory exists for best model: {self.config.checkpoint_dir}")
                if not ensure_directory_exists(self.config.checkpoint_dir):
                    raise RuntimeError(f"无法创建或写入检查点目录: {self.config.checkpoint_dir}")
                
                best_model_path = os.path.join(self.config.checkpoint_dir, 'best_model.pth')
                print(f"Saving best model to: {best_model_path}")
                
                # 使用安全的保存方法
                checkpoint_data = {
                    'generator_state_dict': self.best_generator_state,
                    'discriminator_state_dict': self.best_discriminator_state,
                    'best_gen_loss': self.best_gen_loss,
                    'best_disc_loss': self.best_disc_loss
                }
                
                if not safe_torch_save(checkpoint_data, best_model_path):
                    raise RuntimeError(f"无法保存最佳模型到 {best_model_path}")
                    
                print(f"最佳模型已保存至: {best_model_path}")
            except Exception as e:
                print(f"Error saving best model: {e}")
                import traceback
                traceback.print_exc()
                raise
    
    def save_checkpoint(self, epoch):
        """
        保存模型检查点
        
        Args:
            epoch: 当前训练轮数
        """
        try:
            # 确保检查点目录存在且可写
            print(f"Ensuring checkpoint directory exists: {self.config.checkpoint_dir}")
            if not ensure_directory_exists(self.config.checkpoint_dir):
                raise RuntimeError(f"无法创建或写入检查点目录: {self.config.checkpoint_dir}")
            
            checkpoint = {
                'generator_state_dict': self.generator.state_dict(),
                'discriminator_state_dict': self.discriminator.state_dict(),
                'gen_optimizer_state_dict': self.gen_optimizer.state_dict(),
                'disc_optimizer_state_dict': self.disc_optimizer.state_dict(),
                'gen_scheduler_state_dict': self.gen_scheduler.state_dict(),
                'disc_scheduler_state_dict': self.disc_scheduler.state_dict(),
                'epoch': epoch,
                'gen_losses': self.gen_losses,
                'disc_losses': self.disc_losses,
                'best_gen_loss': self.best_gen_loss,
                'best_disc_loss': self.best_disc_loss,
                'config': {
                    'lr_scheduler': getattr(self.config, 'lr_scheduler', 'exponential'),
                    'num_epochs': self.config.num_epochs,
                    'lr': self.config.lr,
                    'eta_min': getattr(self.config, 'eta_min', 1e-6)
                }
            }
            
            checkpoint_path = os.path.join(self.config.checkpoint_dir, f"checkpoint_epoch_{epoch}.pth")
            print(f"Saving checkpoint to: {checkpoint_path}")
            
            # 使用安全的保存方法
            if not safe_torch_save(checkpoint, checkpoint_path):
                raise RuntimeError(f"无法保存检查点到 {checkpoint_path}")
                
            print(f"Checkpoint saved successfully for epoch {epoch}")
        except Exception as e:
            print(f"Error saving checkpoint for epoch {epoch}: {e}")
            import traceback
            traceback.print_exc()
            raise
        
    def load_checkpoint(self, checkpoint_path):
        """
        加载模型检查点
        
        Args:
            checkpoint_path: 检查点文件路径
            
        Returns:
            int: 恢复训练的起始epoch
        """
        print(f"Loading checkpoint from: {checkpoint_path}")
        checkpoint = torch.load(checkpoint_path, map_location=self.config.device)
        
        self.generator.load_state_dict(checkpoint['generator_state_dict'])
        self.discriminator.load_state_dict(checkpoint['discriminator_state_dict'])
        self.gen_optimizer.load_state_dict(checkpoint['gen_optimizer_state_dict'])
        self.disc_optimizer.load_state_dict(checkpoint['disc_optimizer_state_dict'])
        
        # 恢复调度器状态
        if 'gen_scheduler_state_dict' in checkpoint and 'disc_scheduler_state_dict' in checkpoint:
            self.gen_scheduler.load_state_dict(checkpoint['gen_scheduler_state_dict'])
            self.disc_scheduler.load_state_dict(checkpoint['disc_scheduler_state_dict'])
            print("调度器状态恢复成功")
        else:
            print("警告: 检查点中未找到调度器状态，将使用初始调度器状态")
        
        # 恢复训练状态
        if 'gen_losses' in checkpoint:
            self.gen_losses = checkpoint['gen_losses']
        if 'disc_losses' in checkpoint:
            self.disc_losses = checkpoint['disc_losses']
        if 'best_gen_loss' in checkpoint:
            self.best_gen_loss = checkpoint['best_gen_loss']
        if 'best_disc_loss' in checkpoint:
            self.best_disc_loss = checkpoint['best_disc_loss']
            
        # 对于余弦退火调度器，确保配置一致性
        start_epoch = checkpoint.get('epoch', 0)
        if 'config' in checkpoint:
            saved_config = checkpoint['config']
            if (hasattr(self.config, 'lr_scheduler') and self.config.lr_scheduler == 'cosine' and
                saved_config.get('lr_scheduler') == 'cosine'):
                # 验证关键参数一致性
                if self.config.num_epochs != saved_config.get('num_epochs', self.config.num_epochs):
                    print(f"警告: 训练总轮数不一致。配置文件: {self.config.num_epochs}, 检查点: {saved_config.get('num_epochs')}")
                    print("这可能影响余弦退火调度器的行为。")
                
                if self.config.lr != saved_config.get('lr', self.config.lr):
                    print(f"警告: 初始学习率不一致。配置文件: {self.config.lr}, 检点: {saved_config.get('lr')}")
                    
                if getattr(self.config, 'eta_min', 1e-6) != saved_config.get('eta_min', 1e-6):
                    print(f"警告: 最小学习率不一致。配置文件: {getattr(self.config, 'eta_min', 1e-6)}, 检查点: {saved_config.get('eta_min')}")
        
        print(f"检查点加载完成，恢复训练从 epoch {start_epoch+1} 开始")
        return start_epoch
