# 技术回答助手（RAG 系统）

面向技术文档的检索增强生成（RAG）问答系统。支持多领域扩展、混合检索、流式输出、本地零依赖运行。

---

## 目录

- [快速开始（30 秒体验）](#快速开始30-秒体验)
- [系统架构](#系统架构)
- [使用方式](#使用方式)
- [核心特性](#核心特性)
- [配置说明](#配置说明)
- [扩展指南](#扩展指南)
- [开发指南](#开发指南)
- [资源占用与清理](#资源占用与清理)
- [常见问题](#常见问题)

---

## 快速开始（30 秒体验）

```bash
# 1. 环境准备（首次）
conda activate rag-assistant
cp .env.example .env         # 复制配置模板
# 编辑 .env，填入 DEEPSEEK_API_KEY=sk-xxxxx

# 2. 创建领域 + 放入文档
python main.py new my-domain --name "我的领域"
# 将 .md / .html 文件放入 domains/my-domain/documents/

# 3. 构建索引（首次需下载模型，约 2-3 分钟）
python main.py build my-domain

# 4. 启动服务
python main.py serve

# 5. 打开浏览器 → http://localhost:8100 → 开始提问
```

> **无需 Docker、无需 Redis**。系统会自动使用本地文件存储，缓存不可用时静默跳过。

---

## 系统架构

```
浏览器 (http://localhost:8100)
  │
  ▼
FastAPI ──→ RAGEngine
              │
              ├── 1. 缓存检查 (Redis / 自动跳过)
              ├── 2. 查询改写 (HyDE, 可选)
              ├── 3. 混合检索 (向量 + BM25 → RRF 融合)
              ├── 4. 重排序 (bge-reranker-base)
              ├── 5. 相关性过滤
              └── 6. LLM 生成 (DeepSeek → 流式输出)
```

**数据流**：问题 → 缓存命中则直接返回 → 向量检索 + BM25 关键词检索 → RRF 融合排名 → Cross-Encoder 精排 → 构建 Prompt → LLM 流式生成 → 逐字返回前端

---

## 使用方式

### 方式一：网页聊天（推荐）

启动服务后打开 **http://localhost:8100**

- 顶部下拉框切换领域
- 输入问题，回车发送
- 答案逐字流式显示

### 方式二：API 调用

```bash
# 非流式
curl -X POST http://localhost:8100/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "How to create an agent?", "domain": "langchain"}'

# 流式
curl -X POST http://localhost:8100/chat/stream \
  -H "Content-Type: application/json" \
  -d '{"question": "What is LCEL?", "domain": "langchain"}'
```

### 方式三：命令行工具箱

```bash
python main.py status        # 检查项目状态
python main.py new <领域>     # 创建新领域
python main.py build <领域>   # 构建索引
python main.py serve          # 启动服务
python main.py test           # 运行测试
```

### API 端点

| 端点 | 方法 | 说明 |
|------|------|------|
| `/` | GET | 聊天网页界面 |
| `/health` | GET | 健康检查（含基础设施状态） |
| `/domains` | GET | 列出所有可用领域 |
| `/chat` | POST | 非流式问答 |
| `/chat/stream` | POST | SSE 流式问答 |
| `/docs` | GET | Swagger API 文档 |

---

## 核心特性

| 特性 | 实现 | 说明 |
|------|------|------|
| 🔀 混合检索 | 向量 + BM25 + RRF 融合 | 语义 + 关键词互补，排名融合而非分数融合 |
| 📊 重排序 | bge-reranker-base | Cross-Encoder 精排，提升首条命中率 |
| ⚡ 流式输出 | SSE | 逐 token 返回，首字延迟低 |
| 💾 语义缓存 | Redis（可选） | 相似问题命中直接返回；Redis 不可用时自动跳过 |
| 🔌 领域插件 | 目录级隔离 | 新增领域 = 建目录 + 放文档 + 构建索引 |
| 🛡️ 代码感知 | 代码块保护 + 符号提取 | 切分不破坏代码块，提取函数/类/API 签名 |
| 🏠 本地模式 | 自动降级 | 无 Docker → Qdrant 本地文件；无 Redis → 跳过缓存 |

---

## 配置说明

### 环境变量 （.env）

```bash
# LLM API Key（必填）
DEEPSEEK_API_KEY=sk-xxxxxxxx

# 基础设施地址（未填则使用本地模式）
QDRANT_URL=http://localhost:6333    # 不填 → 本地文件模式
REDIS_URL=redis://localhost:6379/0  # 不填 → 缓存静默跳过

# 服务
PORT=8100                           # 端口号
LOG_LEVEL=INFO                      # DEBUG / INFO / WARNING
EMBEDDING_DEVICE=cpu                # cpu / cuda
```

### 领域配置 （domains/<id>/config.yaml）

每个领域一个 `config.yaml`，主要配置项：

```yaml
embedding:
  model: BAAI/bge-large-en-v1.5   # 英文文档推荐此模型
  device: cpu                      # cpu / cuda

retrieval:
  top_k: 20                        # 初筛返回数
  final_k: 5                       # 最终返回数
  fusion_method: rrf               # rrf（推荐）/ weighted_sum
  hyde_enabled: false              # HyDE 改写，开启后每问多一次 LLM 调用

generation:
  provider: deepseek               # deepseek / openai / vllm
  model: deepseek-chat
  temperature: 0.1                 # 技术问答建议 0.1
```

### LLM 切换

```yaml
# DeepSeek（默认）
generation:
  provider: deepseek
  model: deepseek-chat
  api_key_env: DEEPSEEK_API_KEY

# OpenAI
generation:
  provider: openai
  model: gpt-4o
  api_key_env: OPENAI_API_KEY

# 本地 vLLM
generation:
  provider: vllm
  model: Qwen/Qwen2-7B-Instruct
  api_base: http://localhost:8000/v1
```

### 嵌入模型选择

| 场景 | 推荐模型 | 维度 |
|------|----------|------|
| 英文技术文档 | `BAAI/bge-large-en-v1.5` | 1024 |
| 中文技术文档 | `BAAI/bge-large-zh-v1.5` | 1024 |
| 中英混合 | `intfloat/multilingual-e5-large` | 1024 |

---

## 扩展指南

### 添加新领域

```bash
# 1. 创建
python main.py new docker --name "Docker 技术助手"

# 2. 放入文档
cp ~/docker-docs/*.md domains/docker/documents/

# 3. 构建索引
python main.py build docker

# 4. 无需重启服务，刷新页面即可在下拉框中看到新领域
```

### 自定义系统 Prompt

编辑 `domains/<id>/prompts/system.yaml`：

```yaml
system: |
  You are a Docker expert.

  ## References
  {context}

  ## Rules
  1. Always include Dockerfile examples
  2. Cite sources with 📎

  ## Question
  {question}
```

变量 `{context}` 和 `{question}` 由系统自动填充。

---

## 开发指南

### 项目结构

```
├── main.py                # 统一入口
├── .env.example           # 环境变量模板
├── docker-compose.yml     # 基础设施编排（可选）
├── DESIGN.md              # 架构设计文档
│
├── core/                  # 核心引擎
│   ├── config.py          #   配置模型（Pydantic v2）
│   ├── settings.py        #   全局配置（.env 加载）
│   ├── engine.py          #   RAG 引擎入口
│   ├── retrieval.py       #   混合检索 + RRF + 重排序
│   ├── generation.py      #   LLM 客户端 + 流式
│   ├── ingestion.py       #   文档加载 + 切分 + 索引
│   └── cache.py           #   语义缓存
│
├── api/                   # FastAPI 层
│   ├── main.py            #   应用 + 聊天页面
│   └── schemas.py         #   请求/响应模型
│
├── domains/               # 领域插件（每目录一个领域）
│   ├── _template/         #   新领域模板
│   ├── langchain/
│   └── fastapi/
│
├── scripts/               # 工具脚本
│   ├── build_index.py     #   构建索引
│   ├── new_domain.py      #   创建领域
│   ├── fetch_docs.py      #   获取文档
│   └── dev.py             #   开发者工具箱
│
└── tests/                 # 测试（21 个）
```

### 运行测试

```bash
python main.py test        # 运行全部测试
python -m pytest tests/ -v # 详细输出
```

---

## 资源占用与清理

### 内存占用（运行时）

| 模型 | 大小 | 加载时机 |
|------|------|----------|
| 嵌入模型 (bge-large-en-v1.5) | ~1.3 GB | 首次查询时加载，驻留内存 |
| 重排序模型 (bge-reranker-base) | ~400 MB | 首次查询时加载，驻留内存 |
| jieba 分词词典 | ~50 MB | 使用 BM25 时加载 |
| **合计** | **~1.7 GB** | |

如果内存紧张，可以换用小模型：

```yaml
# 嵌入：bge-small-en-v1.5（384 维，~130MB）
embedding:
  model: BAAI/bge-small-en-v1.5
  dimension: 384

# 关闭重排序（省 ~400MB）
retrieval:
  rerank_enabled: false
```

### 磁盘占用

| 位置 | 内容 | 大小 |
|------|------|------|
| `~/.cache/huggingface/hub/` | 模型文件缓存 | ~1.7 GB |
| `domains/*/.qdrant_local/` | 向量索引 | 取决于文档量 |
| `domains/*/bm25_index.pkl` | BM25 索引 | 取决于文档量 |

### 如何清理

```bash
# 清理模型缓存（释放 ~1.7GB 磁盘）
# Windows:
rmdir /s C:\Users\%USERNAME%\.cache\huggingface

# 清理向量索引（重建：python main.py build <domain>）
rmdir /s domains\*\\.qdrant_local
del domains\*\bm25_index.pkl

# 清理 Python 缓存
find . -type d -name "__pycache__" -exec rm -rf {} +
```

> 删除缓存后，下次启动会重新下载模型（~2-3 分钟）。

---

## 常见问题

### Q: 启动后显示 "Qdrant 不可达"

正常。系统会自动降级为本地文件模式，问答功能不受影响。如需服务器模式：`docker compose up -d qdrant`

### Q: 启动后显示 "Redis 不可达"

正常。系统会自动跳过缓存，问答功能不受影响。如需缓存：`docker compose up -d redis`

### Q: 首次查询很慢（30 秒+）

首次查询需加载模型到内存（~1.7GB）。后续查询秒级响应。如需加速首次加载：配置中设 `device: cuda`（需 GPU）。

### Q: 查询报错 "Collection xxx not found"

该领域的索引未构建。解决方法：

```bash
# 放入文档后构建索引
python main.py build <domain>
```

### Q: 如何切换 LLM？

编辑 `.env` 设置对应的 API Key，然后改 `domains/<id>/config.yaml` 中 `generation.provider`。

### Q: 忘记设置 API Key 就启动了？

```bash
# 编辑 .env，填入 Key
vim .env

# 重启服务
python main.py serve
```

### Q: 如何查看检索到了什么文档？

设置 `LOG_LEVEL=DEBUG` 重启，或使用 `/chat` 非流式接口的 `sources` 字段。

### Q: 端口 8100 被占用怎么办？

编辑 `.env`，改 `PORT=8101`（或其他端口），重启服务。

### Q: 文档是中文但用了英文嵌入模型，有影响吗？

有。英文模型对中文的语义区分度会下降 15-30%。中文文档应使用 `BAAI/bge-large-zh-v1.5`，修改 `config.yaml` 后重建索引。

---

## 技术栈

| 层级 | 技术 |
|------|------|
| 嵌入 | BGE-large-en-v1.5 + Sentence-Transformers |
| 检索 | Qdrant + BM25 + RRF |
| 重排 | BGE-reranker-base (FlagEmbedding) |
| 生成 | DeepSeek / OpenAI / vLLM |
| 缓存 | Redis（可选，自动降级） |
| API | FastAPI + SSE |
| 配置 | Pydantic v2 + YAML |

---

## License

MIT
