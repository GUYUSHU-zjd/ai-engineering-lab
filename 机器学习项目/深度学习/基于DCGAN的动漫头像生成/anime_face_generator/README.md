# Anime Face Generator

基于深度卷积生成对抗网络（DCGAN）的动漫头像生成器。

## 项目概述

本项目使用PyTorch实现DCGAN（Deep Convolutional Generative Adversarial Networks）来生成动漫风格的人脸图像。通过训练模型，可以自动生成新的、独特的动漫头像。

## 功能特性

- 图像预处理：将原始图像统一调整为64x64大小并归一化
- 模型训练：使用DCGAN框架进行端到端训练
- 图像生成：从随机噪声生成新的动漫头像
- 定期保存训练过程中的样本和模型检查点
- 模块化设计便于配置和扩展

## 技术架构

- 后端：Python 3.7+
- 深度学习框架：PyTorch >=1.9.0, torchvision >=0.10.0
- 数据处理：numpy>=1.21.0, Pillow>=8.3.0
- 可视化：matplotlib>=3.3.4
- 进度显示：tqdm>=4.62.0
- 配置格式：YAML

## 项目结构

```
anime_face_generator/
├── configs/                 # 配置文件
├── data/                    # 数据目录
│   ├── processed/           # 处理后的数据
│   └── raw/                 # 原始数据
├── checkpoints/             # 模型检查点
├── samples/                 # 训练过程中生成的样本
├── scripts/                 # 可执行脚本
│   ├── generate.py          # 图像生成脚本
│   ├── preprocess.py        # 数据预处理脚本
│   ├── quick_train_test.py  # 快速训练测试脚本
│   ├── train.py             # 训练脚本
│   ├── validate_checkpoint.py # 检查点验证脚本
│   └── test_suite.py        # 统一测试套件
├── src/                     # 源代码
│   ├── config/              # 配置模块
│   ├── models/              # 模型定义
│   ├── training/            # 训练逻辑
│   └── utils/               # 工具函数
└── README.md
```

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 1. 数据预处理

```bash
python scripts/preprocess.py --input_dir data/raw/images --output_dir data/processed/images --size 64
```

### 2. 模型训练

```bash
python scripts/train.py
```

或者使用快速训练测试：

```bash
python scripts/quick_train_test.py
```

### 3. 从检查点恢复训练

如果训练中断，可以从保存的检查点恢复训练：

```bash
# 指定具体的检查点文件
python scripts/train.py --checkpoint checkpoints/checkpoint_epoch_10.pth

# 自动查找并加载最新的检查点
python scripts/train.py --checkpoint
```

### 4. 验证检查点文件

在恢复训练前，可以验证检查点文件的完整性和兼容性：

```bash
python scripts/validate_checkpoint.py checkpoints/checkpoint_epoch_10.pth
```

### 5. 图像生成

```bash
python scripts/generate.py --num_images 64 --checkpoint checkpoints/checkpoint_epoch_X.pth
```

### 6. 运行统一测试套件

为确保项目各组件正常工作，可以运行统一测试套件：

```bash
# 运行所有测试
python scripts/test_suite.py

# 运行特定测试
python scripts/test_suite.py --test paths     # 路径测试
python scripts/test_suite.py --test flow      # 流程测试
python scripts/test_suite.py --test save      # 保存功能测试
python scripts/test_suite.py --test checkpoint # 检查点恢复测试
python scripts/test_suite.py --test checkpoint_load # 使用真实数据测试检查点加载
python scripts/test_suite.py --test quick     # 快速训练测试
```

## 配置说明

配置文件位于 `configs/` 目录下，可以通过修改 `dcgan.yaml` 来调整训练参数。

### 学习率调度器配置

项目支持多种学习率调度策略：

1. **指数衰减调度器**（默认）：
   ```yaml
   lr_scheduler: "exponential"
   lr_decay: 0.99
   ```

2. **余弦退火调度器**：
   ```yaml
   lr_scheduler: "cosine"
   eta_min: 1e-6
   ```

余弦退火调度器在整个训练过程中平滑地降低学习率，从初始学习率逐渐降低到 `eta_min`，有助于模型更好地收敛。

## 后续优化思考

1. **学习率调度策略**：
   - 实现更复杂的调度器，如余弦退火、循环学习率等
   - 根据训练损失动态调整学习率

2. **先进模型架构**：
   - 尝试使用ResNet块改进生成器和判别器
   - 探索Self-Attention GAN (SAGAN) 架构
   - 实现Progressive GAN训练策略

3. **数据增强方法**：
   - 添加更多图像增强技术，如色彩抖动、随机擦除等
   - 实现Mixup或CutMix增强策略

4. **评估指标**：
   - 集成FID (Fréchet Inception Distance) 评估生成质量
   - 添加IS (Inception Score) 评估多样性和质量
   - 实现用户研究评估方法

5. **训练策略**：
   - 实现梯度惩罚机制（如WGAN-GP）
   - 添加谱归一化以稳定训练
   - 尝试不同的损失函数组合

## Windows系统注意事项

在Windows系统上，PyTorch可能存在保存模型时报告"Parent directory does not exist"的问题，即使目录确实存在。项目已实现以下解决方案：

1. 使用内存缓冲区保存模型，绕过PyTorch直接文件路径操作
2. 先将模型保存到内存中，然后写入文件系统
3. 通过路径规范化和显式目录创建确保兼容性

如果遇到模型保存问题，请确保使用项目提供的[safe_torch_save](file://d:\GitHub-xiangmu\data-analysis-projects\机器学习项目\深度学习\基于DCGAN的动漫头像生成\anime_face_generator\src\training\trainer.py#L8-L46)函数。