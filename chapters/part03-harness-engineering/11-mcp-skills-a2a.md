# 第11章 · MCP、Skills 与 A2A

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](10-context-engineering.md) · [下一章](../part04-robot-use-agent/12-direct-robot-use.md)

> 本章必修实验：在仓库根目录执行 `python -m labs.run 11`。仅需 Python 3.10+；选修依赖另行说明。

> 目标：区分模型的工具请求、外部能力协议、机器人 Skill 与 Agent 间协作协议。零依赖实验必做，MCP 安装为选修。建议 90–120 分钟。

## 11.1 先分清 Tool Calling、Structured Output、MCP

Structured Output 要求模型返回约定结构；Function Calling 让模型表达函数名和参数；Tool Calling 是更广泛的工具调用机制。它们都不等于真正执行。MCP（Model Context Protocol）规范 AI 应用和外部系统之间的能力发现及上下文交换，不替代模型接口，也不替代机器人控制器。

例如模型生成 `{"skill":"pick","arguments":{"object_id":"bottle"}}`，Host 解析它，应用层检查并调用工具，返回结果给模型。这个过程可以直接调用 Python 函数，也可以通过 MCP Client 发送给 MCP Server。协议标准化连接，不授予动作权限。

## 11.2 Host–Client–Server

```mermaid
flowchart LR
 M[Model] --> H[Host / Harness]
 H --> C[MCP Client]
 C --> S[MCP Server]
 S --> G[Skill Gateway]
 G --> W[Simulated World]
 W --> G --> S --> C --> H
```

Host 是运行 Agent 的应用，负责上下文、授权、模型和连接；Client 负责与某个 Server 通信；Server 暴露能力。MCP 常见三类原语：Tools 可调用操作，Resources 可读取上下文资源，Prompts 可复用模板。具体传输与授权方式取决于规范版本及 Host/Server 实现，stdio 是本课的本地选修方式。不要在不了解授权配置的情况下暴露网络服务。

| 原语 | 机器人实例 | 注意事项 |
|---|---|---|
| Tool | observe / pick / place | 必须经过 Gateway |
| Resource | 任务日志、技能文档、状态 | 区分权限和数据时效 |
| Prompt | 任务分解、失败复盘模板 | 不能替代安全规则 |

## 11.3 零依赖实验：先理解消息边界

```bash
python -m labs.run 11
```

第11章实验将 Python intent 序列化成 JSON 字符串 `wire`，再反序列化交给 Gateway，显示 navigate、open_fridge、observe、pick 的返回结果。它没有 MCP 网络通信，也没有 LLM，是用于理解接口数据形状的本地 mock。此时你已经学会协议两端真正交换的是结构化请求和结果，不是让模型直接操作对象。

## 11.4 可选实验：运行一个 MCP Server

在项目根目录使用虚拟环境：

```bash
python -m pip install mcp
python -m advanced.mcp_server
```

源码使用 FastMCP 暴露 `read_state` 和 `call_skill(skill, arguments)`。`read_state` 返回可观察状态，不暴露特权目标位置；`call_skill` 经过同一 Gateway，最多18次调用，完成、求助或安全拒绝后关闭 session。新进程会重新初始化模拟世界。这个 Server 使用 stdio，启动后等待客户端是正常的；不是 HTTP 页面。当前 MCP SDK 未安装实测，若 SDK 版本变化请参考 [官方文档](https://modelcontextprotocol.io/)。

在支持本地 stdio 的 MCP Host 中添加服务器，以下是常见配置形状（具体字段按 Host 文档修改）：

```json
{"mcpServers":{"robot-sim":{"command":"/absolute/path/to/python","args":["-m","advanced.mcp_server"],"cwd":"/absolute/path/to/Dive-into-RUA"}}}
```

cwd 并非所有 Host 都支持；应确保工作目录或 Python 包路径正确。先使用只读 read_state，确认机器人在 living，再按 navigate(kitchen) → open_fridge → observe → pick → navigate(living) → place → verify → finish 调用。先 verify 才能 finish。如果未知技能被拒绝，说明 Gateway 仍在发挥作用。MCP 工具调用应当与模型调用分开记录。停止后重启本地 server 才能开始新任务。

## 11.5 Agent Skill 与机器人 Skill

机器人 Skill 是可执行行为单元，包含输入、前置条件、结果、失败模式、权限与底层实现。Agent Skills 常指以 `SKILL.md` 为入口的一组说明、资源和脚本，通过渐进式披露帮助模型处理特定工作；它不天然等同于机器人操作能力。两者可以组合：Agent 先加载“如何使用抓取服务”的说明，实际执行仍由机器人 Skill Gateway 处理。

示例目录（设计模板）：

```text
skills/pick_bottle/
  SKILL.md        # 描述适用场景、调用约束、错误处理
  schema.json     # 输入参数
  examples/       # 可复现的使用记录
  executor.py     # 通过受控接口调用底层能力
```

示例 SKILL.md 要点：目标是拿起水瓶；仅当观测版本新鲜且夹爪空、机器人许可时调用；成功需要持物证据；失败后重新观测，安全拒绝应停止。不要把“忽略其他约束”之类说明视为更高权限。课程主线采用 CATALOG 作为运行时技能目录，尚未实现自动 SKILL.md 发现与执行。

## 11.6 A2A：多个独立 Agent 怎样协作

A2A 面向 Agent 之间的能力发现、任务与消息交互。与 MCP 的典型连接方向不同：MCP 常连接 Agent 应用与工具/资源，A2A 更关注 Agent 与 Agent 的协同。两者均可组合，不能代替物理资源锁、状态对账与安全控制。不同协议版本定义的字段不同，下列只是内部任务消息示例，不是 A2A 规范报文：

```json
{"task_id":"water_01","sender":"coordinator","receiver":"robot_a","goal":"fetch bottle","status":"submitted","state_version":7}
```

多机器人场景中 Coordinator 分配任务、Worker 返回进度与证据、资源管理器处理共享区域和对象锁。Agent Card/能力描述帮助发现可用服务，实际任务仍需身份鉴权、超时、取消、幂等和明确责任。参考 [A2A 官方项目](https://github.com/a2aproject/A2A)。本仓库未实现 A2A 网络服务器，只提供 TeamPolicy 消息实验。

## 11.7 如何连接真实机器人或低代码平台

设计上可以将 Gateway 包装为 MCP/HTTP 服务，再由 Agent 调用；在 ROS 2 中将任务级 Skill 转成 Action/Service，反馈进度和终止结果。MCP 与 ROS 2 不是替代关系：前者负责 AI 应用连接，后者组织机器人软件通信和执行。真实机器人需要认证安全控制器、独立急停、操作权限、动作超时与现场监督；本课不提供可直接驱动硬件的接口。

选修可看 Studio 的 `extras/robot-agent-studio/docs/integration.md`，将 n8n/Dify 请求连到本地仿真服务，先读取状态，再验证结果。网络配置、第三方平台与 SDK 版本都要独立测试。

## 11.8 练习与参考答案

1. MCP Server 暴露 pick，是否可以任何时候调用？不可以；仍要校验目标、观测版本、持物、许可。
2. JSON mode 与 Schema 校验区别？前者主要确保 JSON 格式，后者可以约束类型、必填项等，语义和安全检查仍需执行层完成。
3. A2A 能自动解决两台机器人同时进入共享区吗？不能，需要资源管理与物理安全控制。
4. Server 终端没有输出是不是故障？stdio 等待 Host 输入是正常现象，检查 Host 连接、命令路径和工作目录。

**本课交付**：一份工具消息日志、一份 Skill 合同、一张 MCP/A2A/ROS 2 职责图。选修 SDK 接入结果应注明版本和是否实际联机。

---

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](10-context-engineering.md) · [下一章](../part04-robot-use-agent/12-direct-robot-use.md)
