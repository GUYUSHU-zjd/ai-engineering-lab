# LangChain 入门项目

## 项目结构
```text
📁 LangChain入门/
│   📁 config/                    # 配置文件目录
│   │   📄 settings.py            # 项目配置和设置
│   │
│   📁 data/                      # 数据文件目录
│   │   📄 Lifestyle_and_Health_Risk_Prediction_Synthetic_Dataset.csv
│   │
│   📁 tools/                     # 工具类目录
│   │   📄 search_tools.py        # 搜索引擎工具实现
│   │
│   📁 tests/                     # 测试文件目录（预留）
│   │
│   📄 .env                       # 环境变量配置文件
│   📄 app.py                     # 基础对话版本（教学示例1）
│   📄 agent_demo.py              # Agent版本（教学示例2）
│   📄 llm_zhipu.py               # 智谱AI LLM 包装器
│   📄 custom_parser.py           # 自定义输出解析器
│   📄 setup_and_test.py          # 环境验证和测试脚本
│   📄 requirements.txt           # 项目依赖列表
│
│   📁 __pycache__/               # Python 缓存文件（自动生成）
```

### 1. 基础对话版本 (app.py)
- 简单的对话机器人
- 使用 LLMChain + Memory
- 适合学习 LangChain 基础

### 2. Agent 版本 (agent_demo.py)  
- 智能助手，具备搜索能力
- 使用 Agent + Tools
- 适合学习高级功能

## 运行说明

1. 基础版本：
```bash
python app.py
```
2. Agent版本：
```bash
python agent_demo.py
```