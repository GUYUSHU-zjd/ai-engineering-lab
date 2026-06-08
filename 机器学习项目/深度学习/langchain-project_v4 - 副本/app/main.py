import sys
import os
import logging

# 将项目根目录添加到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
sys.path.insert(0, project_root)

from app.core.config import settings

# 在应用入口统一配置日志
logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from app.api.endpoints import router
from app.core.config import settings

# 创建FastAPI应用
app = FastAPI(
    title="智能助手API",
    description="基于LangChain和智谱AI的智能天气查询系统。提供天气查询、网络搜索和智能对话功能的API服务。",
    version=settings.APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# 直接添加CORS中间件（修复版本）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应限制为具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载API路由
app.include_router(router, prefix=settings.API_PREFIX)

# 挂载静态文件（使用绝对路径，不依赖 CWD）
_static_dir = os.path.join(project_root, "app", "static")
app.mount("/static", StaticFiles(directory=_static_dir), name="static")

@app.get("/",
         summary="首页",
         description="返回聊天页面")
async def read_index():
    """返回聊天页面"""
    return FileResponse(os.path.join(project_root, 'app', 'static', 'html', 'index.html'))

@app.get("/settings",
         summary="设置页面",
         description="返回设置页面")
async def read_settings():
    """返回设置页面"""
    return FileResponse(os.path.join(project_root, 'app', 'static', 'html', 'settings.html'))

@app.get("/models",
         summary="模型可视化页面",
         description="返回模型可视化页面")
async def read_models():
    """返回模型可视化页面"""
    return FileResponse(os.path.join(project_root, 'app', 'static', 'html', 'models.html'))

@app.get("/info",
         summary="API信息",
         description="返回API基本信息和端点列表")
async def api_info():
    """API信息端点"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "description": "基于LangChain和智谱AI的天气查询系统",
        "debug_mode": settings.DEBUG,
        "api_versions": {
            "v1": {
                "prefix": f"{settings.API_PREFIX}/v1",
                "endpoints": {
                    "chat": f"{settings.API_PREFIX}/v1/chat",
                    "weather": f"{settings.API_PREFIX}/v1/weather",
                    "health": f"{settings.API_PREFIX}/v1/health",
                    "tools_status": f"{settings.API_PREFIX}/v1/tools/status",
                    "digit_recognition": f"{settings.API_PREFIX}/v1/digit-recognition/predict",
                    "sales_prediction": f"{settings.API_PREFIX}/v1/sales-prediction/predict"
                }
            }
        },
        "docs": {
            "swagger": "/docs",
            "redoc": "/redoc",
            "openapi": "/openapi.json"
        }
    }

# API版本信息端点
@app.get("/api/versions",
         summary="API版本信息",
         description="返回支持的API版本列表")
async def api_versions():
    """API版本信息端点"""
    return {
        "versions": [
            {
                "version": "v1",
                "status": "stable",
                "release_date": "2025-10-01",
                "prefix": f"{settings.API_PREFIX}/v1",
                "endpoints": [
                    "/chat",
                    "/weather",
                    "/health"
                ]
            }
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app, 
        host=settings.API_HOST, 
        port=settings.API_PORT,
        reload=settings.DEBUG
    )