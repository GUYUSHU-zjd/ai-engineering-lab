"""RAG 引擎 —— 编排检索与生成的完整流程。

这是系统的核心入口，领域无关，完全由 DomainConfig 驱动。

v0.1 固定流程：
    Cache → HyDE → Retrieve → Rerank → Filter → Generate → Verify → Cache

使用方式：
    config = DomainConfig.from_yaml(Path("domains/langchain/config.yaml"))
    engine = RAGEngine(config)
    answer = await engine.answer("How to create a LangChain agent?")
"""

from __future__ import annotations

import time
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import AsyncIterator, Optional

from langchain_core.documents import Document

from .config import DomainConfig
from .retrieval import Retriever
from .generation import (
    LLMClient,
    PromptBuilder,
    AnswerVerifier,
    create_llm_client,
)
from .cache import SemanticCache

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════
# 响应模型
# ═══════════════════════════════════════════════════════════════════

@dataclass
class Answer:
    """回答结果"""
    question: str
    answer: str
    domain: str
    sources: list[dict] = field(default_factory=list)   # [{source, content_snippet}]
    confidence: float = 1.0
    from_cache: bool = False
    time_ms: float = 0.0


# ═══════════════════════════════════════════════════════════════════
# RAG 引擎
# ═══════════════════════════════════════════════════════════════════

class RAGEngine:
    """RAG 引擎 —— 编排检索 + 生成的完整流程。

    领域无关，所有行为由 DomainConfig 驱动。
    """

    def __init__(self, config: DomainConfig):
        self.config = config
        self._llm: Optional[LLMClient] = None
        self._retriever: Optional[Retriever] = None
        self._prompt_builder: Optional[PromptBuilder] = None
        self._verifier: Optional[AnswerVerifier] = None
        self._cache: Optional[SemanticCache] = None

    @classmethod
    def from_yaml(cls, yaml_path: Path) -> "RAGEngine":
        """从 YAML 配置文件创建引擎。

        Example:
            engine = RAGEngine.from_yaml(Path("domains/langchain/config.yaml"))
        """
        config = DomainConfig.from_yaml(yaml_path)
        return cls(config)

    # ── 延迟初始化 ──

    @property
    def llm(self) -> LLMClient:
        if self._llm is None:
            self._llm = create_llm_client(self.config)
        return self._llm

    @property
    def retriever(self) -> Retriever:
        if self._retriever is None:
            self._retriever = Retriever(self.config, self.llm)
        return self._retriever

    @property
    def prompt_builder(self) -> PromptBuilder:
        if self._prompt_builder is None:
            self._prompt_builder = PromptBuilder(self.config)
        return self._prompt_builder

    @property
    def verifier(self) -> AnswerVerifier:
        if self._verifier is None:
            self._verifier = AnswerVerifier(self.llm)
        return self._verifier

    @property
    def cache(self) -> SemanticCache:
        if self._cache is None:
            self._cache = SemanticCache(self.config)
        return self._cache

    # ── 核心方法 ──

    async def answer(self, question: str) -> Answer:
        """回答一个问题（非流式）。

        Args:
            question: 用户问题

        Returns:
            Answer 对象，包含答案、来源、置信度等
        """
        t0 = time.time()

        # 0. 缓存检查
        cached = await self.cache.lookup(question)
        if cached:
            return Answer(
                question=question,
                answer=cached,
                domain=self.config.domain.id,
                from_cache=True,
                time_ms=(time.time() - t0) * 1000,
            )

        # 1. 检索文档
        docs = await self.retriever.retrieve(question)
        logger.info(f"[{self.config.domain.id}] 检索到 {len(docs)} 个文档")

        # 2. 构建 Prompt
        system, user_prompt = self.prompt_builder.build(question, docs)

        # 3. LLM 生成
        answer_text = await self.llm.generate(
            prompt=user_prompt,
            system=system,
            temperature=self.config.generation.temperature,
            max_tokens=self.config.generation.max_tokens,
        )

        # 4. 答案验证（可选）
        confidence = 1.0
        if self.config.generation.verify_enabled:
            result = await self.verifier.verify(answer_text, docs)
            confidence = result["confidence"]

        # 5. 构建来源
        sources = [
            {
                "source": doc.metadata.get("source", "unknown"),
                "content_snippet": doc.page_content[:200],
            }
            for doc in docs
        ]

        # 6. 写入缓存
        await self.cache.store(question, answer_text)

        return Answer(
            question=question,
            answer=answer_text,
            domain=self.config.domain.id,
            sources=sources,
            confidence=confidence,
            time_ms=(time.time() - t0) * 1000,
        )

    async def answer_stream(self, question: str) -> AsyncIterator[str]:
        """流式回答一个问题。

        每次 yield 一个文本片段，适用于 SSE 输出。
        第一个 yield 包含元数据 JSON，后续是文本 token。
        """
        t0 = time.time()

        # 0. 缓存检查
        cached = await self.cache.lookup(question)
        if cached:
            yield cached
            return

        # 1. 检索文档
        docs = await self.retriever.retrieve(question)
        logger.info(f"[{self.config.domain.id}] 检索到 {len(docs)} 个文档")

        # 2. 构建 Prompt
        system, user_prompt = self.prompt_builder.build(question, docs)

        # 3. 构建来源（在流式开始前发送）
        sources = [
            {
                "source": doc.metadata.get("source", "unknown"),
                "content_snippet": doc.page_content[:200],
            }
            for doc in docs
        ]

        # 4. 流式生成
        full_answer = ""
        async for token in self.llm.generate_stream(
            prompt=user_prompt,
            system=system,
            temperature=self.config.generation.temperature,
            max_tokens=self.config.generation.max_tokens,
        ):
            full_answer += token
            yield token

        # 5. 写入缓存
        await self.cache.store(question, full_answer)

        elapsed_ms = (time.time() - t0) * 1000
        logger.info(
            f"[{self.config.domain.id}] 流式回答完成 "
            f"({len(full_answer)} chars, {elapsed_ms:.0f}ms)"
        )
