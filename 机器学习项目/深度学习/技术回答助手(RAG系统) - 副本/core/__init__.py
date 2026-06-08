"""RAG 核心引擎 —— 领域无关的检索增强生成框架。

模块：
- config:     Pydantic 配置模型，YAML 驱动
- ingestion:  文档加载、切分、代码提取、索引构建
- retrieval:  混合检索 + RRF 融合 + 重排序 + HyDE 改写
- generation: LLM 客户端 + 流式输出 + 答案验证
- cache:      Redis 语义相似度缓存
- engine:     RAG 引擎主入口，编排完整流程

为避免循环导入和过度耦合，__init__.py 只暴露轻量级的配置模型。
引擎和检索器等重量级模块由调用方直接从子模块导入。
"""

from .config import DomainConfig

__all__ = ["DomainConfig"]


def get_engine(config: "DomainConfig") -> "RAGEngine":
    """延迟加载 RAGEngine（避免在不需要时导入全部重依赖）。"""
    from .engine import RAGEngine
    return RAGEngine(config)
