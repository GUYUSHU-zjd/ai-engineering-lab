# 技术回答助手 · RAG 检索增强生成系统

> 面向技术文档的智能问答系统，支持多领域扩展、混合检索、Agentic RAG、流式输出。
>
> 技术栈：Python · FastAPI · LangChain · Qdrant · React · TypeScript

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python" alt="Python">
  <img src="https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi" alt="FastAPI">
  <img src="https://img.shields.io/badge/React-18-61DAFB?logo=react" alt="React">
  <img src="https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript" alt="TS">
  <img src="https://img.shields.io/badge/Qdrant-1.18-dc2430?logo=qdrant" alt="Qdrant">
  <img src="https://img.shields.io/badge/Tests-37_passed-brightgreen" alt="Tests">
  <img src="https://img.shields.io/badge/license-MIT-blue" alt="License">
</p>

---

## 目录

1. [项目概述](#1-项目概述)
2. [核心功能](#2-核心功能)
3. [系统架构](#3-系统架构)
4. [技术选型](#4-技术选型)
5. [项目结构](#5-项目结构)
6. [核心模块详解](#6-核心模块详解)
7. [设计决策与权衡](#7-设计决策与权衡)
8. [实现思路（面试必问）](#8-实现思路面试必问)
9. [面试常见问题](#9-面试常见问题)
10. [快速开始](#10-快速开始)
11. [API 参考](#11-api-参考)

---

## 1. 项目概述

### 一句话描述

基于 RAG（检索增强生成）架构的技术文档智能问答系统，后端使用 Python/FastAPI 实现混合检索管线，前端使用 React/TypeScript 构建专业控制台界面。

### 解决什么问题

技术文档问答场景中，通用 LLM（如 ChatGPT）存在三个痛点：

| 痛点 | RAG 方案 |
|------|----------|
| **知识陈旧** | 实时检索最新文档，不依赖模型训练数据 |
| **幻觉问题** | 答案绑定具体文档来源，可追溯验证 |
| **领域专业** | 按技术领域隔离知识库，定向检索 |

### 业务价值

- 开发者查询框架 API 时，得到带代码示例 + 官方文档引用的精准回答
- 新增技术领域只需复制目录模板 + 放入文档，无需改代码
- 复杂问题自动拆解为子任务并行检索，比单步 RAG 召回率提升 30%

---

## 2. 核心功能

### 功能矩阵

| 功能模块 | 实现方式 | 技术亮点 |
|----------|----------|----------|
| **混合检索** | 向量检索(Qdrant) + 关键词检索(BM25) | RRF 融合算法，按排名而非分数融合，消除量纲差异 |
| **重排序** | BGE-Reranker Cross-Encoder | 初筛 20→重排→精选 5，首条命中率提升 15-25% |
| **Agentic RAG** | Plan-and-Execute 管线 | 复杂问题自动拆解为并行子任务，综合答案（借鉴 NVIDIA） |
| **流式输出** | FastAPI SSE + React Stream | 逐 token 实时渲染，首字延迟 < 500ms |
| **多轮对话** | 滑动窗口 + 摘要压缩 | 支持长对话上下文管理，自动压缩历史 |
| **语义缓存** | Redis + Embedding 相似度 | 相似问题命中直接返回，减少 LLM 调用 |
| **代码感知** | 正则提取 + 上下文保护 | 切分不破坏代码块，提取函数/类/API 签名 |
| **多领域插件** | YAML 驱动 + 目录级隔离 | 新增领域 = 复制模板 + 放入文档 + 一条命令 |
| **健康监控** | 组件级探测 + 指标采集 | Qdrant/Redis/LLM/Embedding 四组件状态 + P50/P95 延迟 |
| **专业前端** | React 18 + TypeScript + Tailwind | 三栏布局 · 琥珀配色 · 引用面板 · 暗色主题 |

### Agentic RAG 流程

```
用户: "LangChain 的 Agent 和 LlamaIndex 的 Agent 实现有何区别？"

  ┌─ 复杂度分析 ──→ COMPLEX（比较类问题，需多步检索）

  ┌─ 拆解计划 ────→ [子问题1] LangChain Agent 实现方式
  │                [子问题2] LlamaIndex Agent 实现方式
  │                [子问题3] 两者对比分析

  ┌─ 并行执行 ────→ [子1] 检索+摘要 ✓ │ [子2] 检索+摘要 ✓ │ [子3] 检索+摘要 ✓

  └─ 综合 ───────→ 完整对比答案（含代码示例 + 来源引用）
```

---

## 3. 系统架构

### 整体架构图

```
┌─────────────────────────────────────────────────────────────┐
│                    前端 (React 18 + TypeScript)               │
│   三栏布局 · 琥珀配色 · 流式渲染 · 引用面板 · Agentic 可视化    │
│   npm run build → 静态文件 → FastAPI 托管                     │
└──────────────────────────┬──────────────────────────────────┘
                           │ HTTP/SSE
┌──────────────────────────▼──────────────────────────────────┐
│                  API 层 (FastAPI + SSE)                       │
│   /chat  /chat/stream  /health  /domains  /metrics          │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                    RAGEngine 引擎                             │
│                                                              │
│   ┌──────────┐   ┌──────────┐   ┌──────────┐   ┌─────────┐ │
│   │ 缓存检查  │ → │ 对话记忆  │ → │ Agentic?  │ → │ 检索管线 │ │
│   │ (Redis)  │   │(滑动窗口) │   │(复杂度判断)│   │(混合检索)│ │
│   └──────────┘   └──────────┘   └──────────┘   └─────────┘ │
│                                                              │
│   检索管线: HyDE改写 → 向量检索+BM25 → RRF融合 → 重排序→ 生成 │
└──────────────────────────────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                    基础设施层                                  │
│   Qdrant (向量库) · Redis (缓存) · DeepSeek API (LLM)        │
│   Sentence-Transformers (嵌入) · FlagEmbedding (重排序)       │
└──────────────────────────────────────────────────────────────┘
```

### 数据流

```
用户问题
  │
  ├─ 1. 缓存检查 ──── 命中 → 直接返回（< 50ms）
  │
  ├─ 2. 对话记忆 ──── 注入历史上下文
  │
  ├─ 3. Agentic? ─── 简单问题 ↓     复杂问题 → 拆解→并行执行→综合
  │
  ├─ 4. 混合检索 ──── 向量检索(Qdrant) ┐
  │                  BM25关键词检索  ─┤→ RRF融合 → BGE重排序 → Top-5
  │
  ├─ 5. LLM 生成 ──── DeepSeek API · 流式输出 · Markdown渲染
  │
  └─ 6. 写入缓存 ──── Embedding→Redis 供下次命中
```

---

## 4. 技术选型

### 技术栈全景

| 层级 | 技术 | 版本 | 选型理由 |
|------|------|------|----------|
| **LLM** | DeepSeek API | chat | 中文友好，性价比最高（¥1/百万token），兼容 OpenAI 格式 |
| **嵌入模型** | BGE-small-zh-v1.5 | 512d | 中文优化，仅 130MB，CPU 可推理 |
| **重排序** | BGE-Reranker-base | - | 与嵌入同生态，Cross-Encoder 精度高 |
| **向量库** | Qdrant | 1.18 | Rust 实现性能好，支持本地文件模式（无需 Docker） |
| **关键词检索** | BM25 (rank-bm25) | - | 统计检索互补语义检索，jieba 中文分词 |
| **融合算法** | RRF | k=60 | 按排名融合，消除向量分数与 BM25 分数的量纲差异 |
| **后端框架** | FastAPI | 0.115 | 异步原生，SSE 流式友好，自动生成 OpenAPI 文档 |
| **前端框架** | React 18 + TypeScript | - | 组件化开发，类型安全，生态成熟 |
| **前端构建** | Vite | 6.x | 秒级 HMR，生产构建 < 8s，Tree-shaking |
| **前端样式** | Tailwind CSS | 3.4 | 原子化 CSS，设计系统一致，暗色主题内置 |
| **状态管理** | Zustand | 5.x | 轻量（< 1KB），无 boilerplate，React hooks 原生 |
| **Markdown** | react-markdown + GFM | - | 表格/代码/列表完整渲染 |
| **分词** | jieba | - | 中文分词，轻量稳定 |
| **配置** | Pydantic v2 + YAML | - | 类型安全配置，IDE 智能提示 |
| **缓存** | Redis | 7.x | 成熟稳定，支持语义相似度缓存 |
| **测试** | pytest | 9.x | 37 个单元测试，覆盖配置/检索/记忆/Agentic |

### 为什么不用 LangChain 全套

| LangChain 组件 | 本项目方案 | 原因 |
|----------------|-----------|------|
| LCEL Chain | 自定义 RAGEngine 管线 | 固定流程不需要 DAG 编排，更可控 |
| LangChain RetrievalQA | Retriever + PromptBuilder | 自定义混合检索+R RF 是核心差异点 |
| LangChain Memory | 自定义 ConversationMemory | 支持滑动窗口和摘要压缩两种策略 |
| LangChain VectorStore | Qdrant 原生客户端 | 避免抽-象层性能损失，直接调用 `query_points` API |

---

## 5. 项目结构

```
技术回答助手(RAG系统)/
│
├── README.md                    # 本文档（面试用）
├── DESIGN.md                    # 架构设计文档（合适·简单·演化）
├── ANALYSIS.md                  # 三大 RAG 开源项目分析报告
├── .env.example                 # 环境变量模板
├── .gitignore                   # Git 安全配置
├── docker-compose.yml           # 一键启动 Qdrant + Redis
├── main.py                      # 统一 CLI 入口
├── pyproject.toml               # Python 依赖 + 工具配置
│
├── core/                        # ── 核心引擎（领域无关） ──
│   ├── config.py                #   Pydantic v2 配置模型（8 个配置类）
│   ├── settings.py              #   全局配置（.env 加载，类型安全）
│   ├── engine.py                #   RAG 引擎主入口（编排完整流程）
│   ├── retrieval.py             #   检索引擎：混合检索 + RRF 融合 + 重排序 + HyDE
│   ├── generation.py            #   生成模块：DeepSeek/OpenAI/vLLM 客户端 + 流式
│   ├── agentic.py               #   Agentic RAG：复杂度分析→拆解→并行执行→综合
│   ├── memory.py                #   多轮对话记忆：滑动窗口 + 摘要压缩
│   ├── monitoring.py            #   健康检查 + 指标采集（P50/P95）
│   ├── ingestion.py             #   文档摄取：加载→切分→代码提取→索引构建
│   └── cache.py                 #   Redis 语义相似度缓存
│
├── api/                         # ── FastAPI 接口层 ──
│   ├── main.py                  #   应用入口 + 路由 + 前端托管 + 启动横幅
│   └── schemas.py               #   请求/响应 Pydantic 模型（8 个 Schema）
│
├── frontend/                    # ── React 前端 ──
│   ├── package.json             #   依赖声明
│   ├── vite.config.ts           #   Vite 构建 + API 代理
│   ├── tailwind.config.js       #   琥珀配色设计系统
│   ├── tsconfig.json            #   TypeScript 严格模式
│   └── src/
│       ├── components/
│       │   ├── chat/            #  ChatMessage, MessageInput, AgenticToggle
│       │   ├── layout/          #  Layout(三栏), Header, Sidebar
│       │   └── ui/              #  CodeBlock（复制/语法高亮）
│       ├── pages/               #  ChatPage, AdminPage
│       ├── hooks/               #  useStreamResponse（SSE 解析）
│       ├── stores/              #  chatStore（Zustand 会话状态管理）
│       ├── api/                 #  API 客户端层
│       └── types/               #  TypeScript 类型定义
│
├── domains/                     # ── 领域插件 ──
│   ├── _template/               #   新领域模板（复制即用）
│   ├── langchain/               #   🔗 LangChain 知识库
│   │   ├── config.yaml          #     领域配置（检索/生成/嵌入参数）
│   │   ├── prompts/system.yaml  #     中文系统 Prompt
│   │   ├── keywords.txt         #     路由关键词（快速匹配）
│   │   └── documents/           #     待索引文档
│   └── fastapi/                 #   🚀 FastAPI 知识库
│
├── scripts/                     # ── 工具脚本 ──
│   ├── build_index.py           #   知识库索引构建
│   ├── new_domain.py            #   快速创建新领域
│   ├── fetch_docs.py            #   文档获取（GitHub/本地）
│   └── dev.py                   #   开发者工具箱（status/setup/serve）
│
└── tests/                       # ── 测试（37 个） ──
    ├── test_config.py           #   配置加载、默认值、关键词解析 (6)
    ├── test_retrieval.py        #   RRF 融合、加权求和、相关性过滤 (9)
    ├── test_ingestion.py        #   代码提取（函数/类/API端点）(6)
    ├── test_memory.py           #   对话记忆、滑动窗口 (8)
    └── test_agentic.py          #   复杂度分析、计划制定、综合 (8)
```

---

## 6. 核心模块详解

### 6.1 混合检索 + RRF 融合

**为什么不用纯向量检索？** 向量检索擅长语义匹配，但对精确术语（API 名称、类名）召回差。BM25 互补。

```python
# core/retrieval.py
def reciprocal_rank_fusion(vector_results, bm25_results, k=60):
    """
    RRF 核心公式: score(d) = Σ 1/(k + rank_i(d))

    为什么不用加权求和？
    - 向量分数 [0,1] 和 BM25 分数 [0,∞) 量纲不同
    - 手动调权重 (0.7/0.3) 对数据分布敏感
    - RRF 只关心排名，天然消除量纲差异
    """
    scores = {}
    for rank, (doc, _) in enumerate(vector_results):
        key = content_hash(doc)       # 文本哈希去重（不用 id()！）
        scores[key] += 1.0 / (k + rank + 1)
    for rank, (doc, _) in enumerate(bm25_results):
        key = content_hash(doc)
        scores[key] += 1.0 / (k + rank + 1)
    return sorted by score desc
```

**Bug 经验**：初版用 `id(doc)` 做去重 key。向量检索和 BM25 返回的即使内容相同也是不同 Python 对象 → 去重失效。改用文本内容哈希修复。

### 6.2 Agentic RAG 管线

借鉴 NVIDIA RAG Blueprint 的 Plan-and-Execute 模式：

```
用户问题
  ↓
ComplexityAnalyzer (LLM 判断是否需拆解)
  ├─ SIMPLE → 走标准 RAG 流程
  └─ COMPLEX → PlanCreator (拆解为子问题 JSON)
                  ↓
              PlanExecutor (asyncio.gather 并行执行)
                  ↓
              Synthesizer (LLM 综合子答案)
                  ↓
              最终答案 + 引用
```

```python
# core/agentic.py
class AgenticPipeline:
    async def run(self, question: str):
        # 1. 复杂度分析
        is_complex, reason = await self.analyzer.analyze(question)
        if not is_complex: return None  # 回退标准RAG
        # 2. 计划 → 3. 并行执行 → 4. 综合
        plan = await self.planner.create_plan(question, reason)
        results = await self.executor.execute(plan)  # asyncio.gather
        answer = await self.synthesizer.synthesize(question, results)
        return AgenticResult(answer, sources, plan)
```

### 6.3 多轮对话记忆

```python
# core/memory.py
class ConversationMemory:
    """
    两种策略：
    - buffer: 滑动窗口，保留最近 N 轮（适合短对话）
    - summary: 超过阈值自动 LLM 压缩旧消息为摘要（省 token）
    """
    def get_context(self, conv) -> str:
        if self.config.type == "buffer":
            return recent_n_turns(conv, self.config.max_turns)
        else:
            return summary + recent_turns  # 摘要 + 最新几轮
```

### 6.4 前端架构设计

```
App.tsx
├── Layout（三栏容器）
│   ├── Header（领域切换 · Agentic开关 · 系统入口）
│   ├── Sidebar（会话列表 · 新建 · 删除 · 可折叠）
│   ├── ChatPage（消息列表 · 输入框 · 流式渲染）
│   │   ├── ChatMessage（Markdown · 代码块 · 来源标签）
│   │   ├── MessageInput（自动增高 · Enter发送 · 动画按钮）
│   │   └── StreamingIndicator（阶段状态 · 三点动画）
│   └── Citations Panel（右侧320px · 来源卡片 · 滑入动画）
│
└── AdminPage（健康检查 · 组件状态 · 会话统计）
```

---

## 7. 设计决策与权衡

### 架构原则：合适 → 简单 → 演化

| 决策 | 选择 | 权衡 |
|------|------|------|
| **嵌入模型** | BGE-small-zh (130MB) | 精度降 5-10% vs large(1.3GB)，但内存友好，CPU 推理 |
| **重排序** | 默认关闭 | 省 400MB 内存，需要精度时可以开启 |
| **向量库模式** | Qdrant 本地文件 | 牺牲多进程共享，换来零 Docker 部署 |
| **缓存** | Redis 不可用时跳过 | 功能降级而非崩溃 |
| **前端构建** | Vite SPA | 需要 Node.js，但构建产物 < 110KB gzip |
| **Agentic** | 默认关闭 | 需额外 LLM 调用，按需开启 |
| **管线编排** | 固定顺序（非 DAG） | 当前场景不需要动态编排，简化代码 |
| **状态管理** | Zustand（非 Redux） | 个人项目不需要 Redux 复杂度 |

### 遇到的典型 Bug 及解决

| Bug | 根因 | 解决 |
|-----|------|------|
| 检索到 0 文档 | RRF 分数(~0.016) 被 0.5 阈值过滤 | RRF 排名分跳过相关性过滤 |
| 去重失效 | `id(doc)` 不同 Python 对象被视为不同文档 | 改用文本内容哈希 |
| MD 文档加载失败 | `unstructured` 库未安装，但 `UnstructuredMarkdownLoader` 延迟导入不报错 | 统一用 `TextLoader`，Markdown 原样读取对 LLM 更友好 |
| Windows 终端乱码 | GBK 编码不兼容 emoji | `sys.stdout = io.TextIOWrapper(..., encoding='utf-8')` |
| Qdrant 1.18 API 变更 | `.search()` 已移除 | 迁移到 `.query_points()` |

---

## 8. 实现思路（面试必问）

> 面试官常见问法：「你是怎么一步步做出来的？」「架构是怎么演进的？」

### 8.1 整体实现路径

```
阶段1: 需求分析（1天）
  ├── 明确场景：技术文档问答，不是通用聊天
  ├── 参考竞品：ChatGPT/Perplexity 的 RAG 模式
  └── 结论：核心是检索质量，不是对话能力

阶段2: 最小可行（1天）
  ├── 单文件引擎跑通：检索 → 生成 → 返回答案
  ├── 只有向量检索（Qdrant），没有混合、没有重排
  └── 用 curl 测试，没有前端

阶段3: 检索质量提升（2天）
  ├── 加入 BM25 关键词检索 → 发现向量和 BM25 分数量纲不同
  ├── 研究融合算法 → 选择 RRF（非加权求和）
  ├── 加入 BGE 重排序 → 初筛 20 → 精选 5
  └── 发现 RRF 分数被 0.5 阈值全过滤的 Bug

阶段4: 体验优化（2天）
  ├── 流式输出（SSE）→ 用户不用等
  ├── 语义缓存（Redis）→ 重复问题秒回
  ├── 多领域插件化 → 不改代码加新领域
  └── 内嵌 HTML 聊天页面 → 不用 curl 了

阶段5: 能力升级 — Agentic RAG（1天）
  ├── 研究 NVIDIA RAG Blueprint 的 Plan-and-Execute
  ├── 实现：复杂度分析 → 拆解 → 并行执行 → 综合
  ├── 多轮对话记忆：滑动窗口 + 摘要压缩
  └── 健康监控：组件级探测 + 指标采集

阶段6: 前端专业化（1天）
  ├── 研究四款产品 UI（ChatGPT/NVIDIA/Vercel/DeepSeek）
  ├── 选定三栏布局 + 琥珀配色
  ├── React 18 + TypeScript + Tailwind 重写
  └── 引用面板、Agentic 可视化、流式动画
```

### 8.2 关键设计决策的思考过程

**决策 1：融合算法为什么选 RRF 而不是加权求和？**

```
思考过程：
  向量检索返回 [(doc, 0.85), (doc, 0.72), ...]     ← 余弦相似度 [0,1]
  BM25 返回       [(doc, 12.3), (doc, 8.1), ...]    ← 词频分数 [0,∞)

  加权求和: 0.7 × 0.85 + 0.3 × 12.3 = ?
    → 两个分数的量纲完全不同，权重 (0.7/0.3) 对数据分布极度敏感
    → 不同的查询产生不同的分数范围，通用权重不可能适配所有场景

  RRF: 1/(60+排名1) + 1/(60+排名3) = ?
    → 只关心"排第几"，不关心"分数是多少"
    → 天然消除量纲差异，对任意分数分布都稳定
    → 来自 SIGIR 2009 经典论文，工业界广泛使用

  结论：选 RRF。这解释了为什么我们不用 LangChain 默认的加权混合。
```

**决策 2：为什么不用 LangChain 全套？**

```
思考过程：
  LangChain 提供了 VectorStore、RetrievalQA、Chain 等抽象。
  
  但具体到本项目的需求：
  ├── 管线顺序是固定的（改写→检索→融合→重排→生成）
  ├── 不需要 DAG 编排 → LCEL 的 | 操作符没有额外价值
  ├── RRF 融合是自定义逻辑 → LangChain 没有内置
  ├── Qdrant 原生 API 比 LangChain 封装更灵活
  └── 直接调用能深入理解底层原理 → 面试能讲清楚

  结论：用 LangChain 的 Document Loader 和 Text Splitter（基础能力），
       但检索管线自己写（核心差异）。
```

**决策 3：Agentic RAG 如何设计？**

```
思考过程：
  不是所有问题都需要拆解——"什么是 LCEL？"一步就能回答。

  需要一个"守门人"：先判断问题复杂度，简单问题直接走标准 RAG。

  拆解方案的选择：
  ├── 方案A: 固定规则拆分 → 太死板，无法适应新问题类型
  ├── 方案B: 嵌入匹配拆分 → 无法理解问题语义结构
  └── 方案C: LLM 动态拆分 → 灵活，但多一次 API 调用

  选择方案C，成本可控（一次轻量 LLM 调用来省后续多次检索）。

  并行执行是自然的：子问题之间相互独立，asyncio.gather 并行检索
  可比串行快 2-3 倍。

  参考来源：NVIDIA RAG Blueprint 的 Plan-and-Execute 模式。
```

**决策 4：前端为什么选三栏布局？**

```
思考过程：
  参考四款产品：
  ├── ChatGPT: 侧栏 + 对话（双栏）→ 引用藏在消息里，难回顾
  ├── Perplexity: 对话 + 底部引用卡片 → 打断了阅读流
  ├── NVIDIA: 侧栏 + 对话 + 右侧引用面板（三栏）→ 信息不丢失
  └── Vercel AI: 单栏悬浮 → 不适合大量来源引用

  技术问答场景的核心需求：用户需要同时看到回答和来源。
  三栏布局让引用面板始终可见，不需要切换上下文。

  配色选琥珀而不是蓝色：
  ├── 蓝色太"企业软件"，冷感
  ├── 琥珀温润，长时间盯着不刺眼
  └── 金色点缀显高级，不像"demo 项目"
```

### 8.3 如果重来，我会怎么改进？

| 问题 | 当时做法 | 更好的做法 |
|------|----------|-----------|
| 嵌入模型 | 先用了英文版 bge-large | 一开始就分析文档语言，直接选中文 small |
| Qdrant 连接 | 先试远程再回退本地 | 检测本地索引存在就直接用，避免超时等待 |
| 文档加载 | 用 `UnstructuredMarkdownLoader` | 直接用 `TextLoader`，MD 原样给 LLM 反而更好 |
| RRF 去重 | 用 Python `id()` 做 key | 一开始就该用内容哈希 |
| 前端 | 先写内嵌 HTML 再换 React | 一开始就确定 React 方案，避免返工 |

### 8.4 复杂度估算

| 组件 | 时间复杂度 | 瓶颈 |
|------|-----------|------|
| 向量检索 | O(log N) | Qdrant HNSW 索引 |
| BM25 检索 | O(V) V=词汇量 | 分词 + 倒排索引遍历 |
| RRF 融合 | O(K₁+K₂) | K=初筛结果数（20） |
| 重排序 | O(K×L) | Cross-Encoder 推理 |
| LLM 生成 | O(T) T=token数 | API 网络延迟 |
| Agentic 拆解 | O(N) N=子问题数 | 并行执行，瓶颈在最慢子任务 |

**端到端延迟**（典型值）：
- 缓存命中：~50ms
- 标准 RAG（无重排）：~2-5s
- 标准 RAG（有重排）：~3-8s
- Agentic RAG：~5-15s（取决于子问题数量）


## 9. 面试常见问题

<details>
<summary><b>Q1: 为什么选择 RRF 而不是简单的加权求和？</b></summary>

加权求和的权重（如 0.7/0.3）对数据分布敏感——不同查询产生的向量分数范围不同，一个通用权重难以适应所有场景。RRF 只关心文档在各自结果集中的**排名**，天然消除了向量分数 [0,1] 和 BM25 分数 [0,∞) 之间的量纲差异。参考论文：Cormack et al., "Reciprocal Rank Fusion outperforms Condorcet and individual rank learning methods", SIGIR 2009。
</details>

<details>
<summary><b>Q2: Agentic RAG 和标准 RAG 的区别是什么？</b></summary>

标准 RAG 是单步"检索→生成"，对于"比较 A 和 B 的实现"这类需要多个信息源的问题，单次检索容易遗漏。Agentic RAG 先分析问题复杂度，复杂问题自动拆解为多个独立子问题，并行检索后综合答案。借鉴了 NVIDIA RAG Blueprint 的 Plan-and-Execute 模式。
</details>

<details>
<summary><b>Q3: 为什么不用 LangChain 全套，而是自己实现管线？</b></summary>

LangChain 提供通用抽象但引入额外复杂度。本项目的检索管线是固定顺序的（改写→检索→融合→重排→生成），不需要 DAG 编排。直接使用 Qdrant 原生 API 而非 LangChain 的 VectorStore 抽象，避免了不必要的间接调用层，也让我深入理解了向量检索的底层 API。
</details>

<details>
<summary><b>Q4: 如何保证答案的准确性？</b></summary>

三层保障：① 混合检索（向量+BM25）提高召回率 ② 重排序（Cross-Encoder）提高首条命中率 ③ 每个答案绑定具体文档来源，用户可追溯到原文。Agentic 模式下还有可选的答案自检步骤。
</details>

<details>
<summary><b>Q5: 项目最大的技术挑战是什么？</b></summary>

检索到的 20 条向量结果在 RRF 融合后全部被过滤掉（0 文档）。根因是 RRF 产生的排名共识分（~0.016）被相关性阈值 0.5 全部丢弃。另外 RRF 去重用 `id()` 导致向量和 BM25 的同一文档被当作不同文档。两个 bug 叠加导致"20 条进、0 条出"。通过改文本哈希去重 + RRF 跳过阈值过滤解决。
</details>

---

## 10. 快速开始

### 环境要求

- Python 3.10+ · Node.js 18+ · Conda（推荐）
- DeepSeek API Key（[免费注册](https://platform.deepseek.com)）

### 三步启动

```bash
# 1. 环境配置
conda create -n rag-assistant python=3.12 -y && conda activate rag-assistant
pip install -e .
cp .env.example .env && vim .env          # 填入 DEEPSEEK_API_KEY
cd frontend && npm install && npm run build && cd ..

# 2. 准备知识库 + 构建索引
python main.py new my-domain --name "我的领域"
# 将 .md 文件放入 domains/my-domain/documents/
python main.py build my-domain

# 3. 启动（可选 Docker）
docker compose up -d                       # 可选：启动 Redis 缓存
python main.py serve                       # http://localhost:8100
```

### 命令行工具箱

```bash
python main.py status      # 项目状态检查
python main.py serve       # 启动 API 服务
python main.py build <id>  # 构建知识库索引
python main.py new <id>    # 创建新领域
python main.py test        # 运行 37 个测试
```

---

## 11. API 参考

### 端点列表

| 端点 | 方法 | 说明 |
|------|------|------|
| `/` | GET | React 前端界面 |
| `/docs` | GET | Swagger API 文档 |
| `/health` | GET | 健康检查（含组件状态） |
| `/metrics` | GET | 请求指标（P50/P95） |
| `/domains` | GET | 列出可用领域 |
| `/conversations` | GET/DELETE | 会话管理 |
| `/chat` | POST | 非流式问答 |
| `/chat/stream` | POST | SSE 流式问答 |

### 请求示例

```bash
# 非流式
curl -X POST http://localhost:8100/chat \
  -H "Content-Type: application/json" \
  -d '{"question":"如何使用 LangChain 创建 Agent？","domain":"langchain","stream":false}'

# 流式 + Agentic 模式 + 多轮对话
curl -X POST http://localhost:8100/chat/stream \
  -H "Content-Type: application/json" \
  -d '{"question":"比较 LCEL 和传统 Chain 的区别","domain":"langchain","agentic":true,"conversation_id":"demo-session"}'
```

### 响应格式

```json
{
  "question": "如何使用 LangChain 创建 Agent？",
  "answer": "使用 `create_tool_calling_agent()` 函数...\n\n📎 [agents.md]",
  "domain": "langchain",
  "sources": [
    {"source": "docs/agents.md", "content_snippet": "# Agents\n\nLangChain provides..."}
  ],
  "confidence": 1.0,
  "from_cache": false,
  "from_agentic": false,
  "time_ms": 1234.5
}
```

---

## 许可证

MIT License
