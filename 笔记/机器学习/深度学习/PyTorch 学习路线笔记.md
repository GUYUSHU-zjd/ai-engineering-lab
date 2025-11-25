## PyTorch 学习路线笔记

---

### 一、核心基础

#### 1. Tensor 操作
PyTorch 的核心数据结构，类似于 NumPy 的 ndarray，但支持 GPU 加速和自动微分。
```python
# === 创建张量示例 ===
import torch
import numpy as np

# 基本创建
x1 = torch.rand(3, 4)        # 随机值 [0,1)
x2 = torch.zeros(2, 3)       # 全零
x3 = torch.ones(1, 5)        # 全一
x4 = torch.tensor([1, 2, 3]) # 从数据创建

# 属性查看
def check_tensor_properties(tensor):
    print(f"Shape: {tensor.shape}")
    print(f"Data type: {tensor.dtype}")
    print(f"Device: {tensor.device}")
    print(f"Requires grad: {tensor.requires_grad}")

# === 索引与变换 ===
# 切片操作
tensor_2d = torch.rand(4, 6)
sliced = tensor_2d[0:2, :3]  # 前两行，前三列

# 矩阵运算
a = torch.rand(2, 3)
b = torch.rand(3, 2)
matmul_result = torch.matmul(a, b)  # 通用矩阵乘
mm_result = torch.mm(a, b)          # 仅2D矩阵乘

# 广播机制示例
broadcast_a = torch.ones(3, 1)
broadcast_b = torch.rand(1, 4)
broadcast_c = broadcast_a + broadcast_b  # 自动广播为 (3,4)

# === 与 NumPy 互操作 ===
# CPU 张量 ↔ NumPy
numpy_array = np.array([1, 2, 3])
tensor_from_numpy = torch.from_numpy(numpy_array)
numpy_from_tensor = tensor_from_numpy.numpy()

# 设备转移
if torch.cuda.is_available():
    gpu_tensor = tensor_from_numpy.cuda()
    cpu_tensor = gpu_tensor.cpu()

```

#### 2. 自动微分（Autograd）
PyTorch 通过 autograd 实现自动求导，是训练神经网络的核心机制。
```python

# === 基础自动微分 ===
def basic_autograd_example():
    x = torch.tensor([2.0], requires_grad=True)
    y = x ** 2                  # y = x²
    y.backward()                # 反向传播
    print(f"Gradient at x=2: {x.grad}")  # 输出: tensor([4.]) → dy/dx = 2x = 4

# === 训练循环中的梯度管理 ===
class TrainingLoopExample:
    def __init__(self, model, optimizer):
        self.model = model
        self.optimizer = optimizer
    
    def training_step(self, data, target):
        # 典型训练步骤
        self.optimizer.zero_grad()   # 1. 清零梯度
        output = self.model(data)    # 前向传播
        loss = torch.nn.functional.cross_entropy(output, target)
        loss.backward()              # 2. 反向传播
        self.optimizer.step()        # 3. 更新参数
        return loss.item()

```
关键概念总结：
- requires_grad=True: 标记该张量需要计算梯度（通常用于模型参数）
- backward(): 触发反向传播，计算所有 requires_grad=True 张量的梯度  
- grad: 存储梯度值
- zero_grad(): 清零梯度（防止累积）

注意：只有叶节点张量（如模型权重）会保存梯度，中间变量默认不保存。
```python

# === 梯度计算控制 ===
def gradient_control_example():
    # 方法1：临时禁用梯度计算
    with torch.no_grad():
        # 这里不会计算梯度，常用于推理或中间计算
        x = torch.rand(3, 3)
        y = x * 2  # 不会跟踪梯度
    
    # 方法2：永久设置
    tensor = torch.tensor([1.0])
    tensor.requires_grad = False  # 禁用梯度

```
---

### 二、神经网络构建

#### 1. nn.Module 基础
所有神经网络模块的基类，用于构建自定义模型。
```python

import torch.nn as nn

class SimpleNN(nn.Module):
    def __init__(self, input_size, hidden_size, output_size):
        super(SimpleNN, self).__init__()
        self.fc1 = nn.Linear(input_size, hidden_size)
        self.relu = nn.ReLU()
        self.fc2 = nn.Linear(hidden_size, output_size)
    
    def forward(self, x):
        x = self.fc1(x)
        x = self.relu(x)
        x = self.fc2(x)
        return x

```
#### 2. 常用网络层
```python

# 常用层示例
def common_layers_example():
    # 卷积层
    conv = nn.Conv2d(in_channels=3, out_channels=64, kernel_size=3, stride=1, padding=1)
    
    # 池化层  
    pool = nn.MaxPool2d(kernel_size=2, stride=2)
    
    # 全连接层
    linear = nn.Linear(in_features=784, out_features=10)
    
    # 激活函数
    relu = nn.ReLU()
    sigmoid = nn.Sigmoid()
    tanh = nn.Tanh()
    
    # 正则化
    dropout = nn.Dropout(p=0.5)
    batch_norm = nn.BatchNorm2d(64)

```
#### 3. CNN 分类器示例
```python

class CNNClassifier(nn.Module):
    def __init__(self, num_classes=10):
        super(CNNClassifier, self).__init__()
        self.features = nn.Sequential(
            nn.Conv2d(3, 32, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2)
        )
        self.classifier = nn.Sequential(
            nn.Dropout(0.5),
            nn.Linear(64 * 8 * 8, 128),
            nn.ReLU(),
            nn.Dropout(0.5),
            nn.Linear(128, num_classes)
        )
    
    def forward(self, x):
        x = self.features(x)
        x = x.view(x.size(0), -1)  # 展平
        x = self.classifier(x)
        return x

```
---

### 三、数据加载与训练

#### 1. 数据集和数据加载器
```python

from torch.utils.data import Dataset, DataLoader

class CustomDataset(Dataset):
    def __init__(self, data, labels, transform=None):
        self.data = data
        self.labels = labels
        self.transform = transform
    
    def __len__(self):
        return len(self.data)
    
    def __getitem__(self, idx):
        sample = self.data[idx]
        label = self.labels[idx]
        
        if self.transform:
            sample = self.transform(sample)
            
        return sample, label

# 数据加载器使用
def dataloader_example(dataset):
    dataloader = DataLoader(
        dataset,
        batch_size=32,
        shuffle=True,
        num_workers=2
    )
    return dataloader

```
#### 2. 完整训练流程模板
```python

class TrainingPipeline:
    def __init__(self, model, optimizer, criterion, device):
        self.model = model
        self.optimizer = optimizer
        self.criterion = criterion
        self.device = device
        
    def train_epoch(self, train_loader):
        self.model.train()
        running_loss = 0.0
        
        for batch_idx, (data, target) in enumerate(train_loader):
            data, target = data.to(self.device), target.to(self.device)
            
            # 训练步骤
            self.optimizer.zero_grad()
            output = self.model(data)
            loss = self.criterion(output, target)
            loss.backward()
            self.optimizer.step()
            
            running_loss += loss.item()
            
        return running_loss / len(train_loader)
    
    def validate(self, val_loader):
        self.model.eval()
        val_loss = 0.0
        correct = 0
        
        with torch.no_grad():
            for data, target in val_loader:
                data, target = data.to(self.device), target.to(self.device)
                output = self.model(data)
                val_loss += self.criterion(output, target).item()
                pred = output.argmax(dim=1)
                correct += pred.eq(target).sum().item()
                
        accuracy = 100. * correct / len(val_loader.dataset)
        return val_loss / len(val_loader), accuracy

```
#### 3. 模型保存与加载
```python

def model_io_example(model, optimizer):
    # 保存完整模型
    torch.save(model, 'complete_model.pth')
    
    # 保存状态字典（推荐）
    torch.save({
        'model_state_dict': model.state_dict(),
        'optimizer_state_dict': optimizer.state_dict(),
    }, 'checkpoint.pth')
    
    # 加载模型
    checkpoint = torch.load('checkpoint.pth')
    model.load_state_dict(checkpoint['model_state_dict'])
    optimizer.load_state_dict(checkpoint['optimizer_state_dict'])

```
---

### 四、进阶主题

#### 1. 设备管理
```python

def device_management():
    # 自动选择设备
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f'Using device: {device}')
    
    # 多GPU训练
    if torch.cuda.device_count() > 1:
        model = nn.DataParallel(model)
    
    # 将模型移到设备
    model = model.to(device)
    return model, device

```
#### 2. 自定义损失函数
```python

class CustomLoss(nn.Module):
    def __init__(self, weight=None):
        super(CustomLoss, self).__init__()
        self.weight = weight
    
    def forward(self, inputs, targets):
        # 自定义损失计算逻辑
        loss = (inputs - targets) ** 2
        if self.weight is not None:
            loss = loss * self.weight
        return loss.mean()

```

### 学习路径建议（细化版）

1. **基础阶段**（1-2周）
   - 掌握Tensor操作和自动微分
   - 完成3-5个简单线性回归/分类任务
   - 掌握PyTorch基本数据处理流程

2. **构建阶段**（2-3周）
   - 深入理解nn.Module和网络层
   - 实现并训练2-3个CNN模型（如MNIST/CIFAR-10）
   - 实践数据增强技术

3. **训练阶段**（2-3周）
   - 掌握完整的训练流程（数据加载、训练、验证、测试）
   - 实现模型评估指标（准确率、F1值等）
   - 体验不同优化器（SGD、Adam、RMSprop）的效果

4. **进阶阶段**（2-3周）
   - 掌握设备管理、多GPU训练
   - 实现自定义损失函数和评估指标
   - 尝试模型优化策略（数据增强、正则化、架构调整）
   - 完成2-3个实战项目

5. **实战项目**（持续进行）
   - 从简单项目开始（如图像分类）
   - 逐步挑战复杂任务（目标检测、图像分割）
   - 参考B站/GitHub/kaggle上的开源项目

每个阶段都要配合实际项目练习，从简单到复杂逐步深入。