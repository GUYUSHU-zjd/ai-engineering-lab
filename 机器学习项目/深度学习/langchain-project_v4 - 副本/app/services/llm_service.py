# app/services/llm_service.py
import sys
import os
import asyncio
import time
import hashlib
import logging
from typing import Optional, Dict

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from app.core.config import settings

logger = logging.getLogger(__name__)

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
        
        # 限流控制配置
        self.max_retries = 3  # 最大重试次数
        self.base_delay = 1.0  # 基础延迟时间（秒）
        self.request_timestamps = []  # 记录请求时间戳
        self.min_request_interval = 2.0  # 最小请求间隔（秒），避免过于频繁
        
        # 响应缓存（短期缓存，5分钟有效期）
        self.cache: Dict[str, dict] = {}
        self.cache_ttl = 300  # 缓存有效期（秒）
    
    def _get_cache_key(self, message: str) -> str:
        """生成消息的缓存键"""
        return hashlib.md5(message.encode('utf-8')).hexdigest()
    
    def _get_cached_response(self, cache_key: str) -> Optional[str]:
        """从缓存中获取响应"""
        if cache_key in self.cache:
            cached_data = self.cache[cache_key]
            if time.time() - cached_data['timestamp'] < self.cache_ttl:
                logger.info("使用缓存响应（节省API调用）")
                return cached_data['response']
            else:
                # 缓存过期，删除
                del self.cache[cache_key]
        return None
    
    def _cache_response(self, cache_key: str, response: str):
        """缓存响应"""
        self.cache[cache_key] = {
            'response': response,
            'timestamp': time.time()
        }
        # 清理过期的缓存（保持缓存大小合理）
        if len(self.cache) > 100:
            oldest_keys = sorted(self.cache.keys(), key=lambda k: self.cache[k]['timestamp'])[:10]
            for key in oldest_keys:
                del self.cache[key]
    
    def _check_rate_limit(self):
        """检查并控制请求频率"""
        current_time = time.time()
        
        # 清理超过1分钟的旧记录
        self.request_timestamps = [
            ts for ts in self.request_timestamps 
            if current_time - ts < 60
        ]
        
        # 如果最近请求太频繁，等待一下
        if len(self.request_timestamps) > 0:
            last_request_time = self.request_timestamps[-1]
            time_since_last = current_time - last_request_time
            
            if time_since_last < self.min_request_interval:
                wait_time = self.min_request_interval - time_since_last
                logger.info(f"限流控制：等待 {wait_time:.2f} 秒以避免过于频繁的请求")
                time.sleep(wait_time)
        
        # 记录当前请求时间
        self.request_timestamps.append(time.time())
    
    async def chat(self, message: str, retry_count: int = 0) -> str:
        """与LLM对话，带重试、限流控制和缓存"""
        try:
            # 先检查缓存
            cache_key = self._get_cache_key(message)
            cached_response = self._get_cached_response(cache_key)
            if cached_response:
                return cached_response
            
            # 检查请求频率
            self._check_rate_limit()
            
            response = await self.llm.ainvoke([HumanMessage(content=message)])
            result = response.content
            
            # 缓存成功的响应
            self._cache_response(cache_key, result)
            
            return result
            
        except Exception as e:
            error_message = str(e)
            
            # 判断是否为速率限制错误
            is_rate_limit = "429" in error_message or "1305" in error_message or "访问量过大" in error_message
            
            if is_rate_limit and retry_count < self.max_retries:
                # 指数退避策略：第1次等1秒，第2次等3秒，第3次等5秒
                delay = self.base_delay * (2 ** retry_count) + retry_count
                
                logger.warning(f"检测到速率限制错误（429），第 {retry_count + 1}/{self.max_retries} 次重试")
                logger.info(f"   等待 {delay} 秒后重试...")
                
                # 等待指定时间
                await asyncio.sleep(delay)
                
                # 递归重试
                return await self.chat(message, retry_count + 1)
            
            elif is_rate_limit:
                # 重试次数用尽，返回友好提示
                logger.error(f"已达到最大重试次数（{self.max_retries}次），API仍被限流")
                return (
                    "抱歉，由于当前AI服务访问量较大，暂时无法为您提供回答。\n"
                    "建议您：\n"
                    "1. 稍等片刻后再次尝试\n"
                    "2. 简化您的问题描述\n"
                    "3. 或者我可以基于已有知识为您提供帮助"
                )
            
            else:
                # 其他错误，直接返回
                logger.error(f"LLM调用失败：{error_message}")
                return f"抱歉，处理您的请求时出现了问题：{str(e)}"

# 创建单例实例
llm_service = LLMService()
