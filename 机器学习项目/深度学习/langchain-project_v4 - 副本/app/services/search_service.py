# app/services/search_service.py
"""
异步搜索服务
集成博查AI搜索API，提供网页搜索和内容摘要功能
支持优雅降级：当API不可用时返回友好提示
"""

import logging
import json
import asyncio
from typing import Dict, Any, Optional, List
import httpx
from app.core.config import settings
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class SearchService:
    """异步搜索服务，增强错误处理和性能"""
    
    def __init__(self):
        self.api_key = settings.BOCHAI_API_KEY
        self.api_url = settings.BOCHAI_API_URL
        
        # 检查API密钥是否配置
        if not self.api_key:
            logger.warning("未配置BOCHAI_API_KEY，搜索功能将不可用")
            self.is_available = False
        else:
            self.is_available = True
            self.headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
        
        self.cache: Dict[str, Dict] = {}
        self.cache_ttl = settings.SEARCH_CACHE_TTL
        logger.info(f"搜索服务初始化完成，可用状态: {self.is_available}")
    
    async def _safe_request(self, payload: Dict) -> Optional[Dict]:
        """异步安全的API请求处理"""
        # 如果API密钥未配置，直接返回错误
        if not self.is_available:
            return {"error": "搜索功能未配置，请在.env文件中设置BOCHAI_API_KEY"}
        
        cache_key = json.dumps(payload, sort_keys=True)
        # 检查缓存是否存在且未过期
        if cache_key in self.cache:
            cached_item = self.cache[cache_key]
            if datetime.now() - cached_item['timestamp'] < timedelta(seconds=self.cache_ttl):
                logger.debug("搜索缓存命中")
                return {"data": {"webPages": {"value": cached_item['results']}}}
            else:
                # 缓存过期，删除它
                del self.cache[cache_key]
        
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.post(
                    self.api_url,
                    headers=self.headers,
                    json=payload
                )
                response.raise_for_status()
                result = response.json()
                
                # 缓存成功结果
                if result.get('code') == 200:
                    formatted_results = self._format_results(result)
                    self.cache[cache_key] = {
                        'results': formatted_results,
                        'timestamp': datetime.now()
                    }
                    
                return result
                
        except httpx.TimeoutException:
            logger.error("搜索请求超时")
            return {"error": "搜索请求超时，请稍后重试"}
        except httpx.ConnectError:
            logger.error("搜索连接错误")
            return {"error": "网络连接错误，请检查网络连接"}
        except httpx.HTTPStatusError as e:
            status_code = e.response.status_code
            if status_code == 401:
                logger.error("API密钥无效")
                return {"error": "API密钥无效，请检查BOCHAI_API_KEY配置"}
            elif status_code == 403:
                logger.error("账户余额不足")
                return {"error": "账户余额不足，请充值"}
            elif status_code == 429:
                logger.error("请求频率超限")
                return {"error": "请求频率超限，请稍后重试"}
            else:
                logger.error(f"HTTP错误: {status_code}")
                return {"error": f"HTTP错误: {status_code}"}
        except Exception as e:
            logger.error(f"搜索请求异常: {str(e)}")
            return {"error": f"搜索请求异常: {str(e)}"}
    
    async def search(self, query: str, max_results: int = 5) -> Dict:
        """异步执行搜索"""
        if not query or len(query.strip()) < 2:
            return {"error": "搜索词太短，请输入至少2个字符"}
        
        if len(query) > 200:
            query = query[:200]
            logger.warning(f"搜索词过长，已截断: {query}")
        
        payload = {
            "query": query.strip(),
            "freshness": "noLimit",
            "summary": True,
            "count": min(max_results, 10)
        }
        
        result = await self._safe_request(payload)
        
        if isinstance(result, dict) and "error" in result:
            return result
        
        if not result or result.get('code') != 200:
            error_msg = result.get('message', '未知错误') if result else '无响应'
            logger.error(f"搜索API返回错误: {error_msg}")
            # 修复返回值类型不一致的问题
            return {"error": f"搜索失败: {error_msg}"}
        
        return {"results": self._format_results(result)}
    
    def _format_results(self, result: Dict) -> List[Dict]:
        """格式化搜索结果"""
        data = result.get('data', {})
        web_pages = data.get('webPages', {})
        results = web_pages.get('value', [])
        
        if not results:
            return []
        
        formatted_results = []
        for item in results:
            formatted_result = {
                "title": item.get('name', '无标题'),
                "url": item.get('url', ''),
                "display_url": item.get('displayUrl', ''),
                "snippet": item.get('snippet', '无摘要'),
                "summary": item.get('summary', ''),
                "site_name": item.get('siteName', '未知网站'),
                "site_icon": item.get('siteIcon', ''),
                "date_published": item.get('datePublished', ''),
                "date_last_crawled": item.get('dateLastCrawled', '')
            }
            formatted_results.append(formatted_result)
        
        return formatted_results
    
    async def search_with_fallback(self, query: str, max_results: int = 5) -> List[Dict]:
        """带备用方案的异步搜索"""
        result = await self.search(query, max_results)
        
        if "error" not in result and result.get("results"):
            return result["results"]
        
        logger.warning(f"搜索失败，使用备用方案: {query}")
        return [{
            "title": "搜索服务提示",
            "snippet": "博查AI搜索暂时不可用，请检查网络连接或API配置",
            "site_name": "系统提示"
        }]

# 延迟实例化
def get_search_service() -> SearchService:
    return SearchService()

# 创建全局实例
search_service = get_search_service()