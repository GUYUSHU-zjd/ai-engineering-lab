from fastapi import HTTPException, Header, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from typing import Optional
import hashlib
import hmac
import time
from app.core.config import settings

# JWT Bearer认证
security = HTTPBearer()

class SecurityManager:
    """安全管理器 - 使用最新安全实践"""
    
    @staticmethod
    def create_access_token(data: dict, expires_delta: Optional[int] = None):
        """创建JWT访问令牌"""
        to_encode = data.copy()
        if expires_delta:
            expire = time.time() + expires_delta
        else:
            expire = time.time() + (settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        return encoded_jwt
    
    @staticmethod
    def verify_token(token: str):
        """验证JWT令牌"""
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            return payload
        except JWTError:
            return None
    
    @staticmethod
    def verify_api_key(api_key: str, expected_key: str) -> bool:
        """验证API密钥 - 使用恒定时间比较防止时序攻击"""
        if not api_key or not expected_key:
            return False
        return hmac.compare_digest(api_key.strip(), expected_key.strip())
    
    @staticmethod
    def create_request_signature(secret: str, data: str, timestamp: str) -> str:
        """创建请求签名防止重放攻击"""
        message = f"{data}{timestamp}"
        return hmac.new(
            secret.encode(), 
            message.encode(), 
            hashlib.sha256
        ).hexdigest()

# 依赖项：JWT令牌验证
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """获取当前用户依赖项"""
    token = credentials.credentials
    payload = SecurityManager.verify_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证令牌",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return payload

# 依赖项：API密钥验证（可选）
async def verify_api_key(x_api_key: Optional[str] = Header(None)):
    """验证API密钥依赖项"""
    # 如果设置了全局API密钥则验证，否则跳过
    expected_key = getattr(settings, 'GLOBAL_API_KEY', None)
    if expected_key and not SecurityManager.verify_api_key(x_api_key, expected_key):
        raise HTTPException(
            status_code=401, 
            detail="无效的API密钥"
        )
    return True

# CORS配置函数（供main.py使用）
def get_cors_middleware():
    """获取CORS中间件配置"""
    from fastapi.middleware.cors import CORSMiddleware
    return CORSMiddleware(
        app=None,  # 将在main.py中设置
        allow_origins=["*"],  # 生产环境应限制
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )