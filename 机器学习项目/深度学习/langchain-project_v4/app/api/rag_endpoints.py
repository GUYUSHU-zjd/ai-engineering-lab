"""
RAG 文档管理 API 端点
上传 / 状态 / 清除
"""
import os
import tempfile
import logging
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from app.services.rag_service import rag_service

logger = logging.getLogger(__name__)

MAX_UPLOAD_MB = 20
ALLOWED_EXTENSIONS = {".pdf", ".txt", ".md"}

router = APIRouter(
    prefix="/documents",
    tags=["documents"],
    responses={404: {"description": "Not Found"}},
)


@router.post("/upload", summary="上传文档并构建索引")
async def upload_document(file: UploadFile = File(..., description="PDF/TXT/MD 文档")):
    """上传文档，自动提取文本并构建 FAISS 索引"""
    # 校验扩展名
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件格式: {ext}。支持: {', '.join(ALLOWED_EXTENSIONS)}",
        )

    # 校验大小
    content = await file.read()
    size_mb = len(content) / (1024 * 1024)
    if size_mb > MAX_UPLOAD_MB:
        raise HTTPException(
            status_code=413,
            detail=f"文件过大 ({size_mb:.1f}MB)，最大支持 {MAX_UPLOAD_MB}MB",
        )

    # 保存到临时文件
    suffix = ext
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(content)
        tmp_path = tmp.name

    try:
        result = await rag_service.ingest_file(tmp_path, file.filename or "unknown")
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return JSONResponse(content=result)
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


@router.get("/status", summary="查询文档索引状态")
async def documents_status():
    """返回当前索引状态：文件列表、片段数量"""
    return rag_service.get_status()


@router.delete("/clear", summary="清除所有文档索引")
async def clear_documents():
    """清除 FAISS 索引和元数据"""
    return rag_service.clear_index()
