# app/agents/weather_agent_graph.py
import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from typing import Annotated, Literal, TypedDict
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

# 定义智能体状态
class AgentState(MessagesState):
    pass

def build_tools():
    """
    根据配置动态构建可用工具列表
    
    设计原则：
    1. LLM对话是核心功能，始终可用
    2. 外部工具（天气、搜索等）是增强功能，按需加载
    3. 工具不可用时，LLM使用自身知识回答
    """
    tools = []
    unavailable_tools = []
    
    # 1. 数学计算工具 - 无需外部API，始终可用
    try:
        from app.tools.math_tool import math_tool
        tools.append(math_tool)
        logger.info("✓ 数学计算工具已加载")
    except Exception as e:
        logger.error(f"✗ 数学计算工具加载失败: {e}")
    
    # 2. 时间查询工具 - 无需外部API，始终可用
    try:
        from app.tools.time_tool import time_tool
        tools.append(time_tool)
        logger.info("✓ 时间查询工具已加载")
    except Exception as e:
        logger.error(f"✗ 时间查询工具加载失败: {e}")
    
    # 3. 手写数字识别工具 - 需要模型文件
    try:
        from app.tools.digit_recognition_tool import digit_recognition_tool
        from app.models.digit_recognition_model import get_digit_recognition_model
        
        model = get_digit_recognition_model()
        if hasattr(model, 'model_loaded') and model.model_loaded:
            tools.append(digit_recognition_tool)
            logger.info("✓ 手写数字识别工具已加载")
        else:
            unavailable_tools.append("手写数字识别（模型文件未找到）")
            logger.warning("⚠ 手写数字识别工具不可用：模型文件未找到")
    except Exception as e:
        unavailable_tools.append(f"手写数字识别（{str(e)}）")
        logger.warning(f"⚠ 手写数字识别工具加载失败: {e}")
    
    # 4. 天气查询工具 - 需要QWEATHER_API_KEY
    try:
        from app.tools.weather_tool import weather_tool
        from app.services.weather_service import weather_service
        
        if weather_service.api_key:
            tools.append(weather_tool)
            logger.info("✓ 天气查询工具已加载")
        else:
            unavailable_tools.append("天气查询（QWEATHER_API_KEY未配置）")
            logger.warning("⚠ 天气查询工具不可用：QWEATHER_API_KEY未配置")
    except Exception as e:
        unavailable_tools.append(f"天气查询（{str(e)}）")
        logger.warning(f"⚠ 天气查询工具加载失败: {e}")
    
    # 5. 网络搜索工具 - 需要BOCHAI_API_KEY
    try:
        from app.tools.search_tool import search_tool
        from app.services.search_service import search_service

        if search_service.is_available:
            tools.append(search_tool)
            logger.info("✓ 网络搜索工具已加载")
        else:
            unavailable_tools.append("网络搜索（BOCHAI_API_KEY未配置）")
            logger.warning("⚠ 网络搜索工具不可用：BOCHAI_API_KEY未配置")
    except Exception as e:
        unavailable_tools.append(f"网络搜索（{str(e)}）")
        logger.warning(f"⚠ 网络搜索工具加载失败: {e}")

    # 6. 销售预测工具 - 需要模型文件
    try:
        from app.tools.sales_prediction_tool import sales_prediction_tool
        from app.models.sales_prediction_model import get_sales_prediction_model

        model = get_sales_prediction_model()
        if hasattr(model, 'model_loaded') and model.model_loaded:
            tools.append(sales_prediction_tool)
            logger.info("✓ 销售预测工具已加载")
        else:
            unavailable_tools.append("销售预测（模型文件未找到）")
            logger.warning("⚠ 销售预测工具不可用：模型文件未找到")
    except Exception as e:
        unavailable_tools.append(f"销售预测（{str(e)}）")
        logger.warning(f"⚠ 销售预测工具加载失败: {e}")

    # 7. RAG 文档检索工具 - 需要 FAISS 索引
    try:
        from app.tools.retrieval_tool import retrieval_tool
        from app.services.rag_service import rag_service

        tools.append(retrieval_tool)
        status = rag_service.get_status()
        if status["indexed"]:
            logger.info(f"✓ RAG 文档检索工具已加载（{status['total_chunks']} 个片段）")
        else:
            logger.info("✓ RAG 文档检索工具已加载（暂无索引，等待文档上传）")
    except Exception as e:
        unavailable_tools.append(f"RAG 文档检索（{str(e)}）")
        logger.warning(f"⚠ RAG 文档检索工具加载失败: {e}")

    # 打印工具加载总结
    logger.info(f"\n{'='*60}")
    logger.info(f"工具加载完成统计:")
    logger.info(f"  ✓ 可用工具: {len(tools)} 个")
    if unavailable_tools:
        logger.info(f"  ⚠ 不可用工具: {len(unavailable_tools)} 个")
        for tool_name in unavailable_tools:
            logger.info(f"    - {tool_name}")
    logger.info(f"  💡 LLM对话功能始终可用，工具不可用时将使用LLM自身知识回答")
    logger.info(f"{'='*60}\n")
    
    return tools

# 获取工具列表
tools = build_tools()

# 初始化LLM - 这是核心功能，必须成功
try:
    llm = ChatOpenAI(
        openai_api_key=settings.ZHIPUAI_API_KEY,
        base_url=settings.ZHIPUAI_BASE_URL,
        model_name=settings.ZHIPUAI_MODEL,
        temperature=0.1,
        max_tokens=4096,
    )
    logger.info("✓ LLM（智谱AI）初始化成功 - 核心对话功能就绪")
except Exception as e:
    logger.error(f"✗ LLM初始化失败: {e}")
    logger.error("致命错误：LLM是对话系统的核心，无法继续运行")
    raise

# 绑定工具到LLM（如果没有任何工具，也能正常工作）
if tools:
    llm_with_tools = llm.bind_tools(tools)
    logger.info(f"✓ 已绑定 {len(tools)} 个工具到LLM")
else:
    llm_with_tools = llm
    logger.warning("⚠ 没有可用工具，LLM将仅使用自身知识进行对话")

# 定义节点函数
async def call_model(state: AgentState):
    """调用模型进行推理（async，支持流式）"""
    response = await llm_with_tools.ainvoke(state["messages"])
    return {"messages": [response]}

def should_continue(state: AgentState) -> Literal["tools", "__end__"]:
    """决定是否继续执行工具"""
    messages = state['messages']
    last_message = messages[-1]
    # 如果最后一条消息有工具调用，则继续执行工具
    if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
        return "tools"
    # 否则结束
    return "__end__"

# 创建图
workflow = StateGraph(AgentState)

# 添加节点
workflow.add_node("agent", call_model)

# 只有在有工具时才添加工具节点
if tools:
    workflow.add_node("tools", ToolNode(tools))
    workflow.add_conditional_edges(
        "agent",
        should_continue,
        {
            "tools": "tools",
            "__end__": END,
        },
    )
    workflow.add_edge("tools", "agent")
else:
    # 没有工具时，直接从agent到end
    workflow.add_edge("agent", END)

workflow.add_edge(START, "agent")

# 编译图
memory = MemorySaver()
graph = workflow.compile(checkpointer=memory)

class GraphAgent:
    """基于LangGraph的智能体"""

    def __init__(self):
        self.graph = graph
        self.available_tools_count = len(tools)

    async def stream(self, query: str, thread_id: str = "1"):
        """
        流式运行智能体对话，逐 token 产出

        Yields:
            dict: {"type": "token", "content": "..."}
                  或 {"type": "tool_start", "tool": "..."}
                  或 {"type": "tool_end", "tool": "..."}
                  或 {"type": "error", "content": "..."}
                  或 {"type": "done"}
        """
        config = {"configurable": {"thread_id": thread_id}}

        # 构建输入消息：当知识库有文档时，引导 LLM 优先检索
        from app.services.rag_service import rag_service
        rag_status = rag_service.get_status()
        messages = [HumanMessage(content=query)]
        if rag_status["indexed"]:
            from langchain_core.messages import SystemMessage
            file_list = "、".join(rag_status["files"].keys())
            sys_msg = SystemMessage(content=(
                f"知识库中已上传以下文档：{file_list}。"
                "当用户的问题涉及这些文档的内容时，你必须先调用 retrieve_documents 工具检索，"
                "然后基于检索结果回答。禁止在未检索的情况下猜测文档内容。"
                "如果用户问题与文档无关（如天气、计算），则正常使用其他工具或直接回答。"
            ))
            messages.insert(0, sys_msg)

        try:
            token_count = 0

            async for event in self.graph.astream_events(
                {"messages": messages}, config, version="v2"
            ):
                kind = event.get("event")

                # LLM 流式输出 token
                if kind == "on_chat_model_stream":
                    chunk = event["data"]["chunk"]
                    content = getattr(chunk, "content", None)
                    if content:
                        token_count += 1
                        yield {"type": "token", "content": content}

                # 工具调用开始
                elif kind == "on_tool_start":
                    tool_name = event.get("name", "unknown")
                    yield {"type": "tool_start", "tool": tool_name}

                # 工具调用结束
                elif kind == "on_tool_end":
                    tool_name = event.get("name", "unknown")
                    yield {"type": "tool_end", "tool": tool_name}

            # 兜底：如果流式没有产出任何 token（LLM 不支持流式），用最终结果
            if token_count == 0:
                result = await self.graph.ainvoke({"messages": messages}, config)
                for message in reversed(result["messages"]):
                    if isinstance(message, AIMessage) and message.content:
                        yield {"type": "token", "content": message.content}
                        break

            yield {"type": "done"}

        except Exception as e:
            logger.error(f"流式处理错误: {e}")
            # 降级策略：直接使用 LLM 流式回复
            try:
                logger.info("使用降级策略：直接调用LLM流式对话")
                async for chunk in llm.astream(query):
                    content = getattr(chunk, "content", None)
                    if content:
                        yield {"type": "token", "content": content}
                yield {"type": "done"}
            except Exception as fallback_error:
                logger.error(f"降级策略也失败: {fallback_error}")
                yield {"type": "error", "content": "抱歉，系统暂时无法处理您的请求，请稍后再试。"}
                yield {"type": "done"}

    async def run(self, query: str) -> str:
        try:
            config = {"configurable": {"thread_id": "1"}}
            from app.services.rag_service import rag_service
            rag_status = rag_service.get_status()
            messages = [HumanMessage(content=query)]
            if rag_status["indexed"]:
                from langchain_core.messages import SystemMessage
                file_list = "、".join(rag_status["files"].keys())
                messages.insert(0, SystemMessage(content=(
                    f"知识库中已上传以下文档：{file_list}。"
                    "当用户的问题涉及这些文档的内容时，你必须先调用 retrieve_documents 工具检索，"
                    "然后基于检索结果回答。禁止在未检索的情况下猜测文档内容。"
                )))

            result = await self.graph.ainvoke({"messages": messages}, config)
            
            # 返回最后一条AI消息
            for message in reversed(result["messages"]):
                if isinstance(message, AIMessage):
                    return message.content
            
            return "抱歉，我没有理解您的问题。"
        except Exception as e:
            error_msg = f"智能体处理错误: {str(e)}"
            logger.error(error_msg)
            
            # 降级策略：直接使用LLM回复，不经过工具
            try:
                logger.info("使用降级策略：直接调用LLM进行对话")
                direct_response = await llm.ainvoke(query)
                return direct_response.content
            except Exception as fallback_error:
                logger.error(f"降级策略也失败: {fallback_error}")
                return "抱歉，系统暂时无法处理您的请求，请稍后再试。"

# 创建单例实例
graph_agent = GraphAgent()