# Agent2Robot：动手学 Robot-Use Agent

**From Agent Fundamentals to Robot-Use Intelligence**

面向初学者的 Robot-Use Agent 开源实践教程：连接 AI Agent Engineering 与 Robotics Engineering，从大模型智能体基础出发，学会让通用智能体感知、理解并使用机器人，构建具备自主规划、可靠执行、失败恢复与持续学习能力的具身智能体。

**核心理念：Think · Act · Verify · Remember · Learn**

![机器人端着水瓶，从打开的冰箱走向客厅](docs/assets/banner.jpg)

[在浏览器里边读边看它跑](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/) · [English](README_EN.md) · [课程大纲](curriculum/OUTLINE.md)

当前版本 **v0.2**：14 课可运行教材 + 轻量仿真 + Harness + Memory/Context + Studio + CPU 策略学习。规划中的 23 章完整教材见大纲；未标注「已交付」的内容不代表本仓库已实现。

不用 GPU、不用 API Key、不用真机即可跑通主线（符号仿真）。不要求 ROS / MuJoCo。

---

## 目录

1. [项目介绍](#01-项目介绍)
2. [快速体验](#02-快速体验)
3. [课程设计与学习路线](#03-课程设计与学习路线)
4. [完整课程目录](#04-完整课程目录)
5. [项目目录结构](#05-项目目录结构)
6. [安装与运行](#06-安装与运行)
7. [30 天学习计划](#07-30-天学习计划)
8. [评测与项目质量](#08-评测与项目质量)
9. [Roadmap](#09-roadmap)
10. [社区与贡献指南](#10-社区与贡献指南)

---

## 01 项目介绍

### 项目定位

用「冰箱取水 → 放到茶几」等可复现任务，把 **Model + Harness + Skills + Runtime** 串成实验：策略只提议，Gateway 裁决，Evaluator 只认独立证据。模型不得绕过执行层直接控电机。

### 三项核心能力

1. **Robot Agent Harness Engineering** — 合同、网关、证据、安全与预算，解决可靠运行  
2. **Robot-Use Agent Engineering** — 通用模型如何使用机器人（工作流 / Studio，预留 VLA 路线）  
3. **Robot Agent Evaluation & Learning** — 评测、Rollout、奖励与策略改进  

### 适用人群

- 具身智能初学者、高校学生与科研人员  
- 从大模型 Agent 转向具身智能的开发者  
- 需要 Harness / 任务规划的机器人工程师  
- 关注 VLA、Agentic RL 与开源实践的学习者  

### 项目特色

零基础友好 · 实践驱动 · 软硬件解耦 · 系统化覆盖 Agent / Harness / Skill / Memory / Context / MCP / Evaluation / Agentic RL · 前沿索引与阶段项目交付。

---

## 02 快速体验

### 网页 Demo

打开 [在线课程页](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/)。实验室 [`#home`](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#home)，第 00–12 课 [`#00`](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#00) … [`#12`](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#12)。本地打开 `docs/index.html`。

### 这条路会出事

![六步：客厅、打开冰箱、观察、瓶子滑落、再看一眼、放到茶几](docs/assets/route.jpg)

第 4 步瓶子掉了。旧观察过期，Gateway 拒绝用过期观察去抓。反馈策略多走两步成功；固定计划走完原列表后求助。

### 本机一条命令

```bash
python -m robot_agent.cli run --scenario slip
python -m unittest discover -s tests -v
```

### 阶段项目速览

| 项目 | 路径 | 一句话 |
|---|---|---|
| Hello Robot Agent | [projects/01-hello-robot-agent](projects/01-hello-robot-agent/) | 最小 Agent Loop |
| Robot Skill Lab | [projects/02-robot-skill-lab](projects/02-robot-skill-lab/) | 二维臂分拣 + GIF |
| Robot Harness Lab | [projects/03-robot-harness-lab](projects/03-robot-harness-lab/) | 取水合同与验收 |
| Robot-Use Agent Studio | [projects/04-robot-use-agent-studio](projects/04-robot-use-agent-studio/) | 可视化编排 |
| Embodied Agent RL Lab | [projects/05-embodied-agent-rl-lab](projects/05-embodied-agent-rl-lab/) | CPU 策略学习 |
| Personal Robot Agent | [projects/06-personal-robot-agent](projects/06-personal-robot-agent/) | 毕业交付清单 |

---

## 03 课程设计与学习路线

按「基础知识 → 机器人使用 → 核心工程 → 综合实践 → 持续学习 → 前沿研究」展开。

```text
Part 01 智能体基础     Hello Robot Agent（课 00–02）
Part 02 机器人使用     Robot Skill Lab（二维仿真项目）
Part 03 核心工程       Robot Harness Lab（课 03、05–09）
Part 04 Robot-Use      Studio + 工作流（课 04）
Part 05 学习改进       Embodied Agent RL Lab（课 10）
Part 06 前沿与综合     Personal Robot Agent（课 11–12）
```

完整规划与「已交付 / 规划中」见 [curriculum/OUTLINE.md](curriculum/OUTLINE.md)。

---

## 04 完整课程目录

| 课 | 模块 | 知识点 | 实验 | 难度 |
|---|---|---|---|---|
| [00 环境与 Python](lessons/00-start.md) · [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#00) | Part 01 | 字典=状态，函数=决策 | `run --scenario normal` | ★☆☆ |
| [01 Agent 与具身模型](lessons/01-agent.md) · [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#01) | Part 01 | 聊天 vs Agent；四层 | `empty-fridge` | ★☆☆ |
| [02 ReAct 与固定计划](lessons/02-loop.md) · [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#02) | Part 01 | 闭环 vs 开环 | `slip` plan/react | ★★☆ |
| [03 技能合同与验收](lessons/03-harness.md) · [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#03) | Part 03 | 合同、证据、急停 | `contracts` | ★★☆ |
| [04 工作流](lessons/04-workflow.md) · [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#04) | Part 04 | 技能序列与 verify | workflow JSON | ★★☆ |
| [05 多智能体](lessons/05-frameworks.md) · [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#05) | Part 03 | Observer/Planner/Reviewer | `--mode team` | ★★☆ |
| [06 记忆](lessons/06-memory.md) · [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#06) | Part 03 | 失败入库与检索 | memory CLI | ★★☆ |
| [07 上下文](lessons/07-context.md) · [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#07) | Part 03 | 预算与安全字段 | `context` | ★★☆ |
| [08 MCP 与协议](lessons/08-protocol.md) · [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#08) | Part 03 | 能力交换仍走 Gateway | 选修 MCP | ★★★ |
| [09 仿真与评测](lessons/09-simulation.md) · [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#09) | Part 03 | 十情景 × 两策略 | `benchmark` | ★★☆ |
| [10 策略学习](lessons/10-rl.md) · [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#10) | Part 05 | BC + 组内优势 REINFORCE | `train` | ★★★ |
| [11 综合交付](lessons/11-capstone.md) · [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#11) | Part 06 | 可恢复 + 安全零运动 | 测试验收 | ★★★ |
| [12 前沿阅读](lessons/12-frontier.md) · [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#12) | Part 06 | 论文映射回本课 | 阅读表 | ★★☆ |

---

## 05 项目目录结构

```text
Agent2Robot/
├── README.md / README_EN.md
├── curriculum/OUTLINE.md        # 六大模块与 23 章规划
├── lessons/                     # v0.2 已交付 00–12 课
├── robot_agent/                 # Harness Lab 运行时（CLI）
├── projects/
│   ├── 01-hello-robot-agent/
│   ├── 02-robot-skill-lab/      # 二维机械臂
│   ├── 03-robot-harness-lab/
│   ├── 04-robot-use-agent-studio/
│   ├── 05-embodied-agent-rl-lab/
│   └── 06-personal-robot-agent/
├── docs/                        # GitHub Pages 交互课
├── tests/ · examples/ · scripts/ · advanced/
└── .github/workflows/
```

执行主线：用户任务 → 规划 → Context → Skill → Harness 校验 → Runtime → Observation/Evidence → Evaluator → 继续 / 重规划 / 求助 / 结束。  
改进闭环：Rollout → 质量评估 → 经验沉淀 → 优化 Model/Skill/Harness → 独立评测 → 发布或回滚。

---

## 06 安装与运行

### 基础环境

- Python **3.10+**，仓库根目录执行  
- 主线 **标准库即可**

```bash
python -m robot_agent.cli run --scenario normal
python -m robot_agent.cli run --scenario slip --mode react
python -m robot_agent.cli benchmark
python -m unittest discover -s tests -v
```

子命令：`run` / `train` / `memory` / `benchmark` / `contracts` / `context`。

### 阶段项目

```bash
# Skill Lab
cd projects/02-robot-skill-lab
python main.py --backend planar --mode hybrid --slip --out trace.json

# Studio
cd projects/04-robot-use-agent-studio
python -m studio.server   # http://127.0.0.1:8765
```

### 选修

| 用途 | 做法 |
|---|---|
| LLM 策略 | `.env.example` 中 `LLM_*`，勿提交密钥 |
| MCP / 训练栈 | `advanced/requirements.txt` 按需安装 |
| Lab GIF | Lab 目录 `pip install Pillow` 后 `render.py` |

### 常见问题

| 现象 | 处理 |
|---|---|
| 找不到 `python` | Windows `py -3`；Unix `python3` |
| `ModuleNotFoundError: robot_agent` | 回到仓库根，不要停在 `projects/` 子目录跑主线 CLI |
| Plan 在 `slip` 失败 | 预期；改用 `--mode react` |
| 真机 / GPU | 超出 v0.2 主线；见大纲「规划中」 |

符号仿真不连接硬件。

---

## 07 30 天学习计划

| 阶段 | 天数 | 目标 |
|---|---|---|
| Part 01 | D1–D7 | 课 00–02；跑通 normal / slip |
| Part 02 | D8–D11 | Skill Lab 三种 mode + 滑落 |
| Part 03 | D12–D20 | 课 03、05–09；自读 benchmark |
| Part 04 | D21–D23 | 课 04 + Studio 导出工作流 |
| Part 05 | D24–D26 | `train` 对照 `examples/training.json` |
| Part 06 | D27–D30 | 课 11–12 + [毕业清单](projects/06-personal-robot-agent/) |

---

## 08 评测与项目质量

- 单元测试 11 项：`examples/test-results.txt`  
- CI：Python 3.10 / 3.12 + `benchmark` + 站点构建  
- 训练样例：随机 0% → BC 63% → RL 92%（表格策略，**不是**完整 GRPO）  

安全拒绝 ≠ 能力失败。数字不能外推到大模型或真机。

---

## 09 Roadmap

**v0.2 已有：** 14 课、符号 Harness、Memory/Context、Skill Lab、Studio、CPU 策略学习、Pages 交互课。

**后续重点：** 扩充至约 23 章；机器人基础知识专章；真实模型工具调用；视觉空间接地；Code as Policy；MuJoCo 等物理仿真选修；混合 VLA（仍经 Harness）；统一评测体系；论文/开源八维解读索引。

---

## 10 社区与贡献指南

- 修课文、补英文、加测试时勿绕过独立验收与安全零运动  
- 新章节请在 [OUTLINE.md](curriculum/OUTLINE.md) 标明「规划中 → 已交付」  
- 提 PR 前：`python -m unittest discover -s tests -v` 与 `python -m robot_agent.cli benchmark`  

交流：[在线课](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/) · [Xbotics 手册第 19 讲](https://xbotics-embodied-ai-club.github.io/Xbotics-Embodied-AI-Handbook/part6-agent-world-model/19-embodied-agent.html)

致谢 HelloAgents、Xbotics 具身智能俱乐部及相关开源作者。本教程为教学缩影，不构成对论文结果的复现背书。

若尚无 `LICENSE`，使用前请与维护者确认；默认想定为本地教学与实验。

---

符号仿真，不连接硬件。先让证据与合同把任务拿稳，再谈更大的世界。
