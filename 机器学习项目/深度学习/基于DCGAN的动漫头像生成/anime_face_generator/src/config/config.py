import torch
import os

class Config:
    # 获取项目根目录的绝对路径
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    # 数据相关配置
    data_path = os.path.join(project_root, 'data', 'processed', 'images')  # 数据集路径
    image_size = 64                         # 图像大小
    batch_size = 128                        # 批次大小
    num_workers = 2                         # 数据加载线程数
    seed = 42                               # 随机种子，用于实验可复现
    
    # 模型相关配置
    latent_dim = 100                        # 随机噪声维度
    ngf = 64                                # 生成器特征图数量
    ndf = 64                                # 判别器特征图数量
    nc = 3                                  # 图像通道数 (RGB)
    
    # 训练相关配置
    lr = 0.0002                             # 学习率
    beta1 = 0.5                             # Adam优化器参数
    num_epochs = 50                         # 训练轮数 (从200减少到50)
    checkpoint_interval = 3                 # 检查点保存间隔(epochs) 从5改为3
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    
    # 学习率调度器配置
    lr_scheduler = 'exponential'            # 学习率调度器类型: 'exponential' 或 'cosine'
    lr_decay = 0.99                         # 指数衰减因子 (仅在使用指数调度器时有效)
    eta_min = 1e-6                          # 余弦退火的最小学习率 (仅在使用余弦调度器时有效)
    
    # 新增训练优化配置
    label_smoothing = 0.1                   # 标签平滑参数
    noise_std = 0.1                         # 添加到输入图像的噪声标准差
    
    # 输出相关配置
    sample_dir = os.path.join(project_root, 'samples')               # 生成样本保存目录
    checkpoint_dir = os.path.join(project_root, 'checkpoints')       # 模型保存目录
    sample_interval = 500                   # 采样间隔(步数)
    
    def __init__(self):
        # 打印调试信息
        print(f"Project root: {self.project_root}")
        print(f"Checkpoint dir: {self.checkpoint_dir}")
        print(f"Sample dir: {self.sample_dir}")
        print(f"Checkpoint dir exists: {os.path.exists(self.checkpoint_dir)}")
        
        # 创建必要的目录
        os.makedirs(self.sample_dir, exist_ok=True)
        os.makedirs(self.checkpoint_dir, exist_ok=True)
        print(f"Directories created successfully")