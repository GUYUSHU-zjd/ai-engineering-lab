import os
import matplotlib.pyplot as plt
import torch
import torchvision as tv
import torchvision.transforms as transforms
from torchvision.transforms import ToPILImage
import torch.nn as nn
import torch.nn.functional as F
from torch import optim
from torch.utils.tensorboard import SummaryWriter
import time

class CIFAR10Model(nn.Module):
    def __init__(self):
        super(CIFAR10Model, self).__init__()
        # 第一个卷积层：输入通道3(RGB)，输出通道32，卷积核3x3，padding=1保持尺寸
        self.conv1 = nn.Conv2d(3, 32, 3, padding=1)
        # 第二个卷积层：输入通道32，输出通道64，卷积核3x3，padding=1
        self.conv2 = nn.Conv2d(32, 64, 3, padding=1)
        # 第三个卷积层：输入通道64，输出通道128，卷积核3x3，padding=1
        self.conv3 = nn.Conv2d(64, 128, 3, padding=1)
        # 全连接层
        self.fc1 = nn.Linear(128 * 4 * 4, 512)  # 经过3次池化：32->16->8->4
        self.fc2 = nn.Linear(512, 256)
        self.fc3 = nn.Linear(256, 10)
        # 正则化
        self.dropout = nn.Dropout(0.3)
        self.batch_norm1 = nn.BatchNorm2d(32)
        self.batch_norm2 = nn.BatchNorm2d(64)
        self.batch_norm3 = nn.BatchNorm2d(128)

    def forward(self, x):
        # 卷积块1
        x = F.relu(self.batch_norm1(self.conv1(x)))
        x = F.max_pool2d(x, 2)  # 32x32 -> 16x16
        
        # 卷积块2
        x = F.relu(self.batch_norm2(self.conv2(x)))
        x = F.max_pool2d(x, 2)  # 16x16 -> 8x8
        
        # 卷积块3
        x = F.relu(self.batch_norm3(self.conv3(x)))
        x = F.max_pool2d(x, 2)  # 8x8 -> 4x4
        
        # 展平
        x = x.view(x.size(0), -1)
        
        # 全连接层
        x = F.relu(self.fc1(x))
        x = self.dropout(x)
        x = F.relu(self.fc2(x))
        x = self.dropout(x)
        x = self.fc3(x)
        return x

def main():
    # 创建必要的目录
    os.makedirs('./model/cifar10', exist_ok=True)
    os.makedirs('./logs', exist_ok=True)
    
    # 设置设备
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"使用设备: {device}")
    
    # 1. 数据准备和预处理
    print("准备数据...")
    
    # 定义数据预处理管道 - 添加数据增强
    train_transform = transforms.Compose([
        transforms.RandomHorizontalFlip(p=0.5),  # 随机水平翻转
        transforms.RandomCrop(32, padding=4),    # 随机裁剪
        transforms.ToTensor(),
        transforms.Normalize((0.4914, 0.4822, 0.4465), (0.2470, 0.2435, 0.2616))  # CIFAR-10的标准值
    ])

    test_transform = transforms.Compose([
        transforms.ToTensor(),
        transforms.Normalize((0.4914, 0.4822, 0.4465), (0.2470, 0.2435, 0.2616))
    ])

    # 加载训练集
    try:
        trainset = tv.datasets.CIFAR10(
            root='data/',
            train=True,
            download=True,
            transform=train_transform
        )
    except Exception as e:
        print(f"加载训练集时出错: {e}")
        return

    # 创建训练数据加载器
    trainloader = torch.utils.data.DataLoader(
        trainset,
        batch_size=128,  # 增大batch_size以利用GPU并行性
        shuffle=True,
        num_workers=2,
        pin_memory=True if torch.cuda.is_available() else False
    )

    # 加载测试集
    try:
        testset = tv.datasets.CIFAR10(
            root='data/',
            train=False,
            download=False,
            transform=test_transform
        )
    except Exception as e:
        print(f"加载测试集时出错: {e}")
        return

    # 创建测试数据加载器
    testloader = torch.utils.data.DataLoader(
        testset,
        batch_size=128,
        shuffle=False,
        num_workers=2,
        pin_memory=True if torch.cuda.is_available() else False
    )

    # CIFAR-10的10个类别标签
    classes = ('飞机', '汽车', '鸟', '猫', '鹿', '狗', '青蛙', '马', '船', '卡车')

    # 2. 创建模型和优化器
    print("初始化模型...")
    model = CIFAR10Model().to(device)
    
    # 打印模型信息
    total_params = sum(p.numel() for p in model.parameters())
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"模型总参数量: {total_params:,}")
    print(f"可训练参数量: {trainable_params:,}")
    
    # 定义损失函数和优化器
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001, weight_decay=1e-4)
    scheduler = optim.lr_scheduler.StepLR(optimizer, step_size=10, gamma=0.5)
    
    # TensorBoard记录
    writer = SummaryWriter('./logs/cifar10')

    # 3. 训练函数
    def train(epoch):
        model.train()
        running_loss = 0.0
        correct = 0
        total = 0
        start_time = time.time()
        
        for batch_idx, (inputs, targets) in enumerate(trainloader):
            inputs, targets = inputs.to(device), targets.to(device)
            
            optimizer.zero_grad()
            outputs = model(inputs)
            loss = criterion(outputs, targets)
            loss.backward()
            optimizer.step()
            
            running_loss += loss.item()
            _, predicted = outputs.max(1)
            total += targets.size(0)
            correct += predicted.eq(targets).sum().item()
            
            if batch_idx % 100 == 99:
                batch_loss = running_loss / 100
                batch_acc = 100. * correct / total
                print(f'轮次: {epoch+1}, 批次: {batch_idx+1}, 损失: {batch_loss:.4f}, 准确率: {batch_acc:.2f}%')
                
                # 记录到TensorBoard
                writer.add_scalar('训练损失', batch_loss, epoch * len(trainloader) + batch_idx)
                writer.add_scalar('训练准确率', batch_acc, epoch * len(trainloader) + batch_idx)
                
                running_loss = 0.0
                correct = 0
                total = 0
        
        epoch_time = time.time() - start_time
        print(f'轮次 {epoch+1} 训练完成，耗时: {epoch_time:.2f}秒')

    # 4. 测试函数
    def test(epoch):
        model.eval()
        test_loss = 0
        correct = 0
        total = 0
        
        with torch.no_grad():
            for inputs, targets in testloader:
                inputs, targets = inputs.to(device), targets.to(device)
                outputs = model(inputs)
                loss = criterion(outputs, targets)
                
                test_loss += loss.item()
                _, predicted = outputs.max(1)
                total += targets.size(0)
                correct += predicted.eq(targets).sum().item()
        
        test_loss /= len(testloader)
        accuracy = 100. * correct / total
        
        print(f'测试集 - 轮次: {epoch+1}, 平均损失: {test_loss:.4f}, 准确率: {correct}/{total} ({accuracy:.2f}%)')
        
        # 记录到TensorBoard
        writer.add_scalar('测试损失', test_loss, epoch)
        writer.add_scalar('测试准确率', accuracy, epoch)
        
        return accuracy

    # 5. 可视化预测结果
    def visualize_predictions(num_images=12):
        model.eval()
        dataiter = iter(testloader)
        images, labels = next(dataiter)
        images, labels = images.to(device), labels.to(device)
        
        with torch.no_grad():
            outputs = model(images)
            _, predicted = torch.max(outputs, 1)
        
        # 将图像转换回可显示的范围
        images = images.cpu()
        mean = torch.tensor([0.4914, 0.4822, 0.4465]).view(3, 1, 1)
        std = torch.tensor([0.2470, 0.2435, 0.2616]).view(3, 1, 1)
        images = images * std + mean  # 反标准化
        images = torch.clamp(images, 0, 1)  # 限制在[0,1]范围内
        
        # 绘制图像和预测结果
        fig, axes = plt.subplots(3, 4, figsize=(12, 9))
        for i in range(min(num_images, 12)):
            row = i // 4
            col = i % 4
            img = images[i].permute(1, 2, 0)  # CHW -> HWC
            axes[row, col].imshow(img)
            color = 'green' if predicted[i] == labels[i] else 'red'
            axes[row, col].set_title(f'真实: {classes[labels[i]]}\n预测: {classes[predicted[i]]}', color=color)
            axes[row, col].axis('off')
        
        plt.tight_layout()
        plt.savefig('./cifar10_predictions.png', dpi=150, bbox_inches='tight')
        plt.show()

    # 6. 主训练循环
    print("开始训练...")
    best_accuracy = 0
    start_epoch = 0
    
    # 加载已有模型（如果存在）
    model_path = './model/cifar10/best_model.pkl'
    if os.path.exists(model_path):
        try:
            model.load_state_dict(torch.load(model_path, map_location=device))
            print("加载已有模型成功!")
            # 可以在这里添加代码来获取之前的最佳准确率
        except Exception as e:
            print(f"加载模型时出错: {e}，将从头开始训练")
    
    for epoch in range(start_epoch, 50):  # 训练50个epoch
        print(f"\n—————— 第 {epoch+1} 轮训练开始 ——————")
        
        train(epoch)
        accuracy = test(epoch)
        scheduler.step()
        
        # 保存最佳模型
        if accuracy > best_accuracy:
            best_accuracy = accuracy
            torch.save(model.state_dict(), './model/cifar10/best_model.pkl')
            torch.save({
                'epoch': epoch,
                'model_state_dict': model.state_dict(),
                'optimizer_state_dict': optimizer.state_dict(),
                'best_accuracy': best_accuracy,
            }, './model/cifar10/checkpoint.pkl')
            print(f"新的最佳模型已保存! 准确率: {accuracy:.2f}%")
        
        # 每10轮保存一次检查点
        if epoch % 10 == 9:
            torch.save(model.state_dict(), f'./model/cifar10/model_epoch_{epoch+1}.pkl')
            print(f"检查点模型已保存 (轮次 {epoch+1})")
    
    print(f"\n训练完成! 最佳测试准确率: {best_accuracy:.2f}%")
    
    # 7. 最终评估和可视化
    print("\n进行最终评估...")
    
    # 加载最佳模型进行最终测试
    if os.path.exists('./model/cifar10/best_model.pkl'):
        model.load_state_dict(torch.load('./model/cifar10/best_model.pkl'))
        final_accuracy = test(0)  # 用0作为epoch参数，因为我们只是测试
        print(f"最终模型测试准确率: {final_accuracy:.2f}%")
    
    # 可视化一些预测结果
    print("\n生成预测可视化...")
    visualize_predictions()
    
    # 关闭TensorBoard
    writer.close()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n训练被用户中断")
    except Exception as e:
        print(f"程序运行出错: {e}")
        import traceback
        traceback.print_exc()