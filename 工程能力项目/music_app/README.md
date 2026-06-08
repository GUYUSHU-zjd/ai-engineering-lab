# Music App API - 高性能音乐数据服务

<p align="center">
  <img src="https://img.shields.io/badge/FastAPI-0.104.1-009688?style=flat-square&logo=fastapi" alt="FastAPI">
  <img src="https://img.shields.io/badge/Python-3.8+-3776AB?style=flat-square&logo=python" alt="Python">
  <img src="https://img.shields.io/badge/Redis-7.0-DC382D?style=flat-square&logo=redis" alt="Redis">
  <img src="https://img.shields.io/badge/Docker-24.0-2496ED?style=flat-square&logo=docker" alt="Docker">
  <img src="https://img.shields.io/github/license/your-username/music-app?style=flat-square" alt="License">
</p>

## 📋 目录

- [项目简介](#项目简介)
- [核心特性](#核心特性)
- [快速开始](#快速开始)
- [技术架构](#技术架构)
- [API接口](#api接口)
- [项目路线图](#项目路线图)
- [贡献指南](#贡献指南)

## 项目简介

Music App API 是一个基于 FastAPI 构建的高性能音乐数据服务，专为现代音乐播放器设计。通过统一的 API 接口，为前端应用提供音乐搜索、播放链接获取、歌词同步等核心功能。

### 解决的问题
- 🎯 统一多个音乐平台的数据接口
- ⚡ 通过智能缓存提升响应速度
- 🔧 提供标准化的 RESTful API
- 🛡️ 内置安全认证和限流保护

## 核心特性

### 🚀 高性能架构
- **异步处理**: 基于 asyncio 的全异步架构
- **多级缓存**: Redis + 内存缓存，响应时间 < 100ms
- **负载均衡**: 支持水平扩展和高并发访问

### 🎵 多平台支持
- 支持网易云、QQ音乐、Spotify 等主流音乐平台
- 智能音乐源切换机制
- 统一的数据格式输出

### 🔒 安全可靠
- JWT Token 认证
- API 请求限流
- 完善的错误处理机制
- 详细的访问日志记录

## 快速开始

### 环境要求
- Python 3.8+
- Redis 6.0+
- Docker (可选)

### 本地开发

```bash
# 克隆项目
git clone https://github.com/your-username/music-app.git
cd music-app

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件配置相关参数

# 启动开发服务器
python run_dev.py
```

服务将在 `http://localhost:8000` 启动，API 文档地址：`http://localhost:8000/docs`

### Docker 部署

```bash
# 构建镜像
docker-compose up --build

# 后台运行
docker-compose up -d
```

## 技术架构

### 系统架构图
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   前端客户端     │────│   FastAPI服务    │────│   第三方音乐API  │
│  (音乐播放器)    │    │   (本项目)       │    │   (多平台)      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │              ┌─────────────────┐              │
         │              │   Redis缓存层    │              │
         │              └─────────────────┘              │
         │                       │                       │
         │              ┌─────────────────┐              │
         │              │   日志监控系统   │              │
         │              └─────────────────┘              │
         └───────────────────监控告警─────────────────────┘
```

### 技术栈

| 类别 | 技术选型 | 说明 |
|------|----------|------|
| **Web框架** | FastAPI + Uvicorn | 现代化的异步Python Web框架 |
| **异步处理** | asyncio + httpx | 高性能HTTP客户端 |
| **缓存** | Redis | 分布式缓存解决方案 |
| **配置管理** | Pydantic Settings | 类型安全的配置管理 |
| **日志系统** | Python logging | 标准日志库 |
| **部署** | Docker + Nginx | 容器化部署方案 |

### 项目结构
```
app/
├── api/           # API路由层
│   └── endpoints/ # 接口定义
├── core/          # 核心配置
├── models/        # 数据模型
├── services/      # 业务逻辑层
└── utils/         # 工具函数
```

## API接口

### 基础接口规范
所有API响应遵循统一格式：
```json
{
  "success": true,
  "data": {},
  "error": null,
  "timestamp": "2024-01-01T00:00:00Z"
}
```

### 核心接口列表

#### 1. 音乐搜索
```
GET /api/v1/search
参数：
- keyword*: 搜索关键词
- source: 音乐源 (netease, tencent, spotify等)
- page: 页码 (默认1)
- limit: 每页数量 (默认20)
```

#### 2. 获取歌曲详情
```
GET /api/v1/music/{track_id}
参数：
- track_id*: 歌曲ID
- source: 音乐源
```

#### 3. 获取播放链接
```
GET /api/v1/music/{track_id}/url
参数：
- quality: 音质 (128, 192, 320, flac)
```

#### 4. 获取歌词
```
GET /api/v1/music/{track_id}/lyric
返回：
- lyric: 原始歌词
- tlyric: 翻译歌词(可选)
```

#### 5. 获取专辑封面
```
GET /api/v1/music/{track_id}/cover
参数：
- size: 图片尺寸 (300, 500)
```

### 错误码说明
- `200`: 成功
- `400`: 请求参数错误
- `401`: 未授权
- `404`: 资源不存在
- `429`: 请求过于频繁
- `500`: 服务器内部错误

## 项目路线图

### 当前进度

## 文档资源

| 文档 | 说明 | 链接 |
|------|------|------|
| 📖 开发指南 | 详细的开发计划和技术实现 | [DEVELOPMENT.md](DEVELOPMENT.md) |
| 📚 API文档 | 完整的API接口说明 | [API_DOCUMENTATION.md](API_DOCUMENTATION.md) |
| 🏗️ 架构设计 | 系统架构和技术选型 | 本文档 |
| 🐛 问题反馈 | Bug报告和功能建议 | [Issues](https://github.com/your-username/music-app/issues) |

## 贡献指南
```

d:\GitHub-xiangmu\data-analysis-projects\工程能力项目\music_app\README.md
```markdown
<<<<<<< SEARCH
- [项目简介](#项目简介)
- [核心特性](#核心特性)
- [快速开始](#快速开始)
- [技术架构](#技术架构)
- [API接口](#api接口)
- [项目路线图](#项目路线图)
- [贡献指南](#贡献指南)
- [项目简介](#项目简介)
- [核心特性](#核心特性)
- [快速开始](#快速开始)
- [技术架构](#技术架构)
- [API接口](#api接口)
- [项目路线图](#项目路线图)
- [文档资源](#文档资源)
- [贡献指南](#贡献指南)
✅ 第一阶段：基础环境搭建完成  
✅ 第二阶段：核心服务层开发中  
⏳ 第三阶段：API接口完善  
⏳ 第四阶段：安全优化  
⏳ 第五阶段：生产部署  

### 未来规划
- [ ] 支持更多音乐平台
- [ ] 添加用户收藏功能
- [ ] 实现播放历史记录
- [ ] 集成推荐算法
- [ ] 移动端SDK开发

详细开发计划请参考 [DEVELOPMENT.md](DEVELOPMENT.md)

## 贡献指南

### 开发流程
1. Fork 项目仓库
2. 创建功能分支：`git checkout -b feature/amazing-feature`
3. 提交更改：`git commit -m 'Add some amazing feature'`
4. 推送到分支：`git push origin feature/amazing-feature`
5. 开启 Pull Request

### 代码规范
- 遵循 PEP8 编码规范
- 函数和类必须包含文档字符串
- 关键业务逻辑需要单元测试
- 使用类型注解提高代码可读性

### 测试要求
```
# 运行单元测试
pytest tests/

# 代码质量检查
flake8 app/
black app/
```

## 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 联系方式

- 📧 邮箱: [your-email@example.com]
- 🐛 Issues: [GitHub Issues](https://github.com/your-username/music-app/issues)
- 💬 Discussions: [GitHub Discussions](https://github.com/your-username/music-app/discussions)

---
*最后更新时间: 2024年*

# API说明
搜索
API：https://music-api.gdstudio.xyz/api.php?types=search&source=[MUSIC SOURCE]&name=[KEYWORD]&count=[PAGE LENGTH]&pages=[PAGE NUM]

source：音乐源。可选项，参数值netease（默认）、tencent、tidal、spotify、ytmusic、qobuz、joox、deezer、migu、kugou、kuwo、ximalaya、apple。部分可能失效，建议使用稳定音乐源

* 高级用法：在音乐源后加上"*_album*"，如"netease_album"，可获取专辑中的曲目列表

name：关键字。必选项，关键字可以是曲目名、歌手名、专辑名

count：页面长度。可选项，一次返回显示多少内容，默认为20条

pages：页码。可选项，返回搜索结果第几页，默认为第1页

返回：id（曲目ID，即track_id）、name（歌曲名）、artist（歌手列表）、album（专辑名）、pic_id（专辑图ID）、url_id（URL ID，废弃）、lyric_id（歌词ID）、source（音乐源）


获取歌曲
API：https://music-api.gdstudio.xyz/api.php?types=url&source=[MUSIC SOURCE]&id=[TRACK ID]&br=[128/192/320/740/999]

source：音乐源。可选项，参数值netease（默认）、tencent、tidal、spotify、ytmusic、qobuz、joox、deezer、migu、kugou、kuwo、ximalaya、apple。部分可能失效，建议使用稳定音乐源

id：曲目ID。必选项，即track_id，根据音乐源不同，曲目ID的获取方式各不相同，可通过本站提供的搜索接口获取

br：音质。可选项，可选128、192、320、740、999（默认），其中740、999为无损音质

返回：url（音乐链接）、br（实际返回音质）、size（文件大小，单位为KB）


获取专辑图
API：https://music-api.gdstudio.xyz/api.php?types=pic&source=[MUSIC SOURCE]&id=[PIC ID]&size=[300/500]

source：音乐源。可选项，参数值netease（默认）、tencent、tidal、spotify、ytmusic、qobuz、joox、deezer、migu、kugou、kuwo、ximalaya、apple。部分可能失效，建议使用稳定音乐源

id：专辑图ID。必选项，专辑图ID即pic_id，可通过本站提供的搜索接口获取

size：图片尺寸。可选项，可选300（默认）、500，其中300为小图，500为大图，返回的图片不一定是300px或500px

返回：url（专辑图链接）


获取歌词
API：https://music-api.gdstudio.xyz/api.php?types=lyric&source=[MUSIC SOURCE]&id=[LYRIC ID]

source：音乐源。可选项，参数值netease（默认）、tencent、tidal、spotify、ytmusic、qobuz、joox、deezer、migu、kugou、kuwo、ximalaya、apple。部分可能失效，建议使用稳定音乐源

id：歌词ID。必选项，歌词ID即lyric_id（一般与曲目ID相同），可通过本站提供的搜索接口获取

返回：lyric（LRC格式的原语种歌词）、tlyric（LRC格式的中文翻译歌词，不一定会返回）