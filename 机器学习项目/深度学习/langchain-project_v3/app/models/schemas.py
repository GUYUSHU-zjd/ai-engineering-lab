# app/models/schemas.py
from pydantic import BaseModel
from typing import Optional

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str
    status: str = "success"

class WeatherRequest(BaseModel):
    city: str

class WeatherResponse(BaseModel):
    city: str
    temperature: Optional[str] = None
    description: Optional[str] = None
    humidity: Optional[str] = None
    wind: Optional[str] = None
    error: Optional[str] = None

class HealthResponse(BaseModel):
    status: str
    version: Optional[str] = None
    components: Optional[dict] = None
    service: Optional[str] = None  # 保持向后兼容
