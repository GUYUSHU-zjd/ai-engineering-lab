"""测试检索引擎 —— RRF 融合、重排序等"""

import pytest
from core.retrieval import (
    reciprocal_rank_fusion,
    weighted_sum_fusion,
    RelevanceJudge,
)
from langchain_core.documents import Document


def make_doc(text: str, source: str = "test.md") -> Document:
    return Document(page_content=text, metadata={"source": source})


class TestRRFFusion:
    """RRF 融合测试"""

    def test_rrf_basic(self):
        """基本 RRF 融合：两个列表都有结果"""
        docs = [make_doc("A"), make_doc("B"), make_doc("C")]
        vec = [(docs[0], 0.9), (docs[1], 0.7), (docs[2], 0.5)]
        bm25 = [(docs[1], 0.95), (docs[2], 0.6), (docs[0], 0.3)]

        result = reciprocal_rank_fusion(vec, bm25)

        # 文档 B 在两个列表中都排前列，应该总分最高
        assert len(result) == 3
        # RRF 分数不受量纲影响，按排名融合

    def test_rrf_empty_bm25(self):
        """BM25 为空时，RRF 应退化为向量结果"""
        docs = [make_doc("A"), make_doc("B")]
        vec = [(docs[0], 0.9), (docs[1], 0.7)]

        result = reciprocal_rank_fusion(vec, [])

        assert len(result) == 2
        assert result[0][0] == docs[0]

    def test_rrf_empty_vector(self):
        """向量为空时，RRF 应退化为 BM25 结果"""
        docs = [make_doc("A"), make_doc("B")]
        bm25 = [(docs[0], 0.9), (docs[1], 0.7)]

        result = reciprocal_rank_fusion([], bm25)

        assert len(result) == 2
        assert result[0][0] == docs[0]

    def test_rrf_different_sizes(self):
        """两个结果集大小不同"""
        docs = [make_doc(f"doc{i}") for i in range(10)]
        vec = [(docs[i], 0.9 - i * 0.05) for i in range(5)]     # 5 个结果
        bm25 = [(docs[i], 0.8 - i * 0.1) for i in range(3, 10)]  # 7 个结果

        result = reciprocal_rank_fusion(vec, bm25)

        assert len(result) > 0
        # 重叠的文档排在前面
        overlap_docs = {id(docs[3]), id(docs[4])}
        top_ids = {id(doc) for doc, _ in result[:3]}
        assert len(overlap_docs & top_ids) > 0


class TestWeightedSumFusion:
    """加权求和融合测试"""

    def test_weighted_sum_basic(self):
        """基本加权求和"""
        docs = [make_doc("A"), make_doc("B")]
        vec = [(docs[0], 0.9), (docs[1], 0.5)]
        bm25 = [(docs[1], 0.9), (docs[0], 0.3)]

        # vector weight 0.7: A = 0.7*0.9 + 0.3*0.3 = 0.63+0.09 = 0.72
        #                    B = 0.7*0.5 + 0.3*0.9 = 0.35+0.27 = 0.62
        result = weighted_sum_fusion(vec, bm25, vector_weight=0.7)

        assert result[0][0] == docs[0]  # A 应排第一
        assert result[1][0] == docs[1]  # B 排第二


class TestRelevanceJudge:
    """相关性判断测试"""

    def test_filter_basic(self):
        """基本过滤：低分文档被丢弃"""
        from unittest.mock import Mock
        mock_config = Mock()
        mock_config.retrieval.relevance_threshold = 0.5
        judge = RelevanceJudge(mock_config)

        docs = [make_doc("A"), make_doc("B"), make_doc("C")]
        scored = [(docs[0], 0.9), (docs[1], 0.3), (docs[2], 0.6)]

        result = judge.filter(scored)

        assert len(result) == 2
        kept_docs = {d.page_content for d, _ in result}
        assert "A" in kept_docs
        assert "C" in kept_docs
        assert "B" not in kept_docs

    def test_filter_empty(self):
        """空列表不过滤"""
        from unittest.mock import Mock
        mock_config = Mock()
        mock_config.retrieval.relevance_threshold = 0.5
        judge = RelevanceJudge(mock_config)

        result = judge.filter([])
        assert result == []

    def test_filter_all_pass(self):
        """全部通过阈值"""
        from unittest.mock import Mock
        mock_config = Mock()
        mock_config.retrieval.relevance_threshold = 0.5
        judge = RelevanceJudge(mock_config)

        docs = [make_doc("A"), make_doc("B")]
        scored = [(docs[0], 0.9), (docs[1], 0.8)]

        result = judge.filter(scored)

        assert len(result) == 2

    def test_filter_with_explicit_threshold(self):
        """显式传递阈值覆盖配置"""
        from unittest.mock import Mock
        mock_config = Mock()
        mock_config.retrieval.relevance_threshold = 0.5
        judge = RelevanceJudge(mock_config)

        docs = [make_doc("A")]
        scored = [(docs[0], 0.6)]

        # 用更严格的阈值覆盖
        result = judge.filter(scored, threshold=0.8)
        assert len(result) == 0  # 0.6 < 0.8，被过滤
