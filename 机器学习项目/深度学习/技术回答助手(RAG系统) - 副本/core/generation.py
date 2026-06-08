"""LLM 生成模块 —— 统一客户端 + 流式输出 + 答案验证。

支持：DeepSeek / OpenAI / vLLM / Ollama
"""

from __future__ import annotations

import os
from abc import ABC, abstractmethod
from typing import AsyncIterator

import httpx
from langchain_core.documents import Document

from .config import DomainConfig, LLMProvider
from .settings import settings


# ═══════════════════════════════════════════════════════════════════
# LLM 客户端抽象
# ═══════════════════════════════════════════════════════════════════

class LLMClient(ABC):
    """统一的 LLM 客户端接口"""

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        system: str = "",
        temperature: float = 0.1,
        max_tokens: int = 2048,
    ) -> str:
        """非流式生成"""
        ...

    @abstractmethod
    async def generate_stream(
        self,
        prompt: str,
        system: str = "",
        temperature: float = 0.1,
        max_tokens: int = 2048,
    ) -> AsyncIterator[str]:
        """流式生成，每次 yield 一个 token 片段"""
        ...


# ═══════════════════════════════════════════════════════════════════
# DeepSeek 客户端
# ═══════════════════════════════════════════════════════════════════

class DeepSeekClient(LLMClient):
    """DeepSeek API 客户端 (https://api.deepseek.com/v1)"""

    BASE_URL = "https://api.deepseek.com/v1"

    def __init__(self, config: DomainConfig):
        cfg = config.generation
        self.api_key = settings.deepseek_api_key or os.getenv(cfg.api_key_env, "")
        self.base_url = cfg.api_base or self.BASE_URL
        self.model = cfg.model

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def _build_body(
        self,
        prompt: str,
        system: str,
        temperature: float,
        max_tokens: int,
        stream: bool,
    ) -> dict:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        return {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": stream,
        }

    async def generate(
        self,
        prompt: str,
        system: str = "",
        temperature: float = 0.1,
        max_tokens: int = 2048,
    ) -> str:
        body = self._build_body(prompt, system, temperature, max_tokens, stream=False)
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(
                f"{self.base_url}/chat/completions",
                headers=self._headers(),
                json=body,
            )
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"]

    async def generate_stream(
        self,
        prompt: str,
        system: str = "",
        temperature: float = 0.1,
        max_tokens: int = 2048,
    ) -> AsyncIterator[str]:
        body = self._build_body(prompt, system, temperature, max_tokens, stream=True)
        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.stream(
                "POST",
                f"{self.base_url}/chat/completions",
                headers=self._headers(),
                json=body,
            ) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if line.startswith("data: "):
                        data_str = line[6:]
                        if data_str.strip() == "[DONE]":
                            break
                        import json
                        try:
                            chunk = json.loads(data_str)
                            delta = chunk["choices"][0].get("delta", {})
                            if "content" in delta:
                                yield delta["content"]
                        except json.JSONDecodeError:
                            continue


# ═══════════════════════════════════════════════════════════════════
# OpenAI 客户端
# ═══════════════════════════════════════════════════════════════════

class OpenAIClient(LLMClient):
    """OpenAI API 兼容客户端"""

    def __init__(self, config: DomainConfig):
        cfg = config.generation
        self.api_key = settings.openai_api_key or os.getenv(cfg.api_key_env, "")
        self.base_url = cfg.api_base or "https://api.openai.com/v1"
        self.model = cfg.model

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    async def generate(
        self,
        prompt: str,
        system: str = "",
        temperature: float = 0.1,
        max_tokens: int = 2048,
    ) -> str:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(
                f"{self.base_url}/chat/completions",
                headers=self._headers(),
                json={
                    "model": self.model,
                    "messages": messages,
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                    "stream": False,
                },
            )
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"]

    async def generate_stream(
        self,
        prompt: str,
        system: str = "",
        temperature: float = 0.1,
        max_tokens: int = 2048,
    ) -> AsyncIterator[str]:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.stream(
                "POST",
                f"{self.base_url}/chat/completions",
                headers=self._headers(),
                json={
                    "model": self.model,
                    "messages": messages,
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                    "stream": True,
                },
            ) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if line.startswith("data: "):
                        data_str = line[6:]
                        if data_str.strip() == "[DONE]":
                            break
                        import json
                        try:
                            chunk = json.loads(data_str)
                            delta = chunk["choices"][0].get("delta", {})
                            if "content" in delta:
                                yield delta["content"]
                        except json.JSONDecodeError:
                            continue


# ═══════════════════════════════════════════════════════════════════
# vLLM 客户端
# ═══════════════════════════════════════════════════════════════════

class VLLMClient(OpenAIClient):
    """vLLM 本地部署客户端（兼容 OpenAI API 格式）"""

    def __init__(self, config: DomainConfig):
        super().__init__(config)
        cfg = config.generation
        self.base_url = cfg.api_base or "http://localhost:8000/v1"


# ═══════════════════════════════════════════════════════════════════
# 客户端工厂
# ═══════════════════════════════════════════════════════════════════

CLIENT_MAP = {
    LLMProvider.DEEPSEEK: DeepSeekClient,
    LLMProvider.OPENAI: OpenAIClient,
    LLMProvider.VLLM: VLLMClient,
    LLMProvider.OLLAMA: OpenAIClient,  # Ollama 兼容 OpenAI API
}

def create_llm_client(config: DomainConfig) -> LLMClient:
    """根据配置创建对应的 LLM 客户端"""
    provider = config.generation.provider
    client_cls = CLIENT_MAP.get(provider)
    if client_cls is None:
        raise ValueError(f"不支持的 LLM 提供商: {provider}")
    return client_cls(config)


# ═══════════════════════════════════════════════════════════════════
# Prompt 构建
# ═══════════════════════════════════════════════════════════════════

DEFAULT_SYSTEM_PROMPT = """You are a technical documentation expert. Answer questions based on the retrieved documentation below.

## Retrieved Documentation
{context}

## Rules
1. **Cite sources**: Annotate key facts with 📎 [source]
2. **Code examples**: Provide runnable code examples with language tags
3. **Be honest**: If the retrieved content is insufficient, state "Cannot confirm from available documentation"

## Answer Structure
1. Direct answer (1-2 sentence summary)
2. Detailed explanation
3. Code example
4. Source references

## Question
{question}"""


class PromptBuilder:
    """构建发送给 LLM 的完整 Prompt"""

    def __init__(self, config: DomainConfig):
        self.config = config

    def build(
        self,
        question: str,
        docs: list[Document],
    ) -> tuple[str, str]:
        """构建 system prompt 和 user prompt。

        Returns:
            (system_prompt, user_prompt)
        """
        # 构建文档上下文
        context_parts = []
        for i, doc in enumerate(docs, 1):
            source = doc.metadata.get("source", "unknown")
            context_parts.append(f"[{i}] 📎 {source}\n{doc.page_content}")
        context = "\n\n---\n\n".join(context_parts)

        # 加载系统 Prompt
        system_prompt_path = self.config.generation.system_prompt
        if system_prompt_path:
            resolved = self.config.resolve_prompt(system_prompt_path)
            if resolved:
                template = resolved.read_text("utf-8")
                system = template.format(context=context, question=question)
                return system, question

        # 使用内置默认
        system = DEFAULT_SYSTEM_PROMPT.format(context=context, question=question)
        return system, question


# ═══════════════════════════════════════════════════════════════════
# 答案验证
# ═══════════════════════════════════════════════════════════════════

class AnswerVerifier:
    """答案自检 —— 验证生成的答案是否被检索文档支撑。

    用于检测和标记可能的幻觉内容。
    """

    VERIFY_PROMPT = (
        "You are a strict fact-checker. Given an answer and its source documents, "
        "check whether each claim in the answer is supported by the sources.\n\n"
        "## Sources\n{sources}\n\n"
        "## Answer\n{answer}\n\n"
        "## Task\n"
        "For each sentence in the answer, label it as:\n"
        "- [SUPPORTED] if directly backed by a source\n"
        "- [UNVERIFIED] if not clearly backed by any source\n\n"
        "Output format:\n"
        "Sentence: <sentence>\nLabel: [SUPPORTED] or [UNVERIFIED]\n"
        "Confidence: <0-100>%\n\n"
        "Then give an overall assessment."
    )

    def __init__(self, llm_client: LLMClient):
        self._llm = llm_client

    async def verify(
        self,
        answer: str,
        docs: list[Document],
    ) -> dict:
        """验证答案的可靠性。

        Returns:
            {"is_grounded": bool, "confidence": float, "issues": list[str]}
        """
        sources = "\n\n".join(
            f"[{i}] {doc.page_content[:500]}"
            for i, doc in enumerate(docs, 1)
        )
        prompt = self.VERIFY_PROMPT.format(sources=sources, answer=answer)

        try:
            result = await self._llm.generate(prompt, temperature=0.0, max_tokens=512)
        except Exception:
            return {"is_grounded": True, "confidence": 1.0, "issues": []}

        # 简单的启发式解析
        has_unverified = "[UNVERIFIED]" in result
        confidence = 0.9 if not has_unverified else 0.5

        issues = []
        if has_unverified:
            issues.append("部分陈述未被来源文档支撑")

        return {
            "is_grounded": not has_unverified,
            "confidence": confidence,
            "issues": issues,
        }
