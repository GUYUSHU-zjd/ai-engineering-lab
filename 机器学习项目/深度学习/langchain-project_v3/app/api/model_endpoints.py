"""
模型API端点
提供手写数字识别和电商销售预测等模型服务的API接口
"""

import os
import sys
from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any
import tempfile
import uuid

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# 导入模型路径配置
try:
    from models.configs.model_paths import PRETRAINED_MODELS
    from app.models.digit_recognition_model import get_digit_recognition_model
    from app.models.sales_prediction_model import get_sales_prediction_model
except ImportError as e:
    # 如果导入失败，尝试其他导入方式
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    from models.configs.model_paths import PRETRAINED_MODELS
    from app.models.digit_recognition_model import get_digit_recognition_model
    from app.models.sales_prediction_model import get_sales_prediction_model

# 创建API路由，添加prefix
router = APIRouter(
    prefix="/digit-recognition",
    tags=["digit-recognition"],
    responses={404: {"description": "Not Found"}},
)

# 创建电商销售预测API路由
sales_prediction_router = APIRouter(
    prefix="/sales-prediction",
    tags=["sales-prediction"],
    responses={404: {"description": "Not Found"}},
)

class SalesPredictionRequest(BaseModel):
    """电商销售预测请求模型"""
    features: Dict[str, Any] = {}

@router.post("/predict", 
             summary="手写数字识别预测接口",
             description="上传手写数字图像，使用LeNet-5bt模型进行识别并返回预测结果")
async def digit_recognition_endpoint(
    image: UploadFile = File(..., description="手写数字图像文件"),
    model_type: Optional[str] = Form("lenet-5bt", description="模型类型")
):
    """手写数字识别API端点"""
    try:
        # 检查文件类型
        if image.content_type not in ["image/jpeg", "image/png", "image/jpg"]:
            raise HTTPException(status_code=400, detail="只支持JPEG、PNG格式的图像文件")
        
        # 创建临时文件保存上传的图像
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(image.filename)[1]) as tmp_file:
            tmp_file.write(await image.read())
            tmp_file_path = tmp_file.name
        
        try:
            # 获取模型实例
            model = get_digit_recognition_model()
            
            # 检查模型是否已加载
            if not (hasattr(model, 'model_loaded') and model.model_loaded):
                raise HTTPException(status_code=400, detail="模型未加载，请检查模型文件是否存在")
            
            # 执行预测
            result = model.predict(tmp_file_path)
            
            # 删除临时文件
            os.unlink(tmp_file_path)
            
            # 检查是否有错误
            if "error" in result:
                raise HTTPException(status_code=400, detail=result["error"])
            
            return JSONResponse(content={
                "success": True,
                "result": result
            })
            
        except Exception as e:
            # 确保临时文件被删除
            if os.path.exists(tmp_file_path):
                os.unlink(tmp_file_path)
            # 如果已经是HTTPException则重新抛出
            if isinstance(e, HTTPException):
                raise
            raise HTTPException(status_code=500, detail=f"模型预测失败: {str(e)}")
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"处理请求时出错: {str(e)}")

@router.get("/info",
            summary="模型信息接口",
            description="获取手写数字识别模型的基本信息")
async def model_info_endpoint():
    """获取模型信息"""
    try:
        # 获取模型实例
        model = get_digit_recognition_model()
        
        # 获取模型配置
        model_config = PRETRAINED_MODELS.get('lenet-5bt')
        if not model_config:
            raise HTTPException(status_code=500, detail="模型配置未找到")
        
        # 检查模型文件是否存在
        model_file_exists = os.path.exists(model_config['path'])
        model_loaded = hasattr(model, 'model_loaded') and model.model_loaded
        
        return JSONResponse(content={
            "model_name": "LeNet-5bt",
            "description": model_config['description'],
            "input_shape": model_config['input_shape'],
            "output_classes": model_config['output_classes'],
            "classes": model_config['classes'],
            "model_file_exists": model_file_exists,
            "model_loaded": model_loaded,
            "model_file_path": model_config['path']
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取模型信息失败: {str(e)}")

@sales_prediction_router.post("/predict",
                              summary="电商销售预测接口",
                              description="使用XGBoost模型预测下周销售额")
async def sales_prediction_endpoint(request: SalesPredictionRequest):
    """电商销售预测API端点"""
    try:
        # 获取模型实例
        model = get_sales_prediction_model()
        
        # 检查模型是否已加载
        if not (hasattr(model, 'model_loaded') and model.model_loaded):
            raise HTTPException(status_code=400, detail="模型未加载，请检查模型文件是否存在")
        
        # 执行预测
        result = model.predict(request.features)
        
        # 检查是否有错误
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        
        return JSONResponse(content={
            "success": True,
            "result": result
        })
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"模型预测失败: {str(e)}")

@sales_prediction_router.get("/info",
                             summary="电商销售预测模型信息接口",
                             description="获取电商销售预测模型的基本信息")
async def sales_prediction_model_info_endpoint():
    """获取电商销售预测模型信息"""
    try:
        # 获取模型实例
        model = get_sales_prediction_model()
        
        # 获取模型配置
        model_config = PRETRAINED_MODELS.get('xgboost-sales-prediction')
        if not model_config:
            raise HTTPException(status_code=500, detail="模型配置未找到")
        
        # 检查模型文件是否存在
        model_file_exists = os.path.exists(model_config['path'])
        model_loaded = hasattr(model, 'model_loaded') and model.model_loaded
        
        return JSONResponse(content={
            "model_type": "XGBoost",
            "description": model_config['description'],
            "input_features": model_config['input_features'],
            "output_type": model_config['output_type'],
            "model_file_exists": model_file_exists,
            "model_loaded": model_loaded,
            "model_file_path": model_config['path']
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取模型信息失败: {str(e)}")

