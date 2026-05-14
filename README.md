# 企业办公智能体Agent系统

![Docs](https://img.shields.io/badge/%E6%96%87%E6%A1%A3-%E5%9C%A8%E7%BA%BF-green.svg?logo=readthedocs&label=Docs)
![Python](https://img.shields.io/badge/Python-3.12+-blue.svg)
![LangChain](https://img.shields.io/badge/LangChain-1.4+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-1.4+-green.svg)
![LangGraph](https://img.shields.io/badge/LangGraph-1.2+-green.svg)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0+-orange.svg)
![Redis](https://img.shields.io/badge/Redis-1.104+-red.svg)
![License](https://img.shields.io/badge/License-MIT-lightgrey.svg)


#### 介绍
🥇🥇🥇本项目为**企业级办公智能体Agent系统**，主打轻量化、高可扩展的智能办公解决方案，通过大模型\+智能工作流编排，替代传统人工重复性办公操作，覆盖企业日常办公全场景，支持自定义技能扩展、会话记忆留存、权限安全管控，适配中小企业及中大型企业私有化部署需求,基于 FastAPI + LangChain + LangGraph 构建的agent系统，通过自然语言交互完成日程、邮件、文档、会议、ERP 等多场景办公事务

#### 软件架构
本系统采用**分层模块化微服务架构**，基于FastAPI搭建高性能接口服务，依托LangChain实现大模型能力封装，结合LangGraph完成智能Agent工作流编排，搭配数据库与缓存实现数据持久化与高速访问，整体架构解耦性强、扩展性高、便于迭代维护。

#### 核心技术栈

- **开发语言**：Python 3\.12\+

- **后端框架**：FastAPI 1\.4\+（高性能异步接口服务）

- **大模型框架**：LangChain 1\.4\+、LangGraph 1\.2\+（Agent智能编排、状态机管理）

- **ORM框架**：SQLAlchemy 2\.0\+（数据库持久化操作）

- **缓存中间件**：Redis 1\.104\+（会话记忆、接口缓存、高频数据加速）

- **授权机制**：JWT 鉴权，实现用户身份安全校验

#### 项目分层结构

- **接口层**：apps/api/v1，统一提供对话、任务、技能调用REST接口

- **核心编排层**：apps/core，基于LangGraph实现Agent状态机、智能路由与任务编排

- **业务技能层**：apps/skills，封装日历、邮件、文档、会议、ERP五大类办公技能

- **服务支撑层**：apps/services，提供会话记忆、身份鉴权核心能力

- **工具通用层**：apps/utils，包含全局配置、日志管理、异常统一处理

#### 安装教程

本项目支持本地开发环境部署，操作简单、依赖轻量化，具体安装步骤如下：

1. **环境准备**
安装 **Python 3.12** 及以上版本，并配置好本地 Python 环境变量；
安装 Redis 服务并启动本地缓存服务，保证默认端口可正常访问。

2. **克隆项目仓库**
打开终端，执行以下命令拉取项目源码：
```bash
git clone 项目仓库地址
cd 项目文件夹
```

3.  **安装项目依赖**
使用 pip 批量安装所有依赖包：
```bash
pip install -r requirements.txt
```

4.  **初始化配置文件**
复制默认配置模板，修改数据库、Redis、大模型密钥等相关自定义参数，适配本地运行环境。

5.  **启动项目服务**
执行启动命令，运行 FastAPI 后端服务：
```bash
python main.py
```

#### 使用说明

1. **服务访问**
项目启动成功后，默认访问本地服务地址，可直接打开接口文档页面，查看全部API接口信息。

2. **基础对话使用**
通过接口发起自然语言对话，系统自动匹配对应技能模块，完成日程查询、邮件编辑、文档解析、会议预约等智能操作。

3. **会话记忆功能**
系统默认开启短期\+长期记忆机制，可留存用户对话上下文，实现连续对话、任务接续执行。

4. **自定义技能扩展**
参照扩展开发文档，基于技能基类快速新增自定义办公技能，注册后系统自动加载。

5. **权限与安全使用**
通过JWT令牌完成身份校验，支持多用户隔离使用，保障企业办公数据与对话数据安全。


#### 📚 文档索引

| 序号 | 文档 | 内容主题 |
| ---- | ---- | -------- |
| 00 | [项目计划书](./docs/00-项目计划书.md) | 介绍项目所有内容及项目定位、功能 |
| 01 | [项目概览](./docs/01-项目概览.md) | 项目定位、功能版图、技术栈 |
| 02 | [快速开始](./docs/02-快速开始.md) | 环境准备、安装、启动、第一个对话 |
| 03 | [系统架构](./docs/03-系统架构.md) | 分层设计、请求链路、目录结构 |
| 04 | [核心工作流 LangGraph](./docs/04-核心工作流-LangGraph.md) | `AgentGraph` 状态机、节点、路由逻辑 |
| 05 | [技能系统 Skills](./docs/05-技能系统-Skills.md) | 基类、注册中心、自动加载、五大技能 |
| 06 | [API 接口文档](./docs/06-API接口文档.md) | `/chat`、`/chat/simple`、`/tasks` 接口 |
| 07 | [服务层](./docs/07-服务层-记忆与鉴权.md) | 记忆存储、短期/长期记忆、JWT 鉴权 |
| 08 | [工具与配置](./docs/08-工具与配置.md) | `Settings`、日志、异常处理 |
| 09 | [扩展开发指南](./docs/09-扩展开发指南.md) | 新增技能、自定义节点、测试与调试 |


#### 🗺️ 推荐阅读路线

- **新手入门/初次接入项目**：`01 项目概览` → `02 快速开始` → `03 系统架构`，快速建立整体认知

- **深入理解 Agent 智能编排逻辑**：重点研读 `04 核心工作流 LangGraph`

- **业务功能二次开发、新增办公能力**：优先阅读 `05 技能系统` \+ `09 扩展开发指南`

- **前端对接、接口联调开发**：直接查阅 `06 API 接口文档`

- **运维部署、环境适配与上线**：参考 `02 快速开始` \+ `08 工具与配置`

#### 🧱 项目结构速览

- **项目入口**：\[main\.py\]\(\.\./main\.py\) — 初始化 FastAPI 应用、路由注册、服务启动入口

- **智能编排核心**：`apps/core/graph\.py` — LangGraph 状态机核心，负责 LLM 推理、工具调用与流程编排

- **办公技能中心**：`apps/skills/` — 内置 11 项办公技能，覆盖日历、邮件、文档、会议、ERP 五大业务分类

- **接口服务层**：`apps/api/v1/` — 统一提供智能对话入口、技能直接调用、任务管理等 REST 接口

- **公共支撑层**：`apps/services/`（会话记忆、身份鉴权）、`apps/utils/`（全局配置、日志工具、异常封装）

#### 参与贡献

1.  Fork 本仓库
2.  新建 Feat_xxx 分支
3.  提交代码
4.  新建 Pull Request


#### 特技

1.  使用 Readme\_XXX.md 来支持不同的语言，例如 Readme\_en.md, Readme\_zh.md
2.  Gitee 官方博客 [blog.gitee.com](https://blog.gitee.com)
3.  你可以 [https://gitee.com/explore](https://gitee.com/explore) 这个地址来了解 Gitee 上的优秀开源项目
4.  [GVP](https://gitee.com/gvp) 全称是 Gitee 最有价值开源项目，是综合评定出的优秀开源项目
5.  Gitee 官方提供的使用手册 [https://gitee.com/help](https://gitee.com/help)
6.  Gitee 封面人物是一档用来展示 Gitee 会员风采的栏目 [https://gitee.com/gitee-stars/](https://gitee.com/gitee-stars/)
