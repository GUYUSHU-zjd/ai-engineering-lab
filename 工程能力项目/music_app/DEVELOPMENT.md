# 开发指南

## 详细开发计划

### 第一阶段：基础环境搭建 (1-2天)

#### 1.1 项目初始化
- [x] 创建项目目录结构
- [x] 初始化Git仓库
- [x] 配置虚拟环境
- [x] 安装基础依赖包

#### 1.2 核心配置文件
- [x] `requirements.txt` - 依赖管理
- [x] `config.py` - 应用配置
- [x] `.env` - 环境变量配置
- [x] `logging_config.py` - 日志配置

#### 1.3 基础工具类
- [x] `http_client.py` - 异步HTTP客户端
- [x] `cache.py` - Redis缓存封装
- [x] `security.py` - 认证授权模块

### 第二阶段：核心服务层开发 (3-5天)

#### 2.1 音乐源抽象层
- [ ] `music_source.py` - 音乐源基类定义
- [ ] `gdstudio_source.py` - GDStudio音乐源实现
- [ ] `backup_source.py` - 备用音乐源实现
- [ ] 音乐源工厂模式实现

#### 2.2 数据模型定义
- [ ] `models/music.py` - 音乐相关数据模型
- [ ] Pydantic模型验证
- [ ] 数据传输对象(DTO)设计

#### 2.3 核心业务逻辑
- [ ] 音乐搜索服务
- [ ] 歌曲详情获取服务
- [ ] 专辑图片获取服务
- [ ] 歌词获取服务

### 第三阶段：API接口开发 (2-3天)

#### 3.1 RESTful API设计
- [ ] `/api/v1/search` - 音乐搜索接口
- [ ] `/api/v1/music/{track_id}` - 获取歌曲详情
- [ ] `/api/v1/music/{track_id}/url` - 获取播放链接
- [ ] `/api/v1/music/{track_id}/lyric` - 获取歌词
- [ ] `/api/v1/music/{track_id}/cover` - 获取专辑封面

#### 3.2 接口文档自动生成
- [ ] Swagger UI集成
- [ ] ReDoc文档生成
- [ ] API示例代码生成

### 第四阶段：安全与优化 (2-3天)

#### 4.1 安全防护
- [ ] JWT Token认证
- [ ] API限流控制
- [ ] 请求频率限制
- [ ] CORS跨域配置

#### 4.2 性能优化
- [ ] Redis缓存策略实现
- [ ] 异步并发处理优化
- [ ] 响应压缩gzip

### 第五阶段：监控与部署 (1-2天)

#### 5.1 监控系统
- [ ] Prometheus指标收集
- [ ] Grafana可视化面板
- [ ] 健康检查接口
- [ ] 错误追踪系统

#### 5.2 部署方案
- [ ] Docker容器化
- [ ] Nginx反向代理配置
- [ ] CI/CD流水线配置
- [ ] 生产环境部署文档

## 技术实现细节

### 缓存策略设计

#### 缓存层级
1. **一级缓存**: Redis分布式缓存 (TTL: 1小时)
2. **二级缓存**: 本地内存缓存 (TTL: 10分钟)

#### 缓存键命名规范
```
music:search:{keyword}:{source}:{page}  # 搜索结果缓存
music:detail:{track_id}:{source}        # 歌曲详情缓存
music:url:{track_id}:{quality}          # 播放链接缓存
music:lyric:{track_id}                  # 歌词缓存
music:cover:{pic_id}:{size}             # 封面图片缓存
```

### 错误处理机制

#### 统一异常处理
```python
class MusicAppException(Exception):
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
```

#### 常见异常类型
- `ValidationException`: 参数验证错误
- `NotFoundException`: 资源不存在
- `RateLimitException`: 请求频率超限
- `ExternalAPIException`: 第三方API调用失败

### 性能优化要点

#### 异步编程最佳实践
```python
# 使用 asyncio.gather 并发执行多个请求
async def fetch_multiple_sources(keyword: str):
    tasks = [
        netease_source.search(keyword),
        qq_source.search(keyword),
        spotify_source.search(keyword)
    ]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    return [r for r in results if not isinstance(r, Exception)]
```

#### Redis缓存优化
```python
# 使用pipeline批量操作
async def batch_cache_set(items: dict):
    pipe = redis.pipeline()
    for key, value in items.items():
        pipe.setex(key, ttl, json.dumps(value))
    await pipe.execute()
```

## 测试策略

### 单元测试
```bash
# 运行特定模块测试
pytest tests/test_services/ -v

# 生成覆盖率报告
pytest --cov=app --cov-report=html tests/
```

### 集成测试
```python
@pytest.mark.integration
async def test_full_search_flow():
    # 测试完整的搜索流程
    response = await client.get("/api/v1/search?keyword=周杰伦")
    assert response.status_code == 200
    assert len(response.json()["data"]) > 0
```

### 性能测试
```bash
# 使用locust进行压力测试
locust -f tests/performance_test.py
```

## 部署运维

### Docker Compose 配置
```yaml
version: '3.8'
services:
  app:
    build: .
    ports:
      - "8000:8000"
    environment:
      - REDIS_URL=redis://redis:6379
    depends_on:
      - redis
  
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
```

### Nginx 配置示例
```nginx
upstream music_api {
    server app:8000;
}

server {
    listen 80;
    server_name api.music-app.com;
    
    location / {
        proxy_pass http://music_api;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 监控告警

### Prometheus 指标
```python
from prometheus_client import Counter, Histogram

REQUEST_COUNT = Counter('requests_total', 'Total requests', ['method', 'endpoint'])
REQUEST_LATENCY = Histogram('request_duration_seconds', 'Request latency')
```

### 健康检查接口
```
GET /health
返回: {"status": "healthy", "timestamp": "..."}
```

## 常见问题解答

### Q: 如何添加新的音乐源？
A: 继承 `BaseMusicSource` 类，实现相应的抽象方法，然后在工厂中注册。

### Q: 缓存失效策略是什么？
A: 采用懒加载策略，缓存过期后首次访问时重新获取数据。

### Q: 如何处理第三方API不稳定？
A: 实现熔断器模式，当某个音乐源连续失败时自动切换到备用源。

---
*持续更新中...*