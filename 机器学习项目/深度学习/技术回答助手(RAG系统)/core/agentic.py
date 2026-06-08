"""Agentic RAG 管线 —— Plan-and-Execute 模式。

借鉴 NVIDIA RAG Blueprint 的 Agentic RAG 设计：
复杂问题自动拆解为可并行执行的子任务，各自检索后综合成完整答案。

流程：
    用户问题 → 复杂度分析 → [简单] → 标准RAG
                          → [复杂] → Scope发现 → 制定计划
                                   → 并行执行子任务 → 综合 → 可选验证
"""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass, field
from typing import Optional

from langchain_core.documents import Document

from .config import DomainConfig

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════
# 数据模型
# ═══════════════════════════════════════════════════════════════════

@dataclass
class SubTask:
    """拆解后的子任务"""
    id: str
    question: str                       # 子问题
    keywords: list[str] = field(default_factory=list)
    rationale: str = ""                 # 为什么需要这个子问题


@dataclass
class SubTaskResult:
    """子任务执行结果"""
    task: SubTask
    documents: list[Document] = field(default_factory=list)
    summary: str = ""                   # 子问题的摘要回答
    error: Optional[str] = None


@dataclass
class Plan:
    """执行计划"""
    original_question: str
    is_complex: bool                    # 是否需要拆解
    subtasks: list[SubTask] = field(default_factory=list)
    reasoning: str = ""                 # 拆解理由

    @property
    def task_count(self) -> int:
        return len(self.subtasks)


@dataclass
class AgenticResult:
    """Agentic RAG 的执行结果"""
    answer: str
    sources: list[dict]
    plan: Optional[Plan] = None
    sub_results: list[SubTaskResult] = field(default_factory=list)
    used_agentic: bool = False
    stage: str = ""                     # 当前阶段（用于流式事件）


# ═══════════════════════════════════════════════════════════════════
# 复杂度分析
# ═══════════════════════════════════════════════════════════════════

COMPLEXITY_PROMPT = """Analyze whether this technical question requires decomposition:

Question: {question}

A question is COMPLEX if it has any of these characteristics:
1. Multi-hop: requires information from multiple documents to answer
2. Comparative: asks to compare, contrast, or evaluate multiple things
3. Multi-aspect: asks about several different aspects/topics simultaneously
4. Conditional: involves "if...then" or scenario-based reasoning

A question is SIMPLE if it's a single, direct question about one topic.

Reply with ONLY one line:
COMPLEX|<reason>  or  SIMPLE|<reason>

Examples:
- "What is LCEL?" → SIMPLE|single definition question
- "How does LangChain Agent compare to LlamaIndex Agent?" → COMPLEX|comparative across frameworks
- "How to implement RAG with FastAPI, including error handling and streaming?" → COMPLEX|multi-aspect implementation
- "How to use RunnableLambda?" → SIMPLE|single API usage question"""


class ComplexityAnalyzer:
    """分析问题复杂度，决定是否需要 Agentic 处理"""

    def __init__(self, llm_client, config: AgenticConfig):
        self._llm = llm_client
        self.config = config

    async def analyze(self, question: str) -> tuple[bool, str]:
        """返回 (是否复杂, 理由)"""
        if not self.config.enabled:
            return False, "agentic disabled"

        prompt = COMPLEXITY_PROMPT.format(question=question)

        try:
            result = await self._llm.generate(prompt, temperature=0.0, max_tokens=128)
            line = result.strip().split("\n")[0]
            if line.startswith("COMPLEX"):
                return True, line.split("|", 1)[-1] if "|" in line else "multi-hop question"
            else:
                return False, line.split("|", 1)[-1] if "|" in line else "simple question"
        except Exception:
            return False, "analysis failed, defaulting to simple"


# ═══════════════════════════════════════════════════════════════════
# 计划制定
# ═══════════════════════════════════════════════════════════════════

PLAN_PROMPT = """Decompose this complex question into {max_sub} or fewer independent sub-questions.

Original: {question}
Reason it's complex: {reason}

Rules:
- Each sub-question should be independently answerable
- Cover all aspects of the original question
- Include keywords for each sub-question to guide retrieval
- Output format (JSON array):

```json
[
  {{"question": "sub-question 1", "keywords": ["kw1", "kw2"], "rationale": "why needed"}},
  ...
]
```

Only output the JSON array, nothing else."""


class PlanCreator:
    """将复杂问题拆解为子问题执行计划"""

    def __init__(self, llm_client, config: AgenticConfig):
        self._llm = llm_client
        self.config = config

    async def create_plan(self, question: str, reason: str) -> Plan:
        """创建执行计划"""
        prompt = PLAN_PROMPT.format(
            question=question,
            reason=reason,
            max_sub=self.config.max_sub_questions,
        )

        try:
            import json
            result = await self._llm.generate(prompt, temperature=0.1, max_tokens=1024)
            # 提取 JSON
            start = result.find("[")
            end = result.rfind("]") + 1
            if start >= 0 and end > start:
                tasks_data = json.loads(result[start:end])
                subtasks = [
                    SubTask(
                        id=f"sub_{i}",
                        question=t["question"],
                        keywords=t.get("keywords", []),
                        rationale=t.get("rationale", ""),
                    )
                    for i, t in enumerate(tasks_data)
                ]
                return Plan(
                    original_question=question,
                    is_complex=True,
                    subtasks=subtasks[:self.config.max_sub_questions],
                    reasoning=reason,
                )
        except Exception as e:
            logger.warning(f"Plan creation failed: {e}")

        # 回退：单子任务 = 原问题
        return Plan(
            original_question=question,
            is_complex=True,
            subtasks=[SubTask(id="sub_0", question=question, rationale="fallback")],
            reasoning=reason,
        )


# ═══════════════════════════════════════════════════════════════════
# 执行引擎
# ═══════════════════════════════════════════════════════════════════

SUMMARY_PROMPT = """Based on the retrieved documents, answer this sub-question concisely:

Sub-question: {question}

Documents:
{docs}

Provide a concise answer (2-4 sentences) with source references."""


class PlanExecutor:
    """并行执行子任务的检索和摘要"""

    def __init__(self, retriever, llm_client, config: AgenticConfig):
        self._retriever = retriever
        self._llm = llm_client
        self.config = config

    async def execute(self, plan: Plan) -> list[SubTaskResult]:
        """执行计划中的所有子任务"""
        if self.config.parallel_execution:
            tasks = [self._execute_one(task) for task in plan.subtasks]
            return await asyncio.gather(*tasks)
        else:
            results = []
            for task in plan.subtasks:
                results.append(await self._execute_one(task))
            return results

    async def _execute_one(self, task: SubTask) -> SubTaskResult:
        """执行单个子任务"""
        try:
            # 检索
            docs = await self._retriever.retrieve(task.question)

            # 生成摘要
            if docs:
                docs_text = "\n\n".join(
                    f"[{i+1}] {d.page_content[:500]}" for i, d in enumerate(docs[:5])
                )
                prompt = SUMMARY_PROMPT.format(question=task.question, docs=docs_text)
                summary = await self._llm.generate(prompt, temperature=0.1, max_tokens=512)
            else:
                summary = "No relevant documents found."

            return SubTaskResult(task=task, documents=docs, summary=summary)
        except Exception as e:
            return SubTaskResult(task=task, error=str(e))


# ═══════════════════════════════════════════════════════════════════
# 综合
# ═══════════════════════════════════════════════════════════════════

SYNTHESIS_PROMPT = """Synthesize the following sub-answers into a comprehensive, well-structured response.

Original question: {question}

Sub-answers:
{sub_answers}

Rules:
1. Organize logically - group related information
2. Remove redundancy - don't repeat the same point
3. Preserve source references (📎 format)
4. Provide code examples where relevant
5. End with a summary if the question is complex

Final answer:"""


class Synthesizer:
    """综合子任务结果为最终答案"""

    def __init__(self, llm_client):
        self._llm = llm_client

    async def synthesize(self, question: str, sub_results: list[SubTaskResult]) -> str:
        """综合所有子任务结果"""
        if len(sub_results) == 1:
            return sub_results[0].summary

        parts = []
        for i, r in enumerate(sub_results):
            status = "✅" if not r.error else f"❌ {r.error}"
            parts.append(
                f"### Sub-question {i+1}: {r.task.question}\n"
                f"Status: {status}\n"
                f"Answer: {r.summary}\n"
            )
        sub_answers = "\n".join(parts)

        prompt = SYNTHESIS_PROMPT.format(question=question, sub_answers=sub_answers)

        try:
            return await self._llm.generate(prompt, temperature=0.1, max_tokens=2048)
        except Exception:
            return "\n\n".join(r.summary for r in sub_results if not r.error)


# ═══════════════════════════════════════════════════════════════════
# Agentic 管线
# ═══════════════════════════════════════════════════════════════════

class AgenticPipeline:
    """Agentic RAG 管线 —— 分析 → 计划 → 执行 → 综合

    用法:
        pipeline = AgenticPipeline(config, retriever, llm_client)
        result = await pipeline.run(question)
    """

    def __init__(self, config: DomainConfig, retriever, llm_client):
        cfg = config.agentic
        self.config = config
        self.analyzer = ComplexityAnalyzer(llm_client, cfg)
        self.planner = PlanCreator(llm_client, cfg)
        self.executor = PlanExecutor(retriever, llm_client, cfg)
        self.synthesizer = Synthesizer(llm_client)
        self._enabled = cfg.enabled
        self._verify = cfg.enable_verification

    @property
    def enabled(self) -> bool:
        return self._enabled

    async def run(self, question: str) -> Optional[AgenticResult]:
        """执行 Agentic 管线。返回 None 表示问题简单，应走标准 RAG。"""
        if not self._enabled:
            return None

        # 1. 复杂度分析
        is_complex, reason = await self.analyzer.analyze(question)
        if not is_complex:
            logger.info(f"[Agentic] 问题简单，走标准RAG: {reason}")
            return None

        logger.info(f"[Agentic] 检测到复杂问题: {reason}")

        # 2. 制定计划
        plan = await self.planner.create_plan(question, reason)
        logger.info(f"[Agentic] 拆解为 {plan.task_count} 个子任务")

        # 3. 并行执行
        sub_results = await self.executor.execute(plan)
        success_count = sum(1 for r in sub_results if not r.error)
        logger.info(f"[Agentic] {success_count}/{len(sub_results)} 个子任务成功")

        # 4. 综合
        answer = await self.synthesizer.synthesize(question, sub_results)

        # 5. 收集来源
        sources = []
        for r in sub_results:
            for doc in r.documents:
                sources.append({
                    "source": doc.metadata.get("source", "unknown"),
                    "content_snippet": doc.page_content[:200],
                    "sub_question": r.task.question,
                })

        return AgenticResult(
            answer=answer,
            sources=sources,
            plan=plan,
            sub_results=sub_results,
            used_agentic=True,
            stage="complete",
        )
