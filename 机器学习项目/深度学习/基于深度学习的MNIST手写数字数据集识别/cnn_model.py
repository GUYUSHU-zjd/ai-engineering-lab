import os
import matplotlib.pyplot as plt
import torch
from PIL import Image
from torch import nn
from torch.nn import Conv2d, Linear, ReLU
from torch.nn import MaxPool2d
from torchvision import transforms
from torchvision.datasets import MNIST
from torch.utils.data import DataLoader

# 预处理
transform = transforms.Compose([
    transforms.ToTensor(),
])

# 加载数据集
train_data = MNIST(root='./data', train=True, transform=transform, download=True)
train_loader = DataLoader(dataset=train_data, batch_size=64, shuffle=True)
test_data = MNIST(root="./data", train=False, transform=transform, download=True)
test_loader = DataLoader(dataset=test_data, batch_size=64, shuffle=True)

class MnistModel(nn.Module):
    def __init__(self):
        super(MnistModel, self).__init__()
        self.conv1 = Conv2d(in_channels=1, out_channels=10, kernel_size=5, stride=1, padding=0)
        self.maxpool1 = MaxPool2d(2)
        self.conv2 = Conv2d(in_channels=10, out_channels=20, kernel_size=5, stride=1, padding=0)
        self.maxpool2 = MaxPool2d(2)
        self.linear1 = Linear(320, 128)
        self.linear2 = Linear(128, 64)
        self.linear3 = Linear(64, 10)
        self.relu = ReLU()

    def forward(self, x):
        x = self.relu(self.maxpool1(self.conv1(x)))
        x = self.relu(self.maxpool2(self.conv2(x)))
        x = x.view(x.size(0), -1)
        x = self.linear1(x)
        x = self.linear2(x)
        x = self.linear3(x)
        return x

model = MnistModel()
criterion = nn.CrossEntropyLoss()
optimizer = torch.optim.SGD(model.parameters(), lr=0.14)

def train():
    for index, data in enumerate(train_loader):
        input, target = data
        y_predict = model(input)
        loss = criterion(y_predict, target)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        if index % 100 == 0:
            torch.save(model.state_dict(), "./model/cnn/model.pkl")
            torch.save(optimizer.state_dict(), "./model/cnn/optimizer.pkl")
            print(f"训练次数为：{index}，损失值为：{loss.item()}")

def test():
    correct = 0
    total = 0
    with torch.no_grad():
        for data in test_loader:
            input, target = data
            output = model(input)
            _, predict = torch.max(output.data, dim=1)
            total += target.size(0)
            correct += (predict == target).sum().item()
    print(f"测试准确率为：{correct / total:.6f}")

if __name__ == '__main__':
    # 创建模型目录
    os.makedirs('./model/cnn', exist_ok=True)
    os.makedirs('./data', exist_ok=True)
    
    # 加载已有模型
    if os.path.exists('./model/cnn/model.pkl'):
        model.load_state_dict(torch.load("./model/cnn/model.pkl"))
    
    # 训练和测试
    for i in range(15):
        print(f"————————第{i+1}轮测试开始——————")
        train()
        test()