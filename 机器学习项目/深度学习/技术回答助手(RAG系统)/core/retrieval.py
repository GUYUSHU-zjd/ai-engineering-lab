"""检索引擎 —— 混合检索 + RRF 融合 + 重排序 + HyDE 改写。

这是 RAG 系统检索质量的核心。
"""

from __future__ import annotations

import pickle
from pathlib import Path
from typing import Optional

import numpy as np
from langchain_core.documents import Document
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer

from .config import DomainConfig


# ═══════════════════════════════════════════════════════════════════
# 向量检索
# ═══════════════════════════════════════════════════════════════════

class VectorRetriever:
    """基于 Qdrant 的向量语义检索"""

    def __init__(self, config: DomainConfig):
        self.config = config
        self._model: Optional[SentenceTransformer] = None
        self._qdrant: Optional[QdrantClient] = None

    @property
    def model(self) -> SentenceTransformer:
        if self._model is None:
            cfg = self.config.embedding
            self._model = SentenceTransformer(cfg.model, device=cfg.device)
        return self._model

    @property
    def qdrant(self) -> QdrantClient:
        if self._qdrant is None:
            cfg = self.config.vector_store
            # 优先本地模式（如果存在索引数据）
            local_path = self.config.domain_dir / ".qdrant_local"
            if local_path.exists() and list(local_path.iterdir()):
                self._qdrant = QdrantClient(path=str(local_path))
                return self._qdrant
            # 回退到远程服务器
            if cfg.url:
                self._qdrant = QdrantClient(url=cfg.url, api_key=cfg.api_key, timeout=5)
                return self._qdrant
            raise RuntimeError(
                f"领域 '{self.config.domain.id}' 未构建索引。"
                f"运行: python main.py build {self.config.domain.id}"
            )
        return self._qdrant

    def search(self, query: str, top_k: int | None = None) -> list[tuple[Document, float]]:
        """向量检索，返回 [(文档, 相似度分数), ...]"""
        cfg = self.config.retrieval
        k = top_k or cfg.top_k
        emb_cfg = self.config.embedding

        query_vec = self.model.encode(
            query,
            normalize_embeddings=emb_cfg.normalize,
        ).tolist()

        try:
            results = self.qdrant.query_points(
                collection_name=self.config.collection_name,
                query=query_vec,
                limit=k,
            )
        except Exception as e:
            error_msg = str(e)
            if "not found" in error_msg.lower():
                raise RuntimeError(
                    f"领域 '{self.config.domain.id}' 尚未构建索引。"
                    f"请先放入文档到 domains/{self.config.domain.id}/documents/，"
                    f"然后运行: python main.py build {self.config.domain.id}"
                )
            raise

        return [
            (Document(page_content=r.payload.get("text", ""), metadata=r.payload), r.score)
            for r in results.points
        ]


# ═══════════════════════════════════════════════════════════════════
# BM25 关键词检索
# ═══════════════════════════════════════════════════════════════════

class BM25Retriever:
    """基于 BM25 的关键词检索"""

    def __init__(self, config: DomainConfig):
        self.config = config
        self._bm25 = None
        self._docs: list[Document] = []

    @property
    def is_loaded(self) -> bool:
        return self._bm25 is not None

    def load(self) -> None:
        """从磁盘加载 BM25 索引"""
        index_path = self.config.domain_dir / "bm25_index.pkl"
        if not index_path.exists():
            raise FileNotFoundError(
                f"BM25 索引不存在: {index_path}。请先运行 build_index.py"
            )
        with open(index_path, "rb") as f:
            data = pickle.load(f)
        self._bm25 = data["model"]
        self._docs = data["documents"]

    def search(self, query: str, top_k: int | None = None) -> list[tuple[Document, float]]:
        """BM25 检索，返回 [(文档, 分数), ...]"""
        if not self.is_loaded:
            self.load()

        import jieba
        cfg = self.config.retrieval
        k = top_k or cfg.top_k

        tokens = list(jieba.cut(query)) + query.split()
        tokens = [t.lower() for t in tokens if t.strip()]

        scores = self._bm25.get_scores(tokens)
        # 归一化到 [0, 1]
        max_score = scores.max() if scores.max() > 0 else 1.0
        scores = scores / max_score

        top_indices = np.argsort(scores)[::-1][:k]
        return [
            (self._docs[i], float(scores[i]))
            for i in top_indices
        ]


# ═══════════════════════════════════════════════════════════════════
# RRF 融合
# ═══════════════════════════════════════════════════════════════════

def reciprocal_rank_fusion(
    vector_results: list[tuple[Document, float]],
    bm25_results: list[tuple[Document, float]],
    k: int = 60,
) -> list[tuple[Document, float]]:
    """RRF (Reciprocal Rank Fusion) —— 对排名而非分数进行融合。

    用文本内容哈希去重（而非 Python 对象 id），确保向量检索和 BM25
    返回的同一文档能被正确合并。

    Args:
        vector_results: 向量检索结果
        bm25_results: BM25 检索结果
        k: 平滑参数（默认 60，来自经典论文）

    Returns:
        按 RRF 分数降序排列的文档列表
    """
    scores: dict[str, float] = {}
    doc_store: dict[str, Document] = {}

    def _key(doc: Document) -> str:
        # 用文本前 200 字符 + source 作为去重 key
        return doc.metadata.get("source", "") + "::" + doc.page_content[:200]

    for rank, (doc, _) in enumerate(vector_results):
        key = _key(doc)
        if key not in doc_store:
            doc_store[key] = doc
        scores[key] = scores.get(key, 0) + 1.0 / (k + rank + 1)

    for rank, (doc, _) in enumerate(bm25_results):
        key = _key(doc)
        if key not in doc_store:
            doc_store[key] = doc
        scores[key] = scores.get(key, 0) + 1.0 / (k + rank + 1)

    sorted_items = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return [(doc_store[key], score) for key, score in sorted_items]


def weighted_sum_fusion(
    vector_results: list[tuple[Document, float]],
    bm25_results: list[tuple[Document, float]],
    vector_weight: float = 0.7,
) -> list[tuple[Document, float]]:
    """加权求和融合 —— 简单但需要手动调权重"""
    scores: dict[int, float] = {}
    doc_store: dict[int, Document] = {}

    for doc, score in vector_results:
        doc_id = id(doc)
        doc_store[doc_id] = doc
        scores[doc_id] = scores.get(doc_id, 0) + vector_weight * score

    bm25_weight = 1.0 - vector_weight
    for doc, score in bm25_results:
        doc_id = id(doc)
        doc_store[doc_id] = doc
        scores[doc_id] = scores.get(doc_id, 0) + bm25_weight * score

    sorted_items = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return [(doc_store[doc_id], score) for doc_id, score in sorted_items]


# ═══════════════════════════════════════════════════════════════════
# 重排序
# ═══════════════════════════════════════════════════════════════════

class Reranker:
    """使用 Cross-Encoder 对检索结果重新排序。

    模型：BAAI/bge-reranker-base
    原理：Cross-Encoder 同时看到 query 和 document，判断更精确，
          但计算量比 Bi-Encoder 大，所以只在初筛结果上使用。
    """

    def __init__(self, config: DomainConfig):
        self.config = config
        self._model = None

    @property
    def model(self):
        if self._model is None:
            from FlagEmbedding import FlagReranker
            cfg = self.config.retrieval
            self._model = FlagReranker(
                cfg.rerank_model,
                use_fp16=self.config.embedding.device != "cpu",
            )
        return self._model

    def rerank(
        self,
        query: str,
        docs: list[tuple[Document, float]],
        top_k: int | None = None,
    ) -> list[tuple[Document, float]]:
        """对初筛结果重新排序。

        Args:
            query: 用户问题
            docs: 初筛结果 [(doc, score), ...]
            top_k: 返回数量（默认使用配置的 final_k）

        Returns:
            重排后的结果 [(doc, rerank_score), ...]
        """
        cfg = self.config.retrieval
        k = top_k or cfg.final_k

        if not docs:
            return []

        # 构建 Cross-Encoder 输入
        pairs = [[query, doc.page_content] for doc, _ in docs]
        scores = self.model.compute_score(pairs, normalize=True)

        # 处理单结果情况
        if isinstance(scores, float):
            scores = [scores]

        # 按分数排序
        ranked = sorted(
            zip([d for d, _ in docs], scores),
            key=lambda x: x[1],
            reverse=True,
        )
        return ranked[:k]


# ═══════════════════════════════════════════════════════════════════
# 相关性判断
# ═══════════════════════════════════════════════════════════════════

class RelevanceJudge:
    """相关性判断 —— 过滤低质量检索结果"""

    def __init__(self, config: DomainConfig):
        self.config = config
        self._threshold = config.retrieval.relevance_threshold

    def filter(
        self,
        docs: list[tuple[Document, float]],
        threshold: float | None = None,
    ) -> list[tuple[Document, float]]:
        """过滤掉相关性分数低于阈值的文档"""
        t = threshold if threshold is not None else self._threshold
        return [(doc, score) for doc, score in docs if score >= t]


# ═══════════════════════════════════════════════════════════════════
# HyDE 查询改写
# ═══════════════════════════════════════════════════════════════════

class HyDERewriter:
    """HyDE (Hypothetical Document Embeddings) —— 用 LLM 生成假设文档来检索。

    原理：用户问题通常很短，直接检索效果不佳。
    先让 LLM "编造"一段可能回答问题的文档，再用这段假设文档去做向量检索。
    假设文档与真实文档在语义空间更接近。

    Args:
        llm_client: 实现了 generate() 方法的 LLM 客户端（来自 generation.py）
    """

    DEFAULT_PROMPT = (
        "Write a technical documentation passage that answers the following question.\n"
        "Write in a factual, technical documentation style, as if you were writing "
        "official API documentation.\n\n"
        "Question: {question}\n\n"
        "Passage:"
    )

    def __init__(self, config: DomainConfig, llm_client=None):
        self.config = config
        self._llm = llm_client

    def set_llm(self, llm_client) -> None:
        self._llm = llm_client

    async def rewrite(self, question: str) -> list[str]:
        """生成假设文档，返回 [原问题, 假设文档] 两个查询"""
        cfg = self.config.retrieval
        if not cfg.hyde_enabled or self._llm is None:
            return [question]

        prompt = self.DEFAULT_PROMPT.format(question=question)
        try:
            hypothetical = await self._llm.generate(
                prompt,
                temperature=cfg.hyde_temperature,
                max_tokens=cfg.hyde_max_tokens,
            )
            return [question, hypothetical]
        except Exception:
            return [question]


# ═══════════════════════════════════════════════════════════════════
# 检索引擎（聚合入口）
# ═══════════════════════════════════════════════════════════════════

class Retriever:
    """检索引擎 —— 聚合向量检索、BM25、RRF 融合、重排序。

    这是外部调用的统一入口。
    """

    def __init__(self, config: DomainConfig, llm_client=None):
        self.config = config
        self.vector = VectorRetriever(config)
        self.bm25 = BM25Retriever(config)
        self.reranker = Reranker(config)
        self.judge = RelevanceJudge(config)
        self.hyde = HyDERewriter(config, llm_client)

    async def retrieve(self, question: str) -> list[Document]:
        """检索完整流程：改写 → 混合检索 → RRF → 重排序 → 过滤。

        Args:
            question: 用户原始问题

        Returns:
            最终的相关文档列表（纯 Document，不含分数）
        """
        cfg = self.config.retrieval

        # 0. HyDE 查询改写
        queries = await self.hyde.rewrite(question)

        # 1. 向量检索（使用改写后的第一个查询）
        vector_results = self.vector.search(queries[0])

        # 2. BM25 检索
        if cfg.hybrid_enabled:
            try:
                bm25_results = self.bm25.search(queries[0])
            except FileNotFoundError:
                bm25_results = []
        else:
            bm25_results = []

        # 3. 融合
        if bm25_results and cfg.hybrid_enabled:
            if cfg.fusion_method == "rrf":
                fused = reciprocal_rank_fusion(vector_results, bm25_results, cfg.rrf_k)
            else:
                fused = weighted_sum_fusion(vector_results, bm25_results, cfg.bm25_weight)
        else:
            fused = vector_results

        # 4. 重排序
        if cfg.rerank_enabled:
            candidates = fused[:cfg.rerank_top_k]
            ranked = self.reranker.rerank(question, candidates, cfg.final_k)
        else:
            ranked = fused[:cfg.final_k]

        # 5. 相关性过滤（RRF 排名分跳过，仅对原始向量分数过滤）
        used_rrf = bm25_results and cfg.hybrid_enabled and cfg.fusion_method == "rrf"
        if used_rrf:
            filtered = ranked  # RRF 分数是排名共识，不适用相关性阈值
        else:
            filtered = self.judge.filter(ranked)

        return [doc for doc, _ in filtered]
