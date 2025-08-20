# Flash Crowd - 智能体平台

<div align="center">

![Flash Crowd Logo](https://img.shields.io/badge/Flash%20Crowd-AI%20Agent%20Platform-blue?style=for-the-badge&logo=robot)

**由江西智能化软件工程团队携手众灿互动公司共同打造的下一代智能体交互平台**

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.68+-green.svg)](https://fastapi.tiangolo.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

</div>

## 📖 项目简介

Flash Crowd 是一个现代化的智能体平台，旨在为用户提供多样化的 AI 智能体服务。该平台采用模块化设计，支持动态加载和管理多个智能体，为不同场景提供专业的 AI 解决方案。

### 🌟 核心特性

- **🤖 多智能体支持** - 支持同时运行多个专业化智能体
- **🔧 模块化架构** - 易于扩展和维护的模块化设计
- **📋 Schema 系统** - 完整的输入输出格式定义和验证系统
- **🎨 现代化界面** - 美观直观的聊天交互界面
- **⚡ 高性能** - 基于 FastAPI 的异步处理架构
- **🔌 插件化** - 支持自定义智能体和工具扩展
- **📱 响应式设计** - 完美适配桌面和移动设备
- **🔒 类型安全** - 基于 Pydantic 的数据验证和类型检查

## 🚀 快速开始

### 环境要求

- Python 3.10
- pip 包管理器

### 安装步骤

1. **克隆项目**
   ```bash
   git clone <repository-url>
   cd flash-crowd
   ```

2. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

3. **配置环境变量**
   
   创建 `.env` 文件并配置必要的环境变量：
   ```env
   # OpenAI API 配置
   OPENAI_API_KEY=your_openai_api_key
   OPENAI_BASE_URL=https://api.openai.com/v1
   
   # 其他配置
   DEBUG=True
   ```

4. **启动应用**
   ```bash
   python -m uvicorn main:app --host 0.0.0.0 --port 8000
   ```

5. **访问应用**
   
   打开浏览器访问：http://localhost:8000

## 🏗️ 项目架构

```
flash-crowd/
├── agents/                 # 智能体目录
│   ├── chat_agent/        # 聊天智能体
│   │   ├── dispatch_agent/    # 调度智能体
│   │   │   ├── schema.py      # Schema 定义
│   │   │   ├── agent.toml     # 配置文件
│   │   │   └── app.py         # 智能体实现
│   │   ├── answer_agent/      # 回答智能体
│   │   └── ...
│   └── tool_agent/        # 工具智能体
│       ├── process_agent/     # 处理智能体
│       ├── update_agent/      # 更新智能体
│       └── ...
├── app/                   # 应用核心
│   ├── router.py         # API 路由
│   └── schema/           # 数据模型
│       ├── chat_schema.py    # 聊天相关 Schema
│       └── agent_schema.py   # 智能体基础 Schema
├── core/                  # 核心配置
│   ├── conf.py            # 应用配置
│   ├── path_conf.py       # 路径配置
│   └── registrar.py       # 注册器
├── llms/                  # 大语言模型
│   └── chat_llm.py        # 聊天模型接口
├── utils/                 # 工具类
│   ├── agent_manager.py   # 智能体管理器
│   └── prompt_manager.py  # 提示词管理器
├── templates/             # 前端模板
│   └── index.html         # 主页面
├── static/                # 静态资源
│   ├── css/               # 样式文件
│   └── js/                # JavaScript 文件
├── docs/                 # 文档目录
│   └── schema_guide.md   # Schema 系统指南
└── main.py              # 应用入口
```

## 🔧 如何添加新智能体

### 1. 创建智能体目录

在 `agents/` 目录下创建新的智能体文件夹：

```bash
mkdir agents/chat_agent/my_new_agent
# 或
mkdir agents/tool_agent/my_new_agent
```

### 2. 创建配置文件

在智能体目录下创建 `agent.toml` 配置文件：

```toml
[agent]
name = "my_new_agent"
version = "1.0.0"
description = "我的新智能体"
author = "你的名字"

[llm]
model = "doubao-1-5-pro-32k-250115"
temperature = 0.7
max_tokens = 2000

[prompts]
system_prompt_path = "prompts/system.txt"
```

### 3. 定义 Schema（推荐）

创建 `schema.py` 文件定义输入输出格式：

```python
from app.schema.chat_schema import ChatIn
from app.schema.agent_schema import BaseAgentOut
from pydantic import BaseModel
from typing import Optional, List

class MyNewAgentIn(ChatIn):
    """智能体输入格式"""
    context: Optional[str] = None
    priority: Optional[int] = 1
    custom_param: Optional[str] = None

class MyNewAgentOut(BaseModel):
    """智能体输出格式"""
    result: str
    confidence: Optional[float] = None
    suggestions: Optional[List[str]] = None
    status: str = "completed"
```

### 4. 实现智能体逻辑

创建 `app.py` 文件实现智能体的核心逻辑：

```python
async def run(query: str, chat_llm, llm_config):
    """
    智能体的主要执行函数
    
    参数:
        query: 用户输入的查询
        chat_llm: LLM 实例
        llm_config: LLM 配置
    
    返回:
        智能体的响应结果
    """
    # 在这里实现你的智能体逻辑
    response = await chat_llm.chat(query)
    
    # 如果定义了输出 Schema，可以返回结构化数据
    return {
        "result": response,
        "confidence": 0.9,
        "status": "completed"
    }
```

### 5. 创建提示词文件

在智能体目录下创建 `prompts/` 文件夹和相应的提示词文件：

```bash
mkdir agents/chat_agent/my_new_agent/prompts
echo "你是一个有用的AI助手..." > agents/chat_agent/my_new_agent/prompts/system.txt
```

### 6. 重启应用

重启应用程序，新的智能体将自动被发现和加载。

### 📋 Schema 系统

Flash Crowd 支持完整的 Schema 系统来定义智能体的输入输出格式：

- **类型安全**: 基于 Pydantic 的数据验证
- **自动验证**: 输入数据自动验证
- **文档化**: 清晰的接口定义
- **可扩展**: 支持自定义字段和验证规则

详细使用方法请参考 [Schema 系统指南](docs/schema_guide.md)。

## 🎯 查看效果

### 1. 启动应用
```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 2. 访问界面
打开浏览器访问 http://localhost:8000

### 3. 选择智能体
在界面顶部的下拉菜单中选择您想要使用的智能体

### 4. 开始对话
在输入框中输入消息，点击发送按钮或按回车键开始与智能体对话

## 🛠️ 开发指南

### API 接口

#### 聊天接口
```http
POST /chat
Content-Type: application/json

{
    "messages": [
        {"role": "user", "content": "用户消息"}
    ],
    "agent": "智能体名称"
}
```

#### 智能体列表
```http
GET /agents
```

### 自定义配置

您可以通过修改以下文件来自定义平台：

- `core/conf.py` - 应用核心配置
- `templates/index.html` - 前端界面
- `static/css/` - 样式文件

## 🤝 贡献指南

我们欢迎社区贡献！请遵循以下步骤：

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 👥 开发团队

**江西智能化软件工程团队 × 众灿互动公司**

- 项目架构设计与核心开发
- 智能体框架设计
- 前端界面开发
- 系统集成与优化

## 📞 联系我们

如有问题或建议，请通过以下方式联系我们：

- 📧 Email: [联系邮箱]
- 🐛 Issues: [GitHub Issues]
- 💬 讨论: [GitHub Discussions]

---

<div align="center">

**感谢使用 Flash Crowd 智能体平台！**

Made with ❤️ by 江西智能化软件工程团队 × 众灿互动公司

</div>