# LangChain 智能天气助手 v2

基于 LangChain 和 LangGraph 构建的智能代理系统，通过大语言模型（LLM）实现多步任务处理与自动化决策。项目结合现代 Web 框架 FastAPI 与 AI 工具链，支持天气查询、网络搜索等工具调用。

## 🎯 项目概述

本项目是一个基于 LangChain 和 LangGraph 构建的智能代理系统，旨在通过大语言模型（LLM）实现多步任务处理与自动化决策。系统结合了现代 Web 框架 FastAPI 与 AI 工具链，支持天气查询、网络搜索等工具调用，并具备可扩展的代理图结构。

### 目标用户
- AI 应用开发者
- LangChain/LangGraph 技术栈学习者
- 需要构建基于 LLM 的自动化任务系统的工程师

### 核心功能
- **智能代理调度**：通过 `weather_agent_graph.py` 实现基于状态机的代理流程控制
- **工具集成**：
  - 天气服务：调用第三方 API 获取实时天气数据
  - 网络搜索：使用 `search_tool.py` 进行网页内容抓取与解析
  - 数学计算：提供全面的数学计算能力，包括基础运算、科学计算、方程求解、统计分析、矩阵运算和微积分
  - 手写数字识别：基于深度学习模型的手写数字识别功能
  - 电商销售预测：基于 XGBoost 模型的销售预测功能
- **Web 接口服务**：基于 FastAPI 提供 RESTful API 支持异步请求
- **前端交互界面**：包含 HTML/CSS/JS 静态资源，支持聊天式交互和设置管理
- **智能日志系统**：可配置的日志记录系统，支持动态调整日志详细程度

## 🏗️ 技术架构

```
[Frontend HTML/JS] 
       ↓
[FastAPI Routes → Dependencies → Security]
       ↓
[Agents (LangGraph StateMachine) → Tools → Services]
       ↓
[LLM (OpenAI/ZhipuAI) + External APIs]
```

### 技术选型

#### 后端技术栈
- **框架**: FastAPI (v0.104.1+)
- **AI 框架**: LangChain (>=0.3.0), LangGraph (>=0.2.0)
- **LLM SDKs**: OpenAI (>=1.3.0), ZhipuAI SDK (>=2.0.0)
- **深度学习框架**: PyTorch (>=1.13.0)
- **服务器**: Uvicorn（ASGI）
- **HTTP 客户端**: `httpx`, `requests`
- **配置管理**: `pydantic-settings`, `.env` 文件
- **日志系统**: Python 内建 logging 模块，支持旋转日志文件

#### 前端技术栈
- HTML5 / CSS3 / JavaScript (ES6+)
- 静态资源管理：原生 JS

#### 第三方服务
- **天气服务**: 和风天气 API
- **搜索服务**: 博查AI搜索 API

## 智能代理（Agent）设计

### 架构概述

本项目使用 LangGraph 实现智能代理，通过状态图（StateGraph）管理代理的执行流程。代理的核心是大语言模型（LLM），它可以调用各种工具来完成复杂的任务。

### Agent 调用模型机制

#### 1. 模型初始化与配置

代理使用智谱AI的GLM模型作为核心推理引擎，通过OpenAI兼容的方式进行调用：

```python
llm = ChatOpenAI(
    openai_api_key=settings.ZHIPUAI_API_KEY,
    base_url=settings.ZHIPUAI_BASE_URL,
    model_name=settings.ZHIPUAI_MODEL,
    temperature=0.1,
    max_tokens=4096,
)
```

这里使用了 `ChatOpenAI` 类来调用智谱AI的模型，这是通过OpenAI兼容API实现的。通过设置 `base_url` 为智谱AI的API地址，我们可以将智谱AI的模型作为OpenAI模型来使用。

#### 2. OpenAI兼容调用方式

项目通过LangChain的OpenAI兼容接口支持多种大语言模型：

1. **智谱AI模型调用**：
   - 使用 `ChatOpenAI` 类
   - 设置 `base_url` 为智谱AI API地址
   - 设置对应的API密钥和模型名称

2. **OpenAI模型调用**：
   - 使用相同的 `ChatOpenAI` 类
   - 使用OpenAI的默认base_url
   - 设置OpenAI的API密钥和模型名称

这种设计使得项目可以轻松切换不同的大语言模型提供商，只需要修改配置即可。

#### 3. 工具绑定

代理将所有可用工具绑定到LLM上，使模型能够识别何时需要调用工具：

```python
llm_with_tools = llm.bind_tools(tools)
```

#### 4. 工具调用流程

1. **用户输入**: 用户通过聊天接口发送问题
2. **模型推理**: Agent调用LLM分析用户意图
3. **工具识别**: 如果需要调用工具，LLM会生成包含工具调用信息的响应
4. **工具执行**: Agent执行相应的工具
5. **结果整合**: 工具执行结果返回给Agent，由LLM生成最终回答
6. **响应返回**: 最终回答返回给用户

#### 5. 支持的工具

- `weather_tool`: 天气查询工具
- `search_tool`: 网络搜索工具
- `math_tool`: 数学计算工具
- `time_tool`: 时间查询工具
- `digit_recognition_tool`: 手写数字识别工具
- `sales_prediction`: 电商销售预测工具

### 调用方法

#### 直接工具调用

每个工具都可以直接调用：

```python
# 销售预测工具调用示例
from app.tools.sales_prediction_tool import sales_prediction_tool

features = {
    "product_id": "P001",
    "store_id": "S001", 
    "avg_monthly_sales": 5000.0,
    "last_week_sales": 1200.0,
    "promotion_flag": 1,
    "month": 12
}

result = sales_prediction_tool._run(features=features)
```

#### Agent 自动调用

当用户通过聊天接口询问相关问题时，Agent会自动识别并调用相应工具：

```
用户: "预测产品P001下个月的销售额"
Agent: 自动调用销售预测工具并返回结果
```

### 模型服务架构

#### 电商销售预测模型

电商销售预测基于XGBoost模型实现，采用本地调用模式，与手写数字识别工具保持一致的架构：

1. **模型训练与调用分离**：模型服务模块仅包含模型加载和预测功能，不包含任何数据清洗、特征工程或模型训练逻辑
2. **本地调用模式**：推理服务通过加载预训练模型文件进行预测，降低部署复杂度
3. **特征工程一致性**：确保输入数据经过与训练阶段完全一致的特征工程处理流程

#### 手写数字识别模型

手写数字识别基于LeNet-5bt深度学习模型实现：

1. **PyTorch框架**：使用PyTorch构建和训练模型
2. **本地调用**：模型文件本地存储，直接加载使用
3. **图像预处理**：自动处理输入图像，适配模型要求的输入格式

## 🚀 快速开始

### 环境要求
- Python >= 3.9
- pip 包管理器

### 安装步骤

1. 克隆项目
```bash
git clone <项目地址>
cd langchain-project_v2
```

2. 创建虚拟环境
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

3. 安装依赖
```bash
pip install -r requirements.txt
```

4. 配置环境变量
创建 `.env` 文件并添加以下配置：
```env
# 和风天气配置
QWEATHER_API_KEY=your_qweather_api_key
QWEATHER_API_HOST=your_qweather_api_host

# 智谱AI配置
ZHIPUAI_API_KEY=your_zhipuai_api_key
ZHIPUAI_BASE_URL=https://open.bigmodel.cn/api/paas/v4
ZHIPUAI_MODEL=glm-4

# 博查AI搜索配置
BOCHAI_API_KEY=your_bochai_api_key
BOCHAI_API_URL=https://api.bochaai.com/v1/web-search

# 日志配置
# 日志配置
LOG_LEVEL=INFO
ENABLE_DETAILED_LOGGING=False
```

如果需要使用高级数学功能（如解方程、矩阵运算、微积分等），请额外安装 sympy：
```bash
pip install sympy
```

如果需要使用深度学习模型功能，请安装 PyTorch 和相关依赖：
```bash
pip install torch torchvision Pillow
```

### 启动项目

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

访问 http://localhost:8000 查看应用

## 🧪 测试

项目包含多个层级的测试，确保功能的正确性和稳定性：

### 单元测试
运行特定功能的单元测试：

```bash
# 运行数学功能专项测试
python app/test/test_math_tool.py

# 运行高级数学功能测试
python app/test/test_advanced_math.py

# 运行手写数字识别功能测试
python app/test/test_digit_recognition.py

# 运行销售预测功能测试
python app/test/test_sales_tool.py

# 运行深度学习模型专项测试
python app/test/test_deep_learning_models.py
```

### 集成测试
运行全阶段集成测试：

```
# 运行全阶段测试（包括新添加的手写数字识别功能）
python app/test/test_all_phases.py
```

### 完整测试流程

#### 方法1：单元测试（无需启动服务）

```bash
# 运行全阶段测试
python app/test/test_all_phases.py
```

**注意**：
- 此方法测试核心功能和服务层
- API端点测试会失败（因为服务未启动），这是正常的
- 重点关注前四个阶段的测试结果

#### 方法2：集成测试（需要启动服务）

```bash
# 终端1：启动FastAPI服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 等待服务启动完成（看到 "Application startup complete"）

# 终端2：运行测试
python app/test/test_all_phases.py
```

**预期结果**：
- ✅ 所有27个测试都应该通过
- 通过率应达到 100%

### 常见问题

#### Q1: 智谱AI API返回429错误（速率限制）

**现象**：
```
HTTP 429 - {'code': '1113', 'message': '余额不足或无可用资源包,请充值。'}
```

**原因**：
- 免费模型有请求频率限制（通常每分钟几次）
- 短时间内多次调用会触发限流

**解决方案**：

1. **系统已自动处理**：
   - 实现了智能重试机制（最多3次，指数退避）
   - 添加了响应缓存（5分钟内相同问题直接返回缓存）
   - 提供降级响应（LLM完全不可用时给出友好提示）

2. **手动优化**：
   ```env
   # .env 文件中调整配置
   ZHIPUAI_MODEL=glm-4-5-flash  # 使用免费模型
   ZHIPUAI_MAX_RETRIES=5        # 增加重试次数
   ZHIPUAI_TIMEOUT=30           # 增加超时时间
   ```

3. **测试时避免频繁调用**：
   - 两次测试之间等待至少10秒
   - 或使用不同的问题进行测试

4. **长期方案**：
   - 申请智谱AI开发者配额提升
   - 或考虑使用付费套餐获得更高配额

#### Q2: API端点测试显示"连接被拒绝"

**原因**：FastAPI服务未启动

**解决**：先运行 `uvicorn app.main:app --reload`，再执行测试

#### Q3: 天气工具返回错误

**检查**：
- 确认 `QWEATHER_API_KEY` 已正确配置
- 确认城市名称拼写正确
- 查看日志了解详细错误信息

### 测试内容
测试套件包括以下内容：
1. API连接性测试
2. 核心服务测试（天气、数学、搜索、时间服务）
3. 核心工具测试（天气、数学、搜索、时间、手写数字识别、销售预测工具）
4. 智能体功能测试
5. API端点测试
6. 高级功能测试（矩阵运算、微积分等）
7. 新数据预测能力测试

## 📁 项目结构

```
app/
├── agents/           # 智能代理逻辑 (LangGraph 实现)
├── api/              # API 路由和端点
├── core/             # 核心配置和安全模块
├── models/           # 深度学习模型服务
├── services/         # 核心服务 (天气、搜索、LLM)
├── static/           # 静态资源 (HTML, CSS, JS)
├── test/             # 测试文件
└── tools/            # LangChain 工具 (天气查询、网络搜索)

```

## 📡 API 接口

### API 版本控制

项目支持 API 版本控制，当前版本为 v1。所有 API 端点都可通过 `/api/v1` 前缀访问。

### API 端点列表

- `POST /api/v1/chat` - 智能代理对话接口
- `POST /api/v1/weather` - 直接天气查询接口
- `GET /api/v1/health` - 健康检查接口
- `POST /api/v1/digit-recognition/predict` - 手写数字识别接口
- `GET /api/v1/digit-recognition/info` - 手写数字识别模型信息接口
- `POST /api/v1/sales-prediction/predict` - 电商销售预测接口
- `GET /api/v1/sales-prediction/info` - 电商销售预测模型信息接口
- `GET /api/versions` - API 版本信息接口
- `GET /docs` - Swagger UI API 文档
- `GET /redoc` - ReDoc API 文档

### API 文档

详细的 API 使用指南请参考 [API 使用指南](docs/api_guide.md)。

## 📝 设计模式

- **依赖注入**：通过 `dependencies.py` 实现共享组件（如 LLM 客户端）注入
- **策略模式**：不同 LLM 提供商（OpenAI vs ZhipuAI）可通过配置切换
- **观察者模式（隐式）**：LangGraph 中节点回调触发后续动作
- **MVC 变体**：
  - Models: Pydantic schemas 与响应定义
  - Services: 业务逻辑封装
  - Controllers: API Endpoints

## 📚 依赖库

主要依赖库包括：
- fastapi>=0.104.1
- langchain>=0.3.0
- langgraph>=0.2.0
- openai>=1.3.0
- zhipuai>=2.0.0
- torch>=1.13.0
- torchvision>=0.14.0
- httpx>=0.25.0
- beautifulsoup4>=4.12.0
- pydantic>=2.5.0
- python-jose[cryptography]>=3.3.0
- passlib[bcrypt]>=1.7.4

完整依赖列表请查看 [requirements.txt](requirements.txt)

## 🛡️ 安全性

- API 密钥通过 `.env` 文件管理
- 支持 JWT 认证（配置在 `core/security.py` 中）
- 输入内容需防注入攻击（特别是 prompt 注入）

## 📈 性能优化

- 异步处理 I/O 密集型操作（HTTP 请求）
- 缓存机制：对天气和搜索结果进行缓存
- Agent 执行链路优化，超时与重试策略完善
- 模型加载优化：使用单例模式避免重复加载模型
- 智能日志系统：可根据需要调整日志详细程度，避免日志文件过大

## 📝 日志系统

本项目实现了智能日志系统，具有以下特点：

1. **可配置的日志级别**：支持 ERROR、WARNING、INFO、DEBUG 等级别
2. **动态详细程度控制**：通过 `ENABLE_DETAILED_LOGGING` 配置项控制是否记录详细日志
3. **日志文件轮转**：自动管理日志文件大小，避免单个文件过大
4. **结构化日志记录**：统一的日志格式，便于分析和排查问题

### 日志配置

在 `.env` 文件中可以配置以下日志相关参数：

```env
# 日志级别 (DEBUG, INFO, WARNING, ERROR)
LOG_LEVEL=INFO

# 是否启用详细日志记录
ENABLE_DETAILED_LOGGING=False
```

### 使用建议

- **生产环境**：设置 `LOG_LEVEL=INFO`，`ENABLE_DETAILED_LOGGING=False`，只记录关键信息
- **开发调试**：设置 `LOG_LEVEL=DEBUG`，`ENABLE_DETAILED_LOGGING=True`，记录详细调试信息
- **问题排查**：临时设置 `LOG_LEVEL=DEBUG`，`ENABLE_DETAILED_LOGGING=True`，获取详细运行信息

日志文件存储在项目根目录的 `logs` 文件夹中，文件名为 `app.log`，当日志文件超过 10MB 时会自动轮转，最多保留 5 个历史文件。

## 🚧 已知问题和风险

- 未提供单元测试覆盖率信息
- 缺少错误监控与日志记录模块（如 Sentry、Loguru）
- 前端为静态页面，缺乏现代前端框架支持（如 React/Vue）
- 当前无数据库支持，状态持久化能力受限
- LangGraph 版本较新（>=0.2.0），可能存在兼容性变化风险

## 📎 作为微服务集成

本项目已具备作为微服务API提供给其他项目调用的能力：

1. **标准化API接口**：提供RESTful API接口，支持JSON格式数据交换
2. **版本控制**：支持API版本管理，便于后续功能升级
3. **完整文档**：提供Swagger UI和ReDoc两种API文档界面
4. **异步处理**：基于异步框架，支持高并发请求处理
5. **容器化部署**：支持Docker容器化部署，便于微服务架构集成

详细集成指南请参考 [API 使用指南](docs/api_guide.md).

# 智能天气助手

基于LangChain、FastAPI和深度学习模型构建的智能天气查询系统。该系统集成了天气查询、网络搜索和手写数字识别等多种功能。

## 功能特性

- 🤖 智能对话：基于LangChain和智谱AI的智能对话系统
- ☁️ 天气查询：集成和风天气API，提供实时天气和预报信息
- 🔍 网络搜索：**可选功能** - 集成博查AI搜索API（如未配置，系统仍可正常使用其他功能）
- 🧮 数学计算：支持基础运算、方程求解、统计分析等
- ⏰ 时间查询：提供当前时间和日期信息
- 🧠 深度学习：集成手写数字识别模型（LeNet-5bt）
- 🌐 前端界面：现代化的Web界面，支持深色模式和个性化设置

## 项目结构

```
├── app/                    # 应用核心代码
│   ├── agents/            # 智能体实现
│   ├── api/               # API端点
│   ├── core/              # 核心配置和工具
│   ├── models/            # 模型相关代码
│   ├── services/          # 业务服务
│   ├── static/            # 静态资源
│   ├── test/              # 测试代码
│   └── tools/             # 工具实现
├── models/                # 预训练模型和配置
│   ├── configs/           # 模型配置
│   └── pretrained/        # 预训练模型文件
├── docs/                  # 文档
├── requirements.txt       # 依赖包列表
└── environment.yml        # Conda环境配置
```

## 安装和运行

### 环境要求

- Python 3.8+
- PyTorch
- 其他依赖见 requirements.txt

### 安装步骤

1. 克隆项目：
   ```bash
   git clone <项目地址>
   cd langchain-project_v3
   ```

2. 安装依赖：
   ```bash
   pip install -r requirements.txt
   ```

3. 配置环境变量：
   复制 [.env.example](file://d:/GitHub-xiangmu/data-analysis-projects/%E6%9C%BA%E5%99%A8%E5%AD%A6%E4%B9%A0%E9%A1%B9%E7%9B%AE/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/langchain-project_v3/.env.example) 文件为 [.env](file://d:/GitHub-xiangmu/data-analysis-projects/%E6%9C%BA%E5%99%A8%E5%AD%A6%E4%B9%A0%E9%A1%B9%E7%9B%AE/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/langchain-project_v3/.env) 并填写相应API密钥
   
   **必需配置：**
   - `QWEATHER_API_KEY`: 和风天气API密钥
   - `ZHIPUAI_API_KEY`: 智谱AI API密钥
   
   **可选配置：**
   - `BOCHAI_API_KEY`: 博查AI搜索API密钥（如不配置，搜索功能将不可用，但不影响其他功能）

4. 运行应用：
   ```bash
   uvicorn app.main:app --reload
   ```

## 核心功能说明

### 智能体架构设计

本系统采用**以LLM为核心、工具为增强**的优雅降级架构：

```
┌─────────────────────────────────────┐
│     智谱AI LLM（核心，始终可用）      │
└──────────────┬──────────────────────┘
               │
    ┌──────────┼──────────┬──────────┬──────────┐
    │          │          │          │          │
  数学计算   时间查询  天气查询   网络搜索  手写识别
  (必需)     (必需)   (可选)    (可选)   (可选)
```

**设计原则：**

1. **LLM对话是核心**：智谱AI的GLM模型提供基础对话能力，始终可用
2. **外部工具是增强**：天气、搜索等工具通过API调用扩展LLM能力
3. **动态检测可用性**：启动时自动检查各工具的依赖配置
4. **优雅降级策略**：工具不可用时，LLM使用自身知识回答

**工作流程：**

```
用户提问
  ↓
LLM分析意图
  ↓
需要工具？
  ├─ 是 → 工具可用？
  │        ├─ 是 → 调用工具 → 返回结果
  │        └─ 否 → LLM用自身知识回答
  └─ 否 → LLM直接回答
```

### 工具分类与状态

#### ✅ 必需工具（无需外部API）

1. **数学计算工具** (`math_tool`)
   - 支持基础运算、方程求解、统计分析
   - 状态：始终可用
   - 依赖：sympy库

2. **时间查询工具** (`time_tool`)
   - 获取当前时间和日期
   - 状态：始终可用
   - 依赖：无

#### ⚠️ 可选工具（需要API配置）

3. **天气查询工具** (`weather_tool`)
   - 查询实时天气和天气预报
   - 状态：取决于 `QWEATHER_API_KEY` 配置
   - 不可用时：LLM会用自身知识回答一般天气问题

4. **网络搜索工具** (`web_search`)
   - 搜索最新网络信息
   - 状态：取决于 `BOCHAI_API_KEY` 配置
   - 不可用时：LLM会用训练数据中的知识回答

5. **手写数字识别工具** (`digit_recognition_tool`)
   - 基于LeNet-5bt深度学习模型
   - 状态：取决于模型文件是否存在
   - 不可用时：提示用户上传模型文件

### 配置要求

**必需配置（系统启动必须）：**
```env
# 智谱AI配置 - LLM核心
ZHIPUAI_API_KEY=your_zhipuai_api_key_here
```

**可选配置（增强功能）：**
```env
# 和风天气配置 - 天气查询工具
QWEATHER_API_KEY=your_qweather_api_key_here

# 博查AI搜索配置 - 网络搜索工具
BOCHAI_API_KEY=your_bochai_api_key_here
```

### 运行示例

**场景1：仅配置LLM（最小化运行）**
```bash
# .env 中只配置 ZHIPUAI_API_KEY
uvicorn app.main:app --reload
```
- ✅ LLM对话正常
- ✅ 数学计算、时间查询可用
- ⚠️ 天气、搜索、手写识别不可用
- 💡 LLM会用自身知识回答所有问题

**场景2：配置全部工具（完整功能）**
```bash
# .env 中配置所有API密钥
uvicorn app.main:app --reload
```
- ✅ 所有功能可用
- ✅ LLM会智能选择调用工具或使用自身知识

**场景3：部分工具可用**
```bash
# .env 中配置 ZHIPUAI_API_KEY 和 QWEATHER_API_KEY
uvicorn app.main:app --reload
```
- ✅ LLM对话、数学、时间、天气可用
- ⚠️ 搜索、手写识别不可用
- 💡 系统自动调整，不影响正常使用

### 查询工具状态

您可以通过API查询当前可用的工具：

```bash
curl http://localhost:8000/api/v1/tools/status
```

返回示例：
```json
{
  "llm_core": {
    "provider": "智谱AI (ZhipuAI)",
    "model": "glm-4",
    "status": "available"
  },
  "available_tools": [
    {"name": "math_calculation", "available": true},
    {"name": "get_time", "available": true},
    {"name": "get_weather", "available": true}
  ],
  "unavailable_tools": [
    {
      "name": "web_search",
      "available": false,
      "reason": "BOCHAI_API_KEY未配置"
    }
  ],
  "note": "工具不可用时，LLM将使用自身知识回答问题"
}
```

## 未来拓展方向

### 1. 缓存机制的优化

当前版本未启用缓存功能，但代码中已预留了缓存接口。未来可以通过集成Redis来实现多层缓存机制，提升系统性能和用户体验。

#### 实施方案：

1. **安装Redis服务器**：
   - Windows: `choco install redis` 或从官网下载
   - Linux: `sudo apt install redis-server`
   - macOS: `brew install redis`

2. **配置Redis连接**：
   在[.env](file://d:/GitHub-xiangmu/data-analysis-projects/%E6%9C%BA%E5%99%A8%E5%AD%A6%E4%B9%A0%E9%A1%B9%E7%9B%AE/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/langchain-project_v3/.env)文件中添加Redis配置：
   ```
   REDIS_ENABLED=true
   REDIS_HOST=localhost
   REDIS_PORT=6379
   REDIS_DB=0
   REDIS_PASSWORD=
   ```

3. **安装Redis依赖**：
   ```bash
   pip install redis
   ```

4. **启用缓存功能**：
   在[app/core/cache.py](file://d:/GitHub-xiangmu/data-analysis-projects/%E6%9C%BA%E5%99%A8%E5%AD%A6%E4%B9%A0%E9%A1%B9%E7%9B%AE/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/langchain-project_v3/app/core/cache.py)中替换占位符实现为实际的Redis客户端实现。

#### 缓存应用场景：

1. **天气查询缓存**：
   - 缓存天气API查询结果，减少重复请求
   - 设置合理的过期时间（如30分钟）

2. **手写数字识别缓存**：
   - 基于图像内容哈希缓存识别结果
   - 相同图像无需重复推理

3. **对话历史缓存**：
   - 服务器端缓存用户对话历史
   - 支持跨设备同步

4. **搜索结果缓存**：
   - 缓存常见问题的搜索结果
   - 提高响应速度

#### 多级缓存策略：

```
[浏览器缓存] → [应用级缓存(Redis)] → [源服务]
```

#### 智能缓存策略：

- **LRU(最近最少使用)**：适用于大多数场景
- **TTL(生存时间)**：适用于时效性数据
- **缓存预热**：预加载热点数据
- **缓存失效通知**：及时更新过期数据

### 2. 模型优化

- 集成更多深度学习模型
- 实现模型版本管理
- 添加模型性能监控

### 3. 用户系统

- 用户账户管理
- 个性化设置保存
- 对话历史云端同步

### 4. 部署优化

- Docker容器化部署
- Kubernetes集群部署
- 负载均衡和高可用

## 项目特点

- 🏗️ 模块化设计，易于扩展和维护
- 🔧 完整的测试体系，确保代码质量
- 📚 详细的文档和注释
- 🎨 现代化的前端界面
- 🛡️ 完善的错误处理机制
- ⚡ **优雅降级**：部分功能不可用时，系统仍能正常运行

## 技术栈

- 后端：FastAPI、LangChain、PyTorch
- 前端：HTML5、CSS3、JavaScript ES6+
- 部署：Uvicorn
- 数据库：（可选）Redis用于缓存
- 工具：Git、Conda、Pip

## 常见问题

### Q: 为什么没有配置搜索API密钥，系统仍然可以运行？

A: 系统采用了**动态工具加载机制**和**优雅降级策略**。当检测到 `BOCHAI_API_KEY` 未配置时：
- 搜索工具会被标记为不可用
- 智能体会自动从工具列表中排除搜索工具
- 用户尝试使用搜索功能时，会收到友好提示
- 其他功能（天气、数学、时间、手写识别）不受影响

这种设计确保了系统的健壮性和可用性。

### Q: 如何启用搜索功能？

A: 在 [.env](file://d:/GitHub-xiangmu/data-analysis-projects/%E6%9C%BA%E5%99%A8%E5%AD%A6%E4%B9%A0%E9%A1%B9%E7%9B%AE/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/langchain-project_v3/.env) 文件中添加：
```
BOCHAI_API_KEY=your_bochai_api_key_here
```
然后重启应用即可。

## 贡献指南

欢迎提交Issue和Pull Request来改进这个项目。

## 许可证

[MIT License](file:///d%3A/GitHub-xiangmu/data-analysis-projects/%E6%9C%BA%E5%99%A8%E5%AD%A6%E4%B9%A0%E9%A1%B9%E7%9B%AE/%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0/langchain-project_v3/LICENSE)
