"""测试文档摄取 —— 代码提取"""

import pytest
from core.ingestion import CodeExtractor


class TestCodeExtractor:
    """代码语义提取测试"""

    def test_extract_functions(self):
        """提取 Python 函数签名"""
        extractor = CodeExtractor()
        text = """
Here is a code example:

```python
def create_agent(tools: list, llm: BaseLLM) -> Agent:
    \"\"\"Create an agent with tools.\"\"\"
    return Agent(tools, llm)

async def ainvoke(self, input: dict) -> dict:
    return await self.chain.ainvoke(input)
```
"""
        meta = extractor.extract(text, "python")
        assert "create_agent(tools: list, llm: BaseLLM)" in meta.function_signatures
        assert "ainvoke(self, input: dict)" in meta.function_signatures

    def test_extract_classes(self):
        """提取类定义"""
        extractor = CodeExtractor()
        text = """
```python
class RunnablePassthrough(Runnable):
    \"\"\"Pass through inputs unchanged.\"\"\"
    pass

class MyCustomChain(Chain):
    def __init__(self):
        super().__init__()
```
"""
        meta = extractor.extract(text, "python")
        assert "RunnablePassthrough(Runnable)" in meta.class_definitions
        assert "MyCustomChain(Chain)" in meta.class_definitions

    def test_extract_api_endpoints(self):
        """提取 FastAPI 路由端点"""
        extractor = CodeExtractor()
        text = """
```python
@app.get("/items/{item_id}")
async def read_item(item_id: int):
    return {"item_id": item_id}

@router.post("/users/")
async def create_user(user: User):
    return user
```
"""
        meta = extractor.extract(text, "python")
        assert "/items/{item_id}" in meta.api_endpoints
        assert "/users/" in meta.api_endpoints

    def test_extract_empty(self):
        """空文本提取"""
        extractor = CodeExtractor()
        meta = extractor.extract("", "python")
        assert meta.function_signatures == []
        assert meta.class_definitions == []
        assert meta.api_endpoints == []

    def test_extract_no_code_blocks(self):
        """无代码块的纯文本"""
        extractor = CodeExtractor()
        text = "This is just plain text without any code blocks."
        meta = extractor.extract(text, "python")
        assert meta.function_signatures == []
        assert meta.class_definitions == []

    def test_ignore_non_python_blocks(self):
        """忽略非 Python 的代码块"""
        extractor = CodeExtractor()
        text = """
```javascript
function hello() {
    console.log("hello");
}
```

```python
def hello():
    print("hello")
```
"""
        meta = extractor.extract(text, "python")
        assert "hello()" in meta.function_signatures
        # JS 函数不应被提取
        assert "function hello()" not in meta.function_signatures
        assert "hello() {" not in meta.function_signatures
