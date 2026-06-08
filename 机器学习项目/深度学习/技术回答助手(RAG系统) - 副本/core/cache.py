"""语义缓存模块 —— 基于 Redis 的语义相似度缓存。

原理：
1. 将用户问题 embedding 作为缓存 key
2. 新问题来时，计算与缓存 key 的余弦相似度
3. 相似度 > 阈值 → 命中，直接返回缓存答案
4. 相似度 ≤ 阈值 → 未命中，走完整流程后写入缓存
"""

from __future__ import annotations

import json
from typing import Optional

import numpy as np
from sentence_transformers import SentenceTransformer

from .config import DomainConfig
from .settings import settings


class SemanticCache:
    """Redis 语义相似度缓存。

    存储结构（Redis Hash）：
        cache:{collection}:keys     → {embedding_json: question_text}
        cache:{collection}:answers  → {question_text: answer_json}
        cache:{collection}:ttl      → 过期时间
    """

    def __init__(self, config: DomainConfig):
        self.config = config
        self._redis = None
        self._model: Optional[SentenceTransformer] = None
        self._prefix = f"cache:{config.collection_name}"

    @property
    def enabled(self) -> bool:
        return self.config.cache.enabled

    def _get_redis(self):
        if self._redis is None:
            import redis.asyncio as redis
            redis_url = self.config.cache.redis_url or settings.redis_url
            self._redis = redis.from_url(redis_url, decode_responses=True)
        return self._redis

    @property
    def model(self) -> SentenceTransformer:
        if self._model is None:
            cfg = self.config.embedding
            self._model = SentenceTransformer(cfg.model, device=cfg.device)
        return self._model

    def _encode(self, text: str) -> np.ndarray:
        emb_cfg = self.config.embedding
        return self.model.encode(
            text,
            normalize_embeddings=emb_cfg.normalize,
        )

    def _cosine_similarity(self, a: np.ndarray, b: np.ndarray) -> float:
        return float(np.dot(a, b))

    async def lookup(self, question: str) -> Optional[str]:
        """查找缓存。未命中或 Redis 不可用时返回 None"""
        if not self.enabled:
            return None

        try:
            return await self._lookup_impl(question)
        except Exception:
            return None

    async def _lookup_impl(self, question: str) -> Optional[str]:

        redis = self._get_redis()
        threshold = self.config.cache.similarity_threshold
        query_emb = self._encode(question)

        # 遍历所有缓存的 key，计算相似度
        keys_key = f"{self._prefix}:keys"
        cached_keys = await redis.hgetall(keys_key)

        best_score = 0.0
        best_question = None

        for emb_json, cached_question in cached_keys.items():
            cached_emb = np.array(json.loads(emb_json))
            score = self._cosine_similarity(query_emb, cached_emb)
            if score > best_score:
                best_score = score
                best_question = cached_question

        if best_score >= threshold and best_question:
            answers_key = f"{self._prefix}:answers"
            answer_json = await redis.hget(answers_key, best_question)
            if answer_json:
                return json.loads(answer_json).get("answer")
        return None

    async def store(self, question: str, answer: str) -> None:
        """写入缓存。Redis 不可用时静默跳过"""
        if not self.enabled:
            return
        try:
            await self._store_impl(question, answer)
        except Exception:
            pass

    async def _store_impl(self, question: str, answer: str) -> None:

        redis = self._get_redis()
        ttl = self.config.cache.ttl_seconds
        emb = self._encode(question)

        # 存储 embedding key
        keys_key = f"{self._prefix}:keys"
        await redis.hset(keys_key, json.dumps(emb.tolist()), question)
        await redis.expire(keys_key, ttl)

        # 存储答案
        answers_key = f"{self._prefix}:answers"
        await redis.hset(
            answers_key,
            question,
            json.dumps({"answer": answer, "cached_at": None}, ensure_ascii=False),
        )
        await redis.expire(answers_key, ttl)

    async def clear(self) -> None:
        """清空当前领域的全部缓存"""
        if not self.enabled:
            return
        redis = self._get_redis()
        keys = await redis.keys(f"{self._prefix}:*")
        if keys:
            await redis.delete(*keys)
