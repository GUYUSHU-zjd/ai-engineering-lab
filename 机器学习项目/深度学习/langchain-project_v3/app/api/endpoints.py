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
                description="""
与基于 LangChain 和 LangGraph 构建的智能代理进行对话。

核心功能：
- LLM对话（智谱AI）始终可用
- 外部工具（天气、搜索等）按需加载
- 工具不可用时，LLM使用自身知识回答

支持的功能：
- 通用对话和知识问答
- 天气查询（需配置QWEATHER_API_KEY）
- 网络搜索（需配置BOCHAI_API_KEY）
- 数学计算
- 时间查询
- 手写数字识别（需加载模型文件）
                """)
async def chat_endpoint(request: ChatRequest):
    """
    智能体对话端点
    
    设计原则：
    1. LLM对话是核心，始终可用
    2. 外部工具是增强，按需加载
    3. 工具不可用时优雅降级
    """
    try:
        import asyncio
        
        # 设置较长的超时时间（60秒）
        response = await asyncio.wait_for(
            graph_agent.run(request.message),
            timeout=60.0
        )
        return ChatResponse(response=response)
    except asyncio.TimeoutError:
        error_msg = "请求处理超时，请稍后重试或尝试更简单的问题"
        print(error_msg)
        raise HTTPException(status_code=504, detail=error_msg)
    except Exception as e:
        error_msg = f"处理请求时出错: {str(e)}"
        print(error_msg)
        raise HTTPException(status_code=500, detail=error_msg)

@v1_router.get("/tools/status",
               summary="工具状态查询",
               description="查询当前可用的工具列表及其状态")
async def tools_status():
    """获取当前可用工具的状态信息"""
    from app.agents.weather_agent_graph import tools
    
    tool_status = []
    
    # 检查各个工具的状态
    for tool in tools:
        status_info = {
            "name": tool.name,
            "available": True,
            "description": tool.description
        }
        tool_status.append(status_info)
    
    # 检查未加载的工具
    unavailable_tools = []
    
    # 天气工具
    if not any(t.name == "get_weather" for t in tools):
        unavailable_tools.append({
            "name": "get_weather",
            "available": False,
            "reason": "QWEATHER_API_KEY未配置",
            "description": "查询指定城市的实时天气和天气预报信息"
        })
    
    # 搜索工具
    if not any(t.name == "web_search" for t in tools):
        unavailable_tools.append({
            "name": "web_search",
            "available": False,
            "reason": "BOCHAI_API_KEY未配置",
            "description": "搜索最新的网络信息"
        })
    
    # 手写数字识别工具
    if not any(t.name == "digit_recognition" for t in tools):
        unavailable_tools.append({
            "name": "digit_recognition",
            "available": False,
            "reason": "模型文件未找到或未加载",
            "description": "基于LeNet-5bt模型的手写数字识别"
        })
    
    return {
        "llm_core": {
            "provider": "智谱AI (ZhipuAI)",
            "model": settings.ZHIPUAI_MODEL,
            "status": "available",
            "description": "核心对话功能，始终可用"
        },
        "available_tools": tool_status,
        "unavailable_tools": unavailable_tools,
        "total_available": len(tool_status),
        "total_unavailable": len(unavailable_tools),
        "note": "工具不可用时，LLM将使用自身知识回答问题"
    }

@v1_router.post("/weather", response_model=WeatherResponse,
                summary="天气查询接口（直接调用）",
                description="直接调用天气服务，不经过智能体。需要配置QWEATHER_API_KEY。")
async def weather_endpoint(request: WeatherRequest):
    """天气查询端点"""
    try:
        # 第一步：获取城市信息
        city_info = await weather_service.get_city_info(request.city)
        
        if "error" in city_info:
            raise HTTPException(status_code=400, detail=city_info["error"])
        
        city_id = city_info['id']
        
        # 第二步：获取实时天气
        weather_data = await weather_service.get_current_weather(city_id)
        
        if "error" in weather_data:
            raise HTTPException(status_code=400, detail=weather_data["error"])
        
        # 构建响应
        result = {
            "city": city_info['name'],
            "current": weather_data
        }
        
        return WeatherResponse(**result)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取天气信息失败: {str(e)}")

@v1_router.get("/health", response_model=HealthResponse,
               summary="健康检查接口",
               description="检查系统各组件的健康状态")
async def health_check():
    """健康检查端点"""
    # 检查LLM配置
    llm_status = "healthy" if settings.ZHIPUAI_API_KEY else "unconfigured"
    
    # 检查天气服务
    weather_status = "healthy" if weather_service.api_key else "unconfigured"
    
    # 检查搜索服务
    try:
        from app.services.search_service import search_service
        search_status = "healthy" if search_service.is_available else "unconfigured"
    except:
        search_status = "unavailable"
    
    return HealthResponse(
        status="ok",
        version=settings.APP_VERSION,
        components={
            "llm": llm_status,
            "weather_api": weather_status,
            "search_api": search_status
        }
    )

# 先将模型相关路由注册到v1版本下
v1_router.include_router(model_router)
v1_router.include_router(sales_prediction_router)

# 再注册v1路由器到主路由器
router.include_router(v1_router)
