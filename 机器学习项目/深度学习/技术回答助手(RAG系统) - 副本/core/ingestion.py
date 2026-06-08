"""文档摄取模块 —— 加载、切分、代码提取、索引构建。

使用方式：
    python scripts/build_index.py <domain_name>
"""

from __future__ import annotations

import pickle
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from sentence_transformers import SentenceTransformer

from .config import DomainConfig


# ═══════════════════════════════════════════════════════════════════
# 代码提取
# ═══════════════════════════════════════════════════════════════════

@dataclass
class CodeMetadata:
    """从技术文档中提取的代码结构元数据"""
    function_signatures: list[str] = field(default_factory=list)
    class_definitions: list[str] = field(default_factory=list)
    api_endpoints: list[str] = field(default_factory=list)
    imports: list[str] = field(default_factory=list)


class CodeExtractor:
    """从文档的代码块中提取结构化信息。

    对技术文档问答至关重要 —— 用户常问"XX 函数怎么用"，
    这类关键词匹配比语义搜索更精确。
    """

    FUNCTION_PATTERN = re.compile(r'(?:async\s+)?def\s+(\w+\s*\([^)]*\))')
    CLASS_PATTERN = re.compile(r'class\s+(\w+\s*(?:\([^)]*\))?)')
    API_PATTERN = re.compile(r'@(?:app|router)\.(?:get|post|put|delete|patch)\s*\(\s*["\']([^"\']+)')
    IMPORT_PATTERN = re.compile(r'(?:from\s+(\S+)\s+)?import\s+(.+)$', re.MULTILINE)

    def extract(self, text: str, language: str = "python") -> CodeMetadata:
        """从文本中提取代码元数据"""
        code_blocks = self._find_code_blocks(text, language)
        meta = CodeMetadata()

        for block in code_blocks:
            meta.function_signatures.extend(self.FUNCTION_PATTERN.findall(block))
            meta.class_definitions.extend(self.CLASS_PATTERN.findall(block))
            meta.api_endpoints.extend(self.API_PATTERN.findall(block))
            for m in self.IMPORT_PATTERN.finditer(block):
                meta.imports.append(m.group(0).strip())

        return meta

    def _find_code_blocks(self, text: str, language: str) -> list[str]:
        """提取围栏代码块内容"""
        pattern = rf'```{language}\s*\n(.*?)```'
        return re.findall(pattern, text, re.DOTALL | re.IGNORECASE)


# ═══════════════════════════════════════════════════════════════════
# 文档加载
# ═══════════════════════════════════════════════════════════════════

class DocumentLoader:
    """统一的文档加载器。

    所有文本格式（.md / .html / .txt）统一使用 TextLoader。
    对 RAG 场景来说，保留原始 Markdown/HTML 标记比解析后的纯文本更有利——
    LLM 能理解 Markdown 语法，且代码块结构不会被破坏。
    """

    SUPPORTED_SUFFIXES = {".md", ".html", ".htm", ".txt", ".rst", ".py", ".js", ".yaml", ".json"}

    def __init__(self, config: DomainConfig):
        self.config = config

    def load(self) -> list[Document]:
        """加载所有配置路径下的文档"""
        docs = []
        for path in self.config.docs_paths:
            if not path.exists():
                continue
            if path.suffix.lower() not in self.SUPPORTED_SUFFIXES:
                continue
            try:
                loader = TextLoader(str(path), encoding="utf-8")
                loaded = loader.load()
                for doc in loaded:
                    doc.metadata["source"] = str(path)
                docs.extend(loaded)
            except Exception as e:
                print(f"[WARN] 加载失败 {path}: {e}")
        return docs


# ═══════════════════════════════════════════════════════════════════
# 智能切分
# ═══════════════════════════════════════════════════════════════════

class SmartSplitter:
    """智能文档切分器，保护代码块边界不被切断。

    支持两种策略：
    - parent_child: 小子块检索 + 父块喂 LLM（推荐）
    - recursive:    标准递归切分
    """

    CODE_SEPARATORS = [
        "\n```\n",        # 代码块边界
        "\n\n",           # 段落
        "\n",             # 行
        ". ",             # 句子
        " ",              # 词
    ]

    def __init__(self, config: DomainConfig):
        self.config = config
        self.code_extractor = CodeExtractor()

    def split(self, docs: list[Document]) -> tuple[list[Document], list[Document]]:
        """切分文档，返回 (子块列表, 父块列表)"""
        cfg = self.config.documents

        if cfg.chunk_strategy == "parent_child":
            return self._split_parent_child(docs)
        else:
            chunks = self._split_recursive(docs)
            return chunks, chunks  # 递归模式子块=父块

    def _split_recursive(self, docs: list[Document]) -> list[Document]:
        """标准递归切分"""
        cfg = self.config.documents
        separators = self._get_separators()

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=cfg.child_size,
            chunk_overlap=cfg.overlap,
            separators=separators,
            keep_separator=True,
        )
        return splitter.split_documents(docs)

    def _split_parent_child(self, docs: list[Document]) -> tuple[list[Document], list[Document]]:
        """父子文档切分：小子块检索 + 父块作为上下文"""
        cfg = self.config.documents
        separators = self._get_separators()

        # 父块：大块
        parent_splitter = RecursiveCharacterTextSplitter(
            chunk_size=cfg.parent_size,
            chunk_overlap=cfg.overlap,
            separators=separators,
            keep_separator=True,
        )
        parents = parent_splitter.split_documents(docs)

        # 子块：小块，继承父块的 source 元数据
        child_splitter = RecursiveCharacterTextSplitter(
            chunk_size=cfg.child_size,
            chunk_overlap=cfg.overlap,
            separators=separators,
            keep_separator=True,
        )
        children = child_splitter.split_documents(parents)

        # 为子块附加代码元数据
        for child in children:
            lang = child.metadata.get("language", "python")
            code_meta = self.code_extractor.extract(child.page_content, lang)
            child.metadata["code_functions"] = code_meta.function_signatures
            child.metadata["code_classes"] = code_meta.class_definitions
            child.metadata["code_apis"] = code_meta.api_endpoints

        return children, parents

    def _get_separators(self) -> list[str]:
        """根据配置决定分隔符列表"""
        separators = list(self.CODE_SEPARATORS)
        if not self.config.documents.preserve_code_blocks:
            separators.remove("\n```\n")
        return separators


# ═══════════════════════════════════════════════════════════════════
# 索引构建
# ═══════════════════════════════════════════════════════════════════

class Indexer:
    """知识库索引构建器。

    构建三种索引：
    1. Qdrant 向量索引 —— 语义搜索
    2. BM25 关键词索引 —— 精确匹配
    3. 代码符号索引 —— 函数/类名匹配（存入 metadata）

    BM25 索引持久化到 domains/<id>/bm25_index.pkl
    """

    def __init__(self, config: DomainConfig):
        self.config = config
        self._embedding_model: Optional[SentenceTransformer] = None
        self._qdrant: Optional[QdrantClient] = None

    @property
    def embedding_model(self) -> SentenceTransformer:
        if self._embedding_model is None:
            cfg = self.config.embedding
            self._embedding_model = SentenceTransformer(
                cfg.model,
                device=cfg.device,
            )
        return self._embedding_model

    @property
    def qdrant(self) -> QdrantClient:
        if self._qdrant is None:
            cfg = self.config.vector_store
            # 检查本地索引是否已存在
            local_path = self.config.domain_dir / ".qdrant_local"
            local_exists = local_path.exists() and list(local_path.iterdir())
            # 检查远程服务器
            server_ok = False
            if cfg.url:
                try:
                    client = QdrantClient(url=cfg.url, api_key=cfg.api_key, timeout=5)
                    client.get_collections()
                    server_ok = True
                except Exception:
                    pass
            # 决策：本地已有索引 → 用本地；否则尝试服务器
            if local_exists:
                self._qdrant = QdrantClient(path=str(local_path))
                self._qdrant_local = True
                if not server_ok:
                    print("[INFO] 使用本地文件模式存储向量索引")
            elif server_ok:
                self._qdrant = QdrantClient(url=cfg.url, api_key=cfg.api_key, timeout=5)
                self._qdrant_local = False
            else:
                self._qdrant = QdrantClient(path=str(local_path))
                self._qdrant_local = True
                print("[INFO] Qdrant 服务器不可达，使用本地文件模式")
        return self._qdrant

    def build(self, children: list[Document], parents: list[Document]) -> dict:
        """构建全部索引并返回统计信息。

        Returns:
            {"vector_count": int, "bm25_count": int}
        """
        stats = {}

        # 1. 向量索引
        stats["vector_count"] = self._build_vector_index(children)

        # 2. BM25 索引（用父块构建，提供更完整的上下文匹配）
        stats["bm25_count"] = self._build_bm25_index(parents)

        return stats

    def _build_vector_index(self, docs: list[Document]) -> int:
        """构建 Qdrant 向量索引"""
        cfg = self.config.vector_store
        emb_cfg = self.config.embedding

        # 确保 collection 存在
        collections = [c.name for c in self.qdrant.get_collections().collections]
        if cfg.collection not in collections:
            self.qdrant.create_collection(
                collection_name=cfg.collection,
                vectors_config=VectorParams(
                    size=emb_cfg.dimension,
                    distance=Distance.COSINE if cfg.distance == "Cosine"
                    else Distance.EUCLID if cfg.distance == "Euclid"
                    else Distance.DOT,
                ),
            )

        # 批量生成 embedding 并插入
        texts = [doc.page_content for doc in docs]
        embeddings = self.embedding_model.encode(
            texts,
            batch_size=emb_cfg.batch_size,
            normalize_embeddings=emb_cfg.normalize,
            show_progress_bar=True,
        )

        points = []
        for i, (doc, emb) in enumerate(zip(docs, embeddings)):
            payload = {
                "text": doc.page_content,
                **{k: v for k, v in doc.metadata.items() if isinstance(v, (str, int, float, bool, list))},
            }
            points.append(PointStruct(id=i, vector=emb.tolist(), payload=payload))

        # 分批上传（Qdrant 单次上传限制）
        batch_size = 100
        for i in range(0, len(points), batch_size):
            self.qdrant.upsert(
                collection_name=cfg.collection,
                points=points[i:i + batch_size],
            )

        return len(points)

    def _build_bm25_index(self, docs: list[Document]) -> int:
        """构建 BM25 索引并持久化"""
        import jieba
        from rank_bm25 import BM25Okapi

        def tokenize(text: str) -> list[str]:
            # 中英文混合分词
            tokens = list(jieba.cut(text))
            # 也加入空格分词（英文）
            tokens.extend(text.split())
            return [t.lower() for t in tokens if t.strip()]

        tokenized = [tokenize(doc.page_content) for doc in docs]
        bm25 = BM25Okapi(tokenized, k1=1.5, b=0.75)

        # 持久化
        index_path = self.config.domain_dir / "bm25_index.pkl"
        with open(index_path, "wb") as f:
            pickle.dump({
                "model": bm25,
                "documents": docs,
            }, f)

        return len(docs)


# ═══════════════════════════════════════════════════════════════════
# 便捷函数
# ═══════════════════════════════════════════════════════════════════

def build_domain_index(config: DomainConfig) -> dict:
    """为单个领域构建完整索引。

    这是 build_index.py 脚本的核心调用。
    """
    print(f"[INFO] 开始构建领域 '{config.domain.id}' 的索引...")

    # 1. 加载文档
    loader = DocumentLoader(config)
    docs = loader.load()
    print(f"[INFO] 加载了 {len(docs)} 个文档")
    if not docs:
        print("[WARN] 未找到任何文档，检查 documents.paths 配置")
        return {"documents": 0}

    # 2. 切分
    splitter = SmartSplitter(config)
    children, parents = splitter.split(docs)
    print(f"[INFO] 切分为 {len(children)} 个子块, {len(parents)} 个父块")

    # 3. 构建索引
    indexer = Indexer(config)
    stats = indexer.build(children, parents)
    print(f"[INFO] 索引构建完成: {stats}")

    return {**stats, "documents": len(docs)}
