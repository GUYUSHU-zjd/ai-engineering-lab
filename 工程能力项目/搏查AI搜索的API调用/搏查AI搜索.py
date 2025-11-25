import os
import json
import requests
from dotenv import load_dotenv
from typing import Dict, Any, Optional

class SafeBochaiSearch:
    """安全高效的搏查AI搜索客户端"""
    
    def __init__(self):
        load_dotenv()
        self.api_key = os.getenv('BOCHAI_API_KEY')
        self.api_url = os.getenv('BOCHAI_API_URL', 'https://api.bochaai.com/v1/web-search')
        
        if not self.api_key:
            raise ValueError("请在.env文件中设置BOCHAI_API_KEY")
        
        self.headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
    
    def _safe_request(self, payload: Dict) -> Optional[Dict]:
        """安全的API请求处理"""
        try:
            response = requests.post(
                self.api_url,
                headers=self.headers,
                data=json.dumps(payload),
                timeout=15
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"❌ 请求失败: {e}")
            return None
    
    def search(self, query: str, max_results: int = 5) -> Optional[Dict]:
        """执行搜索"""
        if not query or len(query.strip()) < 2:
            print("⚠️  搜索词太短，请输入至少2个字符")
            return None
        
        if len(query) > 200:
            query = query[:200]  # 限制查询长度
        
        payload = {
            "query": query.strip(),
            "freshness": "noLimit",
            "summary": True,
            "count": min(max_results, 10)  # API限制最大50，这里保守用10
        }
        
        result = self._safe_request(payload)
        
        if not result or result.get('code') != 200:
            error_msg = result.get('message', '未知错误') if result else '无响应'
            print(f"❌ 搜索失败: {error_msg}")
            return None
        
        return result
    
    def display_results(self, result: Dict) -> None:
        """简洁显示搜索结果"""
        data = result.get('data', {})
        web_pages = data.get('webPages', {})
        results = web_pages.get('value', [])
        
        if not results:
            print("🔍 未找到相关结果")
            return
        
        print(f"📊 找到 {len(results)} 个结果:")
        print("-" * 50)
        
        for i, item in enumerate(results, 1):
            print(f"{i}. {item.get('name', '无标题')}")
            print(f"   🔗 {item.get('url', '')}")
            print(f"   📝 {item.get('snippet', '无摘要')[:100]}...")
            
            date = item.get('datePublished')
            if date:
                print(f"   ⏰ {date[:10]}")
            print()


def main():
    """主对话循环"""
    print("🔍 搏查AI搜索对话模式")
    print("输入搜索内容开始搜索，输入 'quit' 或 '退出' 结束程序")
    print("=" * 50)
    
    try:
        search_client = SafeBochaiSearch()
    except Exception as e:
        print(f"❌ 初始化失败: {e}")
        return
    
    while True:
        try:
            user_input = input("\n🎯 请输入搜索内容: ").strip()
            
            if user_input.lower() in ['quit', '退出', 'exit', 'q']:
                print("👋 感谢使用，再见！")
                break
            
            if not user_input:
                continue
            
            print("⏳ 搜索中...")
            result = search_client.search(user_input)
            
            if result:
                search_client.display_results(result)
            else:
                print("⚠️  搜索无结果，请尝试其他关键词")
                
        except KeyboardInterrupt:
            print("\n👋 用户中断，程序结束")
            break
        except Exception as e:
            print(f"❌ 发生错误: {e}")


if __name__ == "__main__":
    main()