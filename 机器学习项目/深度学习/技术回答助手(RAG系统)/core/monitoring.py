"""健康检查与监控 —— 依赖状态跟踪 + 请求指标收集。

借鉴 NVIDIA RAG Blueprint 的生产运维体系。

组件：
- HealthChecker: 检查所有依赖的健康状态
- MetricsCollector: 收集请求延迟、计数等指标
- ComponentStatus: 单个组件的状态模型
"""

from __future__ import annotations

import time
import logging
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

from .config import DomainConfig

logger = logging.getLogger(__name__)


class Status(str, Enum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


@dataclass
class ComponentStatus:
    """单个依赖组件的状态"""
    name: str
    status: Status = Status.UNKNOWN
    message: str = ""
    latency_ms: float = 0.0
    last_check: float = 0.0


@dataclass
class SystemHealth:
    """系统整体健康状态"""
    status: Status = Status.UNKNOWN
    components: dict[str, ComponentStatus] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)

    @property
    def healthy_components(self) -> list[str]:
        return [n for n, c in self.components.items() if c.status == Status.HEALTHY]

    @property
    def unhealthy_components(self) -> list[str]:
        return [n for n, c in self.components.items() if c.status == Status.UNHEALTHY]

    def to_dict(self) -> dict:
        return {
            "status": self.status.value,
            "components": {
                name: {
                    "status": comp.status.value,
                    "message": comp.message,
                    "latency_ms": comp.latency_ms,
                }
                for name, comp in self.components.items()
            },
            "timestamp": self.timestamp,
        }


class HealthChecker:
    """健康检查器 —— 探测所有依赖组件"""

    def __init__(self, config: DomainConfig):
        self.config = config

    async def check_all(self) -> SystemHealth:
        """检查所有组件"""
        health = SystemHealth()
        tasks = [
            self._check_qdrant(),
            self._check_redis(),
            self._check_llm(),
            self._check_embedding(),
        ]
        results = await asyncio_gather(*tasks)
        for name, status, msg, lat in results:
            health.components[name] = ComponentStatus(
                name=name, status=status, message=msg, latency_ms=lat, last_check=time.time(),
            )

        # 判定整体状态
        if all(c.status == Status.HEALTHY for c in health.components.values()):
            health.status = Status.HEALTHY
        elif any(c.status == Status.UNHEALTHY for c in health.components.values()):
            health.status = Status.UNHEALTHY
        else:
            health.status = Status.DEGRADED

        return health

    async def _check_qdrant(self) -> tuple[str, Status, str, float]:
        t0 = time.time()
        try:
            from qdrant_client import QdrantClient
            cfg = self.config.vector_store
            # 检查本地模式或远程
            local_path = self.config.domain_dir / ".qdrant_local"
            if local_path.exists():
                client = QdrantClient(path=str(local_path))
            elif cfg.url:
                client = QdrantClient(url=cfg.url, timeout=3)
            else:
                return ("qdrant", Status.UNHEALTHY, "未配置", 0)
            client.get_collections()
            return ("qdrant", Status.HEALTHY, "connected", (time.time() - t0) * 1000)
        except Exception as e:
            return ("qdrant", Status.UNHEALTHY, str(e)[:100], (time.time() - t0) * 1000)

    async def _check_redis(self) -> tuple[str, Status, str, float]:
        t0 = time.time()
        try:
            import redis.asyncio as redis
            r = redis.from_url(self.config.cache.redis_url, socket_connect_timeout=3)
            await r.ping()
            await r.aclose()
            return ("redis", Status.HEALTHY, "connected", (time.time() - t0) * 1000)
        except Exception:
            return ("redis", Status.DEGRADED, "不可达（缓存功能不可用）", (time.time() - t0) * 1000)

    async def _check_llm(self) -> tuple[str, Status, str, float]:
        t0 = time.time()
        try:
            from .settings import settings as global_settings
            if global_settings.deepseek_api_key or global_settings.openai_api_key:
                return ("llm", Status.HEALTHY, "API key configured", (time.time() - t0) * 1000)
            return ("llm", Status.UNHEALTHY, "未配置 API Key", 0)
        except Exception as e:
            return ("llm", Status.UNHEALTHY, str(e)[:100], 0)

    async def _check_embedding(self) -> tuple[str, Status, str, float]:
        t0 = time.time()
        try:
            from sentence_transformers import SentenceTransformer
            model = SentenceTransformer(
                self.config.embedding.model,
                device=self.config.embedding.device,
            )
            _ = model.encode("test", show_progress_bar=False)
            return ("embedding", Status.HEALTHY, f"model: {self.config.embedding.model}",
                    (time.time() - t0) * 1000)
        except Exception as e:
            return ("embedding", Status.UNHEALTHY, str(e)[:100], (time.time() - t0) * 1000)


@dataclass
class RequestMetrics:
    """单次请求的指标"""
    path: str
    method: str
    status_code: int = 0
    latency_ms: float = 0.0
    timestamp: float = field(default_factory=time.time)


class MetricsCollector:
    """请求指标收集器"""

    def __init__(self, max_history: int = 1000):
        self._metrics: list[RequestMetrics] = []
        self._max = max_history

    def record(self, metric: RequestMetrics) -> None:
        self._metrics.append(metric)
        if len(self._metrics) > self._max:
            self._metrics = self._metrics[-self._max:]

    @property
    def total_requests(self) -> int:
        return len(self._metrics)

    @property
    def recent_latency_p50(self) -> float:
        if not self._metrics:
            return 0.0
        recent = self._metrics[-100:]
        latencies = sorted(m.latency_ms for m in recent)
        mid = len(latencies) // 2
        return latencies[mid]

    @property
    def recent_latency_p95(self) -> float:
        if not self._metrics:
            return 0.0
        recent = self._metrics[-100:]
        latencies = sorted(m.latency_ms for m in recent)
        idx = int(len(latencies) * 0.95)
        return latencies[min(idx, len(latencies) - 1)]

    def summary(self) -> dict:
        return {
            "total_requests": self.total_requests,
            "p50_latency_ms": self.recent_latency_p50,
            "p95_latency_ms": self.recent_latency_p95,
        }


# ── 异步 gather 兼容 ──
async def asyncio_gather(*coros):
    """兼容的 asyncio.gather，即使部分失败也返回全部结果"""
    import asyncio
    results = await asyncio.gather(*coros, return_exceptions=True)
    output = []
    defaults = [("unknown", Status.UNKNOWN, "check failed", 0.0)] * len(coros)
    for i, result in enumerate(results):
        if isinstance(result, Exception):
            output.append((f"component_{i}", Status.UNHEALTHY, str(result)[:100], 0.0))
        else:
            output.append(result)
    return output
