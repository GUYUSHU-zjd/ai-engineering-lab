# app/tools/search_tool.py
from langchain.tools import BaseTool
from typing import Optional, Type
from pydantic import BaseModel, Field
# 使用相对导入
from ..services.search_service import search_service

class SearchQueryInput(BaseModel):
    """搜索查询输入参数"""
    query: str = Field(..., description="搜索关键词，用于获取最新的网络信息、新闻、技术文档等")

class SearchTool(BaseTool):
    name: str = "web_search"
    description: str = "搜索最新的网络信息，用于获取实时新闻、最新事件、技术文档、知识解答等。如果搜索功能未配置，会返回友好提示。"
    args_schema: Type[BaseModel] = SearchQueryInput

    def _run(self, query: str) -> str:
        """同步执行搜索"""
        try:
            # 检查搜索服务是否可用
            if not search_service.is_available:
                return "搜索功能当前不可用：未配置BOCHAI_API_KEY。系统仍可正常使用其他功能（天气查询、数学计算、时间查询、手写数字识别等）。"

            # 安全异步调用（兼容已有事件循环的上下文）
            import asyncio
            try:
                loop = asyncio.get_running_loop()
            except RuntimeError:
                result = asyncio.run(search_service.search(query, max_results=3))
            else:
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as pool:
                    future = pool.submit(asyncio.run, search_service.search(query, max_results=3))
                    result = future.result(timeout=15)
            
            if "error" in result:
                return f"搜索失败: {result['error']}"
            
            results = result.get("results", [])
            
            if not results:
                return "未找到相关搜索结果"
            
            # 格式化返回结果
            formatted_results = []
            for i, result in enumerate(results, 1):
                title = result.get('title', '无标题')
                snippet = result.get('snippet', '无摘要')
                url = result.get('url', '')
                site_name = result.get('site_name', '未知来源')
                
                formatted_result = f"{i}. {title}\n   来源: {site_name}\n   摘要: {snippet}"
                if url:
                    formatted_result += f"\n   链接: {url}"
                
                formatted_results.append(formatted_result)
            
            return "\n\n".join(formatted_results)
            
        except Exception as e:
            return f"搜索时出错：{str(e)}"

    async def _arun(self, query: str) -> str:
        """异步执行搜索"""
        try:
            # 检查搜索服务是否可用
            if not search_service.is_available:
                return "搜索功能当前不可用：未配置BOCHAI_API_KEY。系统仍可正常使用其他功能（天气查询、数学计算、时间查询、手写数字识别等）。"
            
            result = await search_service.search(query, max_results=3)
            
            if "error" in result:
                return f"搜索失败: {result['error']}"
            
            results = result.get("results", [])
            
            if not results:
                return "未找到相关搜索结果"
            
            # 格式化返回结果
            formatted_results = []
            for i, result in enumerate(results, 1):
                title = result.get('title', '无标题')
                snippet = result.get('snippet', '无摘要')
                url = result.get('url', '')
                site_name = result.get('site_name', '未知来源')
                
                formatted_result = f"{i}. {title}\n   来源: {site_name}\n   摘要: {snippet}"
                if url:
                    formatted_result += f"\n   链接: {url}"
                
                formatted_results.append(formatted_result)
            
            return "\n\n".join(formatted_results)
            
        except Exception as e:
            return f"搜索时出错：{str(e)}"

# 创建工具实例
search_tool = SearchTool()