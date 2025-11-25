# app/services/llm_service.py
import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage
from app.core.config import settings

class LLMService:
    def __init__(self):
        # 使用智谱AI，兼容OpenAI接口
        self.llm = ChatOpenAI(
            openai_api_key=settings.ZHIPUAI_API_KEY,
            base_url=settings.ZHIPUAI_BASE_URL,
            model_name=settings.ZHIPUAI_MODEL,
            temperature=0.1,
            max_tokens=4096,  # 增加最大输出长度
        )
    
    async def chat(self, message: str) -> str:
        """与LLM对话"""
        try:
            response = await self.llm.ainvoke([HumanMessage(content=message)])
            return response.content
        except Exception as e:
            return f"抱歉，处理您的请求时出现了问题：{str(e)}"

# 创建单例实例
llm_service = LLMService()