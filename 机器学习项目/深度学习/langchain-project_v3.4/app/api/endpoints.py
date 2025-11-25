# app/api/endpoints.py
from fastapi import APIRouter, HTTPException, Depends
from app.models.schemas import ChatRequest, ChatResponse, WeatherRequest, WeatherResponse, HealthResponse
# 使用新的LangGraph智能体
from app.agents.weather_agent_graph import graph_agent
from app.services.weather_service import weather_service
from app.core.config import settings

# 导入模型API端点
from app.api.model_endpoints import router as model_router, sales_prediction_router

# 创建API路由
router = APIRouter()

# v1版本API路由
v1_router = APIRouter(
    prefix="/v1",
    tags=["v1"],
    responses={404: {"description": "Not found"}},
)

@v1_router.post("/chat", response_model=ChatResponse, 
                summary="智能对话接口",
                description="与基于 LangChain 和 LangGraph 构建的智能代理进行对话。代理可以处理天气查询和网络搜索等任务。")
async def chat_endpoint(request: ChatRequest):
    """智能体对话端点（现在支持天气和搜索）"""
    try:
        response = await graph_agent.run(request.message)
        return ChatResponse(response=response)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"处理请求时出错: {str(e)}")

@v1_router.post("/weather", response_model=WeatherResponse,
                summary="天气查询接口",
                description="直接查询指定城市的天气信息，不经过智能代理处理。")
async def weather_endpoint(request: WeatherRequest):
    """直接天气查询端点"""
    try:
        # 获取城市信息
        city_info = await weather_service.get_city_info(request.city)
        if "error" in city_info:
            return WeatherResponse(city=request.city, error=city_info["error"])
        
        # 获取天气信息
        weather_data = await weather_service.get_current_weather(city_info["id"])
        if "error" in weather_data:
            return WeatherResponse(city=request.city, error=weather_data["error"])
        
        return WeatherResponse(
            city=city_info["name"],
            temperature=weather_data["temperature"],
            description=weather_data["description"],
            humidity=weather_data["humidity"],
            wind=weather_data["wind"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询天气时出错: {str(e)}")

@v1_router.get("/health", response_model=HealthResponse,
               summary="健康检查接口",
               description="检查 API 服务的健康状态。")
async def health_check():
    """健康检查端点"""
    return HealthResponse(status="healthy", service="Weather & Search Agent API")

# 将模型路由添加到v1路由中
v1_router.include_router(model_router)
v1_router.include_router(sales_prediction_router)

# 将v1路由添加到主路由中
router.include_router(v1_router)

# 导出v1_router供主应用使用
__all__ = ["router", "v1_router"]