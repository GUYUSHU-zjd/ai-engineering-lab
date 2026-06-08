"""RAG 引擎 —— 编排检索与生成的完整流程。

v0.2 新功能（借鉴 NVIDIA RAG Blueprint）：
    · Agentic RAG：复杂问题自动拆解为并行子任务
    · 多轮对话记忆：滑动窗口 + 摘要压缩
    · 流式阶段事件：实时反馈处理进度

流程：
    简单问题: Cache → Retrieve → Rerank → Generate
    复杂问题: Cache → Analyze → Plan → Execute(parallel) → Synthesize

使用方式：
    config = DomainConfig.from_yaml(Path("domains/langchain/config.yaml"))
    engine = RAGEngine(config)
    answer = await engine.answer("How to create a LangChain agent?")
"""

from __future__ import annotations

import json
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
from .agentic import AgenticPipeline
from .memory import ConversationMemory, Conversation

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
    sources: list[dict] = field(default_factory=list)
    confidence: float = 1.0
    from_cache: bool = False
    from_agentic: bool = False
    time_ms: float = 0.0


# ═══════════════════════════════════════════════════════════════════
# RAG 引擎
# ═══════════════════════════════════════════════════════════════════

class RAGEngine:
    """RAG 引擎 —— 编排检索 + 生成的完整流程。

    领域无关，所有行为由 DomainConfig 驱动。
    支持标准 RAG、Agentic RAG、多轮对话。
    """

    def __init__(self, config: DomainConfig):
        self.config = config
        self._llm: Optional[LLMClient] = None
        self._retriever: Optional[Retriever] = None
        self._prompt_builder: Optional[PromptBuilder] = None
        self._verifier: Optional[AnswerVerifier] = None
        self._cache: Optional[SemanticCache] = None
        self._agentic: Optional[AgenticPipeline] = None
        self._memory: Optional[ConversationMemory] = None

    @classmethod
    def from_yaml(cls, yaml_path: Path) -> "RAGEngine":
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

    @property
    def agentic(self) -> AgenticPipeline:
        if self._agentic is None:
            self._agentic = AgenticPipeline(self.config, self.retriever, self.llm)
        return self._agentic

    @property
    def memory(self) -> ConversationMemory:
        if self._memory is None:
            self._memory = ConversationMemory(self.config.memory, self.llm)
        return self._memory

    # ── 核心方法 ──

    async def answer(
        self,
        question: str,
        conversation_id: str = "",
    ) -> Answer:
        """回答一个问题（非流式）。

        Args:
            question: 用户问题
            conversation_id: 会话ID（用于多轮对话，空字符串=单轮）

        Returns:
            Answer 对象，包含答案、来源、置信度等
        """
        t0 = time.time()

        # 0. 缓存检查（多轮对话跳过缓存）
        if not conversation_id:
            cached = await self.cache.lookup(question)
            if cached:
                return Answer(
                    question=question, answer=cached,
                    domain=self.config.domain.id, from_cache=True,
                    time_ms=(time.time() - t0) * 1000,
                )

        # 1. 多轮对话上下文
        conv_context = ""
        if conversation_id and self.memory.enabled:
            conv = self.memory.get_or_create(conversation_id)
            conv_context = self.memory.get_context(conv)

        # 2. 尝试 Agentic RAG
        if self.config.agentic.enabled:
            from .agentic import AgenticResult
            agentic_result = await self.agentic.run(question)
            if agentic_result is not None:
                # Agentic 处理完成
                if conversation_id and self.memory.enabled:
                    self.memory.add_turn(conv, question, agentic_result.answer)
                return Answer(
                    question=question, answer=agentic_result.answer,
                    domain=self.config.domain.id, sources=agentic_result.sources,
                    from_agentic=True, time_ms=(time.time() - t0) * 1000,
                )

        # 3. 标准 RAG 流程
        # 注入对话上下文
        search_query = question
        if conv_context:
            search_query = f"{conv_context}\n\nCurrent: {question}"

        docs = await self.retriever.retrieve(search_query)
        logger.info(f"[{self.config.domain.id}] 检索到 {len(docs)} 个文档")

        # 构建 Prompt（含对话历史）
        system, user_prompt = self.prompt_builder.build(question, docs)
        if conv_context:
            system = f"## Conversation History\n{conv_context}\n\n{system}"

        answer_text = await self.llm.generate(
            prompt=user_prompt, system=system,
            temperature=self.config.generation.temperature,
            max_tokens=self.config.generation.max_tokens,
        )

        # 验证
        confidence = 1.0
        if self.config.generation.verify_enabled:
            result = await self.verifier.verify(answer_text, docs)
            confidence = result["confidence"]

        sources = [
            {"source": d.metadata.get("source", "unknown"), "content_snippet": d.page_content[:200]}
            for d in docs
        ]

        # 缓存 + 记忆
        if not conversation_id:
            await self.cache.store(question, answer_text)
        if conversation_id and self.memory.enabled:
            self.memory.add_turn(conv, question, answer_text)

        return Answer(
            question=question, answer=answer_text, domain=self.config.domain.id,
            sources=sources, confidence=confidence,
            time_ms=(time.time() - t0) * 1000,
        )

    async def answer_stream(
        self,
        question: str,
        conversation_id: str = "",
    ) -> AsyncIterator[str]:
        """流式回答 —— 含阶段事件通知。

        SSE 事件类型:
            data: <text token>     — 生成文本
            event: stage           — 阶段变更 {"stage":"retrieving|generating|...","msg":"..."}
            event: done            — 完成
            event: error           — 错误
        """
        t0 = time.time()

        # 0. 缓存
        if not conversation_id:
            cached = await self.cache.lookup(question)
            if cached:
                yield {"data": cached}
                return

        # 1. 对话上下文
        conv_context = ""
        conv = None
        if conversation_id and self.memory.enabled:
            conv = self.memory.get_or_create(conversation_id)
            conv_context = self.memory.get_context(conv)

        # 2. Agentic 尝试
        if self.config.agentic.enabled:
            yield self._stage_event("analyzing", "分析问题复杂度...")
            from .agentic import AgenticResult
            agentic_result = await self.agentic.run(question)
            if agentic_result is not None:
                yield self._stage_event("synthesizing",
                    f"综合 {len(agentic_result.sub_results)} 个子任务结果...")
                for chunk in self._chunk_stream(agentic_result.answer):
                    yield {"data": chunk}
                yield {"event": "done", "data": "[DONE]"}
                if conv and self.memory.enabled:
                    self.memory.add_turn(conv, question, agentic_result.answer)
                return

        # 3. 标准 RAG 流式
        yield self._stage_event("retrieving", "检索相关文档...")
        search_query = question
        if conv_context:
            search_query = f"{conv_context}\n\nCurrent: {question}"

        docs = await self.retriever.retrieve(search_query)
        logger.info(f"[{self.config.domain.id}] 检索到 {len(docs)} 个文档")
        yield self._stage_event("generating", "生成回答...")

        system, user_prompt = self.prompt_builder.build(question, docs)
        if conv_context:
            system = f"## Conversation History\n{conv_context}\n\n{system}"

        full_answer = ""
        async for token in self.llm.generate_stream(
            prompt=user_prompt, system=system,
            temperature=self.config.generation.temperature,
            max_tokens=self.config.generation.max_tokens,
        ):
            full_answer += token
            yield {"data": token}

        yield {"event": "done", "data": "[DONE]"}

        # 缓存 + 记忆
        if not conversation_id:
            await self.cache.store(question, full_answer)
        if conv and self.memory.enabled:
            self.memory.add_turn(conv, question, full_answer)

        logger.info(f"[{self.config.domain.id}] 流式完成 ({len(full_answer)} chars, "
                     f"{(time.time()-t0)*1000:.0f}ms)")

    # ── SSE 事件构建 ──

    @staticmethod
    def _stage_event(stage: str, message: str) -> dict:
        return {"event": "stage", "data": json.dumps({"stage": stage, "msg": message})}

    @staticmethod
    def _text_event(token: str) -> dict:
        return {"data": token}

    @staticmethod
    def _chunk_stream(text: str, size: int = 5) -> list[str]:
        return [text[i:i+size] for i in range(0, len(text), size)]
