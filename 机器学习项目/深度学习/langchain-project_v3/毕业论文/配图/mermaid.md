# 系统架构图 - Mermaid 代码集合

本文档包含毕业论文中使用的所有系统架构图的Mermaid代码。

---

## 图1：系统总体分层架构图

### 说明
展示系统的6层架构，从用户界面到底层数据，体现分层设计思想。

### Mermaid 代码

```mermaid
graph TB
    subgraph "用户层 User Layer"
        A1[Web浏览器]
        A2[API客户端]
        A3[第三方应用]
    end
    
    subgraph "接口层 Interface Layer"
        B1[FastAPI Web服务]
        B2[CORS中间件]
        B3[API版本控制 /api/v1]
        B4[请求验证 Pydantic]
    end
    
    subgraph "业务层 Business Layer"
        C1[LangGraph Agent<br/>智能代理核心]
        C2[StateGraph状态管理]
        C3[条件边决策逻辑]
        C4[动态工具加载]
    end
    
    subgraph "工具层 Tool Layer"
        D1[天气查询工具]
        D2[网络搜索工具]
        D3[数学计算工具]
        D4[时间查询工具]
        D5[手写数字识别工具]
        D6[电商销售预测工具]
    end
    
    subgraph "服务层 Service Layer"
        E1[LLM服务<br/>智谱AI GLM]
        E2[模型服务<br/>PyTorch/XGBoost]
        E3[第三方API服务<br/>和风天气/博查AI]
        E4[配置管理服务]
        E5[日志管理服务]
    end
    
    subgraph "数据层 Data Layer"
        F1[.env配置文件]
        F2[预训练模型文件<br/>LeNet-5bt/XGBoost]
        F3[日志文件 logs/]
        F4[静态资源 static/]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B1
    
    B1 --> B2
    B2 --> B3
    B3 --> B4
    B4 --> C1
    
    C1 --> C2
    C2 --> C3
    C3 --> C4
    
    C4 --> D1
    C4 --> D2
    C4 --> D3
    C4 --> D4
    C4 --> D5
    C4 --> D6
    
    D1 --> E3
    D2 --> E3
    D3 --> E1
    D4 --> E1
    D5 --> E2
    D6 --> E2
    
    E1 --> F1
    E2 --> F2
    E3 --> F1
    E4 --> F1
    E5 --> F3
    
    style C1 fill:#e1f5ff,stroke:#0288d1,stroke-width:3px
    style E1 fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    style E2 fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    style F2 fill:#e8f5e9,stroke:#388e3c,stroke-width:2px
```

### 图表特点
- **6层清晰分层**：用户层 → 接口层 → 业务层 → 工具层 → 服务层 → 数据层
- **核心高亮**：LangGraph Agent使用蓝色突出显示
- **颜色编码**：
  - 🔵 蓝色：核心业务逻辑（Agent）
  - 🟠 橙色：大语言模型服务
  - 🟣 紫色：深度学习/机器学习模型
  - 🟢 绿色：持久化数据（模型文件）

---

## 图2：LangGraph Agent 执行流程图

### 说明
详细展示智能代理的状态转移过程，包括工具调用决策、循环控制和优雅降级机制。

### Mermaid 代码

```mermaid
flowchart TD
    Start([用户输入]) --> Input[构造HumanMessage]
    Input --> AgentNode["Agent节点<br/>call_model函数"]
    
    AgentNode --> LLM{LLM推理<br/>是否需要工具?}
    
    LLM -->|是| ToolCheck{工具可用?}
    LLM -->|否| DirectResponse[直接生成回答]
    
    ToolCheck -->|可用| ToolNode["Tools节点<br/>执行工具调用"]
    ToolCheck -->|不可用| Fallback[优雅降级<br/>LLM使用自身知识]
    
    ToolNode --> ToolResult[获取工具执行结果]
    ToolResult --> ToolMessage[构造ToolMessage]
    ToolMessage --> AgentNode
    
    Fallback --> DirectResponse
    DirectResponse --> End([返回响应])
    
    AgentNode -.->|重试机制| RetryCheck{是否限流?}
    RetryCheck -->|是| Wait[指数退避等待]
    Wait --> AgentNode
    RetryCheck -->|否| ErrorHandle[错误处理]
    ErrorHandle --> Fallback
    
    style AgentNode fill:#e1f5ff,stroke:#0288d1,stroke-width:3px
    style ToolNode fill:#fff9c4,stroke:#fbc02d,stroke-width:2px
    style LLM fill:#fce4ec,stroke:#c2185b,stroke-width:2px
    style Fallback fill:#ffebee,stroke:#d32f2f,stroke-width:2px,stroke-dasharray: 5 5
    style DirectResponse fill:#e8f5e9,stroke:#388e3c,stroke-width:2px
```

### 流程说明
1. **正常路径**：用户输入 → LLM推理 → 判断是否需要工具 → 执行工具 → 返回结果给LLM → 生成最终回答
2. **降级路径**：工具不可用时，LLM直接使用自身知识回答
3. **重试机制**：遇到速率限制时，采用指数退避策略重试（最多3次）
4. **循环控制**：工具执行后将结果返回Agent节点，形成闭环

---

## 图3：工具动态加载与优雅降级机制图

### 说明
展示系统启动时的工具检测流程和运行时的降级策略，体现"有则用，无则弃"的设计理念。

### Mermaid 代码

```mermaid
flowchart TB
    subgraph Phase1["📦 启动阶段 Startup"]
        direction TB
        Start([系统启动]) --> LoadEnv[读取.env配置]
        LoadEnv --> CheckTools{检测工具依赖}
        
        CheckTools -->|API密钥存在| WeatherOK[✅ 天气工具]
        CheckTools -->|API密钥存在| SearchOK[✅ 搜索工具]
        CheckTools -->|模型文件存在| DigitOK[✅ 手写识别工具]
        CheckTools -->|模型文件存在| SalesOK[✅ 销售预测工具]
        CheckTools -->|始终可用| MathOK[✅ 数学工具]
        CheckTools -->|始终可用| TimeOK[✅ 时间工具]
        
        CheckTools -->|API密钥缺失| WeatherFail[❌ 天气不可用]
        CheckTools -->|API密钥缺失| SearchFail[❌ 搜索不可用]
        CheckTools -->|模型文件缺失| DigitFail[❌ 手写识别不可用]
        
        WeatherOK & SearchOK & DigitOK & SalesOK & MathOK & TimeOK --> ToolRegistry[注册可用工具列表]
        WeatherFail & SearchFail & DigitFail --> UnavailableList[记录不可用工具]
        
        ToolRegistry --> InitComplete([初始化完成])
        UnavailableList --> InitComplete
    end
    
    subgraph Phase2["⚙️ 运行阶段 Runtime"]
        direction TB
        UserQuery([用户提问]) --> IntentAnalysis[Agent意图分析]
        IntentAnalysis --> NeedTool{需要工具?}
        
        NeedTool -->|否| DirectAnswer[LLM直接回答]
        NeedTool -->|是| ToolAvailable{工具已加载?}
        
        ToolAvailable -->|是| ExecuteTool[执行工具调用]
        ToolAvailable -->|否| FallbackStrategy[优雅降级]
        
        ExecuteTool --> GetResult[获取工具结果]
        FallbackStrategy --> UseLLMKnowledge[LLM使用自身知识]
        
        GetResult --> GenerateResponse[生成最终回复]
        UseLLMKnowledge --> GenerateResponse
        DirectAnswer --> GenerateResponse
        
        GenerateResponse --> ReturnToUser([返回给用户])
    end
    
    Phase1 --> Phase2
    
    style Start fill:#e3f2fd,stroke:#1976d2,stroke-width:3px
    style InitComplete fill:#c8e6c9,stroke:#388e3c,stroke-width:3px
    style UserQuery fill:#fff3e0,stroke:#f57c00,stroke-width:3px
    style ReturnToUser fill:#f3e5f5,stroke:#7b1fa2,stroke-width:3px
    
    style WeatherOK fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px
    style SearchOK fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px
    style DigitOK fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px
    style SalesOK fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px
    style MathOK fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px
    style TimeOK fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px
    
    style WeatherFail fill:#ffcdd2,stroke:#c62828,stroke-width:2px,stroke-dasharray: 5 5
    style SearchFail fill:#ffcdd2,stroke:#c62828,stroke-width:2px,stroke-dasharray: 5 5
    style DigitFail fill:#ffcdd2,stroke:#c62828,stroke-width:2px,stroke-dasharray: 5 5
    
    style ExecuteTool fill:#bbdefb,stroke:#1565c0,stroke-width:2px
    style FallbackStrategy fill:#ffe0b2,stroke:#ef6c00,stroke-width:2px,stroke-dasharray: 5 5
    style UseLLMKnowledge fill:#fff9c4,stroke:#f9a825,stroke-width:2px
    
    classDef success fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px;
    classDef failure fill:#ffcdd2,stroke:#c62828,stroke-width:2px,stroke-dasharray: 5 5;
    classDef process fill:#bbdefb,stroke:#1565c0,stroke-width:2px;
    classDef decision fill:#fff9c4,stroke:#f9a825,stroke-width:2px;
```

### 优化说明

#### **布局改进**
1. **双阶段清晰分离**：使用subgraph将启动阶段和运行阶段明确分开
2. **垂直流向**：采用TB（Top-Bottom）布局，符合阅读习惯
3. **并行节点对齐**：6个工具检测结果水平排列，视觉平衡

#### **视觉优化**
1. **颜色编码系统**：
   - 🟢 绿色：成功加载的工具
   - 🔴 红色虚线：不可用的工具
   - 🔵 蓝色：正常执行流程
   - 🟡 黄色：降级策略路径
   - 🟠 橙色：用户交互节点

2. **图标增强**：
   - 📦 启动阶段标识
   - ⚙️ 运行阶段标识
   - ✅/❌ 成功/失败状态

3. **线型区分**：
   - 实线：正常流程
   - 虚线：降级/备选路径

#### **逻辑简化**
1. **合并相似节点**：将多个检查步骤合并为统一的"检测工具依赖"决策点
2. **减少中间环节**：去掉冗余的状态传递节点
3. **突出关键路径**：强调"工具可用→执行"和"工具不可用→降级"两条主路径

#### **可读性提升**
1. **节点命名简洁**：使用简短明确的名称
2. **条件标注清晰**：在连线上标注判断条件
3. **阶段标题醒目**：使用emoji和加粗文字

### 图表特点

- **启动阶段**：展示6类工具的动态检测过程，根据配置和文件存在性决定加载哪些工具
- **运行阶段**：展示用户请求的处理流程，包括意图分析、工具调用决策、优雅降级机制
- **无缝衔接**：两个阶段通过箭头连接，体现从初始化到运行的完整生命周期
- **优雅降级**：当工具不可用时，自动切换到LLM自身知识，保证系统始终可用

---

## 图4：混合AI模型融合架构图

### 说明
展示三种不同类型AI模型的协同工作机制，体现本研究的创新点。

### Mermaid 代码

```mermaid
graph TB
    subgraph "输入层 Input"
        I1[自然语言查询]
        I2[图像文件]
        I3[结构化数据]
    end
    
    subgraph "路由层 Router"
        R1[LLM意图识别]
        R2[参数提取与映射]
    end
    
    subgraph "大语言模型 LLM Layer"
        L1[智谱AI GLM-4<br/>通用对话与推理]
    end
    
    subgraph "深度学习模型 Deep Learning Layer"
        DL1[LeNet-5bt CNN<br/>手写数字识别]
        DL2[图像预处理<br/>灰度化/归一化/Resize]
    end
    
    subgraph "机器学习模型 ML Layer"
        ML1[XGBoost梯度提升树<br/>电商销售预测]
        ML2[特征工程<br/>100+维特征构建]
    end
    
    subgraph "传统工具 Traditional Tools"
        T1[天气API<br/>和风天气]
        T2[搜索API<br/>博查AI]
        T3[数学计算<br/>sympy库]
        T4[时间查询<br/>datetime库]
    end
    
    subgraph "输出层 Output"
        O1[文本回复]
        O2[识别结果+置信度]
        O3[预测销售额]
        O4[天气信息]
        O5[搜索结果]
        O6[计算结果]
    end
    
    I1 --> R1
    I2 --> DL2
    I3 --> ML2
    
    R1 --> L1
    R1 --> R2
    
    R2 --> L1
    R2 --> DL1
    R2 --> ML1
    R2 --> T1
    R2 --> T2
    R2 --> T3
    R2 --> T4
    
    DL2 --> DL1
    ML2 --> ML1
    
    L1 --> O1
    DL1 --> O2
    ML1 --> O3
    T1 --> O4
    T2 --> O5
    T3 --> O6
    T4 --> O1
    
    style L1 fill:#e1f5ff,stroke:#0288d1,stroke-width:3px
    style DL1 fill:#f3e5f5,stroke:#7b1fa2,stroke-width:3px
    style ML1 fill:#fff3e0,stroke:#f57c00,stroke-width:3px
    style R1 fill:#e8f5e9,stroke:#388e3c,stroke-width:2px
```

### 创新点体现
1. **三类模型融合**：LLM（通用推理）+ DL（图像识别）+ ML（结构化预测）
2. **统一路由机制**：通过LLM意图识别自动选择最合适的模型
3. **标准化接口**：所有模型都封装为统一的Tool接口

---

## 图5：数据流向与时序图

### 说明
展示一次完整请求的数据流转过程，从前端到后端再到数据库。

### Mermaid 代码

```mermaid
sequenceDiagram
    participant U as 用户浏览器
    participant F as FastAPI服务器
    participant A as LangGraph Agent
    participant L as 智谱AI LLM
    participant T as 外部工具/API
    participant M as 本地模型服务
    participant D as 数据层
    
    U->>F: POST /api/v1/chat<br/>{message: "北京天气"}
    activate F
    
    F->>F: CORS校验 & 参数验证
    F->>A: 转发请求
    
    activate A
    A->>L: 发送用户消息
    activate L
    
    L->>L: 意图分析
    L-->>A: 返回工具调用指令<br/>get_weather(city="北京")
    deactivate L
    
    A->>T: 调用天气API
    activate T
    T->>D: 读取API密钥
    D-->>T: 返回QWEATHER_API_KEY
    T->>T: HTTP请求和风天气API
    T-->>A: 返回天气数据
    deactivate T
    
    A->>L: 发送工具执行结果
    activate L
    L->>L: 整合信息生成回答
    L-->>A: 返回最终回复
    deactivate L
    
    A-->>F: 返回响应内容
    deactivate A
    
    F->>D: 记录日志
    D-->>F: 写入logs/app.log
    
    F-->>U: 返回JSON响应<br/>{response: "北京今天..."}
    deactivate F
    
    Note over U,D: 完整请求耗时: 2-5秒
    Note over A,L: LLM可能多次调用<br/>(工具调用循环)
```

### 时序说明
- **总耗时**：2-5秒（取决于LLM响应速度和API延迟）
- **关键路径**：用户 → FastAPI → Agent → LLM → 工具 → LLM → Agent → FastAPI → 用户
- **并行优化**：日志记录异步进行，不阻塞主流程

---

## 图6：微服务部署架构图（扩展）

### 说明
展示系统作为微服务部署时的架构，支持水平扩展和负载均衡。

### Mermaid 代码

```mermaid
graph TB
    subgraph "客户端层 Client Layer"
        C1[Web浏览器]
        C2[移动App]
        C3[第三方系统]
    end
    
    subgraph "负载均衡层 Load Balancer"
        LB[Nginx反向代理]
    end
    
    subgraph "应用服务层 Application Services"
        S1[FastAPI实例1<br/>Port 8001]
        S2[FastAPI实例2<br/>Port 8002]
        S3[FastAPI实例N<br/>Port 800N]
    end
    
    subgraph "共享服务层 Shared Services"
        R[(Redis缓存<br/>可选)]
        L[(日志聚合<br/>ELK Stack)]
    end
    
    subgraph "外部服务 External Services"
        E1[智谱AI API]
        E2[和风天气 API]
        E3[博查AI API]
    end
    
    subgraph "存储层 Storage"
        M1[预训练模型文件<br/>NAS/对象存储]
        M2[配置文件 .env]
    end
    
    C1 --> LB
    C2 --> LB
    C3 --> LB
    
    LB --> S1
    LB --> S2
    LB --> S3
    
    S1 --> R
    S2 --> R
    S3 --> R
    
    S1 --> L
    S2 --> L
    S3 --> L
    
    S1 --> E1
    S2 --> E1
    S3 --> E1
    
    S1 --> E2
    S2 --> E2
    S3 --> E2
    
    S1 --> E3
    S2 --> E3
    S3 --> E3
    
    S1 --> M1
    S2 --> M1
    S3 --> M1
    
    S1 --> M2
    S2 --> M2
    S3 --> M2
    
    style LB fill:#e1f5ff,stroke:#0288d1,stroke-width:3px
    style S1 fill:#e8f5e9,stroke:#388e3c,stroke-width:2px
    style S2 fill:#e8f5e9,stroke:#388e3c,stroke-width:2px
    style S3 fill:#e8f5e9,stroke:#388e3c,stroke-width:2px
    style R fill:#fff3e0,stroke:#f57c00,stroke-width:2px
```

### 部署特点
- **水平扩展**：多个FastAPI实例并行处理请求
- **负载均衡**：Nginx分发流量，避免单点过载
- **共享缓存**：Redis跨实例共享缓存（未来优化方向）
- **集中日志**：ELK Stack聚合日志，便于监控和排查问题

---

## 使用说明

### 如何渲染Mermaid图表

#### 方法1：VS Code插件
1. 安装 "Markdown Preview Mermaid Support" 插件
2. 打开 `.md` 文件
3. 按 `Ctrl+Shift+V` 预览，图表会自动渲染

#### 方法2：在线编辑器
1. 访问 https://mermaid.live/
2. 复制代码粘贴到编辑器
3. 导出为PNG/SVG图片

#### 方法3：Pandoc转换
```
pandoc mermaid.md -o diagrams.pdf --pdf-engine=xelatex
```

### 图片插入论文

将渲染后的图片保存到 `毕业论文/配图/` 目录，然后在论文中引用：

```
![系统总体架构图](配图/system_architecture.png)
*图3-1 系统总体分层架构图*
```

### 修改建议

如需调整图表样式，可以修改：
- **颜色**：更改 `fill:` 和 `stroke:` 的颜色值
- **线宽**：调整 `stroke-width` 数值
- **虚线**：添加 `stroke-dasharray: 5 5`
- **布局**：调整节点顺序或添加子图 `subgraph`

---

## 图表清单

| 图号 | 图名 | 位置 | 说明 |
|------|------|------|------|
| 图3-1 | 系统总体分层架构图 | 第三章 系统设计 | 展示6层架构 |
| 图4-1 | LangGraph Agent执行流程图 | 第四章 详细实现 | 展示状态转移 |
| 图4-2 | 工具动态加载与优雅降级机制图 | 第四章 详细实现 | 展示降级策略 |
| 图4-3 | 混合AI模型融合架构图 | 第四章 详细实现 | 展示三类模型协同 |
| 图4-4 | 混合AI模型协同工作机制图 | 第四章 详细实现 | ⭐ 核心创新点 |
| 图4-5 | Agent状态转移详细图 | 第四章 详细实现 | ⭐ 自主编排证明 |
| 图5-1 | 数据流向与时序图 | 第五章 测试分析 | 展示请求流程 |
| 图6-1 | 微服务部署架构图 | 第六章 展望 | 展示扩展方案 |

---

## 图4-4：混合AI模型协同工作机制图（核心创新）

### 说明
详细展示三类AI模型（LLM、深度学习、机器学习）的协同工作机制，体现本研究的核心创新点——混合AI模型融合架构。

### Mermaid 代码

```mermaid
flowchart TB
    subgraph Input["📥 输入层 Input Layer"]
        direction LR
        Q1[自然语言查询]
        Q2[图像文件<br/>手写数字]
        Q3[结构化数据<br/>销售特征]
    end
    
    subgraph Router["🎯 路由层 Router Layer"]
        R1{LLM意图识别}
        R2[参数提取与映射]
    end
    
    subgraph LLM_Layer["🧠 大语言模型层 LLM Layer"]
        L1[智谱AI GLM-4-5-flash]
        L2[通用对话推理]
        L3[工具调用决策]
    end
    
    subgraph DL_Layer["🔮 深度学习层 Deep Learning Layer"]
        DL_Pre[图像预处理<br/>灰度化→Resize→归一化]
        DL_Model[LeNet-5bt CNN模型<br/>2卷积+2池化+3全连接]
        DL_Output[输出: 数字0-9 + 置信度]
    end
    
    subgraph ML_Layer["📊 机器学习层 Machine Learning Layer"]
        ML_Feature[特征工程<br/>7类100+维特征构建]
        ML_Model[XGBoost梯度提升树<br/>正则化+并行计算]
        ML_Output[输出: 预测销售额]
    end
    
    subgraph API_Layer["🌐 API服务层 External APIs"]
        API_Weather[和风天气API<br/>实时天气数据]
        API_Search[博查AI搜索API<br/>网络信息检索]
        API_Math[sympy数学库<br/>方程/矩阵/微积分]
        API_Time[datetime库<br/>时间日期查询]
    end
    
    subgraph Output["📤 输出层 Output Layer"]
        O1[文本回复]
        O2[识别结果<br/>数字+置信度]
        O3[预测结果<br/>销售额数值]
        O4[天气信息<br/>温度/湿度等]
        O5[搜索结果<br/>网页摘要]
        O6[计算结果<br/>数学答案]
    end
    
    %% 输入到路由
    Q1 --> R1
    Q2 --> DL_Pre
    Q3 --> ML_Feature
    
    %% 路由决策
    R1 -->|通用对话| L2
    R1 -->|需要工具| L3
    L3 --> R2
    
    %% LLM直接处理
    L2 --> O1
    
    %% 路由到各模型/工具
    R2 -->|图像识别| DL_Pre
    R2 -->|销售预测| ML_Feature
    R2 -->|天气查询| API_Weather
    R2 -->|网络搜索| API_Search
    R2 -->|数学计算| API_Math
    R2 -->|时间查询| API_Time
    
    %% 深度学习流程
    DL_Pre --> DL_Model
    DL_Model --> DL_Output
    DL_Output --> O2
    
    %% 机器学习流程
    ML_Feature --> ML_Model
    ML_Model --> ML_Output
    ML_Output --> O3
    
    %% API服务流程
    API_Weather --> O4
    API_Search --> O5
    API_Math --> O6
    API_Time --> O1
    
    %% 样式定义
    style R1 fill:#e8f5e9,stroke:#388e3c,stroke-width:3px
    style L1 fill:#e1f5ff,stroke:#0288d1,stroke-width:3px
    style DL_Model fill:#f3e5f5,stroke:#7b1fa2,stroke-width:3px
    style ML_Model fill:#fff3e0,stroke:#f57c00,stroke-width:3px
    style API_Weather fill:#fce4ec,stroke:#c2185b,stroke-width:2px
    style API_Search fill:#fce4ec,stroke:#c2185b,stroke-width:2px
    style API_Math fill:#fce4ec,stroke:#c2185b,stroke-width:2px
    style API_Time fill:#fce4ec,stroke:#c2185b,stroke-width:2px
    
    classDef llm fill:#e1f5ff,stroke:#0288d1,stroke-width:2px;
    classDef dl fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px;
    classDef ml fill:#fff3e0,stroke:#f57c00,stroke-width:2px;
    classDef api fill:#fce4ec,stroke:#c2185b,stroke-width:2px;
    classDef router fill:#e8f5e9,stroke:#388e3c,stroke-width:2px;
```

### 创新点体现

#### **1. 三类模型深度融合**
- **大语言模型（LLM）**：作为智能中枢，负责意图识别、任务规划和自然语言生成
- **深度学习模型（DL）**：专门处理图像识别任务，LeNet-5bt提供高精度识别能力
- **机器学习模型（ML）**：专注结构化数据预测，XGBoost实现精准销售预测

#### **2. 统一路由机制**
- LLM通过意图识别自动判断用户需求类型
- 根据需求类型路由到最合适的处理模块
- 所有模块都封装为统一的Tool接口，便于扩展

#### **3. 标准化接口设计**
- 每类模型/工具都有明确的输入输出规范
- 参数提取与映射层确保数据格式一致
- 支持即插即用的模块化设计

#### **4. 颜色编码系统**
- 🔵 **蓝色**：大语言模型层（LLM）
- 🟣 **紫色**：深度学习层（DL）
- 🟠 **橙色**：机器学习层（ML）
- 🔴 **粉色**：外部API服务层
- 🟢 **绿色**：路由决策层

---

## 图4-5：Agent状态转移详细图（自主编排证明）

### 说明
详细展示LangGraph Agent的状态机设计，包括状态Schema定义、节点函数逻辑、条件边判断和循环控制机制，证明系统的自主编排能力。

### Mermaid 代码

```mermaid
stateDiagram-v2
    direction TB
    
    state "AgentState Schema" as StateSchema {
        [*] --> Messages
        Messages : messages: List[BaseMessage]<br/>存储对话历史
        Messages --> ToolCalls
        ToolCalls : tool_calls: Optional[List]<br/>待执行的工具调用
        ToolCalls --> Intermediate
        Intermediate : intermediate_results: Dict<br/>中间执行结果
    }
    
    state "Start Node" as Start {
        [*] --> Init
        Init : 构造HumanMessage<br/>content = user_query
    }
    
    state "Agent Node (call_model)" as AgentNode {
        [*] --> CheckRetry
        CheckRetry --> InvokeLLM
        InvokeLLM : llm_with_tools.invoke<br/>(state.messages)
        
        state "重试机制" as Retry {
            [*] --> TryCount
            TryCount : attempt < max_retries?
            TryCount -->|是| WaitTime
            WaitTime : 指数退避等待<br/>wait = 2^attempt + 1
            WaitTime --> InvokeLLM
            TryCount -->|否| Fallback
            Fallback : 降级响应<br/>generate_fallback_response
        }
        
        InvokeLLM --> ParseResult
        ParseResult : 解析LLM响应
        ParseResult -->|有tool_calls| SetToolCalls
        ParseResult -->|无tool_calls| DirectAnswer
        SetToolCalls : state.tool_calls =<br/>response.tool_calls
        DirectAnswer : state.messages.append<br/>(AIMessage)
    }
    
    state "Tools Node (execute_tools)" as ToolsNode {
        [*] --> IterateTools
        IterateTools : for tool_call in<br/>state.tool_calls
        
        state "工具执行" as Exec {
            [*] --> MapTool
            MapTool : 根据name映射到<br/>具体工具函数
            MapTool --> ValidateParams
            ValidateParams : 验证参数schema
            ValidateParams --> Execute
            Execute : tool.run<br/>(tool_call.args)
            Execute --> HandleError
            HandleError : try-except捕获异常
            HandleError -->|成功| StoreResult
            HandleError -->|失败| ErrorMsg
            StoreResult : intermediate_results<br/>[tool_name] = result
            ErrorMsg : 记录错误日志
        }
        
        IterateTools --> Exec
        Exec --> NextTool
        NextTool : 还有未执行工具?
        NextTool -->|是| IterateTools
        NextTool -->|否| ConstructToolMsg
        ConstructToolMsg : 构造ToolMessage列表<br/>添加到messages
    }
    
    state "Conditional Edge (should_continue)" as CondEdge {
        [*] --> CheckToolCalls
        CheckToolCalls : last_message有<br/>tool_calls吗?
        CheckToolCalls -->|是| GoToTools
        CheckToolCalls -->|否| GoToEnd
        GoToTools : return "tools"
        GoToEnd : return "__end__"
    }
    
    %% 状态转移
    Start --> AgentNode
    AgentNode --> CondEdge
    CondEdge -->|tools| ToolsNode
    CondEdge -->|__end__| End
    ToolsNode --> AgentNode
    
    End([End Node]) 
    
    %% 样式定义
    classDef schema fill:#fff9c4,stroke:#f9a825,stroke-width:2px;
    classDef node fill:#bbdefb,stroke:#1565c0,stroke-width:2px;
    classDef condition fill:#ffe0b2,stroke:#ef6c00,stroke-width:2px;
    classDef startend fill:#c8e6c9,stroke:#388e3c,stroke-width:3px;
    
    class StateSchema schema;
    class AgentNode,ToolsNode node;
    class CondEdge condition;
    class Start,End startend;
```

### 自主编排能力证明

#### **1. 状态Schema自主设计**
```
class AgentState(MessagesState):
    messages: List[BaseMessage]        # 对话历史
    tool_calls: Optional[List]         # 待执行工具
    intermediate_results: Dict         # 中间结果
```
- 继承LangGraph的MessagesState
- 自定义扩展字段满足业务需求
- 清晰的状态数据结构定义

#### **2. 节点函数定制开发**
- **call_model节点**：
  - 实现智能重试机制（指数退避）
  - 区分限流错误和其他错误
  - 降级响应保证系统可用性
  
- **execute_tools节点**：
  - 遍历执行多个工具调用
  - 参数验证和异常处理
  - 结果存储到中间状态

#### **3. 条件边逻辑实现**
```
def should_continue(state: AgentState) -> Literal["tools", "__end__"]:
    last_message = state['messages'][-1]
    if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
        return "tools"  # 继续执行工具
    return "__end__"    # 结束流程
```
- 自主编写判断逻辑
- 根据状态决定下一步
- 实现循环控制机制

#### **4. 循环控制与状态流转**
- **正常路径**：Agent → 条件边 → Tools → Agent（循环）→ 条件边 → End
- **重试路径**：Agent（限流）→ 等待 → Agent（重试）
- **降级路径**：Agent（多次失败）→ 降级响应 → End

#### **5. 错误处理机制**
- 每个节点都有try-except保护
- 详细的日志记录
- 多层降级策略确保不崩溃

### 关键创新点

1. **不是简单调用框架**：自主设计了状态Schema、节点逻辑、条件判断
2. **生产级健壮性**：重试、缓存、降级、日志等工程化特性
3. **可扩展架构**：新增工具只需注册，无需修改核心逻辑
4. **可控的执行流程**：通过状态图清晰掌控每一步的执行

---

## 使用说明

## 参考文献

[1] Brown T, Mann B, Ryder N, et al. Language Models are Few-Shot Learners[J]. Advances in Neural Information Processing Systems, 2020, 33: 1877-1901.

[2] Vaswani A, Shazeer N, Parmar N, et al. Attention Is All You Need[C]//Proceedings of the 31st International Conference on Neural Information Processing Systems (NIPS). 2017: 5998-6008.

[3] LangChain Team. LangChain: Building applications with LLMs through composability[M/OL]. GitHub Repository, 2023. https://github.com/langchain-ai/langchain

[4] Team L. LangGraph: Stateful agents for production environments[M/OL]. GitHub Repository, 2024. https://github.com/langchain-ai/langgraph

[5] LeCun Y, Bottou L, Bengio Y, et al. Gradient-based learning applied to document recognition[J]. Proceedings of the IEEE, 1998, 86(11): 2278-2324.

[6] Chen T, Guestrin C. XGBoost: A Scalable Tree Boosting System[C]//Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining. 2016: 785-794.

[7] OpenAI. GPT-4 Technical Report[R]. 2023.

[8] Xi Z, Chen W, Guo X, et al. The Rise and Potential of Large Language Model Based Agents: A Survey[J]. arXiv preprint arXiv:2309.07864, 2023.

---

## 图2-1：Transformer架构示意图

### 说明
展示Transformer模型的核心组件，包括Encoder-Decoder结构、Self-Attention机制和多頭注意力，帮助读者理解大语言模型的底层原理。

### Mermaid 代码

```mermaid
flowchart LR
    subgraph Input["📥 输入层"]
        Tokens[输入Token序列<br/>x₁, x₂, ..., xₙ]
    end
    
    subgraph Encoder["🔵 Encoder层 × N"]
        direction TB
        E1[Multi-Head<br/>Self-Attention]
        E2[Add & Norm]
        E3[Feed Forward<br/>Network]
        E4[Add & Norm]
        
        E1 --> E2
        E2 --> E3
        E3 --> E4
    end
    
    subgraph Decoder["🟠 Decoder层 × N"]
        direction TB
        D1[Masked Multi-Head<br/>Self-Attention]
        D2[Add & Norm]
        D3[Multi-Head<br/>Cross-Attention]
        D4[Add & Norm]
        D5[Feed Forward<br/>Network]
        D6[Add & Norm]
        
        D1 --> D2
        D2 --> D3
        D3 --> D4
        D4 --> D5
        D5 --> D6
    end
    
    subgraph Output["📤 输出层"]
        Softmax[Softmax]
        PredTokens[预测Token<br/>y₁, y₂, ..., yₘ]
    end
    
    Tokens --> Encoder
    Encoder -->|Context Vector| D3
    Tokens --> D1
    D6 --> Softmax
    Softmax --> PredTokens
    
    style Tokens fill:#e3f2fd,stroke:#1976d2,stroke-width:2px
    style E1 fill:#bbdefb,stroke:#1565c0,stroke-width:2px
    style D1 fill:#ffe0b2,stroke:#ef6c00,stroke-width:2px
    style PredTokens fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
```

### 图表特点

- **Encoder-Decoder架构**：左侧蓝色为Encoder，右侧橙色为Decoder
- **Self-Attention机制**：捕捉序列内部依赖关系
- **Cross-Attention机制**：Decoder关注Encoder的输出
- **残差连接**：Add & Norm模块防止梯度消失
- **多层堆叠**：N层Encoder和Decoder堆叠提升表达能力

### 关键技术点

1. **多头自注意力（Multi-Head Self-Attention）**：
   - 将Query、Key、Value分为多个头并行计算
   - 每个头关注不同的子空间信息
   - 最后拼接所有头的输出

2. **位置编码（Positional Encoding）**：
   - 由于Transformer无序列顺序信息
   - 使用正弦/余弦函数为每个位置生成唯一编码
   - 使模型能够感知词语的相对位置

3. **前馈神经网络（Feed Forward Network）**：
   - 两层全连接网络
   - 引入非线性变换
   - 每个位置独立处理

4. **残差连接与层归一化（Add & Norm）**：
   - 缓解深层网络的梯度消失问题
   - 加速训练收敛
   - 提升模型稳定性

---

## 图4-1：手写数字识别预处理流程

### 说明
展示从原始手写数字图片到模型输入的完整预处理流程，包括灰度化、尺寸调整、归一化和张量转换等关键步骤。

### Mermaid 代码

```mermaid
flowchart LR
    subgraph Step1["📸 步骤1：加载图像"]
        RawImg[原始图片<br/>任意尺寸/颜色]
    end
    
    subgraph Step2["⚫ 步骤2：灰度化"]
        GrayImg[灰度图像<br/>单通道 0-255]
    end
    
    subgraph Step3["📐 步骤3：尺寸调整"]
        Resize[Resize至28×28<br/>双线性插值]
    end
    
    subgraph Step4["🔄 步骤4：归一化"]
        Normalize[像素值归一化<br/>除以255 → 0-1范围]
    end
    
    subgraph Step5["🔢 步骤5：标准化"]
        Standardize[MNIST标准化<br/>mean=0.1307, std=0.3081]
    end
    
    subgraph Step6["📊 步骤6：张量转换"]
        Tensor[转换为Tensor<br/>添加批次维度<br/>形状: (1, 1, 28, 28)]
    end
    
    subgraph Step7["🧠 步骤7：模型推理"]
        Model[LeNet-5bt模型<br/>CNN推理]
        Result[输出结果<br/>预测数字 + 置信度]
    end
    
    RawImg --> GrayImg
    GrayImg --> Resize
    Resize --> Normalize
    Normalize --> Standardize
    Standardize --> Tensor
    Tensor --> Model
    Model --> Result
    
    style RawImg fill:#fff3e0,stroke:#f57c00,stroke-width:3px
    style GrayImg fill:#e0e0e0,stroke:#616161,stroke-width:2px
    style Resize fill:#bbdefb,stroke:#1565c0,stroke-width:2px
    style Normalize fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px
    style Standardize fill:#fff9c4,stroke:#f9a825,stroke-width:2px
    style Tensor fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    style Model fill:#e1f5ff,stroke:#0288d1,stroke-width:3px
    style Result fill:#ffebee,stroke:#c62828,stroke-width:3px
```

### 流程说明

#### **步骤1：加载图像**
- 用户上传任意尺寸、任意颜色格式的手写数字图片
- 支持JPG、PNG等常见格式

#### **步骤2：灰度化**
- 将彩色图像转换为单通道灰度图
- 像素值范围：0（黑色）- 255（白色）
- 减少计算复杂度，突出数字轮廓

#### **步骤3：尺寸调整**
- 使用双线性插值算法将图像调整为28×28像素
- 保持长宽比，避免变形
- 适配LeNet-5bt模型的输入要求

#### **步骤4：归一化**
- 将像素值从0-255范围缩放到0-1范围
- 公式：`pixel_value / 255.0`
- 加速模型收敛，提升数值稳定性

#### **步骤5：标准化**
- 使用MNIST数据集的统计信息进行标准化
- 均值：0.1307，标准差：0.3081
- 公式：`(x - mean) / std`
- 使输入分布与训练数据一致

#### **步骤6：张量转换**
- 将NumPy数组转换为PyTorch Tensor
- 添加批次维度：`(H, W)` → `(1, 1, H, W)`
- 最终形状：`(batch_size=1, channels=1, height=28, width=28)`

#### **步骤7：模型推理**
- 输入预处理后的张量到LeNet-5bt模型
- CNN提取层次化特征
- Softmax层输出10个类别的概率分布
- 返回预测数字（0-9）和置信度

### 技术要点

1. **图像反转处理**：
   - MNIST数据集是白底黑字
   - 如果用户上传图片是黑底白字，需要反转
   - 判断条件：`if np.mean(image_array) > 0.5: image_array = 1.0 - image_array`

2. **抗锯齿处理**：
   - Resize时使用抗锯齿算法
   - 避免边缘模糊影响识别准确率

3. **批次维度**：
   - 即使只处理单张图片，也要添加批次维度
   - PyTorch模型期望输入形状为`(N, C, H, W)`

---

## 图4-2：销售预测特征工程流程

### 说明
展示电商销售预测中从原始数据到100+维特征的完整构建流程，包括7类特征的提取和组合过程。

### Mermaid 代码

```mermaid
flowchart TB
    subgraph RawData["📊 原始输入数据"]
        R1[产品ID product_id]
        R2[店铺ID store_id]
        R3[月均销量 avg_monthly_sales]
        R4[上周销量 last_week_sales]
        R5[促销标志 promotion_flag]
        R6[月份 month]
    end
    
    subgraph FeatureEng["⚙️ 特征工程处理"]
        direction TB
        
        subgraph TimeFeat["🕐 时间特征"]
            T1[年/月/周/季度]
            T2[星期/节假日标识]
            T3[sin/cos周期编码]
        end
        
        subgraph LagFeat["⏮️ 滞后特征"]
            L1[过去1/2/3/4周销量]
            L2[过去8/12周销量]
            L3[滞后比率 lag_ratio]
        end
        
        subgraph RollingFeat["📈 滚动统计特征"]
            RL1[滚动均值 mean_2/4/8/12]
            RL2[滚动标准差 std_2/4/8/12]
            RL3[滚动最大/最小值]
            RL4[滚动中位数/偏度/峰度]
        end
        
        subgraph TrendFeat["📉 趋势特征"]
            TR1[一阶/二阶差分]
            TR2[增长率 growth_rate]
            TR3[移动平均斜率]
            TR4[RSI/MACD技术指标]
        end
        
        subgraph SeasonFeat["🌸 季节性特征"]
            S1[春夏秋冬季节标识]
            S2[圣诞节购物季]
            S3[黑色星期五时期]
            S4[南半球季节特征]
        end
        
        subgraph StatFeat["📊 统计特征"]
            ST1[累积销量/平均值]
            ST2[同比/环比增长]
            ST3[波动率 volatility]
            ST4[购买频率/忠诚度]
        end
    end
    
    subgraph FinalFeat["✅ 最终特征向量"]
        F1[100+维特征向量]
        F2[XGBoost模型输入]
    end
    
    R1 & R2 & R3 & R4 & R5 & R6 --> FeatureEng
    
    TimeFeat --> F1
    LagFeat --> F1
    RollingFeat --> F1
    TrendFeat --> F1
    SeasonFeat --> F1
    StatFeat --> F1
    
    F1 --> F2
    
    style RawData fill:#fff3e0,stroke:#f57c00,stroke-width:3px
    style FeatureEng fill:#e3f2fd,stroke:#1976d2,stroke-width:3px
    style TimeFeat fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px
    style LagFeat fill:#bbdefb,stroke:#1565c0,stroke-width:2px
    style RollingFeat fill:#fff9c4,stroke:#f9a825,stroke-width:2px
    style TrendFeat fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    style SeasonFeat fill:#ffe0b2,stroke:#ef6c00,stroke-width:2px
    style StatFeat fill:#ffcdd2,stroke:#c62828,stroke-width:2px
    style FinalFeat fill:#e8f5e9,stroke:#388e3c,stroke-width:3px
```

### 特征工程详解

#### **1. 时间特征（Time Features）**
- **基础时间**：年、月、周、季度、星期、一年中的第几天
- **节假日标识**：是否为巴西主要节日（元旦、劳动节、圣诞节等）
- **周期性编码**：使用sin/cos变换编码月份和周次
  - `month_sin = sin(2π × month / 12)`
  - `month_cos = cos(2π × month / 12)`
  - 更好地表示周期性模式，避免边界跳跃

#### **2. 滞后特征（Lag Features）**
- **历史销量**：过去1、2、3、4、8、12周的销售额
- **滞后比率**：当前销量与历史销量的比值
  - `sales_lag_ratio_1 = current / (lag_1 + ε)`
  - 反映销售的相对变化趋势

#### **3. 滚动统计特征（Rolling Statistics）**
- **窗口大小**：2、4、8、12周
- **统计指标**：
  - 滚动均值（rolling mean）
  - 滚动标准差（rolling std）
  - 滚动最大值/最小值
  - 滚动中位数
  - 滚动偏度（skewness，窗口≥4）
  - 滚动峰度（kurtosis，窗口≥5）
- **变异系数**：`CV = std / mean`，衡量波动程度
- **变化率**：`pct_change(periods=N)`，反映周期性变化

#### **4. 趋势特征（Trend Features）**
- **差分特征**：
  - 一阶差分：`sales_diff = sales[t] - sales[t-1]`
  - 二阶差分：`sales_diff2 = diff.diff()`
- **增长率**：`growth_rate = pct_change()`
- **对数收益率**：`log_return = log(sales[t] / sales[t-1])`
- **移动平均斜率**：通过线性回归计算趋势斜率
- **技术指标**：
  - RSI（相对强弱指数）：衡量超买超卖
  - MACD（移动平均收敛发散）：捕捉趋势变化

#### **5. 季节性特征（Seasonal Features）**
- **季节标识**：春夏秋冬（南半球季节与北半球相反）
- **特殊时期**：
  - 圣诞节购物季（第48周至次年第1周）
  - 黑色星期五时期（第46-48周）
  - 夏季/冬季时期
- **月初/月末**：识别月度销售模式

#### **6. 统计特征（Statistical Features）**
- **累积特征**：
  - 累积销量：`cumulative_sales = cumsum()`
  - 累积平均值：`cumulative_avg = cumulative / count`
- **同比增长**：`yoy_growth = pct_change(periods=12)`
- **环比增长**：`mom_growth = pct_change(periods=4)`
- **波动率**：不同窗口的标准差
- **客户行为**：
  - 购买频率：连续有销售的周数
  - 平均购买金额
  - 客户忠诚度：连续购买周数

### 特征一致性保障

**关键原则**：推理阶段的特征工程流程必须与训练阶段完全一致

1. **相同的特征生成逻辑**：所有100+维特征的计算公式保持一致
2. **相同的参数配置**：滚动窗口大小、滞后步数等超参数不变
3. **相同的缺失值处理**：使用相同的填充策略（如0填充或向前填充）
4. **相同的特征顺序**：确保特征向量维度顺序与训练时一致

**实现方式**：
- 将特征工程代码封装为独立函数 `_preprocess_features()`
- 训练和推理共用同一套代码
- 保存训练时的特征名称列表 `feature_names`
- 推理时严格按照保存的顺序构建特征向量

### 技术价值

通过上述精细化的特征工程，模型能够：
- ✅ 捕捉销售数据的**时间依赖性**（滞后特征）
- ✅ 识别**周期性模式**（滚动统计、季节特征）
- ✅ 发现**趋势变化**（差分、增长率、技术指标）
- ✅ 量化**波动程度**（标准差、变异系数）
- ✅ 理解**外部因素**影响（节假日、促销）

最终显著提升XGBoost模型的预测精度和泛化能力。
