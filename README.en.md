# Enterprise Office Agent System

![Python](https://img.shields.io/badge/Python-3.12+-blue.svg)
![LangChain](https://img.shields.io/badge/LangChain-1.4+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-1.4+-green.svg)
![LangGraph](https://img.shields.io/badge/LangGraph-1.2+-green.svg)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0+-orange.svg)
![Redis](https://img.shields.io/badge/Redis-1.104+-red.svg)
![License](https://img.shields.io/badge/License-MIT-lightgrey.svg)

#### Introduction
This project is an **Enterprise-level Office Agent System**, featuring a lightweight and highly scalable intelligent office solution. Leveraging large language models and intelligent workflow orchestration, it replaces traditional repetitive manual office work and covers all daily enterprise office scenarios.

It supports custom skill extension, conversation memory persistence, and permission security control, meeting the private deployment needs of small, medium and large enterprises.

Built on FastAPI + LangChain + LangGraph, the agent system handles office tasks such as schedule management, emails, documents, meetings and ERP operations through natural language interaction.

#### Software Architecture
The system adopts a **layered modular microservice architecture**.

It builds high-performance interface services based on FastAPI, encapsulates LLM capabilities via LangChain, and implements intelligent Agent workflow orchestration with LangGraph.

Combined with database and cache, it realizes data persistence and high-speed access.

The overall architecture features low coupling, high scalability, and easy iteration and maintenance.

#### Core Tech Stack
- **Programming Language**: Python 3.12+
- **Backend Framework**: FastAPI 1.4+ (High-performance asynchronous API service)
- **LLM Framework**: LangChain 1.4+, LangGraph 1.2+ (Agent orchestration & state machine management)
- **ORM Framework**: SQLAlchemy 2.0+ (Database persistence)
- **Cache Middleware**: Redis 1.104+ (Conversation memory, API caching, high-frequency data acceleration)
- **Authentication**: JWT authentication for secure user identity verification

#### Project Layered Structure
- **API Layer**: `apps/api/v1` — Provides unified REST interfaces for conversation, task and skill invocation
- **Core Orchestration Layer**: `apps/core` — Implements Agent state machine, intelligent routing and task orchestration based on LangGraph
- **Business Skill Layer**: `apps/skills` — Encapsulates five major office skill categories: calendar, email, document, meeting and ERP
- **Service Support Layer**: `apps/services` — Provides core capabilities including conversation memory and identity authentication
- **Common Utility Layer**: `apps/utils` — Global configuration, log management and unified exception handling

#### Installation Guide
This project supports deployment in local development environments with simple operations and lightweight dependencies.

1. **Environment Preparation**
Install Python 3.12 or above and configure environment variables; install and start Redis service to ensure default port accessibility.

2. **Clone Repository**
Open your terminal and run:
```bash
git clone your-repository-url
cd project-folder
```

3. **Install Dependencies**
Install all dependencies via pip:
```bash
pip install -r requirements.txt
```

4. **Initialize Configuration**
Copy the default configuration template, then modify database, Redis and LLM API key parameters to fit your local environment.

5. **Start Service**
Run the FastAPI service:
```bash
python main.py
```

#### Usage Instructions
1. **Service Access**
After startup, access the local service address to open the API documentation page for viewing and online debugging of all interfaces.

2. **Basic Conversation**
Initiate natural language conversations via APIs. The system automatically identifies office requirements, matches corresponding skill modules, and completes schedule inquiry, email editing, document parsing, meeting reservation and other intelligent operations.

3. **Conversation Memory**
Short-term and long-term memory are enabled by default. The system retains conversation context to support continuous dialogue and task resumption without repeated input.

4. **Custom Skill Extension**
Refer to the extension development document to quickly add custom office skills based on the base skill class. New skills are automatically loaded after registration without modifying core source code.

5. **Permission & Security**
Identity verification is implemented via JWT tokens with multi-user isolation, ensuring the security of enterprise office data and conversation records.

#### 📚 Documentation Index
| No. | Document | Topic |
| ---- | ---- | ---- |
| 00 | [Project Plan](./docs/00-项目计划书.md) | Project overview, positioning and features |
| 01 | [Project Overview](./docs/01-项目概览.md) | Project positioning, feature map and tech stack |
| 02 | [Quick Start](./docs/02-快速开始.md) | Environment setup, installation, startup and first conversation |
| 03 | [System Architecture](./docs/03-系统架构.md) | Layered design, request link and directory structure |
| 04 | [Core Workflow LangGraph](./docs/04-核心工作流-LangGraph.md) | AgentGraph state machine, nodes and routing logic |
| 05 | [Skill System](./docs/05-技能系统-Skills.md) | Base class, registration center, auto-loading and five major skills |
| 06 | [API Documentation](./docs/06-API接口文档.md) | `/chat`, `/chat/simple`, `/tasks` interfaces |
| 07 | [Service Layer](./docs/07-服务层-记忆与鉴权.md) | Memory storage, short/long-term memory and JWT authentication |
| 08 | [Tools & Configuration](./docs/08-工具与配置.md) | Settings, logging and exception handling |
| 09 | [Extension Development Guide](./docs/09-扩展开发指南.md) | Add new skills, custom nodes, testing and debugging |

#### 🗺️ Recommended Reading Path
- **Newcomer Getting Started**: `01 Project Overview` → `02 Quick Start` → `03 System Architecture`
- **In-depth Agent Logic**: Focus on `04 Core Workflow LangGraph`
- **Secondary Development & New Features**: Read `05 Skill System` + `09 Extension Development Guide`
- **Frontend Integration & API Debugging**: Refer directly to `06 API Documentation`
- **Operation & Deployment**: Follow `02 Quick Start` + `08 Tools & Configuration`

#### 🧱 Project Structure Overview
- **Entry**: [main.py](./main.py) — FastAPI application initialization, route registration and service entry
- **Agent Core**: `apps/core/graph.py` — LangGraph state machine core for LLM reasoning, tool calling and workflow orchestration
- **Office Skill Center**: `apps/skills/` — Built-in 11 office skills covering calendar, email, document, meeting and ERP
- **API Service Layer**: `apps/api/v1/` — Provides unified REST APIs for intelligent conversation, skill invocation and task management
- **Basic Support Layer**: `apps/services/` (conversation memory & authentication), `apps/utils/` (global config, logging & exception encapsulation)

#### Contributing
1. Fork this repository
2. Create your feature branch: `Feat_xxx`
3. Commit your changes
4. Create a Pull Request

#### Tips
1. Use `Readme_XXX.md` for multi-language support, e.g. `Readme_en.md`, `Readme_zh.md`
2. Gitee Official Blog: [blog.gitee.com](https://blog.gitee.com)
3. Explore excellent open-source projects at: https://gitee.com/explore
4. GVP (Gitee Valuable Project) is a comprehensive evaluation of outstanding open-source projects on Gitee
5. Official Gitee Documentation: https://gitee.com/help
6. Gitee Cover Character is a column showcasing outstanding developers on Gitee

