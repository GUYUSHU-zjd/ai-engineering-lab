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
from app.tools.weather_tool import weather_tool  # 天气查询工具
from app.tools.search_tool import search_tool   # 网络搜索工具
from app.tools.math_tool import math_tool  # 添加数学工具
from app.tools.time_tool import time_tool  # 添加时间工具
from app.tools.digit_recognition_tool import digit_recognition_tool  # 添加手写数字识别工具
from app.core.config import settings

# 定义智能体状态
class AgentState(MessagesState):
    pass

# 工具列表
tools = [weather_tool, search_tool, math_tool, time_tool, digit_recognition_tool]

# 初始化LLM
llm = ChatOpenAI(
    openai_api_key=settings.ZHIPUAI_API_KEY,
    base_url=settings.ZHIPUAI_BASE_URL,
    model_name=settings.ZHIPUAI_MODEL,
    temperature=0.1,
    max_tokens=4096,
)

# 绑定工具到LLM
llm_with_tools = llm.bind_tools(tools)

# 定义节点函数
def call_model(state: AgentState):
    """调用模型进行推理"""
    response = llm_with_tools.invoke(state["messages"])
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
workflow.add_node("tools", ToolNode(tools))

# 添加边
workflow.add_edge(START, "agent")
workflow.add_conditional_edges(
    "agent",
    should_continue,
    {
        "tools": "tools",
        "__end__": END,
    },
)
workflow.add_edge("tools", "agent")

# 编译图
memory = MemorySaver()
graph = workflow.compile(checkpointer=memory)

class GraphAgent:
    """基于LangGraph的智能体"""
    
    def __init__(self):
        self.graph = graph
    
    async def run(self, query: str) -> str:
        """运行智能体对话"""
        try:
            # 构造输入
            config = {"configurable": {"thread_id": "1"}}
            input_messages = [HumanMessage(content=query)]
            
            # 执行图
            result = await self.graph.ainvoke({"messages": input_messages}, config)
            
            # 返回最后一条AI消息
            for message in reversed(result["messages"]):
                if isinstance(message, AIMessage):
                    return message.content
            
            return "抱歉，我没有理解您的问题。"
        except Exception as e:
            error_msg = f"智能体处理错误: {str(e)}"
            print(error_msg)
            # 如果智能体失败，尝试直接使用LLM回复
            try:
                from app.services.llm_service import llm_service
                return await llm_service.chat(query)
            except:
                return "抱歉，系统暂时无法处理您的请求，请稍后再试。"

# 创建单例实例
graph_agent = GraphAgent()