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

# React SPA 构建目录
_react_dir = os.path.join(project_root, "app", "static-react")
_legacy_static = os.path.join(project_root, "app", "static")

# 挂载 React 构建的静态资源（JS/CSS/图片等）
if os.path.isdir(os.path.join(_react_dir, "assets")):
    app.mount("/assets", StaticFiles(directory=os.path.join(_react_dir, "assets")), name="react-assets")

# 保留旧版静态资源兼容
if os.path.isdir(_legacy_static):
    app.mount("/static", StaticFiles(directory=_legacy_static), name="static")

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
                    "sales_prediction": f"{settings.API_PREFIX}/v1/sales-prediction/predict",
                    "documents_upload": f"{settings.API_PREFIX}/v1/documents/upload",
                    "documents_status": f"{settings.API_PREFIX}/v1/documents/status"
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

# React SPA 兜底路由 — 所有非 API 路径返回 index.html
_spa_index = os.path.join(_react_dir, "index.html")
_use_spa = os.path.isfile(_spa_index)

if _use_spa:
    @app.get("/{full_path:path}")
    async def spa_fallback(full_path: str):
        """React SPA — 所有非 API 路径返回 index.html（React Router 接管路由）"""
        # 已匹配的 API / assets / static 路由不会到达这里
        if full_path.startswith("api/") or full_path.startswith("assets/") or full_path.startswith("static/"):
            from fastapi import HTTPException
            raise HTTPException(status_code=404)
        return FileResponse(_spa_index)
else:
    # React 未构建时的旧版兼容路由
    @app.get("/")
    async def read_index():
        return FileResponse(os.path.join(_legacy_static, 'html', 'index.html'))

    @app.get("/settings")
    async def read_settings():
        return FileResponse(os.path.join(_legacy_static, 'html', 'settings.html'))

    @app.get("/models")
    async def read_models():
        return FileResponse(os.path.join(_legacy_static, 'html', 'models.html'))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG
    )