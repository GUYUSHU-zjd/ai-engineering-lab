## Scikit-learn
### Scikit-learn库的四类算法

1. 回归：线性回归、决策树回归、支持向量回归等
2. 分类：逻辑回归、决策树、随机森林、支持向量机等
3. 聚类：K均值聚类、层次聚类等
4. 降维：主成分分析(PCA)、线性判别分析(LDA)等
### 基本建模符号

| 符号 | 含义 |
|---------|---------|
| X_train | 训练数据 |
| X_test  | 测试数据 |
|    X    | 完整数据 |
| y_train | 训练集标签 |
|    y    | 数据标签 |
| y_pred  | 预测标签 |

### 基本建模流程

#### 1. 导入工具包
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
#### 2. 导入数据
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
#### 3. 数据预处理
##### 数据划分
机器学习的数据可以划分为训练集、验证集和测试集，也可以划分为训练集与测试集。
划分比例：通常是8：2或者7：3
```python
from sklearn.model_selection import train_test_split
# 8:2 划分训练集和测试集
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)
```
##### 数据变换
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


##### 特征选择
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


#### 4. 选择算法
##### 监督学习算法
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

##### 无监督学习算法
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


#### 5. 评价
##### 评价指标
##### 交叉验证和超参数调优

#### 6. 部署

```python
# 保存模型
import joblib
joblib.dump(model, 'model.pkl')

# 加载模型
loaded_model = joblib.load('model.pkl')

# 使用模型进行预测
predictions = loaded_model.predict(new_data)
```