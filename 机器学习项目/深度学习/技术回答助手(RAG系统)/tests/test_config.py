"""测试配置模型"""

from pathlib import Path
import tempfile
import pytest
from core.config import DomainConfig, ChunkStrategy, LLMProvider


class TestDomainConfig:
    """DomainConfig 单元测试"""

    def test_from_yaml_basic(self):
        """测试从 YAML 加载基本配置"""
        with tempfile.TemporaryDirectory() as tmp:
            yaml_content = """
domain:
  id: test-domain
  name: Test Domain
  description: A test domain
  icon: "🧪"
  version: "1.0.0"

documents:
  paths:
    - documents/*.md
  chunk_strategy: parent_child
  child_size: 512
  parent_size: 2048

embedding:
  provider: huggingface
  model: BAAI/bge-large-en-v1.5
  dimension: 1024

vector_store:
  url: http://localhost:6333
  collection: test_kb

retrieval:
  top_k: 20
  final_k: 5
  hybrid_enabled: true
  fusion_method: rrf

generation:
  provider: deepseek
  model: deepseek-chat

cache:
  enabled: true
  redis_url: redis://localhost:6379/0
"""
            yaml_path = Path(tmp) / "config.yaml"
            yaml_path.write_text(yaml_content, encoding="utf-8")

            config = DomainConfig.from_yaml(yaml_path)

            assert config.domain.id == "test-domain"
            assert config.domain.name == "Test Domain"
            assert config.documents.chunk_strategy == ChunkStrategy.PARENT_CHILD
            assert config.embedding.model == "BAAI/bge-large-en-v1.5"
            assert config.retrieval.fusion_method == "rrf"
            assert config.generation.provider == LLMProvider.DEEPSEEK
            assert config.cache.enabled is True

    def test_domain_dir_set(self):
        """测试 domain_dir 自动设置"""
        with tempfile.TemporaryDirectory() as tmp:
            yaml_content = """
domain:
  id: test
  name: Test
"""
            yaml_path = Path(tmp) / "config.yaml"
            yaml_path.write_text(yaml_content, encoding="utf-8")

            config = DomainConfig.from_yaml(yaml_path)
            assert config.domain_dir == Path(tmp).resolve()

    def test_defaults(self):
        """测试默认值"""
        with tempfile.TemporaryDirectory() as tmp:
            yaml_content = """
domain:
  id: test
  name: Test
"""
            yaml_path = Path(tmp) / "config.yaml"
            yaml_path.write_text(yaml_content, encoding="utf-8")

            config = DomainConfig.from_yaml(yaml_path)

            # 默认值应该生效
            assert config.documents.child_size == 512
            assert config.documents.parent_size == 2048
            assert config.retrieval.top_k == 20
            assert config.retrieval.final_k == 5
            assert config.generation.temperature == 0.1
            assert config.cache.similarity_threshold == 0.92

    def test_collection_name(self):
        """测试 collection_name 属性"""
        with tempfile.TemporaryDirectory() as tmp:
            yaml_content = """
domain:
  id: test
  name: Test
vector_store:
  collection: my_special_kb
"""
            yaml_path = Path(tmp) / "config.yaml"
            yaml_path.write_text(yaml_content, encoding="utf-8")

            config = DomainConfig.from_yaml(yaml_path)
            assert config.collection_name == "my_special_kb"

    def test_load_keywords(self):
        """测试关键词加载"""
        with tempfile.TemporaryDirectory() as tmp:
            # 写入配置
            yaml_content = """
domain:
  id: test
  name: Test
"""
            yaml_path = Path(tmp) / "config.yaml"
            yaml_path.write_text(yaml_content, encoding="utf-8")

            # 写入关键词文件
            keywords_path = Path(tmp) / "keywords.txt"
            keywords_path.write_text(
                "# comment line\nkeyword1\nkeyword2\n\n# another comment\nkeyword3\n",
                encoding="utf-8",
            )

            config = DomainConfig.from_yaml(yaml_path)
            keywords = config.load_keywords()

            assert keywords == ["keyword1", "keyword2", "keyword3"]
            assert "# comment line" not in keywords

    def test_resolve_prompt_none(self):
        """测试 resolve_prompt 空路径"""
        with tempfile.TemporaryDirectory() as tmp:
            yaml_content = """
domain:
  id: test
  name: Test
"""
            yaml_path = Path(tmp) / "config.yaml"
            yaml_path.write_text(yaml_content, encoding="utf-8")

            config = DomainConfig.from_yaml(yaml_path)
            result = config.resolve_prompt(None)
            assert result is None
