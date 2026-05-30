# 第10章：A2A 多Agent协作示例

基于 [hello-agents](https://pypi.org/project/hello-agents/) 框架，演示 Agent-to-Agent (A2A) 协议的多 Agent 协作模式。

## 项目文件

| 文件 | 说明 |
|------|------|
| `researcher_agent.py` | 研究员 Agent 服务，提供 `research` 技能，监听 `localhost:5000` |
| `coordinator_agent.py` | 协调者 Agent，接收用户研究请求后调用研究员获取资料并整理回复 |
| `client_agent.py` | 客服接待系统，内置技术专家 (`localhost:6000`) 和销售顾问 (`localhost:6001`) 两个 Agent 服务，接待员根据问题类型自动分发 |

## 环境准备

```bash
# 安装依赖
uv sync

# 配置 .env 文件（必填）
OPENAI_API_KEY=your_key
OPENAI_BASE_URL=your_base_url
LLM_MODEL=gpt-5.2
```

## 运行方式

### 示例一：协调者 + 研究员

```bash
# 终端1：启动研究员服务
uv run python researcher_agent.py

# 终端2：运行协调者
uv run python coordinator_agent.py
```

协调者收到用户请求后，通过 A2A 协议调用研究员的 `research` 技能获取资料，再整理回复。

### 示例二：客服接待系统（多Agent）

```bash
uv run python client_agent.py
```

该脚本会自动启动技术专家和销售顾问两个 Agent 服务，然后创建接待员 Agent。接待员根据客户问题类型（技术/销售）自动分发给对应专家处理。

## 架构说明

```
用户
 │
 ▼
协调者/接待员 (SimpleAgent + LLM)
 │
 ├──A2A──▶ 研究员 / 技术专家 (A2AServer, port 5000/6000)
 │
 └──A2A──▶ 销售顾问 (A2AServer, port 6001)
```

- **A2AServer**：通过 Flask 暴露 HTTP API，提供技能注册与执行
- **A2ATool**：SimpleAgent 的工具插件，通过 A2A 协议调用远程 Agent
- **SimpleAgent**：LLM 驱动的 Agent，根据 system_prompt 决策并调用工具

## 注意事项

- 如遇 SSL 证书验证失败，代码中已通过自定义 `httpx.Client(verify=ssl_ctx)` 并手动替换 `llm._client` 解决
- `a2a-sdk` v1.0 将 `A2AClient` 改名为 `Client`，代码中通过 `a2a.client.A2AClient = a2a.client.Client` 补丁兼容
