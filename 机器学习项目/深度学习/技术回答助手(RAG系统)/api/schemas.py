"""API 请求/响应 Pydantic 模型"""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """对话请求"""
    question: str = Field(..., min_length=1, max_length=4096, description="用户问题")
    domain: str = Field(default="langchain", description="目标领域 ID")
    stream: bool = Field(default=True, description="是否流式输出")
    verify: bool = Field(default=False, description="是否启用答案验证")
    conversation_id: str = Field(default="", description="会话ID，空=单轮对话")
    agentic: bool = Field(default=False, description="是否启用 Agentic RAG 模式")


class SourceInfo(BaseModel):
    """引用来源"""
    source: str = Field(..., description="来源文档路径")
    content_snippet: str = Field(..., description="相关文本片段")


class ChatResponse(BaseModel):
    """非流式对话响应"""
    question: str
    answer: str
    domain: str
    sources: list[SourceInfo] = Field(default_factory=list)
    confidence: float = 1.0
    from_cache: bool = False
    from_agentic: bool = False
    time_ms: float = 0.0


class DomainInfo(BaseModel):
    """领域信息"""
    id: str
    name: str
    description: str
    icon: str = "📚"
    enabled: bool = True


class ComponentHealth(BaseModel):
    """单个组件健康状态"""
    status: str = "unknown"     # healthy | degraded | unhealthy | unknown
    message: str = ""
    latency_ms: float = 0.0


class HealthResponse(BaseModel):
    """健康检查"""
    status: str = "ok"
    version: str = "0.2.0"
    components: dict[str, ComponentHealth] = Field(default_factory=dict)
    detail: Optional[dict] = None


class MetricsResponse(BaseModel):
    """指标摘要"""
    total_requests: int = 0
    p50_latency_ms: float = 0.0
    p95_latency_ms: float = 0.0


class ConversationInfo(BaseModel):
    """会话信息"""
    id: str
    turn_count: int
    summary: str = ""


class ErrorResponse(BaseModel):
    """错误响应"""
    error: str
    detail: Optional[str] = None
