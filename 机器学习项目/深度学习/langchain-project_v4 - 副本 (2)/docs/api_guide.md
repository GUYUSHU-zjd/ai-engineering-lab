# API 使用指南

本文档详细介绍了智能天气助手 API 的使用方法，包括认证、端点说明、请求示例和错误处理。

## API 版本

当前 API 版本为 v1，所有端点都以 `/api/v1` 为前缀。

## 认证方式

当前版本的 API 为公开访问，无需特殊认证。在后续版本中可能会添加 API 密钥或 OAuth2 认证机制。

## 基础 URL

```
http://localhost:8000/api/v1
```

在生产环境中，请将 `localhost:8000` 替换为实际的域名和端口。

## API 端点

### 1. 智能对话接口

#### 端点
```
POST /chat
```

#### 描述
与基于 LangChain 和 LangGraph 构建的智能代理进行对话。代理可以处理天气查询、网络搜索和数学计算等任务。

#### 请求参数
| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| message | string | 是 | 用户发送的消息内容 |

#### 请求示例
```bash
curl -X POST "http://localhost:8000/api/v1/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "北京天气怎么样？"}'
```

```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/chat",
    json={"message": "北京天气怎么样？"}
)
print(response.json())
```

#### 响应示例
```json
{
  "response": "根据最新查询，北京当前天气情况如下：...",
  "status": "success"
}
```

### 2. 天气查询接口

#### 端点
```
POST /weather
```

#### 描述
直接查询指定城市的天气信息，不经过智能代理处理。

#### 请求参数
| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| city | string | 是 | 要查询天气的城市名称 |

#### 请求示例
```bash
curl -X POST "http://localhost:8000/api/v1/weather" \
  -H "Content-Type: application/json" \
  -d '{"city": "上海"}'
```

```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/weather",
    json={"city": "上海"}
)
print(response.json())
```

#### 响应示例
```json
{
  "city": "上海",
  "temperature": "22",
  "description": "多云",
  "humidity": "65",
  "wind": "东北风 2级",
  "error": null
}
```

错误响应示例：
```json
{
  "city": "不存在的城市",
  "temperature": null,
  "description": null,
  "humidity": null,
  "wind": null,
  "error": "未找到城市: 不存在的城市"
}
```

### 3. 健康检查接口

#### 端点
```
GET /health
```

#### 描述
检查 API 服务的健康状态。

#### 请求示例
```bash
curl -X GET "http://localhost:8000/api/v1/health"
```

```python
import requests

response = requests.get("http://localhost:8000/api/v1/health")
print(response.json())
```

#### 响应示例
```json
{
  "status": "healthy",
  "service": "Weather & Search Agent API"
}
```

## 错误处理

API 使用标准的 HTTP 状态码来表示请求的结果：

| 状态码 | 说明 |
|--------|------|
| 200 | 请求成功 |
| 400 | 请求参数错误 |
| 422 | 请求体验证失败 |
| 500 | 服务器内部错误 |
| 503 | 服务暂时不可用 |

错误响应格式：
```json
{
  "detail": "错误详情信息"
}
```

## 速率限制

当前版本未实施速率限制，但在生产环境中建议实施适当的速率限制策略以保护服务。

## 集成示例

### Python 集成示例

```python
import requests
import json

class WeatherAgentClient:
    def __init__(self, base_url="http://localhost:8000/api/v1"):
        self.base_url = base_url
        
    def chat(self, message):
        """与智能代理对话"""
        response = requests.post(
            f"{self.base_url}/chat",
            json={"message": message}
        )
        response.raise_for_status()
        return response.json()["response"]
        
    def get_weather(self, city):
        """获取指定城市天气"""
        response = requests.post(
            f"{self.base_url}/weather",
            json={"city": city}
        )
        response.raise_for_status()
        return response.json()
        
    def health_check(self):
        """检查服务健康状态"""
        response = requests.get(f"{self.base_url}/health")
        response.raise_for_status()
        return response.json()

# 使用示例
client = WeatherAgentClient()

# 智能对话
response = client.chat("今天北京天气如何？")
print(f"智能代理回复: {response}")

# 直接查询天气
weather = client.get_weather("北京")
if weather.get("error"):
    print(f"查询失败: {weather['error']}")
else:
    print(f"{weather['city']}当前温度: {weather['temperature']}°C")

# 健康检查
health = client.health_check()
print(f"服务状态: {health['status']}")
```

### JavaScript 集成示例

```javascript
class WeatherAgentClient {
    constructor(baseUrl = 'http://localhost:8000/api/v1') {
        this.baseUrl = baseUrl;
    }
    
    async chat(message) {
        const response = await fetch(`${this.baseUrl}/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ message })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        return data.response;
    }
    
    async getWeather(city) {
        const response = await fetch(`${this.baseUrl}/weather`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ city })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return await response.json();
    }
    
    async healthCheck() {
        const response = await fetch(`${this.baseUrl}/health`);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return await response.json();
    }
}

// 使用示例
const client = new WeatherAgentClient();

// 智能对话
client.chat("上海天气怎么样？")
    .then(response => console.log("智能代理回复:", response))
    .catch(error => console.error("错误:", error));

// 直接查询天气
client.getWeather("上海")
    .then(weather => {
        if (weather.error) {
            console.log("查询失败:", weather.error);
        } else {
            console.log(`${weather.city}当前温度: ${weather.temperature}°C`);
        }
    })
    .catch(error => console.error("错误:", error));
```

## 最佳实践

1. **错误处理**：始终检查 API 响应状态码和错误信息
2. **超时设置**：在生产环境中设置合适的请求超时时间
3. **重试机制**：对临时性错误实施适当的重试策略
4. **缓存策略**：对于不经常变化的数据，实施客户端缓存
5. **监控和日志**：记录 API 调用和错误信息以便调试和监控

## 支持和反馈

如在使用过程中遇到任何问题，请提交 issue 或联系项目维护人员。