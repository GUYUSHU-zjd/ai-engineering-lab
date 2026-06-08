"""领域配置数据模型 —— Pydantic v2 + YAML 驱动。

设计原则：
- 拍平配置，减少嵌套层级
- 用 _enabled: bool 开关代替独立的子配置类
- DomainConfig 从 YAML 加载，驱动全部行为
"""

from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import Optional

import yaml
from pydantic import BaseModel, Field


# ═══════════════════════════════════════════════════════════════════
# 枚举
# ═══════════════════════════════════════════════════════════════════

class ChunkStrategy(str, Enum):
    """文档切分策略"""
    PARENT_CHILD = "parent_child"   # 小子块检索 + 父块喂 LLM
    RECURSIVE = "recursive"         # 标准递归切分


class EmbeddingProvider(str, Enum):
    """嵌入模型提供商"""
    HUGGINGFACE = "huggingface"
    OPENAI = "openai"


class LLMProvider(str, Enum):
    """LLM 提供商"""
    DEEPSEEK = "deepseek"
    OPENAI = "openai"
    VLLM = "vllm"
    OLLAMA = "ollama"


# ═══════════════════════════════════════════════════════════════════
# 配置模型
# ═══════════════════════════════════════════════════════════════════

class DomainMeta(BaseModel):
    """领域元信息"""
    id: str = Field(..., description="领域唯一标识")
    name: str = Field(..., description="领域显示名称")
    description: str = ""
    icon: str = "📚"
    version: str = "1.0.0"
    enabled: bool = True


class DocumentConfig(BaseModel):
    """文档加载与切分配置"""
    paths: list[str] = Field(default_factory=list, description="文档路径 glob 模式")
    exclude: list[str] = Field(default_factory=list, description="排除的路径")
    chunk_strategy: ChunkStrategy = ChunkStrategy.PARENT_CHILD
    child_size: int = Field(default=512, description="子块大小（token 数）")
    parent_size: int = Field(default=2048, description="父块大小（token 数）")
    overlap: int = Field(default=128, description="相邻块重叠 token 数")
    preserve_code_blocks: bool = Field(default=True, description="切分时保护代码块边界")
    detect_languages: list[str] = Field(
        default_factory=lambda: ["python", "javascript", "yaml", "json", "bash"]
    )


class EmbeddingConfig(BaseModel):
    """嵌入模型配置"""
    provider: EmbeddingProvider = EmbeddingProvider.HUGGINGFACE
    model: str = Field(default="BAAI/bge-large-en-v1.5", description="嵌入模型名称")
    dimension: int = Field(default=1024, description="向量维度")
    batch_size: int = 32
    device: str = "cpu"
    normalize: bool = True


class VectorStoreConfig(BaseModel):
    """向量数据库配置"""
    url: str = "http://localhost:6333"
    collection: str = "default_kb"
    distance: str = "Cosine"
    api_key: Optional[str] = None


class RetrievalConfig(BaseModel):
    """检索引擎配置 —— 拍平设计，所有参数在一层"""
    top_k: int = Field(default=20, description="初筛返回数量")
    final_k: int = Field(default=5, description="最终返回数量")

    # 混合检索
    hybrid_enabled: bool = True
    bm25_weight: float = Field(default=0.3, ge=0.0, le=1.0)
    fusion_method: str = Field(default="rrf", description="rrf | weighted_sum")
    rrf_k: int = Field(default=60, description="RRF 平滑参数")

    # 重排序
    rerank_enabled: bool = True
    rerank_model: str = "BAAI/bge-reranker-base"
    rerank_top_k: int = Field(default=10, description="送入 reranker 的候选数")

    # HyDE 查询改写
    hyde_enabled: bool = False
    hyde_temperature: float = 0.3
    hyde_max_tokens: int = 512

    # 相关性过滤
    relevance_threshold: float = Field(default=0.5, description="低于此分数的文档丢弃")


class GenerationConfig(BaseModel):
    """LLM 生成配置"""
    provider: LLMProvider = LLMProvider.DEEPSEEK
    model: str = "deepseek-chat"
    api_base: Optional[str] = None
    api_key_env: str = "DEEPSEEK_API_KEY"
    temperature: float = 0.1
    max_tokens: int = 2048
    top_p: float = 0.9

    system_prompt: Optional[str] = Field(
        default=None, description="系统 Prompt 路径，相对于领域目录"
    )
    stream: bool = True

    # 答案验证
    verify_enabled: bool = False


class CacheConfig(BaseModel):
    """缓存配置"""
    enabled: bool = True
    redis_url: str = "redis://localhost:6379/0"
    ttl_seconds: int = 3600
    similarity_threshold: float = Field(
        default=0.92, description="语义相似度阈值，超过此值视为命中"
    )


class EvalConfig(BaseModel):
    """评估配置"""
    test_set: Optional[str] = None
    metrics: list[str] = Field(default_factory=lambda: ["hit_rate", "mrr"])


class AgenticConfig(BaseModel):
    """Agentic RAG 配置 —— 复杂问题自动拆解为并行子任务"""
    enabled: bool = Field(default=False, description="是否启用 Agentic RAG")
    max_sub_questions: int = Field(default=5, ge=2, le=10, description="最多拆解为多少个子问题")
    confidence_threshold: float = Field(default=0.6, description="复杂度判断阈值，低于此值走标准RAG")
    parallel_execution: bool = Field(default=True, description="子问题是否并行执行")
    enable_verification: bool = Field(default=False, description="合成后是否验证答案")


class MemoryConfig(BaseModel):
    """多轮对话记忆配置"""
    enabled: bool = Field(default=True, description="是否启用对话记忆")
    type: str = Field(default="buffer", description="buffer | summary")
    max_turns: int = Field(default=10, ge=1, le=50, description="保留最近 N 轮对话")
    summary_trigger: int = Field(default=6, description="触发摘要压缩的轮数（仅 summary 模式）")


class MonitoringConfig(BaseModel):
    """监控与健康检查配置"""
    enabled: bool = True
    health_check_interval: int = Field(default=30, description="后台健康检查间隔（秒）")
    collect_metrics: bool = Field(default=True, description="是否收集请求指标")


# ═══════════════════════════════════════════════════════════════════
# 顶层领域配置
# ═══════════════════════════════════════════════════════════════════

class DomainConfig(BaseModel):
    """单个知识领域的完整配置。

    从 domains/<id>/config.yaml 加载，驱动 RAGEngine 的全部行为。
    """
    domain: DomainMeta
    documents: DocumentConfig = Field(default_factory=DocumentConfig)
    embedding: EmbeddingConfig = Field(default_factory=EmbeddingConfig)
    vector_store: VectorStoreConfig = Field(default_factory=VectorStoreConfig)
    retrieval: RetrievalConfig = Field(default_factory=RetrievalConfig)
    generation: GenerationConfig = Field(default_factory=GenerationConfig)
    agentic: AgenticConfig = Field(default_factory=AgenticConfig)
    memory: MemoryConfig = Field(default_factory=MemoryConfig)
    monitoring: MonitoringConfig = Field(default_factory=MonitoringConfig)
    cache: CacheConfig = Field(default_factory=CacheConfig)
    eval: Optional[EvalConfig] = None

    # 运行时字段（不从 YAML 加载）
    domain_dir: Path = Field(default_factory=Path, exclude=True)

    # ── 便捷属性 ──

    @property
    def collection_name(self) -> str:
        return self.vector_store.collection

    @property
    def docs_paths(self) -> list[Path]:
        """将 glob 路径转为绝对路径列表"""
        from glob import glob
        result = []
        for pattern in self.documents.paths:
            abs_pattern = str(self.domain_dir / pattern)
            result.extend(Path(p) for p in glob(abs_pattern, recursive=True))
        return result

    @property
    def keywords_path(self) -> Path:
        return self.domain_dir / "keywords.txt"

    # ── 工厂方法 ──

    @classmethod
    def from_yaml(cls, yaml_path: Path) -> "DomainConfig":
        """从 YAML 文件加载领域配置。"""
        if not yaml_path.exists():
            raise FileNotFoundError(f"配置文件不存在: {yaml_path}")
        with open(yaml_path, "r", encoding="utf-8") as f:
            raw = yaml.safe_load(f)
        config = cls(**raw)
        config.domain_dir = yaml_path.parent.resolve()
        return config

    def resolve_prompt(self, prompt_path: Optional[str]) -> Optional[Path]:
        """解析 Prompt 模板路径（相对于领域目录）。"""
        if prompt_path is None:
            return None
        resolved = self.domain_dir / prompt_path
        return resolved if resolved.exists() else None

    def load_keywords(self) -> list[str]:
        """加载路由关键词（每行一个，#开头为注释）。"""
        path = self.keywords_path
        if not path.exists():
            return []
        return [
            line.strip().lower()
            for line in path.read_text("utf-8").splitlines()
            if line.strip() and not line.startswith("#")
        ]
