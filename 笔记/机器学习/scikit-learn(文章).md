# Scikit-learn
## 前言
在机器学习快速发展的今天，Scikit-learn作为Python中最广泛使用的机器学习库，已成为数据科学家和机器学习工程师的必备工具。然而，面对众多算法和复杂的工作流程，初学者往往难以快速上手，而经验丰富的开发者也常因库的庞大而需要频繁查阅文档。

这份Scikit-learn笔记正是为解决这一痛点而编写。它不是简单的API文档罗列，而是基于系统化学习和实际项目经验的深度整理，融合了从基础概念到实战应用的完整知识体系。

本笔记的最大特点是结构化与实用性并重。无论您是机器学习的初学者，还是希望系统梳理Scikit-learn知识的开发者，这份笔记都将为您提供清晰的导航路径。

## Scikit-learn库介绍
### 什么是Scikit-learn？
Scikit-learn（简称sklearn）是Python中最流行、最全面的机器学习库之一。它构建在NumPy、SciPy和matplotlib之上，提供了统一且高效的API接口，让机器学习变得简单易用。

### 核心特点

| 特点 | 说明 |
|------|------|
| **简单易用** | 一致的API设计，学习曲线平缓 |
| **功能全面** | 覆盖从数据预处理到模型部署的完整流程 |
| **文档完善** | 详细的官方文档和丰富的示例 |
| **社区活跃** | 庞大的用户群体和持续的更新维护 |
| **性能优秀** | 基于NumPy和SciPy，计算效率高 |

### 主要功能模块

```python
# 主要功能模块概览
from sklearn import (
    datasets,        # 数据集
    preprocessing,   # 数据预处理
    feature_selection, # 特征选择
    model_selection, # 模型选择和评估
    linear_model,    # 线性模型
    ensemble,        # 集成方法
    svm,             # 支持向量机
    cluster,         # 聚类算法
    decomposition,   # 降维算法
    metrics,         # 评估指标
    pipeline         # 工作流管道
)
```

### 与其他库的关系
![Scikit-learn生态系统](image/scikit-learn(文章)/Scikit-learn生态系统.png)

## 安装和基础用法
### 基础安装

```bash
# 使用pip安装
pip install scikit-learn

# 使用conda安装
conda install scikit-learn

# 安装特定版本
pip install scikit-learn==1.3.0
```

### 完整数据科学环境安装

```bash
# 安装完整的数据科学套件
pip install numpy scipy matplotlib pandas scikit-learn

# 或者使用Anaconda（包含所有依赖）
conda install anaconda
```

### 验证安装

```python
# 验证安装是否成功
import sklearn
print(f"Scikit-learn版本: {sklearn.__version__}")

# 检查主要模块是否可用
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn import datasets

print("所有模块导入成功！")
```


## Scikit-learn库的四类算法
Scikit-learn库提供了各种算法来解决不同类型的机器学习问题。这些算法可以分为以下四类，每类解决特定类型的问题：

1. 回归：线性回归、决策树回归、支持向量回归等
2. 分类：逻辑回归、决策树、随机森林、支持向量机等
3. 聚类：K均值聚类、层次聚类等
4. 降维：主成分分析(PCA)、线性判别分析(LDA)等

**四类算法对比表**
| 算法类型 | 主要任务 | 典型算法 | 输出类型 | 有无标签 |
|---------|---------|----------|----------|----------|
| 回归 | 预测连续值 | 线性回归、决策树回归 | 连续数值 | 有监督 |
| 分类 | 预测离散类别 | 逻辑回归、随机森林 | 离散类别 | 有监督 |
| 聚类 | 数据分组 | K均值、层次聚类 | 分组标签 | 无监督 |
| 降维 | 特征压缩 | PCA、LDA | 低维表示 | 无监督 |

### 快速决策应用
在面对具体问题时，选择合适的算法至关重要,下面是一张简单的对比表,可以帮助你快速完成算法的选用。

| 算法类型 | 适用场景 | 优点 | 缺点 | 代码复杂度 |
|---------|---------|------|------|-----------|
| 线性回归 | 连续值预测，关系简单 | 简单、计算快 | 无法处理非线性关系 | 低 |
| 决策树回归 | 非线性关系，特征交互 | 可解释性强 | 易过拟合 | 中 |
| 随机森林 | 复杂非线性关系，高维数据 | 准确率高，抗过拟合 | 计算量大，可解释性差 | 中高 |
| SVM | 小样本高维数据 | 在高维空间表现好 | 计算复杂，调参困难 | 高 |

## 基本建模符号
在讲解系统化的建模流程前,请先理解这些符号,有助于清晰地表达数据和模型关系：

| 符号 | 含义 |
|---------|---------|
| X_train | 训练数据 |
| X_test  | 测试数据 |
|    X    | 完整数据 |
| y_train | 训练集标签 |
|    y    | 数据标签 |
| y_pred  | 预测标签 |

## 基本建模流程

### 1. 导入工具包
```python
# 导入数据集，数据预处理库
from sklearn import datasets,preprocessing
# 从模型选择库导入数据切分包
from sklearn.model_selection import train_test_split
# 从线性模型库导入线性回归包
from sklearn.linear_model import LinearRegression
# 从评价指标库导入R2评价指标
from sklearn.metrics import r2_score
```

### 2. 导入数据
Scikit-learn库支持以Numpy的arrays对象、Pandas的series和dataframe对象、Scipy的稀疏矩阵以及其他可转换为**数值型**arrays的数据结构，
```python
from sklearn.datasets import 数据名称
# 例如
# 加载鸢尾花数据集
from sklearn.datasets import load_iris
iris = datasets.load_iris()
X = iris.data
y = iris.target

# 或者加载其他数据集
from sklearn.datasets import load_boston
boston = load_boston()
X = boston.data
y = boston.target
```

### 3. 数据预处理
#### 数据划分
机器学习的数据可以划分为训练集、验证集和测试集，也可以划分为训练集与测试集。
划分比例：通常是8：2或者7：3
```python
from sklearn.model_selection import train_test_split
# 8:2 划分训练集和测试集
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)
```
#### 数据变换
sklean.preprocessing模块包含了数据变换的主要操作：
```python
from sklean.preprocessing import 库名称
```
| 预处理操作         | 库名称                |
|--------------------|-----------------------|
| 标准化             | StandardScaler        |
| 最小最大标准化     | MinMaxScaler          |
| One-Hot编码        | OneHotEncoder         |
| 归一化             | Normalizer            |
| 二值化             | Binarizer             |
| 标签编码           | LabelEncoder          |
| 缺失值编码         | SimpleImputer         |
| 多项式特征生成     | PolynomialFeatures    |

```python
# 示例代码
# 标准化
from sklearn.preprocessing import StandardScaler
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# 最小最大标准化
from sklearn.preprocessing import MinMaxScaler
scaler = MinMaxScaler()
X_scaled = scaler.fit_transform(X)

# One-Hot编码
from sklearn.preprocessing import OneHotEncoder
encoder = OneHotEncoder()
X_encoded = encoder.fit_transform(X_categorical)

# 缺失值处理
from sklearn.impute import SimpleImputer
imputer = SimpleImputer(strategy='mean')
X_imputed = imputer.fit_transform(X_missing)

```


#### 特征选择
```python
# 导入特征选择库
from sklearn import feature_selection as fs
```
* 过滤式 (Filter)
方差阈值：`fs.VarianceThreshold(threshold=0.1)`
卡方检验：`fs.SelectKBest(fs.chi2, k=10)`

* 封装式 (Wrapper)
递归特征消除：`fs.RFE(estimator=LogisticRegression(), n_features_to_select=10)`

* 嵌入式 (Embedded)
L1正则化：`LogisticRegression(penalty='l1')`
树模型重要性：`RandomForestClassifier().feature_importances_`


### 4. 选择算法
#### 监督学习算法
监督学习是机器学习的核心范式之一，其定义为：通过学习输入特征与对应输出标签之间的映射关系，构建预测模型的过程。在监督学习中，训练数据集包含成对的输入特征向量和已知的输出标签，模型通过最小化预测输出与真实标签之间的误差来优化自身。
```python
# 回归示例
from sklearn.linear_model import LinearRegression
model = LinearRegression()
model.fit(X_train, y_train)

# 分类示例
from sklearn.ensemble import RandomForestClassifier
model = RandomForestClassifier(n_estimators=100)
model.fit(X_train, y_train)
```

#### 无监督学习算法
无监督学习是机器学习的另一核心范式，其定义为：在无标签数据条件下，通过识别数据中的结构与模式进行学习的方法。该方法不依赖于预先定义的输出，而是从数据中自动发现潜在的模式、关系或结构。
```python
# 聚类示例
from sklearn.cluster import KMeans
kmeans = KMeans(n_clusters=3)
clusters = kmeans.fit_predict(X)

# 降维示例
from sklearn.decomposition import PCA
pca = PCA(n_components=2)
X_reduced = pca.fit_transform(X)
```


### 5. 评价
#### 评价指标
##### 回归评价指标
- 均方误差(MSE)：计算预测值与实际值之间的平均平方差，提供数据点之间的匹配度量。
- 均方根误差(RMSE)：均方误差的平方根，给较大的误差更多的权重。
- 平均绝对误差(MAE)：测量误差的平均幅度，不考虑其方向。
- R²分数：也称为决定系数，表示可从自变量预测的因变量方差的比例。

##### 分类评价指标
- 准确率(Accuracy)：正确预测的样本数占总样本数的比例。
- 精确率(Precision)：预测为正类的样本中，实际为正类的比例。
- 召回率(Recall)：实际为正类的样本中，被正确预测为正类的比例。
- F1分数(F1 Score)：精确率和召回率的调和平均值，是二者的平衡。
- ROC曲线与AUC：ROC曲线是真正率(TPR)对假正率(FPR)的曲线，AUC是ROC曲线下的面积，用于衡量分类器的整体性能。

##### 聚类评价指标
- 轮廓系数(Silhouette Score)：衡量聚类的紧密度和分离度。
- 簇内距离：同一簇内样本之间的平均距离。
- 簇间距离：不同簇之间样本的平均距离。

#### 交叉验证和超参数调优
##### 交叉检验
交叉验证是一种评估模型性能的方法，通过将数据集划分为多个子集，轮流使用每个子集作为测试集，其余作为训练集，从而获得更可靠的模型性能评估。

常用交叉验证方法：

- K折交叉验证(KFold)：将数据集分为K个子集，轮流使用每个子集作为测试集。
- 分层K折交叉验证(StratifiedKFold)：在分类问题中，保持每个折中类别比例与原始数据集相同。
- 留一交叉验证(LeaveOneOut)：K等于样本总数，每次只留一个样本作为测试集。

##### 超参数调优
超参数是模型在训练前需要设置的参数，如决策树的深度、随机森林的树数量等。超参数调优是选择最佳超参数组合的过程。

常用超参数调优方法：
- 网格搜索(Grid Search)：在预定义的超参数空间中，穷举所有可能的组合，找到最优解。
- 随机搜索(Random Search)：在超参数空间中随机选择组合进行评估，比网格搜索更高效。
- 贝叶斯优化：基于贝叶斯定理，智能地选择下一个要评估的超参数组合。

### 6. 部署
在机器学习项目中，模型训练只是起点，真正的价值在于将模型部署到生产环境中，为实际应用提供预测服务。
```python
# 保存模型
import joblib
joblib.dump(model, 'model.pkl')

# 加载模型
loaded_model = joblib.load('model.pkl')

# 使用模型进行预测
predictions = loaded_model.predict(new_data)
```

## 常见问题与解决方法

### 数据泄露问题
```python
# 错误做法 - 数据泄露
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)  # 在整个数据集上拟合
X_train, X_test = train_test_split(X_scaled)  # 已经泄露了测试集信息

# 正确做法
X_train, X_test = train_test_split(X)
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)  # 只在训练集拟合
X_test_scaled = scaler.transform(X_test)         # 在测试集应用
```

### 类别不平衡
```python
# 错误做法 - 直接使用不平衡数据训练
from sklearn.ensemble import RandomForestClassifier

model = RandomForestClassifier()
model.fit(X_train, y_train)  # 当某些类别样本极少时，模型会偏向多数类

# 正确做法 - 处理类别不平衡
from sklearn.utils.class_weight import compute_class_weight
from sklearn.ensemble import RandomForestClassifier

# 方法1: 使用类别权重
class_weights = compute_class_weight('balanced', classes=np.unique(y_train), y=y_train)
model = RandomForestClassifier(class_weight=dict(enumerate(class_weights)))
model.fit(X_train, y_train)

# 方法2: 使用过采样
from imblearn.over_sampling import SMOTE
smote = SMOTE(random_state=42)
X_resampled, y_resampled = smote.fit_resample(X_train, y_train)
model.fit(X_resampled, y_resampled)
```

### 过拟合
```python
# 错误做法 - 模型过于复杂
from sklearn.tree import DecisionTreeClassifier

model = DecisionTreeClassifier(max_depth=None)  # 不限制深度，容易过拟合
model.fit(X_train, y_train)

# 正确做法 - 防止过拟合
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_score

# 方法1: 使用正则化/简化模型
model = RandomForestClassifier(
    n_estimators=100,
    max_depth=10,           # 限制树深度
    min_samples_split=20,   # 增加分裂所需最小样本数
    min_samples_leaf=10,    # 增加叶节点最小样本数
    max_features='sqrt'     # 限制每次分裂考虑的特征数
)

# 方法2: 使用交叉验证评估
cv_scores = cross_val_score(model, X_train, y_train, cv=5)
print(f"交叉验证分数: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
```

![快速问题排查流程图](image/scikit-learn(文章)/快速问题排查流程图.png)




## 实战入门:鸢尾花分类案例
```python
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt

# 1. 加载数据
iris = load_iris()
X, y = iris.data, iris.target

# 2. 详细数据探索
df = pd.DataFrame(X, columns=iris.feature_names)
df['target'] = y
print("数据探索:")
print(f"数据集形状: {X.shape}")
print(f"特征名称: {iris.feature_names}")
print(f"类别名称: {iris.target_names}")
print("\n数据统计描述:")
print(df.describe())
print("\n类别分布:")
print(df['target'].value_counts())

# 3. 划分训练测试集（分层抽样）
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 4. 数据预处理
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# 5. 模型训练（使用标准化数据）
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train_scaled, y_train)

# 6. 模型评估
y_pred = model.predict(X_test_scaled)

# 交叉验证
cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5)
print(f"\n交叉验证结果: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")

# 准确率和分类报告
accuracy = accuracy_score(y_test, y_pred)
print(f"\n测试集准确率: {accuracy:.4f}")
print("分类报告:")
print(classification_report(y_test, y_pred, target_names=iris.target_names))

# 7. 新样本预测（带输入验证）
def predict_new_flower(features):
    if len(features) != 4:
        raise ValueError("需要4个特征值")
    
    features_array = np.array(features).reshape(1, -1)
    features_scaled = scaler.transform(features_array)
    prediction = model.predict(features_scaled)
    
    return iris.target_names[prediction[0]]

# 测试预测
new_flower = [5.1, 3.5, 1.4, 0.2]
try:
    result = predict_new_flower(new_flower)
    print(f"\n预测新花的类别: {result}")
except ValueError as e:
    print(f"输入错误: {e}")


# 特征重要性图
feature_importance = model.feature_importances_
features = iris.feature_names

plt.figure(figsize=(10, 6))
plt.barh(features, feature_importance)
plt.xlabel('特征重要性')
plt.title('随机森林特征重要性')
plt.show()

```