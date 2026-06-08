"""FastAPI 应用入口 —— RESTful API + SSE 流式输出。

启动方式:
    uvicorn api.main:app --reload
    或: python -m api.main

API 端点:
    POST /chat              — 非流式问答
    POST /chat/stream       — SSE 流式问答
    GET  /domains           — 列出可用领域
    GET  /domains/{id}      — 获取领域信息
    GET  /health            — 健康检查（含 Qdrant + Redis 状态）
"""

from __future__ import annotations

import logging
import sys
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from sse_starlette.sse import EventSourceResponse

from api.schemas import (
    ChatRequest,
    ChatResponse,
    SourceInfo,
    DomainInfo,
    HealthResponse,
    ComponentHealth,
    MetricsResponse,
    ConversationInfo,
    ErrorResponse,
)
from core.config import DomainConfig
from core.engine import RAGEngine
from core.monitoring import HealthChecker, MetricsCollector, RequestMetrics
from core.settings import settings

# ── 日志 ──
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)-5s | %(message)s",
    datefmt="%H:%M:%S",
)
# 抑制第三方库的调试日志
for lib in ["httpx", "huggingface_hub", "sentence_transformers", "jieba", "langchain"]:
    logging.getLogger(lib).setLevel(logging.WARNING)
logger = logging.getLogger("api")

# ── 应用初始化 ──

app = FastAPI(
    title="技术回答助手 (RAG)",
    description="面向技术文档的检索增强生成问答系统",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── 领域注册表 ──
DOMAINS_DIR = Path(__file__).parent.parent / "domains"
_engines: dict[str, RAGEngine] = {}
_available_domains: dict[str, DomainConfig] = {}

# ── 基础设施状态 ──
_service_status: dict[str, bool] = {}
_metrics = MetricsCollector()


def _discover_domains() -> dict[str, DomainConfig]:
    """发现并加载所有可用领域配置"""
    domains = {}
    if not DOMAINS_DIR.exists():
        return domains

    for item in sorted(DOMAINS_DIR.iterdir()):
        if item.is_dir() and not item.name.startswith("_") and not item.name.startswith("."):
            config_path = item / "config.yaml"
            if config_path.exists():
                try:
                    config = DomainConfig.from_yaml(config_path)
                    if config.domain.enabled:
                        domains[config.domain.id] = config
                except Exception as e:
                    logger.warning(f"跳过领域 {item.name}: {e}")
    return domains


async def _check_qdrant() -> bool:
    """检查 Qdrant 是否可用（服务器模式或本地文件模式）"""
    try:
        from qdrant_client import QdrantClient
        # 先试服务器
        client = QdrantClient(url=settings.qdrant_url, timeout=3)
        client.get_collections()
        return True
    except Exception:
        pass
    # 回退检查本地文件模式（任一领域有本地存储即可）
    try:
        for item in DOMAINS_DIR.iterdir():
            local = item / ".qdrant_local"
            if local.exists() and list(local.iterdir()):
                return True
        return False
    except Exception:
        return False


async def _check_redis() -> bool:
    """检查 Redis 是否可达"""
    try:
        import redis.asyncio as redis
        r = redis.from_url(settings.redis_url, socket_connect_timeout=3)
        await r.ping()
        await r.aclose()
        return True
    except Exception:
        return False


@app.on_event("startup")
async def startup():
    """应用启动——发现领域 + 检查基础设施"""
    global _available_domains, _service_status

    # 发现领域
    _available_domains = _discover_domains()

    # 基础设施检查
    _service_status["qdrant"] = await _check_qdrant()
    _service_status["redis"] = await _check_redis()

    # ── 启动横幅 ──
    print(f"""
╔══════════════════════════════════════════════════════╗
║       技术回答助手 (RAG) v0.1.0                       ║
╠══════════════════════════════════════════════════════╣
║  LLM:      {settings.deepseek_api_key and 'DeepSeek ✅' or 'DeepSeek ❌ (未设置 Key)' :<39} ║
║  Qdrant:   {'✅ 已连接' if _service_status['qdrant'] else '❌ 不可达' :<39} ║
║  Redis:    {'✅ 已连接' if _service_status['redis'] else '❌ 不可达' :<39} ║
║  领域数:   {len(_available_domains):<39} ║
╠══════════════════════════════════════════════════════╣
║  API 文档: http://{settings.host}:{settings.port}/docs{'':>20} ║
║  健康检查: http://{settings.host}:{settings.port}/health{'':>16} ║
╚══════════════════════════════════════════════════════╝
""")

    for domain_id, cfg in _available_domains.items():
        logger.info(f"领域就绪: {cfg.domain.icon} {cfg.domain.name} ({domain_id})")

    if not _service_status["qdrant"]:
        logger.warning("Qdrant 未连接 — 检索功能不可用。启动: docker compose up -d qdrant")
    if not _service_status["redis"]:
        logger.warning("Redis 未连接 — 缓存功能不可用。启动: docker compose up -d redis")
    if not _available_domains:
        logger.warning("未发现任何领域 — 运行 scripts/new_domain.py 创建")


def _get_engine(domain_id: str) -> RAGEngine:
    """获取或创建领域对应的 RAG 引擎（延迟初始化）"""
    if domain_id not in _engines:
        if domain_id not in _available_domains:
            raise HTTPException(
                status_code=404,
                detail=f"领域 '{domain_id}' 不存在。可用: {list(_available_domains.keys())}",
            )
        _engines[domain_id] = RAGEngine(_available_domains[domain_id])
    return _engines[domain_id]


# ═══════════════════════════════════════════════════════════════════
# 聊天网页
# ═══════════════════════════════════════════════════════════════════

CHAT_PAGE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>技术回答助手</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:#1a1a2e;color:#e0e0e0;height:100vh;display:flex;flex-direction:column}
.header{background:#16213e;padding:12px 20px;display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #0f3460}
.header h2{font-size:18px}
.header select{background:#0f3460;color:#e0e0e0;border:1px solid #533483;padding:6px 12px;border-radius:6px;font-size:14px}
.chat{flex:1;overflow-y:auto;padding:20px;display:flex;flex-direction:column;gap:16px}
.msg{max-width:80%;padding:12px 16px;border-radius:12px;line-height:1.6;white-space:pre-wrap;word-break:break-word}
.msg.user{align-self:flex-end;background:#533483}
.msg.assistant{align-self:flex-start;background:#16213e;border:1px solid #0f3460}
.msg .label{font-size:11px;opacity:0.6;margin-bottom:4px}
.input-area{display:flex;padding:12px 20px;gap:8px;border-top:1px solid #0f3460;background:#16213e}
.input-area input{flex:1;padding:10px 16px;border-radius:8px;border:1px solid #0f3460;background:#1a1a2e;color:#e0e0e0;font-size:15px;outline:none}
.input-area input:focus{border-color:#533483}
.input-area button{padding:10px 20px;border-radius:8px;border:none;background:#533483;color:#fff;font-size:14px;cursor:pointer}
.input-area button:hover{opacity:0.9}
.input-area button:disabled{opacity:0.5;cursor:not-allowed}
.loading{display:inline-block;width:8px;height:8px;border-radius:50%;background:#e0e0e0;animation:dot 1.4s infinite both}
.loading:nth-child(2){animation-delay:.2s}
.loading:nth-child(3){animation-delay:.4s}
@keyframes dot{0%,80%,100%{opacity:0}40%{opacity:1}}
</style>
</head>
<body>
<div class="header">
<h2>🤖 技术回答助手</h2>
<select id="domain" onchange="updatePlaceholder()">
</select>
</div>
<div class="chat" id="chat"></div>
<div class="input-area">
<input id="question" placeholder="输入技术问题..." onkeydown="if(event.key==='Enter')send()">
<button id="sendBtn" onclick="send()">发送</button>
</div>
<script>
const chat=document.getElementById('chat');
const input=document.getElementById('question');
const btn=document.getElementById('sendBtn');
const domain=document.getElementById('domain');

async function init(){
  const res=await fetch('/domains');
  const domains=await res.json();
  domains.forEach(d=>{
    const opt=document.createElement('option');
    opt.value=d.id;
    opt.textContent=d.icon+' '+d.name;
    domain.appendChild(opt);
  });
}

function addMsg(role,text){
  const div=document.createElement('div');
  div.className='msg '+role;
  div.innerHTML='<div class="label">'+(role==='user'?'🧑 你':'🤖 助手')+'</div>'+text;
  chat.appendChild(div);
  chat.scrollTop=chat.scrollHeight;
  return div;
}

async function send(){
  const q=input.value.trim();
  if(!q||btn.disabled) return;
  input.value='';
  btn.disabled=true;
  addMsg('user',q);
  const div=addMsg('assistant','<span class="loading"></span><span class="loading"></span><span class="loading"></span>');
  div.querySelector('.label').remove();
  div.innerHTML='<div class="label">🤖 助手</div>';
  try{
    const resp=await fetch('/chat/stream',{
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({question:q,domain:domain.value,stream:true})
    });
    const reader=resp.body.getReader();
    const decoder=new TextDecoder();
    let buf='';
    while(true){
      const{value,done}=await reader.read();
      if(done) break;
      buf+=decoder.decode(value,{stream:true});
      const lines=buf.split('\\n');
      buf=lines.pop();
      for(const line of lines){
        if(line.startsWith('data: ')){
          const data=line.slice(6);
          if(data==='[DONE]') continue;
          div.innerHTML+='<span>'+data.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')+'</span>';
          chat.scrollTop=chat.scrollHeight;
        }
      }
    }
  }catch(e){
    div.innerHTML+='<span style="color:#f88">错误: '+e.message+'</span>';
  }
  btn.disabled=false;
  input.focus();
}

init();
input.focus();
</script>
</body>
</html>"""


@app.get("/", response_class=HTMLResponse)
async def chat_page():
    """聊天网页界面（优先使用 React 前端，回退到内嵌页面）"""
    # 生产模式：React SPA
    if FRONTEND_DIST.exists():
        return FileResponse(str(FRONTEND_DIST / "index.html"))
    # 开发模式：内嵌 HTML 页面
    return HTMLResponse(content=CHAT_PAGE)


# ═══════════════════════════════════════════════════════════════════
# API 端点
# ═══════════════════════════════════════════════════════════════════

@app.get("/health", response_model=HealthResponse)
async def health():
    """健康检查 — 含所有组件详细状态"""
    checker = None
    for cfg in _available_domains.values():
        checker = HealthChecker(cfg)
        break

    if checker:
        system = await checker.check_all()
        components = {
            name: ComponentHealth(
                status=comp.status.value,
                message=comp.message,
                latency_ms=comp.latency_ms,
            )
            for name, comp in system.components.items()
        }
        return HealthResponse(
            status=system.status.value,
            version="0.2.0",
            components=components,
            detail={"domains": len(_available_domains)},
        )

    return HealthResponse(
        status="degraded" if _available_domains else "ok",
        version="0.2.0",
        detail={"domains": len(_available_domains)},
    )


@app.get("/metrics", response_model=MetricsResponse)
async def metrics():
    """请求指标摘要"""
    s = _metrics.summary()
    return MetricsResponse(
        total_requests=s["total_requests"],
        p50_latency_ms=s["p50_latency_ms"],
        p95_latency_ms=s["p95_latency_ms"],
    )


@app.get("/conversations", response_model=list[ConversationInfo])
async def list_conversations():
    """列出所有活跃会话"""
    result = []
    for domain_id, engine in _engines.items():
        for conv_id, conv in engine.memory._conversations.items():
            result.append(ConversationInfo(
                id=f"{domain_id}/{conv_id}",
                turn_count=conv.turn_count,
                summary=conv.summary[:200],
            ))
    return result


@app.delete("/conversations/{conv_id}")
async def delete_conversation(conv_id: str):
    """删除指定会话"""
    for engine in _engines.values():
        engine.memory.delete(conv_id)
    return {"status": "ok"}


@app.get("/domains", response_model=list[DomainInfo])
async def list_domains():
    """列出所有可用领域"""
    return [
        DomainInfo(
            id=c.domain.id,
            name=c.domain.name,
            description=c.domain.description,
            icon=c.domain.icon,
            enabled=c.domain.enabled,
        )
        for c in _available_domains.values()
    ]


@app.get("/domains/{domain_id}", response_model=DomainInfo)
async def get_domain(domain_id: str):
    """获取单个领域信息"""
    if domain_id not in _available_domains:
        raise HTTPException(status_code=404, detail=f"领域 '{domain_id}' 不存在")
    c = _available_domains[domain_id]
    return DomainInfo(
        id=c.domain.id,
        name=c.domain.name,
        description=c.domain.description,
        icon=c.domain.icon,
        enabled=c.domain.enabled,
    )


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """非流式问答（支持多轮对话 + Agentic RAG）"""
    t0 = time.time()
    engine = _get_engine(request.domain)

    # 覆盖 agentic 开关
    if request.agentic:
        engine.config.agentic.enabled = True

    try:
        answer = await engine.answer(request.question, request.conversation_id)
    finally:
        engine.config.agentic.enabled = engine.config.agentic.enabled

    _metrics.record(RequestMetrics(
        path="/chat", method="POST", status_code=200,
        latency_ms=answer.time_ms,
    ))

    return ChatResponse(
        question=answer.question, answer=answer.answer, domain=answer.domain,
        sources=[SourceInfo(source=s["source"], content_snippet=s["content_snippet"])
                 for s in answer.sources],
        confidence=answer.confidence, from_cache=answer.from_cache,
        from_agentic=answer.from_agentic, time_ms=answer.time_ms,
    )


@app.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    """SSE 流式问答（含阶段事件 + 多轮对话 + Agentic）"""
    engine = _get_engine(request.domain)
    if request.agentic:
        engine.config.agentic.enabled = True

    async def event_generator():
        try:
            async for event_data in engine.answer_stream(
                request.question, request.conversation_id
            ):
                yield event_data
        except Exception as e:
            logger.error(f"流式输出错误: {e}")
            yield {"event": "error", "data": str(e)}

    return EventSourceResponse(event_generator())


# ═══════════════════════════════════════════════════════════════════
# 前端静态文件（生产模式）
# ═══════════════════════════════════════════════════════════════════

FRONTEND_DIST = Path(__file__).parent.parent / "frontend" / "dist"

if FRONTEND_DIST.exists():
    # 静态资源（JS/CSS）
    app.mount("/assets", StaticFiles(directory=str(FRONTEND_DIST / "assets")), name="assets")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        """SPA 路由：所有非 API 路径返回 index.html"""
        # API 路径不走这里（FastAPI 路由优先级更高）
        file_path = FRONTEND_DIST / full_path
        if file_path.exists() and file_path.is_file():
            return FileResponse(str(file_path))
        return FileResponse(str(FRONTEND_DIST / "index.html"))


# ── 直接启动 ──
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "api.main:app",
        host=settings.host,
        port=settings.port,
        reload=True,
        log_level=settings.log_level.lower(),
    )
