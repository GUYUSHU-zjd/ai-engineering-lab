# 参考项目分析报告

## 一、项目概述

### 1. AI PDF Chatbot (LangGraph + Next.js)

| 维度 | 描述 |
|------|------|
| 技术栈 | TypeScript/Node.js, LangGraph, Next.js, Supabase, OpenAI |
| 核心能力 | PDF 文档上传 → 向量存储 → 智能问答 |
| 架构亮点 | 双图分离（IngestionGraph + RetrievalGraph），查询路由 |
| 前端 | Next.js + Tailwind + shadcn/ui（50+ UI 组件） |

### 2. Ragent (Python RAG 系统)

| 维度 | 描述 |
|------|------|
| 技术栈 | Python, FastAPI, LangChain, Qdrant, Redis, DeepSeek |
| 核心能力 | 多领域 RAG，混合检索（向量+BM25），流式输出 |
| 架构亮点 | 管道式摄入引擎，混合检索+重排序，语义缓存，领域插件 |
| 前端 | FastAPI 内嵌 Jinja2 模板（单页聊天） |

---

## 二、核心技术对比

| 能力 | 我们的项目 | PDF Chatbot | Ragent |
|------|:--:|:--:|:--:|
| Agent 框架 | LangGraph (Py) | LangGraph (TS) | LangChain |
| 流式输出 | SSE ✅ | SSE ✅ | SSE ✅ |
| 工具调用 | 6 个工具 ✅ | ❌ | ❌ |
| 文档摄入 | ❌ 缺失 | ✅ PDF | ✅ PDF/HTML/MD |
| 向量检索 | ❌ 缺失 | ✅ Supabase | ✅ Qdrant |
| 混合检索 | ❌ | ❌ | ✅ BM25 + 向量 |
| 重排序 | ❌ | ❌ | ✅ Cross-Encoder |
| 查询路由 | ❌ | ✅ Router LLM | ❌ |
| 语义缓存 | ❌ | ❌ | ✅ Redis |
| 领域隔离 | ❌ | ❌ | ✅ 目录级插件 |
| 代码感知切分 | ❌ | ❌ | ✅ |
| 前端框架 | Vanilla JS / React | Next.js | Jinja2 |
| 前端 UI 库 | Tailwind 手写 | shadcn/ui | 无 |

---

## 三、可采纳建议（按优先级排序）

### 🥇 第一优先：RAG 文档问答（核心能力补齐）

这是两个项目共同的杀手级功能，也是 AI 应用开发最核心的能力。

**建议实现：**

1. **文档摄入 API** — `POST /api/v1/documents/upload`
   - 支持 PDF/txt/md 文件上传
   - 后端 LangChain `PyPDFLoader` + `RecursiveCharacterTextSplitter` 切分
   - 嵌入模型用智谱AI `embedding-2` 或本地 `bge-small-zh`
   - 向量库用 FAISS（本地，零依赖）或 ChromaDB

2. **新增 `retrieval_tool`** — Agent 可主动检索文档
   ```python
   # 当用户问"这个文档里讲了什么？"时自动触发
   retrieval_tool:
     - 将问题向量化
     - 在 FAISS 中检索 top_k 个片段
     - 返回最相关的内容给 LLM 生成回答
   ```

3. **查询路由**（借鉴 PDF Chatbot）
   - 在 Agent 图中增加路由节点：判断是否需要检索文档
   - 不需要检索 → 直接 LLM 回答
   - 需要检索 → 先检索再回答

**预估工作量**：2 天

---

### 🥈 第二优先：混合检索 + 重排序（检索质量提升）

借鉴 Ragent 的检索架构：

4. **BM25 关键词检索** 补充向量检索
   - 使用 `rank-bm25` 库（Python 轻量）
   - 向量检索 Top-20 + BM25 Top-20 → RRF 融合 → 取 Top-5
   - 解决向量检索对专业术语/数字不敏感的问题

5. **Cross-Encoder 重排序**（可选，有 GPU 时启用）
   - 模型：`BAAI/bge-reranker-base`（~400MB）
   - 精排 Top-5 结果，提升首条准确率 15-30%

**预估工作量**：1 天

---

### 🥉 第三优先：产品化增强

6. **语义缓存**（借鉴 Ragent）
   - 相似度 > 0.92 的问题直接返回缓存答案
   - Redis 可选，本地内存缓存兜底
   - 节省 LLM 调用成本

7. **代码感知切分**（借鉴 Ragent）
   - 识别 markdown 代码块边界
   - 不在代码块中间切断
   - 提取函数/类签名作为元数据

8. **可配置 System Prompt**（借鉴 Ragent）
   - `domains/default/prompts/system.yaml`
   - 支持 `{context}` 和 `{question}` 变量
   - 不同领域不同 prompt

**预估工作量**：1.5 天

---

## 四、实施路线图

```
第1天              第2天              第3天              第4天
┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│ 文档上传 API  │→│ retrieval   │→│ 查询路由     │→│ 混合检索     │
│ FAISS 向量库  │  │ _tool 集成   │  │ Agent 增强   │  │ BM25 + RRF   │
│ 文本切分      │  │ Agent 对话   │  │              │  │              │
└──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘
    RAG 基础         工具集成         智能路由         检索质量
```

---

## 五、建议采纳顺序

| 优先级 | 功能 | 来源 | 价值 |
|:--:|------|------|:--:|
| 1 | 文档摄入 + FAISS 向量库 | 两个项目 | ⭐⭐⭐⭐⭐ |
| 2 | retrieval_tool 集成到 Agent | PDF Chatbot | ⭐⭐⭐⭐⭐ |
| 3 | 查询路由（检索/直答分流） | PDF Chatbot | ⭐⭐⭐⭐ |
| 4 | BM25 + 向量混合检索 | Ragent | ⭐⭐⭐⭐ |
| 5 | 语义缓存 | Ragent | ⭐⭐⭐ |
| 6 | 代码感知切分 | Ragent | ⭐⭐⭐ |
| 7 | 可配置 System Prompt | Ragent | ⭐⭐ |

---
*报告完成。2026年6月*
