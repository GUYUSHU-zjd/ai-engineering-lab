"""
RAG 文档问答服务
文档摄入 → 切分 → 嵌入 → Qdrant 本地存储 → 检索
纯原生 QdrantClient，无 langchain wrapper 版本问题
"""
import os
import json
import logging
from datetime import datetime
from typing import List, Dict, Optional
from uuid import uuid4

logger = logging.getLogger(__name__)


class RagService:
    """RAG 核心引擎"""

    def __init__(self):
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self.index_dir = os.path.join(project_root, "models", "faiss_data")
        self.metadata_path = os.path.join(self.index_dir, "doc_metadata.json")
        self.qdrant_path = os.path.join(self.index_dir, "qdrant_local")
        self.collection = "documents"

        self.chunk_size = 500
        self.chunk_overlap = 50
        self.top_k = 5

        self._embeddings = None
        self._metadata: Dict = {}

        os.makedirs(self.index_dir, exist_ok=True)
        os.makedirs(self.qdrant_path, exist_ok=True)
        self._load_metadata()

    @property
    def embeddings(self):
        if self._embeddings is None:
            from langchain_community.embeddings import ZhipuAIEmbeddings
            from app.core.config import settings
            self._embeddings = ZhipuAIEmbeddings(
                api_key=settings.ZHIPUAI_API_KEY,
                model="embedding-2",
            )
            logger.info("✓ ZhipuAI Embeddings 初始化成功 (embedding-2)")
        return self._embeddings

    _client = None

    def _get_client(self):
        if self._client is None:
            from qdrant_client import QdrantClient
            self._client = QdrantClient(path=self.qdrant_path)
        return self._client

    # ── 元数据 ──
    def _load_metadata(self):
        if os.path.isfile(self.metadata_path):
            try:
                with open(self.metadata_path, "r", encoding="utf-8") as f:
                    self._metadata = json.load(f)
            except Exception:
                self._metadata = {"files": {}, "total_chunks": 0}
        else:
            self._metadata = {"files": {}, "total_chunks": 0}

    def _save_metadata(self):
        with open(self.metadata_path, "w", encoding="utf-8") as f:
            json.dump(self._metadata, f, ensure_ascii=False, indent=2)

    # ── 摄入 ──
    async def ingest_file(self, file_path: str, file_name: str) -> dict:
        """加载 → 切分 → 嵌入 → Qdrant"""
        ext = os.path.splitext(file_name)[1].lower()
        try:
            if ext == ".pdf":
                from langchain_community.document_loaders import PyPDFLoader
                docs = PyPDFLoader(file_path).load()
            elif ext in (".txt", ".md"):
                from langchain_community.document_loaders import TextLoader
                docs = TextLoader(file_path, encoding="utf-8").load()
            else:
                return {"error": f"不支持的文件格式: {ext}"}
            if not docs:
                return {"error": "文档内容为空"}
        except Exception as e:
            return {"error": f"文档加载失败: {str(e)}"}

        from langchain_text_splitters import RecursiveCharacterTextSplitter
        chunks = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size, chunk_overlap=self.chunk_overlap,
            separators=["\n\n", "\n", "。", ".", " ", ""],
        ).split_documents(docs)
        if not chunks:
            return {"error": "切分后无有效片段"}

        try:
            from qdrant_client.models import Distance, VectorParams, PointStruct

            client = self._get_client()
            texts = [c.page_content for c in chunks]
            vectors = self.embeddings.embed_documents(texts)
            dim = len(vectors[0])

            # 先删后建，确保 collection schema 匹配当前数据维度
            try:
                client.delete_collection(self.collection)
            except Exception:
                pass
            client.create_collection(
                collection_name=self.collection,
                vectors_config=VectorParams(size=dim, distance=Distance.COSINE),
            )

            points = [
                PointStruct(id=str(uuid4()), vector=v, payload={"text": t, "source": file_name})
                for v, t in zip(vectors, texts)
            ]
            client.upsert(collection_name=self.collection, points=points)

        except Exception as e:
            logger.error(f"Qdrant 索引失败: {e}", exc_info=True)
            return {"error": f"向量索引失败: {str(e)}"}

        cnt = len(chunks)
        self._metadata["files"][file_name] = {"chunks": cnt, "ingested_at": datetime.now().isoformat()}
        self._metadata["total_chunks"] = sum(f["chunks"] for f in self._metadata["files"].values())
        self._save_metadata()

        logger.info(f"✓ 摄入完成: {file_name} → {cnt} 片段")
        return {"status": "ok", "file_name": file_name, "chunks": cnt, "total_chunks": self._metadata["total_chunks"]}

    # ── 检索 ──
    async def retrieve(self, query: str, top_k: int = None) -> List[str]:
        if top_k is None:
            top_k = self.top_k
        if not self._metadata["files"]:
            return []

        try:
            client = self._get_client()
            query_vector = self.embeddings.embed_query(query)

            results = client.search(
                collection_name=self.collection,
                query_vector=query_vector,
                limit=top_k,
            )

            chunks = []
            for r in results:
                payload = r.payload or {}
                text = payload.get("text", "")
                if text:
                    chunks.append(text)
            return chunks

        except Exception as e:
            logger.error(f"Qdrant 检索失败: {e}")
            return []

    # ── 状态 ──
    def get_status(self) -> dict:
        return {
            "indexed": len(self._metadata.get("files", {})) > 0,
            "files": self._metadata.get("files", {}),
            "total_chunks": self._metadata.get("total_chunks", 0),
        }

    # ── 清除 ──
    def clear_index(self) -> dict:
        import shutil
        self._client = None
        if os.path.isdir(self.qdrant_path):
            shutil.rmtree(self.qdrant_path, ignore_errors=True)
        os.makedirs(self.qdrant_path, exist_ok=True)
        self._metadata = {"files": {}, "total_chunks": 0}
        self._save_metadata()
        logger.info("✓ 索引已清除")
        return {"status": "ok", "message": "索引已清除"}


rag_service = RagService()
