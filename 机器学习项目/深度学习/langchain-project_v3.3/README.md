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

# 运行深度学习模型专项测试
python app/test/test_deep_learning_models.py
```

### 集成测试
运行全阶段集成测试：

```bash
# 运行全阶段测试（包括新添加的手写数字识别功能）
python app/test/test_all_phases.py
```

### 测试内容
测试套件包括以下内容：
1. API连接性测试
2. 核心服务测试（天气、数学、搜索、时间服务）
3. 核心工具测试（天气、数学、搜索、时间、手写数字识别工具）
4. 智能体功能测试
5. API端点测试
6. 高级功能测试（矩阵运算、微积分等）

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
- `POST /api/v1/digit-recognition` - 手写数字识别接口
- `GET /api/v1/digit-recognition/info` - 手写数字识别模型信息接口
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

详细集成指南请参考 [API 使用指南](docs/api_guide.md)。