# API 接口文档

## 基础信息

- **基础URL**: `https://api.music-app.com/v1`
- **协议**: HTTPS
- **数据格式**: JSON
- **字符编码**: UTF-8

## 认证方式

### JWT Token 认证
```http
Authorization: Bearer <your-jwt-token>
```

### 获取Token
```http
POST /auth/login
Content-Type: application/json

{
  "username": "your_username",
  "password": "your_password"
}
```

## 响应格式

### 成功响应
```json
{
  "success": true,
  "data": {
    // 具体数据
  },
  "error": null,
  "timestamp": "2024-01-01T00:00:00Z"
}
```

### 错误响应
```json
{
  "success": false,
  "data": null,
  "error": {
    "code": 404,
    "message": "Resource not found"
  },
  "timestamp": "2024-01-01T00:00:00Z"
}
```

## 音乐相关接口

### 1. 音乐搜索

#### 接口地址
```
GET /search
```

#### 请求参数
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|--------|------|------|--------|------|
| keyword | string | 是 | - | 搜索关键词 |
| source | string | 否 | netease | 音乐源 |
| page | integer | 否 | 1 | 页码 |
| limit | integer | 否 | 20 | 每页数量 |

#### 支持的音乐源
- `netease`: 网易云音乐
- `tencent`: QQ音乐
- `spotify`: Spotify
- `apple`: Apple Music
- `kugou`: 酷狗音乐
- `kuwo`: 酷我音乐

#### 示例请求
```bash
curl "https://api.music-app.com/v1/search?keyword=周杰伦&source=netease&page=1&limit=10"
```

#### 响应示例
```json
{
  "success": true,
  "data": {
    "total": 100,
    "page": 1,
    "limit": 10,
    "songs": [
      {
        "id": "123456",
        "name": "青花瓷",
        "artists": ["周杰伦"],
        "album": "我很忙",
        "duration": 239000,
        "pic_url": "https://example.com/cover.jpg"
      }
    ]
  },
  "error": null,
  "timestamp": "2024-01-01T00:00:00Z"
}
```

### 2. 获取歌曲详情

#### 接口地址
```
GET /music/{track_id}
```

#### 请求参数
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|--------|------|------|--------|------|
| track_id | string | 是 | - | 歌曲ID |
| source | string | 否 | netease | 音乐源 |

#### 示例请求
```bash
curl "https://api.music-app.com/v1/music/123456?source=netease"
```

#### 响应示例
```json
{
  "success": true,
  "data": {
    "id": "123456",
    "name": "青花瓷",
    "artists": ["周杰伦"],
    "album": "我很忙",
    "duration": 239000,
    "publish_time": "2007-11-01",
    "lyric_id": "123456",
    "pic_id": "789012"
  },
  "error": null,
  "timestamp": "2024-01-01T00:00:00Z"
}
```

### 3. 获取播放链接

#### 接口地址
```
GET /music/{track_id}/url
```

#### 请求参数
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|--------|------|------|--------|------|
| track_id | string | 是 | - | 歌曲ID |
| quality | string | 否 | 320 | 音质 |

#### 支持的音质
- `128`: 128kbps
- `192`: 192kbps  
- `320`: 320kbps
- `flac`: 无损音质

#### 示例请求
```bash
curl "https://api.music-app.com/v1/music/123456/url?quality=320"
```

#### 响应示例
```json
{
  "success": true,
  "data": {
    "url": "https://music.example.com/song.mp3",
    "quality": "320",
    "size": "8500KB",
    "expire_at": "2024-01-01T01:00:00Z"
  },
  "error": null,
  "timestamp": "2024-01-01T00:00:00Z"
}
```

### 4. 获取歌词

#### 接口地址
```
GET /music/{track_id}/lyric
```

#### 请求参数
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|--------|------|------|--------|------|
| track_id | string | 是 | - | 歌曲ID |

#### 示例请求
```bash
curl "https://api.music-app.com/v1/music/123456/lyric"
```

#### 响应示例
```json
{
  "success": true,
  "data": {
    "lyric": "[00:00.00]青花瓷\n[00:05.00]词：方文山\n[00:10.00]曲：周杰伦",
    "tlyric": "[00:00.00]Blue and White Porcelain\n[00:05.00]Lyrics: Vincent Fang\n[00:10.00]Composer: Jay Chou"
  },
  "error": null,
  "timestamp": "2024-01-01T00:00:00Z"
}
```

### 5. 获取专辑封面

#### 接口地址
```
GET /music/{track_id}/cover
```

#### 请求参数
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|--------|------|------|--------|------|
| track_id | string | 是 | - | 歌曲ID |
| size | integer | 否 | 300 | 图片尺寸 |

#### 支持的尺寸
- `300`: 300x300 像素
- `500`: 500x500 像素

#### 示例请求
```bash
curl "https://api.music-app.com/v1/music/123456/cover?size=500"
```

#### 响应示例
```json
{
  "success": true,
  "data": {
    "url": "https://example.com/cover_500.jpg",
    "size": 500
  },
  "error": null,
  "timestamp": "2024-01-01T00:00:00Z"
}
```

## 错误码说明

| 错误码 | 说明 | 建议处理方式 |
|--------|------|-------------|
| 200 | 成功 | 正常处理响应数据 |
| 400 | 请求参数错误 | 检查参数格式和必填项 |
| 401 | 未授权 | 检查认证token是否有效 |
| 403 | 禁止访问 | 确认是否有相应权限 |
| 404 | 资源不存在 | 确认资源ID是否正确 |
| 429 | 请求过于频繁 | 降低请求频率，增加延时 |
| 500 | 服务器内部错误 | 稍后重试 |
| 502 | 网关错误 | 检查网络连接 |
| 503 | 服务不可用 | 服务维护中，请稍后重试 |

## 限流规则

- **普通用户**: 100次/分钟
- **认证用户**: 1000次/分钟
- **VIP用户**: 5000次/分钟

超过限流阈值将返回429状态码。

## SDK支持

### JavaScript SDK
```javascript
import MusicAPI from '@music-app/sdk';

const client = new MusicAPI({
  baseURL: 'https://api.music-app.com/v1',
  token: 'your-token'
});

// 搜索音乐
const results = await client.search('周杰伦');
```

### Python SDK
```python
from music_app_sdk import MusicClient

client = MusicClient(
    base_url='https://api.music-app.com/v1',
    token='your-token'
)

# 搜索音乐
results = client.search(keyword='周杰伦')
```

## 更新日志

### v1.0.0 (2024-01-01)
- 初始版本发布
- 支持基础音乐搜索功能
- 实现播放链接获取
- 添加歌词和封面接口

---
*文档版本: v1.0.0*
*最后更新: 2024-01-01*