"""
快速测试路由注册的脚本
"""
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.main import app

def print_routes():
    """打印所有注册的路由"""
    print("=" * 80)
    print("已注册的路由列表")
    print("=" * 80)
    
    for route in app.routes:
        if hasattr(route, 'path') and hasattr(route, 'methods'):
            methods = ', '.join(route.methods - {'HEAD', 'OPTIONS'})
            if methods:  # 只显示有实际方法的路线
                print(f"{methods:10s} {route.path}")
    
    print("=" * 80)
    print(f"总路由数: {len([r for r in app.routes if hasattr(r, 'methods')])}")
    print("=" * 80)

if __name__ == "__main__":
    print_routes()
