# RAG 文档问答功能 — 实施方案

## 一、目标

让用户上传 PDF / txt / md 文档，Agent 能基于文档内容回答问题。
全程本地零依赖（FAISS），不引入 Docker / Redis / 外部向量数据库。

---

## 二、架构设计

```
用户上传 PDF                         用户提问 "文档里讲了什么？"
     │                                      │
     ▼                                      ▼
POST /api/v1/documents/upload          POST /api/v1/chat (SSE)
     │                                      │
     ▼                                      ▼
┌─ RagService ──────────────┐      ┌─ LangGraph Agent ─────────────┐
│ 1. PyPDFLoader 提取文本    │      │ 1. checkQueryType (路由)      │
│ 2. RecursiveTextSplitter   │      │    ├─ 需要检索 → retrieveDocs │
│    chunk_size=500          │      │    └─ 直接问答 → directAnswer │
│ 3. ZhipuAI embedding-2    │      │                               │
│    向量化 (1024 维)        │      │ 2. retrieval_tool 查 FAISS    │
│ 4. FAISS 存入本地          │      │ 3. build prompt + LLM 生成    │
│    models/faiss_data/      │      │ 4. SSE 流式返回 + 引用来源    │
└────────────────────────────┘      └───────────────────────────────┘
```

---

## 三、新增/修改文件清单

```
新增文件 (9个):
├── app/services/rag_service.py        # RAG 核心引擎（加载/切分/嵌入/检索）
├── app/tools/retrieval_tool.py         # LangChain 检索工具
├── app/api/rag_endpoints.py            # 文档上传 API 端点
├── models/faiss_data/                  # FAISS 索引持久化目录
│   └── .gitkeep

修改文件 (3个):
├── app/agents/weather_agent_graph.py   # ① 添加查询路由节点 ② 注册 retrieval_tool
├── app/api/endpoints.py                # 挂载 rag_endpoints 路由
├── app/core/config.py                  # 新增 RAG 配置项
├── requirements.txt                    # 新增 faiss-cpu / pypdf / langchain-text-splitters
```

---

## 四、详细设计

### 4.1 RagService（核心引擎）

```python
# app/services/rag_service.py

class RagService:
    """文档摄入 + FAISS 检索"""

    def __init__(self):
        self.embedding_model = "embedding-2"     # 智谱AI 嵌入模型
        self.embedding_dim = 1024
        self.chunk_size = 500                    # 切分块大小
        self.chunk_overlap = 50                  # 重叠大小
        self.index_path = "models/faiss_data/"   # 索引存储路径
        self.metadata_file = "doc_metadata.json"

    # ── 摄入管线 ──
    async def ingest_file(self, file_path: str, file_name: str) -> dict:
        """1. 加载文档 → 2. 切分 → 3. 嵌入 → 4. 存入 FAISS"""
        # Step 1: PyPDFLoader 或 TextLoader
        # Step 2: RecursiveCharacterTextSplitter(chunk_size=500, overlap=50)
        # Step 3: ZhipuAIEmbeddings (model="embedding-2")
        # Step 4: FAISS.from_documents(chunks, embeddings)
        #          index.save_local(index_path)
        #          update metadata

    # ── 检索管线 ──
    async def retrieve(self, query: str, top_k: int = 5) -> list[str]:
        """查询 FAISS，返回 top_k 个相关文本片段"""
        # 1. embeddings.embed_query(query)
        # 2. FAISS.load_local(index_path, embeddings)
        # 3. index.similarity_search(query, k=top_k)
        # 4. return [doc.page_content for doc in docs]

    # ── 状态查询 ──
    def get_status(self) -> dict:
        """返回：是否已索引、文档数量、片段数量、最后更新时间"""
```

### 4.2 retrieval_tool（Agent 工具）

```python
# app/tools/retrieval_tool.py

class RetrievalTool(BaseTool):
    name = "retrieve_documents"
    description = """
    从已上传的文档中检索相关内容。当用户询问文档内容、需要查找特定信息时使用。
    输入：搜索查询字符串
    返回：最相关的文档片段（最多5条）
    """

    def _run(self, query: str) -> str:
        chunks = await rag_service.retrieve(query, top_k=5)
        if not chunks:
            return "未找到相关文档内容。请先上传文档。"
        return format_chunks(chunks)  # 编号 + 截断
```

### 4.3 查询路由（Agent 图增强）

```python
# 在 weather_agent_graph.py 中新增路由节点

def should_retrieve(state: AgentState) -> Literal["retrieve", "generate"]:
    """LLM 判断是否需要检索文档"""
    # 让 LLM 判断：这个问题需要查文档吗？
    # 返回 "retrieve" 或 "generate"

# 新的图结构：
# START → route_query ─┬→ retrieve_docs → generate → END
#                      └→ generate ────────────────→ END
```

### 4.4 文档上传 API

```python
# app/api/rag_endpoints.py

@router.post("/documents/upload")
async def upload_document(file: UploadFile):
    """支持 PDF / txt / md，最大 20MB"""
    # 1. 校验文件类型和大小
    # 2. 保存到临时目录
    # 3. 调用 rag_service.ingest_file()
    # 4. 返回 { "status": "ok", "chunks": 42, "file_name": "..." }

@router.get("/documents/status")
async def documents_status():
    """返回当前已索引的文档信息"""

@router.delete("/documents/clear")
async def clear_documents():
    """清除索引"""
```

### 4.5 配置项

```python
# app/core/config.py 新增

# RAG 配置
RAG_CHUNK_SIZE: int = 500
RAG_CHUNK_OVERLAP: int = 50
RAG_TOP_K: int = 5
RAG_EMBEDDING_MODEL: str = "embedding-2"
FAISS_INDEX_PATH: str = "models/faiss_data/"
MAX_UPLOAD_SIZE_MB: int = 20
SUPPORTED_FILE_TYPES: list = [".pdf", ".txt", ".md"]
```

### 4.6 前端改动（React）

```
┌─ ChatPage ────────────────────────────────────┐
│ ┌─ Sidebar ─────────────────────────────────┐ │
│ │  💡 快速示例                               │ │
│ │  ...                                       │ │
│ │  ─────────────────────────                │ │
│ │  📄 知识库                    [上传]       │ │
│ │  ├─ report.pdf (42 chunks)   [✕]         │ │
│ │  └─ notes.md (18 chunks)     [✕]         │ │
│ │  已索引: 2 个文件, 60 个片段               │ │
│ └────────────────────────────────────────────┘ │
│ ┌─ ChatArea ────────────────────────────────┐ │
│ │  (现有消息列表 + 输入框)                    │ │
│ │  AI 回复中引用来源:                        │ │
│ │  📎 来源: report.pdf 第3段                 │ │
│ └────────────────────────────────────────────┘ │
└──────────────────────────────────────────────┘
```

---

## 五、数据流全景

```
┌────────── 文档摄入（一次性） ──────────┐
│                                        │
│  PDF → PyPDFLoader → Documents         │
│  → RecursiveCharacterTextSplitter      │
│  → ZhipuAI Embedding-2                 │
│  → FAISS Index (本地文件)               │
│                                        │
└────────────────────────────────────────┘

┌────────── 问答流程（每次对话） ──────────┐
│                                          │
│  用户提问                                 │
│  → query_router (LLM 判断)               │
│     ├─ 需要检索 → FAISS.similarity_search│
│     │             → 构建增强 Prompt       │
│     │             → LLM 流式生成 + 引用   │
│     └─ 不需要检索 → LLM 直接回答          │
│                                          │
└──────────────────────────────────────────┘
```

---

## 六、技术选型理由

| 选择 | 理由 |
|------|------|
| FAISS（非 ChromaDB/Qdrant） | 零依赖，pip install faiss-cpu，无需服务进程 |
| embedding-2（非本地 bge） | 智谱AI 已集成，无额外模型下载，中文效果好 |
| RecursiveTextSplitter | LangChain 内置，比 FixedSize 更智能（按段落/句子边界切分） |
| chunk_size=500, overlap=50 | 经过验证的默认值，平衡精度和召回 |
| 查询路由节点 | 避免每次对话都跑检索（省 token + 提速） |

---

## 七、依赖新增

```txt
# requirements.txt 新增
faiss-cpu>=1.8.0           # Facebook 向量检索库
pypdf>=4.0.0               # PDF 解析
langchain-text-splitters>=0.3.0  # 文档切分（可能已在 langchain 包中）
```

---

## 八、测试场景

| 场景 | 预期行为 |
|------|----------|
| 上传 PDF → 问文档内容 | 检索到相关段落，回答带引用 |
| 未上传文档 → 问文档内容 | "未找到相关文档，请先上传" |
| 问天气（无关问题） | 路由判断无需检索，直接回答 |
| 上传 txt → 清空 → 重新上传 | 索引正确更新 |
| 上传 >20MB 文件 | 返回 413 错误 |

---

## 九、实施步骤（2 天）

| 步骤 | 内容 | 时间 |
|:--:|------|:--:|
| 1 | 创建 `RagService` + FAISS 索引逻辑 | 3h |
| 2 | 创建 `retrieval_tool` + 注册到 Agent | 1h |
| 3 | 添加查询路由节点 | 2h |
| 4 | 创建 `rag_endpoints.py`（上传/状态/清除 API） | 2h |
| 5 | 修改 `endpoints.py` + `config.py` + `requirements.txt` | 0.5h |
| 6 | React 前端：侧边栏文档管理 + 上传组件 | 3h |
| 7 | 测试 + debug + 打磨 | 2h |
| **合计** | | **~13.5h** |

---

*方案完成。等待确认后开始实施。*
