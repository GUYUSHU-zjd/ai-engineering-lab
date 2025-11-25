# 电商销售预测系统

## 项目简介

这是一个基于机器学习的电商销售预测系统，旨在通过对历史销售数据的分析和建模，预测未来的销售趋势，帮助商家优化库存管理和制定营销策略。

## 功能特点

- 数据清洗：处理原始电商数据中的缺失值、异常值等问题
- 特征工程：提取时间序列特征、产品特征等用于建模
- 模型训练：使用XGBoost等算法进行销售预测模型训练
- 结果评估：提供模型性能评估和可视化展示
- 特征重要性分析：分析各特征对预测结果的影响程度

## 目录结构

```
.
├── data/                        # 数据文件目录
├── src/                         # 源代码目录
│   ├── data/                    # 数据处理模块
│   ├── features/                # 特征工程模块
│   └── models/                  # 模型训练模块
├── tests/                       # 测试文件目录
├── main.py                      # 主程序入口
└── README.md                    # 项目说明文档
```

## 环境要求

- Python >= 3.7
- pandas >= 1.3.0
- numpy >= 1.21.0
- scikit-learn >= 1.0.0
- xgboost >= 1.5.0
- matplotlib >= 3.3.0
- seaborn >= 0.11.0

## 安装步骤

1. 克隆项目代码：
```bash
git clone <repository-url>
cd ecommerce-sales-prediction
```

2. 创建虚拟环境（推荐）：
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate     # Windows
```

3. 安装依赖：
```bash
pip install -r requirements.txt
```

## 使用方法

### 运行主程序

```bash
python main.py
```

执行主程序将会完成完整的数据处理、特征工程、模型训练和评估流程，并将训练好的模型保存在 `models/` 目录下。

### 运行测试

运行所有测试：
```bash
python -m pytest tests/
```

或者运行特定测试：

1. 运行基础数据清洗测试：
```bash
python tests/test_cleaning.py
```

2. 运行数据质量评估测试（新添加）：
```bash
python tests/test_data_quality.py
```

3. 运行特征工程测试：
```bash
python tests/test_features.py
```

4. 运行整体流程测试：
```bash
python tests/test_pipeline.py
```

## 模型使用说明

训练好的模型会被自动保存到 `models/` 目录下，默认文件名为 `xgboost_sales_model.pkl`。

### 加载模型进行预测

要在新数据上使用训练好的模型进行预测，可以按照以下步骤操作：

1. 准备新数据，确保其格式与训练数据类似
2. 对新数据进行特征工程处理（必须与训练时使用的处理方法一致）
3. 加载模型并进行预测

示例代码：

```python
import joblib
import pandas as pd
from src.features.engineering import engineer_features

# 加载模型
model_package = joblib.load('models/xgboost_sales_model.pkl')
model = model_package['model']
feature_names = model_package['feature_names']

# 加载并处理新数据
new_data = pd.read_csv('your_new_data.csv')
engineered_data = engineer_features(new_data)

# 提取特征
X_new = engineered_data[feature_names]

# 进行预测
predictions = model.predict(X_new)

# 处理预测结果（如确保非负）
predictions = np.maximum(predictions, 0)
```

### 注意事项

1. 新数据必须经过与训练数据相同的特征工程处理流程
2. 特征名称和顺序必须与训练时保持一致
3. 如果业务场景发生重大变化，建议重新训练模型以保证预测准确性

## 数据说明

本系统使用巴西电商Olist的公开数据集，包含以下数据文件：

- `olist_customers_dataset.csv`: 客户数据
- `olist_geolocation_dataset.csv`: 地理位置数据
- `olist_order_items_dataset.csv`: 订单项数据
- `olist_order_payments_dataset.csv`: 订单支付数据
- `olist_order_reviews_dataset.csv`: 订单评价数据
- `olist_orders_dataset.csv`: 订单数据
- `olist_products_dataset.csv`: 产品数据
- `olist_sellers_dataset.csv`: 卖家数据
- `product_category_name_translation.csv`: 产品类别翻译

## 模块说明

### 数据清洗模块 (`src/data/cleaning.py`)

负责加载、清洗和预处理电商数据集，包括：
- 加载所有相关数据集
- 清洗订单、订单项和产品数据
- 合并数据集创建主数据表
- 生成每周销售额数据

### 特征工程模块 (`src/features/engineering.py`)

负责从清洗后的数据中提取特征，包括：
- 时间序列特征提取（年、月、周、季度、年中天数等）
- 滞后特征（1, 2, 3, 4, 8, 12周的滞后）
- 滚动统计特征（均值、标准差、最大值、最小值）
- 趋势特征（一阶差分、二阶差分、增长率）
- 周期性特征（使用sin/cos变换）
- 同比和环比变化特征

### 模型训练模块 (`src/models/training.py`)

负责模型训练和预测，包括：
- 划分训练集和测试集（保持时间序列顺序）
- 使用XGBoost训练销售预测模型
- 模型评估和预测
- 特征重要性分析
- 时间序列交叉验证的超参数调优
- 支持全面的XGBoost参数调优（包括树结构参数、正则化参数等）

## 测试说明

项目包含多个测试文件用于保证代码质量和验证数据处理逻辑：

- `test_cleaning.py`: 测试数据清洗功能
- `test_data_quality.py`: 详细评估清洗后数据的质量
- `test_features.py`: 测试特征工程功能
- `test_pipeline.py`: 测试整个处理流程

## 注意事项

1. 确保数据文件放置在[data](file:///d%3A/%E7%9F%A5%E8%A1%8C%E5%90%88%E4%B8%80/%E6%AF%95%E4%B8%9A%E8%AE%BE%E8%AE%A1/ecommerce-sales-prediction/data)目录下
2. 如需修改数据源路径，请相应调整代码中的路径参数
3. 模型效果可能因数据集不同而有所差异
4. 对于包含分类特征的数据，系统会自动处理并启用XGBoost的分类特征支持
5. 超参数调优使用时间序列交叉验证，更符合时间序列预测的特点
6. 在Windows系统中，如果项目路径包含中文字符，已自动禁用并行处理以避免编码问题