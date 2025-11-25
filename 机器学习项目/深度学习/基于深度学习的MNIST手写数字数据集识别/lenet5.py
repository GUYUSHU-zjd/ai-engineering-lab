import os
import matplotlib.pyplot as plt
import torch
from PIL import Image
from torch import nn
from torch.nn import Conv2d, Linear, ReLU, Tanh
from torch.nn import MaxPool2d, AvgPool2d
from torchvision import transforms
from torchvision.datasets import MNIST
from torch.utils.data import DataLoader
import torch.optim as optim

# 预处理 - 调整为32x32以符合原始LeNet-5输入尺寸
transform = transforms.Compose([
    transforms.Resize((32, 32)),  # LeNet-5原始输入是32x32
    transforms.ToTensor(),
    transforms.Normalize((0.1307,), (0.3081,))  # MNIST的均值和标准差
])

# 加载数据集
train_data = MNIST(root='./data', train=True, transform=transform, download=True)
train_loader = DataLoader(dataset=train_data, batch_size=64, shuffle=True)
test_data = MNIST(root="./data", train=False, transform=transform, download=True)
test_loader = DataLoader(dataset=test_data, batch_size=64, shuffle=True)

class LeNet5(nn.Module):
    def __init__(self):
        super(LeNet5, self).__init__()
        # 第一个卷积层: 输入1通道，输出6通道，5x5卷积核
        self.conv1 = Conv2d(in_channels=1, out_channels=6, kernel_size=5, stride=1, padding=2)  # padding=2保持尺寸
        # 第一个池化层: 2x2平均池化，步长2
        self.pool1 = AvgPool2d(kernel_size=2, stride=2)
        # 第二个卷积层: 输入6通道，输出16通道，5x5卷积核
        self.conv2 = Conv2d(in_channels=6, out_channels=16, kernel_size=5, stride=1, padding=0)
        # 第二个池化层: 2x2平均池化，步长2
        self.pool2 = AvgPool2d(kernel_size=2, stride=2)
        # 全连接层
        self.fc1 = Linear(16 * 6 * 6, 120)  # 经过两次池化后是6x6
        self.fc2 = Linear(120, 84)
        self.fc3 = Linear(84, 10)
        # 激活函数 - 原始LeNet使用Tanh，也可以用ReLU
        self.activation = Tanh()  # 或者使用ReLU()

    def forward(self, x):
        # 第一层: 卷积 -> 激活 -> 池化
        x = self.pool1(self.activation(self.conv1(x)))
        # 第二层: 卷积 -> 激活 -> 池化
        x = self.pool2(self.activation(self.conv2(x)))
        # 展平
        x = x.view(x.size(0), -1)
        # 全连接层
        x = self.activation(self.fc1(x))
        x = self.activation(self.fc2(x))
        x = self.fc3(x)
        return x

# 创建模型
model = LeNet5()
criterion = nn.CrossEntropyLoss()
optimizer = optim.SGD(model.parameters(), lr=0.01, momentum=0.9)  # 添加动量

# 训练函数
def train(epoch):
    model.train()
    running_loss = 0.0
    for batch_idx, (data, target) in enumerate(train_loader):
        optimizer.zero_grad()
        output = model(data)
        loss = criterion(output, target)
        loss.backward()
        optimizer.step()
        
        running_loss += loss.item()
        if batch_idx % 100 == 99:
            print(f'Epoch: {epoch+1}, Batch: {batch_idx+1}, Loss: {running_loss/100:.6f}')
            running_loss = 0.0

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
def visualize_predictions(num_images=10):
    model.eval()
    dataiter = iter(test_loader)
    images, labels = next(dataiter)
    
    with torch.no_grad():
        outputs = model(images)
        _, predicted = torch.max(outputs, 1)
    
    # 绘制图像和预测结果
    fig, axes = plt.subplots(1, num_images, figsize=(12, 3))
    for i in range(num_images):
        axes[i].imshow(images[i].squeeze(), cmap='gray')
        axes[i].set_title(f'True: {labels[i]}\nPred: {predicted[i]}')
        axes[i].axis('off')
    
    plt.tight_layout()
    plt.savefig('./predictions.png')
    plt.show()

if __name__ == '__main__':
    # 创建目录
    os.makedirs('./model/lenet5', exist_ok=True)
    os.makedirs('./data', exist_ok=True)
    
    # 加载已有模型
    if os.path.exists('./model/lenet5/lenet5_model.pkl'):
        model.load_state_dict(torch.load("./model/lenet5/lenet5_model.pkl"))
        print("Loaded existing model")
    
    # 训练和测试
    best_accuracy = 0
    for epoch in range(15):
        print(f"————————第{epoch+1}轮训练开始————————")
        train(epoch)
        accuracy = test()
        
        # 保存最佳模型
        if accuracy > best_accuracy:
            best_accuracy = accuracy
            torch.save(model.state_dict(), "./model/lenet5/lenet5_best.pkl")
        
        # 每5轮保存一次模型
        if epoch % 5 == 4:
            torch.save(model.state_dict(), "./model/lenet5/lenet5_model.pkl")
            torch.save(optimizer.state_dict(), "./model/lenet5/lenet5_optimizer.pkl")
    
    print(f"训练完成，最佳准确率: {best_accuracy:.2f}%")
    
    # 可视化一些预测结果
    visualize_predictions()