import os
import matplotlib.pyplot as plt
import torch
from torch import nn
from torch.nn import Conv2d, Linear, ReLU
from torch.nn import MaxPool2d, Dropout
from torchvision import transforms
from torchvision.datasets import MNIST
from torch.utils.data import DataLoader
import torch.optim as optim

# 优化的预处理 - 保持原始MNIST尺寸，添加数据增强
transform = transforms.Compose([
    transforms.ToTensor(),
    transforms.Normalize((0.1307,), (0.3081,))  # MNIST标准化的均值和标准差
])

# 加载数据集
train_data = MNIST(root='./data', train=True, transform=transform, download=True)
train_loader = DataLoader(dataset=train_data, batch_size=64, shuffle=True)
test_data = MNIST(root="./data", train=False, transform=transform, download=True)
test_loader = DataLoader(dataset=test_data, batch_size=64, shuffle=True)

class OptimizedLeNet(nn.Module):
    def __init__(self):
        super(OptimizedLeNet, self).__init__()
        # 卷积层1: 输入1通道，输出32通道，5x5卷积核，padding=2保持尺寸
        self.conv1 = Conv2d(in_channels=1, out_channels=32, kernel_size=5, stride=1, padding=2)
        # 池化层1: 2x2最大池化，步长2
        self.pool1 = MaxPool2d(kernel_size=2, stride=2)
        # 卷积层2: 输入32通道，输出64通道，5x5卷积核
        self.conv2 = Conv2d(in_channels=32, out_channels=64, kernel_size=5, stride=1, padding=0)
        # 池化层2: 2x2最大池化，步长2
        self.pool2 = MaxPool2d(kernel_size=2, stride=2)
        # 全连接层 - 修正维度: 64*5*5=1600
        self.fc1 = Linear(64 * 5 * 5, 512)  # 64*5*5=1600
        self.fc2 = Linear(512, 128)
        self.fc3 = Linear(128, 10)
        # 激活函数和正则化
        self.relu = ReLU()
        self.dropout = Dropout(0.5)
        
    def forward(self, x):
        # 第一层: 卷积 -> 激活 -> 池化
        x = self.relu(self.conv1(x))
        x = self.pool1(x)
        # 第二层: 卷积 -> 激活 -> 池化
        x = self.relu(self.conv2(x))
        x = self.pool2(x)
        # 展平
        x = x.view(x.size(0), -1)
        # 全连接层
        x = self.relu(self.fc1(x))
        x = self.dropout(x)  # 只在训练时生效
        x = self.relu(self.fc2(x))
        x = self.fc3(x)
        return x

# 创建模型
model = OptimizedLeNet()
criterion = nn.CrossEntropyLoss()
# 使用Adam优化器，结合了动量和自适应学习率
optimizer = optim.Adam(model.parameters(), lr=0.001, weight_decay=1e-5)

# 学习率调度器
scheduler = optim.lr_scheduler.StepLR(optimizer, step_size=5, gamma=0.7)

# 训练函数
def train(epoch):
    model.train()
    running_loss = 0.0
    correct = 0
    total = 0
    
    for batch_idx, (data, target) in enumerate(train_loader):
        optimizer.zero_grad()
        output = model(data)
        loss = criterion(output, target)
        loss.backward()
        optimizer.step()
        
        running_loss += loss.item()
        _, predicted = torch.max(output.data, 1)
        total += target.size(0)
        correct += (predicted == target).sum().item()
        
        if batch_idx % 100 == 99:
            accuracy = 100. * correct / total
            print(f'Epoch: {epoch+1}, Batch: {batch_idx+1}, Loss: {running_loss/100:.6f}, Acc: {accuracy:.2f}%')
            running_loss = 0.0
            correct = 0
            total = 0

# 测试函数
def test():
    model.eval()
    test_loss = 0
    correct = 0
    total = 0
    with torch.no_grad():
        for data, target in test_loader:
            output = model(data)
            test_loss += criterion(output, target).item()
            _, predicted = torch.max(output.data, 1)
            total += target.size(0)
            correct += (predicted == target).sum().item()
    
    test_loss /= len(test_loader)
    accuracy = 100. * correct / total
    print(f'Test set: Average loss: {test_loss:.4f}, Accuracy: {correct}/{total} ({accuracy:.2f}%)')
    return accuracy

# 可视化一些测试结果
def visualize_predictions(num_images=12):
    model.eval()
    dataiter = iter(test_loader)
    images, labels = next(dataiter)
    
    with torch.no_grad():
        outputs = model(images)
        _, predicted = torch.max(outputs, 1)
    
    # 绘制图像和预测结果
    fig, axes = plt.subplots(2, 6, figsize=(12, 5))
    for i in range(min(num_images, 12)):
        row = i // 6
        col = i % 6
        axes[row, col].imshow(images[i].squeeze(), cmap='gray')
        color = 'green' if predicted[i] == labels[i] else 'red'
        axes[row, col].set_title(f'True: {labels[i]}\nPred: {predicted[i]}', color=color)
        axes[row, col].axis('off')
    
    plt.tight_layout()
    plt.savefig('./lenet-5bt_predictions.png', dpi=150, bbox_inches='tight')
    plt.show()

# 打印模型信息
def print_model_info():
    print("优化版LeNet-5模型结构:")
    print(model)
    
    # 计算参数量
    total_params = sum(p.numel() for p in model.parameters())
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"\n总参数量: {total_params:,}")
    print(f"可训练参数量: {trainable_params:,}")
    
    # 测试一个样本查看各层输出尺寸
    test_input = torch.randn(1, 1, 28, 28)
    print("\n各层输出尺寸:")
    
    # 手动计算各层输出
    x = test_input
    print(f"输入尺寸: {x.shape}")
    
    x = model.conv1(x)
    print(f"卷积层1后: {x.shape}")
    
    x = model.pool1(x)
    print(f"池化层1后: {x.shape}")
    
    x = model.conv2(x)
    print(f"卷积层2后: {x.shape}")
    
    x = model.pool2(x)
    print(f"池化层2后: {x.shape}")

if __name__ == '__main__':
    # 创建目录
    os.makedirs('./model/lenet-5bt', exist_ok=True)
    os.makedirs('./data', exist_ok=True)
    
    # 打印模型信息
    print_model_info()
    
    # 加载已有模型
    if os.path.exists('./model/lenet-5bt/optimized_lenet.pkl'):
        model.load_state_dict(torch.load("./model/lenet-5bt/optimized_lenet.pkl"))
        print("\n加载已有模型成功!")
    
    # 训练和测试
    best_accuracy = 0
    print("\n开始训练...")
    
    for epoch in range(15):
        print(f"\n———————— 第 {epoch+1} 轮训练开始 ————————")
        train(epoch)
        accuracy = test()
        scheduler.step()  # 更新学习率
        
        # 保存最佳模型
        if accuracy > best_accuracy:
            best_accuracy = accuracy
            torch.save(model.state_dict(), "./model/lenet-5bt/optimized_lenet_best.pkl")
            print(f"新的最佳模型已保存，准确率: {accuracy:.2f}%")
        
        # 每5轮保存一次模型
        if epoch % 5 == 4:
            torch.save(model.state_dict(), "./model/lenet-5bt/optimized_lenet.pkl")
            torch.save(optimizer.state_dict(), "./model/lenet-5bt/optimized_lenet_optimizer.pkl")
            print("检查点模型已保存")
    
    print(f"\n训练完成，最佳准确率: {best_accuracy:.2f}%")
    
    # 加载最佳模型进行最终测试
    if os.path.exists('./model/lenet-5bt/optimized_lenet_best.pkl'):
        model.load_state_dict(torch.load("./model/lenet-5bt/optimized_lenet_best.pkl"))
        print("加载最佳模型进行最终测试...")
        final_accuracy = test()
        print(f"最终测试准确率: {final_accuracy:.2f}%")
    
    # 可视化一些预测结果
    print("\n生成预测可视化...")
    visualize_predictions()