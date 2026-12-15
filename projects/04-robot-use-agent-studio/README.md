<div align="center">

# Robot Agent Studio

**从零构建具身智能低代码平台 · Visual Development for Embodied Agents**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](#快速启动)
[![Simulation](https://img.shields.io/badge/Simulation-2--DOF-14b8a6)](#实验结果)
[![Tests](https://img.shields.io/badge/Unit_tests-6_passed-22c55e)](#实验结果)
[![MCP](https://img.shields.io/badge/MCP-optional-8b5cf6)](docs/integration.md)

[中文](README.md) · [English](README_EN.md) · [开发教程](docs/tutorial.md) · [Dify / n8n / MCP](docs/integration.md)

</div>

![Robot Agent Studio 实际运行界面](docs/assets/studio.png)

> Hello Agents 第五章具身智能扩展实践。把机器人感知、抓取、放置、验证和失败恢复封装为可编排节点，将上一章 Robot Agent Lab 的二维仿真及技能执行器升级为真正可执行的工作流编辑器。

## 核心功能

- **Workflow Editor**：拖动节点，点击端口再点击目标节点连线；添加、删除、修改分支；导入/导出 JSON。
- **Workflow Runtime**：支持顺序执行、条件分支、循环、步数预算、失败恢复与任务后置条件验证。
- **Robot Simulator**：Python 实时计算双关节运动学和理想化抓持，随机位置、滑落注入、实时动画；不是录制回放。
- **Agent Node**：默认使用规则决策；可选 OpenAI-compatible API，用真实 LLM 选择下一步技能（本次未联网验证）。
- **Integration**：HTTP API 已验证；MCP Server 与 n8n 示例配置可供扩展，未在第三方平台运行验证。
- **Observability**：活动节点高亮、物体状态、成功计数、重试次数、日志 JSON 导出。

## 快速启动

Python 3.10+，核心只使用标准库，无需 GPU、API Key、npm 或 Docker。

```bash
# 解压后进入项目根目录
cd projects/04-robot-use-agent-studio
python -m studio.server
```

浏览器打开 **http://127.0.0.1:8765**。Windows 也可以双击 `start.bat`（需 Python 已加入 PATH）。

1. 选择 `Skill workflow` 模板，勾选 `Slip fault`。
2. 点击 `Validate` 校验图，再点击 `Run`。
3. 在右侧观察机械臂及失败恢复过程。`Step` 单步执行；`Pause` 在当前节点完成后暂停。
4. 切换 `Agent loop` 模板：Agent 节点反复读取状态、选择技能、执行并校验目标。
5. 修改连线、添加节点，用 `Export JSON` 保存自己的工作流；使用 `Import JSON` 重新加载。

**这是本地应用，不是 GitHub Pages 静态网页。** 在 GitHub 首页可直接展示截图，运行需启动 Python 服务。

## 架构

```mermaid
flowchart TD
    UI[Visual workflow editor] --> API[Local HTTP API]
    D[Dify / n8n] -. HTTP .-> API
    API --> R[Bounded graph runtime]
    R --> A[Rule / optional LLM Agent]
    R --> F[Reflection / retry]
    R --> S[Skill executor]
    A --> S
    MCP[Optional MCP server] --> S
    S --> E[Planar simulator]
    E --> O[Observation + verification]
    O --> R
    R --> T[Trace + metrics]
    T --> UI
```

MCP Server 使用自己的独立仿真环境；HTTP 服务的技能会话与画布执行会话也是分离的，避免意外共用状态。

## 节点库

| 节点 | 功能 | 输出端口 |
|---|---|---|
| Start | 固定颜色分拣目标 | ok |
| Observe | 刷新环境状态 | ok |
| Select | 选择未完成目标 | ok / done |
| Grasp | 抓取目标，校验状态 | ok / fail |
| Place | 放入对应颜色区域 | ok / fail |
| Verify | 校验全部物体是否正确分拣 | ok / fail |
| Reflection | 规则诊断、刷新环境、慢速重试 | ok / fail |
| Agent | 规则或 LLM 技能选择 | ok / fail |
| Finish | 验证后结束 | — |
| Stop | 停止仿真执行 | — |

`Reflection` 为错误码驱动的恢复策略，不是模型自我训练；`Finish` 只有环境状态满足目标才返回成功。

## 实验结果

```bash
python -m unittest discover -s tests -v
python -m studio.evaluate
```

| 模板 | 正常 | 一次性滑落 |
|---|---:|---:|
| Skill workflow | 20/20 | 20/20 |
| Agent loop (规则) | 20/20 | 20/20 |

共 80 个 episode，6 个单元测试通过，另验证了 HTTP API 与浏览器内存页面的真实后端交互、两套模板及单步执行。当前环境禁止浏览器直接导航本地 HTTP 服务，因此浏览器测试采用内存页面桥接本地 HTTP API；普通本地浏览器导航尚需在用户机器验证。完整结果见 `examples/evaluation.json`。

这些结果只验证工作流逻辑和理想运动学环境，不代表真实机器人、真实 LLM 或物理抓取性能。滑落为一次性人为状态变化；没有接触、摩擦及碰撞规划。

## 项目结构

```text
robot-agent-studio/
├── studio/
│   ├── workflow.py          # 图校验与有界执行
│   ├── server.py            # 本地 HTTP 服务
│   ├── agent.py             # 复用上一章技能、LLM、Agent 核心
│   ├── sim.py               # 二维运动学，保留可选 PyBullet 源码
│   ├── mcp_server.py        # 可选 FastMCP 适配
│   └── evaluate.py          # 批量实验
├── web/index.html           # 可视化编排 + 仿真 UI
├── examples/                # 两套 JSON 工作流、n8n 示例、实验结果
├── docs/                    # 教程、接入指南、真实运行截图
├── tests/                   # 单元测试及浏览器测试
├── .github/workflows/ci.yml # Python CI
└── start.bat
```

## 接入 Dify / n8n / MCP

本地 HTTP API：`POST /api/run` 完整执行工作流；`POST /api/robot/reset` 初始化独立技能会话；`POST /api/robot/skill` 调用技能。详见 [接入说明](docs/integration.md)。

可选模型配置：设置 `LLM_BASE_URL`（包含服务需要的 `/v1` 等路径）、`LLM_MODEL_ID`、`LLM_API_KEY` 环境变量，然后选择 Agent loop 并勾选 LLM。密钥仅存在服务端环境变量，不进入网页。LLM 调用会产生提供商费用，错误时受执行预算约束。默认不调用模型。

可选 MCP：`pip install -r requirements-optional.txt`，再执行 `python -m studio.mcp_server`（stdio）或 `python -m studio.mcp_server --http`（本机 HTTP）。未实际安装 MCP SDK 验证。

## 后续路线

- v0.1：可视化图编辑、技能执行与故障注入（当前）。
- v0.2：MuJoCo / PyBullet 实际验证、RGB-D 观测、仿真适配协议。
- v0.3：Dify / n8n 端到端集成、MCP 会话隔离、技能注册插件。
- v0.4：VLA / RL 策略、行为树、Rollout 数据与评测。

目前仅用于本地仿真教学，不提供生产级认证、物理安全控制、真实机器人接口或云部署。请勿将无认证服务暴露公网。尚未选择开源许可证，正式公开发布前请确认授权方式。
