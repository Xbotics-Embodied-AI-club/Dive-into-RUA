# Agent2Robot 课程大纲（v0.2）

核心理念：**Think · Act · Verify · Remember · Learn**

规划为六大模块、约 23 章、6 个阶段性实战。下表区分 **已交付** 与 **后续建设**；未实现章节不代表本仓库已具备对应代码。

## Part 01 智能体基础（Agent Fundamentals）

**阶段项目：** [Hello Robot Agent](../projects/01-hello-robot-agent/) — 最小可运行 Robot Agent。

| 状态 | 内容 | 仓库落点 |
|---|---|---|
| 已交付 | 环境与 Python、Agent 与具身模型、ReAct vs 固定计划 | `lessons/00`–`02`，`robot_agent` CLI |
| 规划中 | 更完整的模型工具调用实验、多工具编排专章 | 后续教材 |

## Part 02 机器人使用基础（Robot Fundamentals）

**阶段项目：** [Robot Skill Lab](../projects/02-robot-skill-lab/) — 二维机械臂红蓝分拣。

| 状态 | 内容 | 仓库落点 |
|---|---|---|
| 已交付 | 二维运动学仿真、技能调用、滑落注入、可视化 | `projects/02-robot-skill-lab/` |
| 规划中 | 机器人能力接口专章、状态/空间关系系统课、MuJoCo 选修 | 后续教材 |

## Part 03 智能体核心工程（Agent Harness Engineering）

**阶段项目：** [Robot Harness Lab](../projects/03-robot-harness-lab/) — 家庭取水闭环。

| 状态 | 内容 | 仓库落点 |
|---|---|---|
| 已交付 | Skill/Task 合同、Gateway、Evidence、Evaluator、安全与预算 | `lessons/03`，`robot_agent/core.py` |
| 已交付 | 多智能体、记忆、上下文、MCP、仿真评测 | `lessons/05`–`09` |
| 规划中 | 断点恢复专章、权限模型深化、统一评测协议 | 后续教材 |

## Part 04 机器人智能体开发（Robot-Use Agent）

**阶段项目：** [Robot-Use Agent Studio](../projects/04-robot-use-agent-studio/) — 可视化编排与实验台。

| 状态 | 内容 | 仓库落点 |
|---|---|---|
| 已交付 | 工作流序列、Studio 画布、日志与策略对比入口 | `lessons/04`，`projects/04-robot-use-agent-studio/` |
| 规划中 | Code as Policy、视觉空间接地、混合 VLA 调用（模型不得绕过执行层） | 后续教材 |

## Part 05 学习与持续改进（Learning & Self-Improvement）

**阶段项目：** [Embodied Agent RL Lab](../projects/05-embodied-agent-rl-lab/) — Rollout → 奖励 → 策略更新。

| 状态 | 内容 | 仓库落点 |
|---|---|---|
| 已交付 | CPU 表格 BC + 组内优势 REINFORCE（非完整 GRPO）、SFT 导出选修 | `lessons/10`，`robot_agent/rl.py`，`advanced/` |
| 规划中 | 真机在线、完整 GRPO/VLA-RL、策略版本发布与回滚流水线 | 后续教材 |

## Part 06 前沿研究与综合实践（Research & Frontier）

**阶段项目：** [Personal Robot Agent](../projects/06-personal-robot-agent/) — 个人毕业项目。

| 状态 | 内容 | 仓库落点 |
|---|---|---|
| 已交付 | 综合验收清单、前沿论文阅读表 | `lessons/11`–`12` |
| 规划中 | 按八维模板持续更新的论文/开源索引、真机 Demo 模板 | 后续教材 |

## 三条技术能力（差异化）

1. **Robot Agent Harness Engineering** — 可靠运行  
2. **Robot-Use Agent Engineering** — 通用模型如何使用机器人  
3. **Robot Agent Evaluation & Learning** — 评测与持续改进  
