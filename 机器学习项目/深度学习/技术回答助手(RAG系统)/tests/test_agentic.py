"""测试 Agentic RAG 管线"""

import pytest
from unittest.mock import AsyncMock, MagicMock
from core.config import AgenticConfig
from core.agentic import (
    ComplexityAnalyzer,
    PlanCreator,
    PlanExecutor,
    Synthesizer,
    Plan,
    SubTask,
    SubTaskResult,
)
from langchain_core.documents import Document


class TestComplexityAnalyzer:
    def test_disabled_config(self):
        """配置关闭时返回简单"""
        llm = AsyncMock()
        config = AgenticConfig(enabled=False)
        analyzer = ComplexityAnalyzer(llm, config)
        result = asyncio_run(analyzer.analyze("How to create an agent?"))
        assert result == (False, "agentic disabled")

    def test_complex_detection(self):
        llm = AsyncMock()
        llm.generate.return_value = "COMPLEX|comparative analysis required"
        config = AgenticConfig(enabled=True)
        analyzer = ComplexityAnalyzer(llm, config)
        result = asyncio_run(analyzer.analyze("Compare LangChain vs LlamaIndex"))
        assert result[0] is True
        assert llm.generate.called

    def test_simple_detection(self):
        llm = AsyncMock()
        llm.generate.return_value = "SIMPLE|single definition question"
        config = AgenticConfig(enabled=True)
        analyzer = ComplexityAnalyzer(llm, config)
        result = asyncio_run(analyzer.analyze("What is LCEL?"))
        assert result[0] is False

    def test_llm_error_returns_simple(self):
        llm = AsyncMock()
        llm.generate.side_effect = Exception("API error")
        config = AgenticConfig(enabled=True)
        analyzer = ComplexityAnalyzer(llm, config)
        result = asyncio_run(analyzer.analyze("Some question"))
        assert result[0] is False


class TestPlanCreator:
    def test_create_plan_basic(self):
        llm = AsyncMock()
        llm.generate.return_value = '''```json
[
  {"question": "What is Agent A?", "keywords": ["agent", "A"], "rationale": "define A"},
  {"question": "What is Agent B?", "keywords": ["agent", "B"], "rationale": "define B"}
]
```'''
        config = AgenticConfig(max_sub_questions=5)
        creator = PlanCreator(llm, config)
        plan = asyncio_run(creator.create_plan("Compare A and B", "comparative"))
        assert plan.is_complex
        assert plan.task_count == 2

    def test_create_plan_llm_error_fallback(self):
        llm = AsyncMock()
        llm.generate.side_effect = Exception("API error")
        config = AgenticConfig()
        creator = PlanCreator(llm, config)
        plan = asyncio_run(creator.create_plan("Some question", "multi-hop"))
        assert plan.task_count == 1
        assert plan.subtasks[0].question == "Some question"


class TestSynthesizer:
    def test_single_result(self):
        llm = AsyncMock()
        synthesizer = Synthesizer(llm)
        result = SubTaskResult(
            task=SubTask(id="0", question="Q?"),
            summary="The answer is 42."
        )
        output = asyncio_run(synthesizer.synthesize("Q?", [result]))
        assert output == "The answer is 42."

    def test_multiple_results(self):
        llm = AsyncMock()
        llm.generate.return_value = "Combined answer"
        synthesizer = Synthesizer(llm)
        results = [
            SubTaskResult(task=SubTask(id="0", question="Q1?"), summary="A1"),
            SubTaskResult(task=SubTask(id="1", question="Q2?"), summary="A2"),
        ]
        output = asyncio_run(synthesizer.synthesize("Compare?", results))
        assert len(output) > 0


def asyncio_run(coro):
    import asyncio
    try:
        loop = asyncio.get_running_loop()
        import nest_asyncio
        nest_asyncio.apply()
    except RuntimeError:
        pass
    return asyncio.run(coro)
