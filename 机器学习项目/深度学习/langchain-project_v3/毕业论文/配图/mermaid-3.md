# 第三章系统架构图 - Mermaid 代码集合

本文档包含第三章系统需求分析与总体设计中使用的架构图Mermaid代码。

---

## 图3-1：功能模块划分图

### 说明
展示系统六大功能模块的职责、位置和相互关系，体现模块化设计思想。

### Mermaid 代码

```mermaid
graph TB
    subgraph Core["🧠 核心控制层"]
        Agent["智能代理核心模块<br/>app/agents/"]
        AgentDesc["• StateGraph编排<br/>• 动态工具加载<br/>• 条件边决策<br/>• LLM推理协调"]
    end
    
    subgraph Tools["🔧 工具集成层"]
        Weather["天气查询工具<br/>WeatherTool"]
        Search["网络搜索工具<br/>SearchTool"]
        Math["数学计算工具<br/>MathTool"]
        Time["时间查询工具<br/>TimeTool"]
        Digit["手写识别工具<br/>DigitRecognitionTool"]
        Sales["销售预测工具<br/>SalesPredictionTool"]
    end
    
    subgraph Services["⚙️ 模型服务层"]
        DL["深度学习模型服务<br/>LeNet-5bt CNN"]
        ML["机器学习模型服务<br/>XGBoost"]
        LLM["LLM服务<br/>智谱AI GLM-4"]
        ThirdParty["第三方API服务<br/>和风天气/博查AI"]
    end
    
    subgraph API["🌐 Web API层"]
        Router["FastAPI路由器<br/>RESTful接口"]
        CORS["CORS中间件"]
        Health["健康检查接口"]
        Chat["聊天接口"]
    end
    
    subgraph Frontend["💻 前端交互层"]
        HTML["index.html<br/>聊天界面"]
        CSS["style.css<br/>样式设计"]
        JS["script.js<br/>交互逻辑"]
    end
    
    subgraph Data["💾 数据持久层"]
        Config[".env配置文件"]
        Models["预训练模型文件<br/>LeNet-5bt/XGBoost"]
        Logs["日志文件 logs/"]
        Static["静态资源 static/"]
    end
    
    Frontend --> API
    API --> Agent
    Agent --> Tools
    Tools --> Services
    Services --> Data
    
    Agent -.->|调用| Weather
    Agent -.->|调用| Search
    Agent -.->|调用| Math
    Agent -.->|调用| Time
    Agent -.->|调用| Digit
    Agent -.->|调用| Sales
    
    Digit --> DL
    Sales --> ML
    Weather & Search --> ThirdParty
    Math & Time --> LLM
    
    style Agent fill:#e1f5ff,stroke:#0288d1,stroke-width:3px
    style Tools fill:#fff9c4,stroke:#fbc02d,stroke-width:2px
    style Services fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    style API fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px
    style Frontend fill:#ffe0b2,stroke:#ef6c00,stroke-width:2px
    style Data fill:#ffcdd2,stroke:#c62828,stroke-width:2px
```

### 图表特点

- **六层清晰分层**：前端交互层 → Web API层 → 核心控制层 → 工具集成层 → 模型服务层 → 数据持久层
- **核心高亮**：智能代理核心模块使用蓝色突出显示
- **颜色编码**：
  - 🔵 蓝色：核心业务逻辑（Agent）
  - 🟡 黄色：工具集成模块
  - 🟣 紫色：模型服务层
  - 🟢 绿色：Web API层
  - 🟠 橙色：前端交互层
  - 🔴 红色：数据持久层
- **依赖方向**：实线表示直接依赖，虚线表示调用关系

---

## 图3-2：模块依赖关系图

### 说明
展示各模块之间的单向依赖关系，体现高内聚低耦合的设计原则。

### Mermaid 代码

```mermaid
flowchart LR
    subgraph Layer1["用户层"]
        User([用户])
        Browser[Web浏览器]
        APIClient[API客户端]
    end
    
    subgraph Layer2["接口层"]
        FastAPI[FastAPI Web服务]
        Middleware[CORS中间件]
        Validation[Pydantic验证]
    end
    
    subgraph Layer3["业务层"]
        Agent[LangGraph Agent]
        StateGraph[StateGraph状态管理]
        ConditionEdge[条件边决策]
    end
    
    subgraph Layer4["工具层"]
        Tool1[天气工具]
        Tool2[搜索工具]
        Tool3[数学工具]
        Tool4[时间工具]
        Tool5[手写识别工具]
        Tool6[销售预测工具]
    end
    
    subgraph Layer5["服务层"]
        LLMService[LLM服务]
        ModelService[模型服务]
        APIService[第三方API服务]
        ConfigService[配置管理服务]
        LogService[日志管理服务]
    end
    
    subgraph Layer6["数据层"]
        EnvFile[.env配置文件]
        ModelFiles[预训练模型文件]
        LogFiles[日志文件]
        StaticFiles[静态资源]
    end
    
    User --> Browser
    User --> APIClient
    
    Browser --> FastAPI
    APIClient --> FastAPI
    
    FastAPI --> Middleware
    Middleware --> Validation
    Validation --> Agent
    
    Agent --> StateGraph
    StateGraph --> ConditionEdge
    
    ConditionEdge --> Tool1
    ConditionEdge --> Tool2
    ConditionEdge --> Tool3
    ConditionEdge --> Tool4
    ConditionEdge --> Tool5
    ConditionEdge --> Tool6
    
    Tool1 & Tool2 --> APIService
    Tool3 & Tool4 --> LLMService
    Tool5 --> ModelService
    Tool6 --> ModelService
    
    LLMService --> EnvFile
    ModelService --> ModelFiles
    APIService --> EnvFile
    ConfigService --> EnvFile
    LogService --> LogFiles
    
    style Agent fill:#e1f5ff,stroke:#0288d1,stroke-width:3px
    style Layer2 fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px
    style Layer3 fill:#bbdefb,stroke:#1565c0,stroke-width:2px
    style Layer4 fill:#fff9c4,stroke:#f9a825,stroke-width:2px
    style Layer5 fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    style Layer6 fill:#ffcdd2,stroke:#c62828,stroke-width:2px
```

### 依赖特点说明

**单向依赖原则**：上层依赖下层，下层不依赖上层，确保依赖方向的清晰性。用户层通过接口层进入系统，接口层调用业务层处理请求，业务层根据需要调用工具层的各个工具，工具层依赖服务层提供底层支持，服务层最终访问数据层获取持久化数据。

**接口抽象原则**：模块间通过标准接口通信，降低耦合度，便于替换实现。例如，所有工具都遵循BaseTool的标准接口（name、description、_run方法），Agent无需关心工具的具体实现细节。

**依赖注入原则**：LLM实例通过依赖注入共享，避免重复创建，提高资源利用率。ModelManager采用单例模式管理模型，确保全局只有一个实例。

**可选依赖原则**：工具层的服务为可选，缺失时触发优雅降级，增强了系统的容错能力。例如，当天气API密钥未配置时，天气工具不会被加载，但其他工具仍可正常使用。

### 图表特点

- **六层架构**：从用户层到数据层逐层展开
- **单向箭头**：所有依赖都是单向的，无循环依赖
- **颜色编码**：每层使用不同颜色区分
- **核心高亮**：LangGraph Agent使用蓝色突出显示
- **布局清晰**：从左到右展示依赖流向

---

## 使用说明

### 在论文中引用

在第三章的相应位置插入图片引用：

```markdown
### 3.4 功能模块划分

根据系统架构设计，将系统划分为六大功能模块，如图3-1所示。

![图3-1 功能模块划分图](配图/figure3-1.png)
*图3-1 功能模块划分图*

### 3.5 模块依赖关系

各模块之间的依赖关系如图3-2所示。

![图3-2 模块依赖关系图](配图/figure3-2.png)
*图3-2 模块依赖关系图*
```

### 导出图片

1. **VS Code预览**：打开mermaid-3.md文件，按`Ctrl+Shift+V`预览
2. **在线编辑器**：访问https://mermaid.live/，复制代码块粘贴，导出PNG/SVG
3. **Mermaid CLI**：`npm install -g @mermaid-js/mermaid-cli`，然后`mmdc -i mermaid-3.md -o figure.png`
