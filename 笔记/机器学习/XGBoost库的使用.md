## XGBoost

### XGBoost的介绍
XGBoost是基于梯度提升框架的一个优化版本。梯度提升是一种迭代的集成算法，通过不断构建新的树来补充之前模型的错误。它依赖多个决策树的集成效果，来提高最终模型的预测能力。
 * Boosting：通过组合多个弱分类器来生成强分类器。
 * 梯度提升：使用损失函数的梯度信息来逐步优化模型。

### XGBoost核心参数

#### 1. 基础参数
**booster** [`default=gbtree`]
- 选择基学习器类型
- 可选值：
  - `gbtree`：基于树的模型（最常用）
  - `gblinear`：线性模型
  - `dart`：Dropouts meet Multiple Additive Regression Trees

**verbosity** [`default=1`]
- 日志打印级别
- 可选值：0(silent), 1(warning), 2(info), 3(debug)

**nthread** [`default=最大可用线程数`]
- 并行计算线程数
- 设置为-1时使用所有可用CPU核心

#### 2. 树模型参数
**eta** [`default=0.3`, `alias: learning_rate`]
- 学习率，缩减每一步的权重值，防止过拟合
- 典型值：0.01-0.2
- 较小的学习率需要更多的迭代次数

**gamma** [`default=0`, `alias: min_split_loss`]
- 节点分裂所需的最小损失减少值
- 值越大，模型越保守
- 典型值：0-1

**max_depth** [`default=6`]
- 树的最大深度
- 控制模型复杂度，防止过拟合
- 典型值：3-10

**min_child_weight** [`default=1`]
- 子节点中最小的样本权重和
- 值越大，模型越保守
- 对于回归问题，近似于最小叶子节点样本数

**subsample** [`default=1`]
- 训练样本采样比例
- 典型值：0.5-1
- 防止过拟合，增强模型泛化能力

**colsample_bytree** [`default=1`]
- 构建每棵树时的特征采样比例
- 典型值：0.5-1
- 类似于随机森林的特征采样

**colsample_bylevel** [`default=1`]
- 每层树分裂时的特征采样比例
- 比colsample_bytree更细粒度的控制

**colsample_bynode** [`default=1`]
- 每个节点分裂时的特征采样比例
- 最细粒度的特征采样控制

**lambda** [`default=1`, `alias: reg_lambda`]
- L2正则化项权重
- 增大该值使模型更保守

**alpha** [`default=0`, `alias: reg_alpha`]
- L1正则化项权重
- 增大该值使模型更保守

**tree_method** [`default=auto`]
- 树构造算法
- 可选值：`auto`, `exact`, `approx`, `hist`, `gpu_hist`

#### 3. 学习任务参数
**objective** [`default=reg:squarederror`]
- 学习任务和损失函数
- 常用值：
  - `reg:squarederror`：回归问题，平方损失
  - `reg:logistic`：二分类，逻辑回归
  - `binary:logistic`：二分类，概率输出
  - `multi:softmax`：多分类
  - `multi:softprob`：多分类，概率输出

**eval_metric** [`根据objective自动选择`]
- 验证数据的评估指标
- 常用值：
  - `rmse`：均方根误差
  - `mae`：平均绝对误差
  - `logloss`：负对数似然
  - `error`：二分类错误率
  - `auc`：AUC面积

**seed** [`default=0`]
- 随机数种子
- 保证结果可重现性

#### 4. 训练过程参数
**num_boost_round** [`default=10`]
- 提升迭代次数（树的数量）
- 需要与学习率配合调整

**early_stopping_rounds**
- 早停轮数
- 当验证集指标在指定轮数内不再提升时停止训练

**scale_pos_weight** [`default=1`]
- 正负样本权重平衡
- 用于处理不平衡数据集
- 通常设置为：负样本数/正样本数


### 基本建模流程

#### 1. 导入工具包
```python
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, mean_squared_error
import pandas as pd
```

#### 2. 数据准备与划分
```python
# 加载数据
data = pd.read_csv('data.csv')
X = data.drop('target', axis=1)
y = data['target']

# 数据集划分
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)
```
#### 3. 参数设置（核心）
```python
# 基础参数配置
params = {
    # 树模型参数
    'max_depth': 6,
    'learning_rate': 0.1,
    'subsample': 0.8,
    'colsample_bytree': 0.8,
    
    # 正则化参数
    'reg_alpha': 0,
    'reg_lambda': 1,
    
    # 学习任务
    'objective': 'binary:logistic',  # 根据任务调整
    'eval_metric': 'logloss',        # 根据任务调整
    'random_state': 42
}
```
#### 4. 模型训练（关键步骤）
```python
# 使用Scikit-learn API（推荐）
model = xgb.XGBClassifier(**params)  # 或 XGBRegressor

# 训练并启用早停
model.fit(
    X_train, y_train,
    eval_set=[(X_test, y_test)],
    early_stopping_rounds=50,
    verbose=100
)
```

#### 5. 模型预测与评估
```python
# 预测
y_pred = model.predict(X_test)
y_pred_proba = model.predict_proba(X_test)

# 评估
accuracy = accuracy_score(y_test, y_pred)
print(f"准确率: {accuracy:.4f}")

# 特征重要性
importance = model.feature_importances_
```
#### 6. 超参数调优（进阶）
```python
from sklearn.model_selection import GridSearchCV

param_grid = {
    'max_depth': [3, 6, 9],
    'learning_rate': [0.01, 0.1, 0.2],
    'n_estimators': [100, 200, 300]
}

grid_search = GridSearchCV(
    xgb.XGBClassifier(),
    param_grid,
    cv=5,
    scoring='accuracy'
)
grid_search.fit(X_train, y_train)
best_model = grid_search.best_estimator_
```