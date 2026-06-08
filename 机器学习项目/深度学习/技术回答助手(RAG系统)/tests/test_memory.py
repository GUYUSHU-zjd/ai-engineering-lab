"""测试多轮对话记忆"""

import pytest
from core.config import MemoryConfig
from core.memory import ConversationMemory, Conversation, Message


class TestConversation:
    def test_add_turn(self):
        conv = Conversation(id="test")
        conv.add_turn("What is LCEL?", "LCEL is LangChain Expression Language.")
        assert conv.turn_count == 1
        assert len(conv.messages) == 2

    def test_multiple_turns(self):
        conv = Conversation(id="test")
        for i in range(5):
            conv.add_turn(f"Q{i}", f"A{i}")
        assert conv.turn_count == 5
        assert len(conv.messages) == 10

    def test_summary_empty_initially(self):
        conv = Conversation(id="test")
        assert conv.summary == ""


class TestConversationMemory:
    def test_buffer_mode_context(self):
        config = MemoryConfig(type="buffer", max_turns=3)
        memory = ConversationMemory(config)

        conv = memory.get_or_create("session-1")
        for i in range(5):
            conv.add_turn(f"Question {i}", f"Answer {i}")

        context = memory.get_context(conv)
        # 只保留最近 3 轮（6 条消息）
        assert "Question 2" in context
        assert "Question 4" in context
        assert "Question 0" not in context  # 最早的被丢弃

    def test_buffer_empty(self):
        config = MemoryConfig(type="buffer")
        memory = ConversationMemory(config)
        conv = memory.get_or_create("empty")
        assert memory.get_context(conv) == ""

    def test_disabled_memory(self):
        config = MemoryConfig(enabled=False)
        memory = ConversationMemory(config)
        conv = memory.get_or_create("off")
        conv.add_turn("Hi", "Hello")
        assert memory.get_context(conv) == ""

    def test_get_or_create_reuses(self):
        config = MemoryConfig()
        memory = ConversationMemory(config)
        a = memory.get_or_create("s1")
        b = memory.get_or_create("s1")
        assert a is b

    def test_delete(self):
        config = MemoryConfig()
        memory = ConversationMemory(config)
        memory.get_or_create("s1")
        assert "s1" in memory._conversations
        memory.delete("s1")
        assert "s1" not in memory._conversations
