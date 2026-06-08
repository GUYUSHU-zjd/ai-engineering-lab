# app/api/endpoints.py
import json
import logging
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from app.models.schemas import ChatRequest, WeatherRequest, WeatherResponse, HealthResponse
# 使用新的LangGraph智能体
from app.agents.weather_agent_graph import graph_agent
from app.services.weather_service import weather_service
from app.core.config import settings

logger = logging.getLogger(__name__)

# 导入模型API端点
from app.api.model_endpoints import router as model_router, sales_prediction_router
# 导入RAG文档管理端点
from app.api.rag_endpoints import router as rag_router

# 创建API路由
router = APIRouter()

# v1版本API路由
v1_router = APIRouter(
    prefix="/v1",
    tags=["v1"],
    responses={404: {"description": "Not found"}},
)

@v1_router.post("/chat",
                summary="智能对话接口（SSE 流式）",
                description="""
与基于 LangChain 和 LangGraph 构建的智能代理进行流式对话。

采用 Server-Sent Events (SSE) 协议，逐 token 推送回复内容。
同时推送工具调用状态（tool_start / tool_end）。

事件格式：
- {"type":"token","content":"..."}  — LLM 生成的文字片段
- {"type":"tool_start","tool":"..."} — 开始调用工具
- {"type":"tool_end","tool":"..."}   — 工具调用结束
- {"type":"done"}                     — 对话结束
- {"type":"error","content":"..."}    — 错误信息
                """)
async def chat_endpoint(request: ChatRequest):
    """
    流式智能体对话端点（SSE）

    设计原则：
    1. LLM对话逐 token 推送，用户即时看到回复
    2. 工具调用状态实时通知前端
    3. 出错时推送错误事件而非断开连接
    """
    async def event_generator():
        try:
            tid = request.thread_id or "default"
            async for event in graph_agent.stream(request.message, thread_id=tid):
                yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
        except Exception as e:
            logger.error(f"SSE 流式处理异常: {e}")
            error_event = {"type": "error", "content": f"处理请求时出错: {str(e)}"}
            yield f"data: {json.dumps(error_event, ensure_ascii=False)}\n\n"
            yield f"data: {json.dumps({'type': 'done'})}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",  # 禁用 nginx 缓冲
        }
    )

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

    # 销售预测工具
    if not any(t.name == "sales_prediction" for t in tools):
        unavailable_tools.append({
            "name": "sales_prediction",
            "available": False,
            "reason": "模型文件未找到或未加载",
            "description": "基于XGBoost模型的电商销售预测"
        })

    # RAG 文档检索工具
    if not any(t.name == "retrieve_documents" for t in tools):
        unavailable_tools.append({
            "name": "retrieve_documents",
            "available": False,
            "reason": "FAISS 依赖未安装或工具加载失败",
            "description": "从已上传文档中检索相关内容"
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
        
        # 构建响应（字段与 WeatherResponse 模型对齐）
        return WeatherResponse(
            city=city_info['name'],
            temperature=weather_data.get('temperature'),
            description=weather_data.get('description'),
            humidity=weather_data.get('humidity'),
            wind=weather_data.get('wind'),
        )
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
v1_router.include_router(rag_router)

# 再注册v1路由器到主路由器
router.include_router(v1_router)
