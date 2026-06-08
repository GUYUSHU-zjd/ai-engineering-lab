"""RAG 核心引擎 —— 领域无关的检索增强生成框架。

模块：
- config:      Pydantic 配置模型，YAML 驱动
- ingestion:   文档加载、切分、代码提取、索引构建
- retrieval:   混合检索 + RRF 融合 + 重排序 + HyDE 改写
- generation:  LLM 客户端 + 流式输出 + 答案验证
- agentic:     🆕 Agentic RAG — 复杂问题拆解为并行子任务
- memory:      🆕 多轮对话记忆 — 滑动窗口 + 摘要压缩
- monitoring:  🆕 健康检查 + 请求指标
- cache:       Redis 语义相似度缓存
- engine:      RAG 引擎主入口，编排完整流程
"""

from .config import DomainConfig

__all__ = ["DomainConfig"]


def get_engine(config: "DomainConfig") -> "RAGEngine":
    """延迟加载 RAGEngine（避免在不需要时导入全部重依赖）。"""
    from .engine import RAGEngine
    return RAGEngine(config)
