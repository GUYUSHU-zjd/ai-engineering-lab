"""多轮对话记忆 —— 支持滑动窗口和摘要压缩两种策略。

借鉴 NVIDIA RAG Blueprint 的多会话/多轮对话设计。

两种策略：
- buffer: 保留最近 N 轮对话（简单直接，适合短对话）
- summary: 轮数超过阈值后自动压缩历史为摘要（省 token，适合长对话）
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Optional

from .config import MemoryConfig

logger = logging.getLogger(__name__)


@dataclass
class Message:
    """单条对话消息"""
    role: str       # "user" | "assistant"
    content: str


@dataclass
class Conversation:
    """一次对话会话"""
    id: str
    messages: list[Message] = field(default_factory=list)
    summary: str = ""                  # 历史摘要（summary 模式）
    turn_count: int = 0                # 总轮数

    @property
    def history(self) -> list[Message]:
        """获取当前对话历史"""
        return self.messages

    def add_turn(self, user_msg: str, assistant_msg: str) -> None:
        self.messages.append(Message(role="user", content=user_msg))
        self.messages.append(Message(role="assistant", content=assistant_msg))
        self.turn_count += 1


class ConversationMemory:
    """多轮对话记忆管理器。

    用法:
        memory = ConversationMemory(config)
        conv = memory.get_or_create("session-123")

        # 获取上下文
        context = memory.get_context(conv)

        # 添加一轮对话
        memory.add_turn(conv, "user question", "assistant answer")
    """

    SUMMARY_PROMPT = (
        "Summarize the following conversation concisely, preserving key facts "
        "and technical details:\n\n{history}\n\nSummary:"
    )

    def __init__(self, config: MemoryConfig, llm_client=None):
        self.config = config
        self._llm = llm_client
        self._conversations: dict[str, Conversation] = {}

    @property
    def enabled(self) -> bool:
        return self.config.enabled

    def get_or_create(self, conversation_id: str) -> Conversation:
        """获取或创建会话"""
        if conversation_id not in self._conversations:
            self._conversations[conversation_id] = Conversation(id=conversation_id)
        return self._conversations[conversation_id]

    def get_context(self, conv: Conversation) -> str:
        """构建注入 Prompt 的对话上下文文本"""
        if not self.enabled or not conv.messages:
            return ""

        if self.config.type == "summary":
            return self._summary_context(conv)
        else:
            return self._buffer_context(conv)

    def _buffer_context(self, conv: Conversation) -> str:
        """滑动窗口：最近 N 轮"""
        max_msgs = self.config.max_turns * 2  # 每轮 = user + assistant
        recent = conv.messages[-max_msgs:]
        lines = []
        for msg in recent:
            role = "User" if msg.role == "user" else "Assistant"
            lines.append(f"{role}: {msg.content}")
        return "\n".join(lines)

    def _summary_context(self, conv: Conversation) -> str:
        """摘要 + 最近轮次"""
        parts = []
        if conv.summary:
            parts.append(f"[Previous conversation summary]\n{conv.summary}")

        # 最近 N 轮不压缩
        recent_turns = min(self.config.max_turns, 3)
        max_msgs = recent_turns * 2
        recent = conv.messages[-max_msgs:]
        if recent:
            lines = []
            for msg in recent:
                role = "User" if msg.role == "user" else "Assistant"
                lines.append(f"{role}: {msg.content}")
            parts.append("\n".join(lines))

        return "\n\n---\n\n".join(parts)

    def add_turn(self, conv: Conversation, user_msg: str, assistant_msg: str) -> None:
        """添加一轮对话，必要时触发摘要"""
        conv.add_turn(user_msg, assistant_msg)

        # 检查是否需要摘要压缩
        if (self.config.type == "summary"
                and conv.turn_count >= self.config.summary_trigger
                and self._llm):
            self._compress(conv)

    async def _compress(self, conv: Conversation) -> None:
        """压缩旧消息为摘要"""
        # 保留最近几轮，压缩更早的
        keep_turns = 2
        keep_msgs = keep_turns * 2
        old_msgs = conv.messages[:-keep_msgs] if len(conv.messages) > keep_msgs else []
        if not old_msgs:
            return

        history = "\n".join(
            f"{'User' if m.role == 'user' else 'Assistant'}: {m.content}"
            for m in old_msgs
        )
        prompt = self.SUMMARY_PROMPT.format(history=history)

        try:
            conv.summary = await self._llm.generate(
                prompt, temperature=0.1, max_tokens=512
            )
            # 移除旧消息，保留摘要
            conv.messages = conv.messages[-keep_msgs:]
            logger.info(f"对话 {conv.id} 已压缩，摘要 {len(conv.summary)} 字符")
        except Exception as e:
            logger.warning(f"对话压缩失败: {e}")

    def delete(self, conversation_id: str) -> None:
        """删除会话"""
        self._conversations.pop(conversation_id, None)

    def clear(self) -> None:
        """清空所有会话"""
        self._conversations.clear()
