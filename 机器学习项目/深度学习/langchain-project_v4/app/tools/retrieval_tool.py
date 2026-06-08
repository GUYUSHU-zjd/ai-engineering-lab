"""
RAG 文档检索工具
为 LangChain Agent 提供从已上传文档中检索相关内容的能力
"""
from langchain.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field
from app.services.rag_service import rag_service
import logging

logger = logging.getLogger(__name__)


class RetrievalInput(BaseModel):
    query: str = Field(
        description="用于检索的关键词或问题，尽量匹配文档中的原文表述",
    )


class RetrievalTool(BaseTool):
    name: str = "retrieve_documents"
    description: str = (
        "从用户已上传的知识库文档中检索相关内容。"
        "当用户提到上传的文件、文档、知识库，或问'文档里讲了什么'、"
        "'根据上传的资料'、'查一下文档'、'文件里有没有提到'等问题时，"
        "必须先调用此工具获取文档片段，再基于片段回答。"
        "如果用户问题与已上传文档无关（如天气、计算），则不需要调用。"
    )
    args_schema: Type[BaseModel] = RetrievalInput

    def _run(self, query: str) -> str:
        """同步检索（LangGraph 异步图中会自动路由到 _arun）"""
        status = rag_service.get_status()
        if not status["indexed"]:
            return "知识库为空，请先上传文档。"
        try:
            import asyncio, concurrent.futures
            try:
                loop = asyncio.get_running_loop()
            except RuntimeError:
                return asyncio.run(self._retrieve(query))

            future = concurrent.futures.Future()
            def _run():
                try:
                    result = asyncio.run(self._retrieve(query))
                    future.set_result(result)
                except Exception as e:
                    future.set_exception(e)
            import threading
            t = threading.Thread(target=_run, daemon=True)
            t.start()
            return future.result(timeout=30)
        except Exception as e:
            logger.error(f"检索出错: {e}")
            return f"检索出错: {str(e)}"

    async def _arun(self, query: str) -> str:
        return await self._retrieve(query)

    async def _retrieve(self, query: str) -> str:
        status = rag_service.get_status()
        if not status["indexed"]:
            return "知识库为空，请先上传文档。"

        chunks = await rag_service.retrieve(query, top_k=5)
        if not chunks:
            return "未找到与查询相关的文档内容，请尝试换一种问法。"

        lines = [f"从 {len(status['files'])} 个文档中检索到 {len(chunks)} 个相关片段：\n"]
        for i, chunk in enumerate(chunks, 1):
            display = chunk[:500] + "..." if len(chunk) > 500 else chunk
            lines.append(f"\n--- 片段 {i} ---\n{display}")
        return "\n".join(lines)


retrieval_tool = RetrievalTool()
