import torch
import torchvision.transforms as transforms
from torch.utils.data import DataLoader, Dataset
from PIL import Image
import os

def get_data_loader(config):
    """
    获取数据加载器
    
    Args:
        config: 配置对象
        
    Returns:
        DataLoader: 数据加载器
    """
    # 检查数据路径是否存在
    if not os.path.exists(config.data_path):
        raise FileNotFoundError(f"数据路径 {config.data_path} 不存在")
    
    # 定义数据预处理（增加更多数据增强）
    transform = transforms.Compose([
        transforms.Resize(config.image_size),
        transforms.CenterCrop(config.image_size),
        transforms.RandomHorizontalFlip(p=0.5),  # 随机水平翻转
        transforms.ToTensor(),
        transforms.Normalize((0.5, 0.5, 0.5), (0.5, 0.5, 0.5))  # 归一化到 [-1, 1]
    ])
    
    # 加载数据集
    dataset = ImageFolderDataset(root=config.data_path, transform=transform)
    
    # 创建数据加载器
    dataloader = DataLoader(
        dataset, 
        batch_size=config.batch_size, 
        shuffle=True, 
        num_workers=config.num_workers,
        pin_memory=True if torch.cuda.is_available() else False  # 使用GPU时加速数据传输
    )
    
    return dataloader

class ImageFolderDataset(Dataset):
    """
    自定义数据集类，用于直接从文件夹加载图像（无需子文件夹分类）
    """
    def __init__(self, root, transform=None):
        self.root = root
        self.transform = transform
        self.images = [os.path.join(root, f) for f in os.listdir(root) 
                      if f.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.tiff'))]
        
    def __len__(self):
        return len(self.images)
    
    def __getitem__(self, idx):
        img_path = self.images[idx]
        image = Image.open(img_path).convert('RGB')
        
        if self.transform:
            image = self.transform(image)
            
        # 返回图像和一个虚拟标签（DCGAN不需要真实标签）
        return image, 0