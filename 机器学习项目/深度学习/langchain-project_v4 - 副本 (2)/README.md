# AI 智能助手

基于 **LangChain + LangGraph** 构建的多工具智能代理系统，支持流式对话、工具调用、模型推理。前端采用玻璃态科技风设计，后端 FastAPI + SSE 流式响应。

---

## 🏗️ 架构

```
┌─ 前端 (HTML/CSS/JS) ──────────────────────────────────┐
│  聊天界面 · 模型可视化 · 个性设置                          │
│  Markdown 渲染 (marked.js) · 数学公式 (KaTeX)           │
└────────────────────┬────────────────────────────────────┘
                     │ SSE Streaming
┌────────────────────▼────────────────────────────────────┐
│  FastAPI 后端                                           │
│  /api/v1/chat (SSE) · /weather · /health · /models/*    │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│  LangGraph Agent (weather_agent_graph.py)               │
│  StateGraph → ToolNode → LLM (OpenAI 兼容)              │
│                                                         │
│  6 个工具:                                               │
│  🌤天气  🔍搜索  🧮数学  ⏰时间  ✍️数字识别  📈销售预测  │
└─────────────────────────────────────────────────────────┘
```

---

## 🚀 快速开始

### 环境要求
- Python >= 3.9
- Conda（推荐）或 venv

### 1. 安装

```bash
# 创建环境
conda create -n langchain-env python=3.10 -y
conda activate langchain-env

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置

复制 `.env.example` 为 `.env`，填入 API 密钥（详见下方 [LLM 提供商配置](#-llm-提供商配置)）：

```env
# 必填：LLM API
ZHIPUAI_API_KEY=your_api_key_here
ZHIPUAI_BASE_URL=https://open.bigmodel.cn/api/paas/v4
ZHIPUAI_MODEL=glm-4.5-air

# 可选：天气查询
QWEATHER_API_KEY=your_qweather_key
QWEATHER_API_HOST=your_qweather_host

# 可选：网络搜索
BOCHAI_API_KEY=your_bochai_key
```

### 3. 启动

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

访问 http://localhost:8000 进入聊天界面。

---

## 🤖 LLM 提供商配置

项目使用 `ChatOpenAI`（OpenAI 兼容接口），**理论上支持任何 OpenAI 兼容的 API 服务**。只需修改 `.env` 中三个字段即可切换模型。

### 智谱AI GLM（默认）

```env
ZHIPUAI_API_KEY=your_zhipuai_api_key
ZHIPUAI_BASE_URL=https://open.bigmodel.cn/api/paas/v4
ZHIPUAI_MODEL=glm-4.5-air
```

获取 Key：https://open.bigmodel.cn → 注册 → API Keys

### DeepSeek

```env
ZHIPUAI_API_KEY=sk-your_deepseek_api_key
ZHIPUAI_BASE_URL=https://api.deepseek.com/v1
ZHIPUAI_MODEL=deepseek-chat
```

获取 Key：https://platform.deepseek.com → 注册 → API Keys

> DeepSeek 提供 500 万 tokens 免费额度，`deepseek-chat` 模型性价比极高。

### OpenAI

```env
ZHIPUAI_API_KEY=sk-your_openai_api_key
ZHIPUAI_BASE_URL=https://api.openai.com/v1
ZHIPUAI_MODEL=gpt-4o
```

获取 Key：https://platform.openai.com → API Keys

### 其他兼容服务

| 服务 | BASE_URL | 模型示例 |
|------|----------|----------|
| 硅基流动 (SiliconFlow) | `https://api.siliconflow.cn/v1` | `Qwen/Qwen2.5-7B-Instruct` |
| 阿里百炼 (DashScope) | `https://dashscope.aliyuncs.com/compatible-mode/v1` | `qwen-plus` |
| Moonshot (月之暗面) | `https://api.moonshot.cn/v1` | `moonshot-v1-8k` |
| 零一万物 | `https://api.lingyiwanwu.com/v1` | `yi-large` |
| 任意 Ollama 本地部署 | `http://localhost:11434/v1` | `llama3` |

> **原理**：`config.py` 的 `ZHIPUAI_*` 字段名只是历史命名，实际通过 `langchain_openai.ChatOpenAI` 调用，完全兼容 OpenAI API 协议。切换模型只需改 `.env`，**无需改任何代码**。

---

## 📡 API 端点

| 方法 | 路径 | 说明 |
|------|------|------|
| `POST` | `/api/v1/chat` | 流式对话（SSE） |
| `POST` | `/api/v1/weather` | 天气查询 |
| `GET` | `/api/v1/health` | 健康检查 |
| `GET` | `/api/v1/tools/status` | 工具状态 |
| `POST` | `/api/v1/digit-recognition/predict` | 手写数字识别 |
| `GET` | `/api/v1/digit-recognition/info` | 识别模型信息 |
| `POST` | `/api/v1/sales-prediction/predict` | 销售预测 |
| `GET` | `/api/v1/sales-prediction/info` | 预测模型信息 |

完整交互式文档：启动后访问 `/docs`（Swagger UI）或 `/redoc`

---

## 📁 项目结构

```
langchain-project_v4/
├── app/
│   ├── agents/weather_agent_graph.py   # LangGraph Agent（核心）
│   ├── api/endpoints.py                # API 路由（SSE 流式）
│   ├── api/model_endpoints.py          # 模型推理 API
│   ├── core/config.py                  # 配置管理（Pydantic Settings）
│   ├── core/security.py                # JWT + API Key 认证
│   ├── models/                         # 深度学习模型服务
│   │   ├── digit_recognition_model.py  # LeNet-5bt 手写数字识别
│   │   └── sales_prediction_model.py   # XGBoost 销售预测
│   ├── services/                       # 业务服务层
│   ├── tools/                          # LangChain 工具（6个）
│   ├── static/                         # 前端静态资源
│   │   ├── css/tokens.css              # 设计令牌系统
│   │   ├── css/chat/                   # 聊天页组件样式
│   │   ├── html/                       # 页面模板
│   │   └── js/                         # 前端逻辑
│   └── test/                           # 测试文件
├── models/pretrained/                  # 预训练模型文件
├── requirements.txt
├── .env                                # 环境变量（不入库）
└── README.md
```

---

## 🛠️ 技术栈

| 层 | 技术 |
|----|------|
| Agent 框架 | LangChain 0.3 + LangGraph 0.2 |
| LLM | OpenAI 兼容协议（智谱/DeepSeek/OpenAI/...） |
| 后端 | FastAPI + Uvicorn (ASGI) |
| 流式 | Server-Sent Events (SSE) |
| 深度学习 | PyTorch (LeNet-5bt) + XGBoost |
| 前端 | Vanilla JS + CSS Glassmorphism |
| 公式渲染 | KaTeX + marked.js |
| 配置 | Pydantic Settings + .env |

---

## 🧪 测试

```bash
# 单元测试
python app/test/test_math_tool.py
python app/test/test_time_tool.py
python app/test/test_sales_tool.py

# 集成测试（需先启动服务）
python app/test/test_all_phases.py
```

---

## 📄 License

MIT
