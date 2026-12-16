<div align="center">

<img src="docs/assets/banner.svg" alt="Dive-into-RUA" width="100%" />

# Dive-into-RUA · 动手学 Robot-Use Agent

**从数字智能体到物理世界：从第一行 Python 到可验证、可评测的 Robot-Use Agent。**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB) ![Core](https://img.shields.io/badge/Core-CPU%20%2F%20No%20API-0d9488) ![Course](https://img.shields.io/badge/Lessons-23-64748b)

[English](README_EN.md) · [课程首页](docs/index.html) · [快速体验](#二快速体验) · [课程目录](#四完整课程目录) · [Hands-on RUA](hands-on-rua/README.md) · [研究导航](references/README.md) · [贡献指南](CONTRIBUTING.md)

</div>

## 一、项目介绍

**Dive-into-RUA** 是 Xbotics 具身智能方向的实战教程：学习如何让通用 Agent 通过工具、技能和受约束的运行系统使用机器人，而不是直接生成电机指令。课程贯穿 Model + Harness、Skill Contract、Evidence、Evaluator、Memory、Context、MCP、Agentic RL 等能力。

RUA（Robot-Use Agent）是具身智能 Agent 的一条技术路线；与 Coding Agent 使用终端和代码类似，它通过有限的物理能力接口完成目标。学习者先在符号环境和二维运动学仿真中理解系统，再选择真实模型、物理仿真或真机扩展。**基础必修无需机器人、GPU、大模型 API、ROS 或 Docker。**

适合有意学习 Agent 的 Python 初学者、机器人开发者、高校学生和科研人员。23章提供原理解释、代码、实验、边界说明及练习；六个阶段项目共用核心代码，不要求重复搭建环境。

## 二、快速体验

| 家庭机器人取水 | Robot-Use Agent 网格探索 |
|---|---|
| ![实际家庭任务界面](docs/assets/household.png) | ![RUA 轨迹回放](docs/assets/rua-preview.png) |
| [Harness 回放](docs/household.html) | [RUA 回放](docs/rua.html) |
| **二维机械臂分拣** | **Robot Agent Studio** |
| ![机械臂实测轨迹](extras/robot-agent-lab-github/docs/assets/demo.gif) | ![Studio 实际运行截图](docs/assets/studio.png) |
| [机械臂源码](extras/robot-agent-lab-github/) | [Studio 源码与安装](extras/robot-agent-studio/) |

下载仓库后直接双击 `docs/index.html`，打开静态课程门户，浏览23章 HTML 教材和仿真回放；Studio 则需要启动本地 Python 服务。GitHub Pages 可在仓库 Settings → Pages 中选择分支 `main` 和 `/docs`，实际部署后再使用在线站点地址。

```bash
python -m labs.run 00
python -m robot_agent.cli run --scenario slip
python -m robot_agent.rua --seed 4 --target blue --slip
```

网页展示实际运行的 Python 轨迹，并非浏览器实时物理引擎或真实 VLM。基础运行全离线。

## 三、教程设计与学习路线

```mermaid
flowchart TD
 A[Part 01 · Agent Fundamentals] --> B[Part 02 · Robot Fundamentals]
 B --> C[Part 03 · Harness Engineering]
 C --> D[Part 04 · Robot-Use Agent]
 D --> E[Part 05 · Learning and Self-Improvement]
 E --> F[Part 06 · Frontier and Graduation Project]
```

| 阶段 | 知识 | 实战成果 |
|---|---|---|
| Part 01 · 智能体基础 | Python、模型、工具调用和规划 | [Hello Robot Agent](projects/01-hello-robot-agent/README.md) |
| Part 02 · 机器人使用基础 | 仿真、观测、空间接地与技能 | [Robot Skill Lab](projects/02-robot-skill-lab/README.md) |
| Part 03 · Harness 核心工程 | 合同、记忆、上下文、协议 | [Robot Harness Lab](projects/03-robot-harness-lab/README.md) |
| Part 04 · Robot-Use Agent 开发 | 基础动作、DSL、混合宏、工作流 | [Robot Use Agent Studio](projects/04-robot-use-agent-studio/README.md) |
| Part 05 · 学习与持续改进 | 评测、BC、RL、回归改进 | [Embodied Agent Rl Lab](projects/05-embodied-agent-rl-lab/README.md) |
| Part 06 · 前沿与综合实践 | 研究阅读与毕业项目 | [Personal Robot Agent](projects/06-personal-robot-agent/README.md) |

## 四、完整课程目录

每章在根目录执行 `python -m labs.run NN`，从 00 至 22。点击标题进入完整教材。

| 模块 | 章节 | 实验 | 难度 |
|---|---|---|---|
| P01 | [00 · Python 与开发环境](chapters/part01-agent-fundamentals/00-python.md) | Python 状态决策 / [补充循环](labs/chapter00_basics/) | 入门 |
| P01 | [01 · 从 Chatbot 到 Embodied Agent](chapters/part01-agent-fundamentals/01-embodied-agent.md) | 取水 Agent / [三种对照](labs/chapter01_intro/) | 入门 |
| P01 | [02 · Structured Output 与 Tool Calling](chapters/part01-agent-fundamentals/02-tool-calling.md) | mock 原生 Tool Calling | 入门 |
| P01 | [03 · 经典 Agent 范式](chapters/part01-agent-fundamentals/03-agent-patterns.md) | 计划 vs 反馈 | 入门 |
| P02 | [04 · 机器人系统与仿真入门](chapters/part02-robot-fundamentals/04-robot-simulation.md) | 二维 IK / [正运动学补充实验](labs/chapter04_simulation/) | 入门 |
| P02 | [05 · Observation 与 Action](chapters/part02-robot-fundamentals/05-observation-action.md) | 局部观察与动作 | 入门 |
| P02 | [06 · 空间理解与 Grounding](chapters/part02-robot-fundamentals/06-spatial-grounding.md) | 合成 RGB-D 坐标 | 入门 |
| P02 | [07 · Robot Primitive 与 Skill](chapters/part02-robot-fundamentals/07-primitive-skill.md) | 组合技能 | 入门 |
| P03 | [08 · Harness 与 Runtime](chapters/part03-harness-engineering/08-harness.md) | 合同、证据及安全门 / [JustRUA](hands-on-rua/02-JustRUA/) | 实践 |
| P03 | [09 · Memory 与 RAG](chapters/part03-harness-engineering/09-memory-rag.md) | SQLite 记忆 | 实践 |
| P03 | [10 · Context Engineering](chapters/part03-harness-engineering/10-context-engineering.md) | 字符预算 GSSC | 实践 |
| P03 | [11 · MCP、Skills 与 A2A](chapters/part03-harness-engineering/11-mcp-skills-a2a.md) | 本地协议 mock | 实践 |
| P04 | [12 · Direct Robot Use](chapters/part04-robot-use-agent/12-direct-robot-use.md) | 随机布局 RUA / [OpenRUA](hands-on-rua/01-OpenRUA/) | 实践 |
| P04 | [13 · Code as Policy](chapters/part04-robot-use-agent/13-code-as-policy.md) | 有限 JSON DSL | 实践 |
| P04 | [14 · Hybrid Agent & VLA](chapters/part04-robot-use-agent/14-hybrid-vla.md) | 混合宏路由 | 实践 |
| P04 | [15 · 低代码与 Agent 框架](chapters/part04-robot-use-agent/15-agent-frameworks.md) | 工作流与角色消息 | 实践 |
| P05 | [16 · Evaluation 与 Benchmark](chapters/part05-learning/16-evaluation.md) | 匹配 benchmark | 实践 |
| P05 | [17 · SFT 与模仿学习](chapters/part05-learning/17-sft.md) | CPU 行为克隆 / [Fast-RUA](hands-on-rua/03-Fast-RUA/) | 进阶 |
| P05 | [18 · Embodied Agentic RL](chapters/part05-learning/18-agentic-rl.md) | CPU 强化学习 / [PEAR](hands-on-rua/04-PEAR/) | 进阶 |
| P05 | [19 · 数据回流与 RSI](chapters/part05-learning/19-self-improvement.md) | 策略回归对比 | 进阶 |
| P06 | [20 · Robot-Use Agent 前沿研究](chapters/part06-frontier/20-frontier-research.md) | 论文映射与交接 | 进阶 |
| P06 | [21 · Agentic VLA 与 Robot Agent OS](chapters/part06-frontier/21-agentic-vla-os.md) | 证据交接 | 进阶 |
| P06 | [22 · Graduation Project](chapters/part06-frontier/22-graduation-project.md) | 综合项目 | 进阶 |

## 五、统一技术架构

```mermaid
flowchart TD
 U[Human Instruction] --> A[L1 Agent / Cognition: Planning, Memory, Context]
 A --> H[L2 Harness: Task Contract, Gateway, Runtime, Safety]
 H --> S[L3 Tools and Skills: Primitive, Geometry, Semantic Skill]
 S --> W[L4 Robot Runtime: Symbolic, Grid, Planar]
 W --> O[Observation and Evidence]
 O --> V[Independent Evaluator]
 V --> H
 H --> A
 H --> L[Rollout and Learning]
 L -. independent validation .-> A
 S -. optional future adapter .-> X[VLA / Physics / Real Robot]
```

| 层级 | 职责 | 本版实现 |
|---|---|---|
| Cognition | 理解、规划、选择 | 规则基线、可选 JSON/原生工具模型接口 |
| Harness | 合同、调度、验证、安全 | `core.py`、`memory.py`、执行预算与验收 |
| Tools & Skills | 基础动作、空间计算、宏 | `rua.py`、`grounding.py`、`rua_tools.py` |
| Runtime | 环境与身体交互 | 符号、离散网格、二维运动学 |
| Learning | 评测、BC、RL、改进 | 表格策略、回归实验、SFT 数据导出 |

模型输出只是一条请求；是否执行、任务是否完成必须由独立程序确认。真实 VLA/物理/硬件连接是扩展接口，不是本版已经实现的能力。

## 六、核心实战项目

六个 [阶段项目](projects/) 都配有运行命令、源码阅读路径、验收任务和边界。项目 04 的网格实验与原 Studio 是独立后端，不假装已统一实时引擎。

| 实验 | 内容 |
|---|---|
| 家庭取水 | 正常、抓取滑落、冰箱无水、目标缺失、缺失/过期证据、低电量、急停、碰撞标志、离线 |
| 机械臂分拣 | 两连杆 FK/IK、插值、分类、抓取失败恢复；理想附着 |
| RUA Grid | 局部观测、随机目标、primitive 与宏、独立 finish 检查 |
| Code as Policy | 有限 JSON 顺序程序、完整预检、运行失败停止；不执行任意 Python |
| Studio | 可视化工作流、节点、执行日志、二维仿真 |
| Learning Lab | 专家数据、BC、组内标准化策略梯度、回归测试 |

## 七、Hands-on RUA 开源项目实战

23 章仍是系统化主教材；另辟 [hands-on-rua/](hands-on-rua/README.md) 专区，把公开 **RUA 开源项目 / 系统**（不要一律称为“模型”）串成第二条路线：使用 → 构建 Harness → 训练 → 扩展。轻量仿真负责门槛，开源项目负责深度；**本仓库未 vendoring 其源码，也未完成完整环境复现**。

| 阶段 | 项目 | 建议时机 | 主归属 |
|---|---|---|---|
| 01 Run a RUA | [OpenRUA](hands-on-rua/01-OpenRUA/) | 第00–07章后 | 第12章 · 辅 02、04 |
| 02 Build a RUA | [JustRUA](hands-on-rua/02-JustRUA/) | 第08–16章后 | 第08章 · 辅 05、06、10、13、16 |
| 03 Train a RUA | [Fast-RUA](hands-on-rua/03-Fast-RUA/) | 第17–18章后 | 第17–18章 · 辅 06、13、21、22 |
| 04 Scale a RUA | [PEAR](hands-on-rua/04-PEAR/) | 研究级选修 | 第18章 · 辅 16、19、21 |
| 05 Extended | [ORA](hands-on-rua/05-Extended-Projects/ORA.md) · [uni-robot-agent](hands-on-rua/05-Extended-Projects/uni-robot-agent.md) · [X-Harness](hands-on-rua/05-Extended-Projects/X-Harness.md) | 按兴趣 | 第08、12、13、16、20章 |

推理常需高端 GPU，完整后训练常需多节点；基础课先做架构阅读、数据抽样与已有权重部署，不要求初学者完整复现训练。

## 八、Agentic RL 与持续改进

固定 CPU 教学协议（100次评估，400组训练，每组4条轨迹）：随机策略 0% → 行为克隆 63% → 强化学习 92%。算法是表格 softmax 策略 + 组内标准化 REINFORCE，**不是完整 LLM GRPO，也不是 VLA 或真机训练**。测试任务类型与训练部分重叠，不代表开放任务泛化。详见 [第18章](chapters/part05-learning/18-agentic-rl.md) 和 [真实训练记录](examples/training.json)。

```mermaid
flowchart LR
 E[Execute] --> R[Rollout]
 R --> Q[Reward / Evidence]
 Q --> I[Improve policy or harness]
 I --> V[Independent regression]
 V -->|accept| E
 V -->|reject| I
```

## 九、前沿技术与开源生态

[完整研究索引](references/README.md) · [Hands-on 专区](hands-on-rua/README.md) · [第20章前沿研究](chapters/part06-frontier/20-frontier-research.md) · [第21章 Agentic VLA / OS](chapters/part06-frontier/21-agentic-vla-os.md)

| 技术 | 代表项目 | 学习问题 |
|---|---|---|
| Robot Use | [OpenRUA](https://arxiv.org/abs/2610.02459)、[uni-robot-agent](https://arxiv.org/abs/2611.01560)、[ORA](https://github.com/fast-rua/ORA) | 通用模型如何使用机器人接口 |
| Harness | [JustRUA](https://arxiv.org/abs/2611.16009)、[X-Harness](https://github.com/google-research/x-as-policies)、[Harness VLA](https://arxiv.org/abs/2607.08448) | 工具粒度、上下文、几何、控制变量 |
| Learning | [Fast-RUA](https://arxiv.org/abs/2612.06021)、[PEAR](https://arxiv.org/abs/2611.18562)、[Embodied Planner-R1](https://github.com/OpenMOSS/Embodied-Planner-R1)、[SimpleVLA-RL](https://arxiv.org/abs/2509.09674) | SFT、仿真 RL、后训练基础设施 |
| Memory | [ReMEmbR](https://github.com/NVIDIA-AI-IOT/remembr)、[LongContextVLA](https://arxiv.org/abs/2612.03534) | 时空检索、视觉历史 |
| Evaluation | [RoboDojo](https://arxiv.org/abs/2607.04434)、[LIBERO](https://github.com/Lifelong-Robot-Learning/LIBERO) | 公平协议、观测和独立 verifier |

近期核心条目在2026-12-16核对公开资料；论文与第三方框架未整体复现，不将论文结果算作本仓库成绩。

## 十、仓库结构

```text
Dive-into-RUA/
├── README.md / README_EN.md
├── chapters/                 # 六大模块、23章教材
├── robot_agent/              # 教学核心实现
│   ├── core.py               # 合同、环境、Gateway、Evaluator、Runtime
│   ├── policies.py           # 固定计划、规则角色、可选 JSON LLM
│   ├── native_tools.py       # 原生 Tool Calling 适配器
│   ├── grounding.py          # 合成坐标转换与可达性
│   ├── rua.py                # 局部观测网格环境
│   ├── rua_tools.py          # 有限 DSL 与混合宏
│   ├── memory.py             # SQLite 与 GSSC
│   ├── benchmark.py          # 匹配评测
│   ├── rl.py                 # CPU 策略学习
│   └── cli.py
├── labs/                     # 23个逐章入口
│   ├── chapter00_basics/     # 第00章完整状态循环与单元测试
│   ├── chapter01_intro/      # 第01章 Chatbot/Workflow/Agent 对照
│   └── chapter04_simulation/ # 第04章双连杆正运动学实验与单元测试
├── projects/                 # 6个阶段项目指南
├── hands-on-rua/             # 开源项目实战专区（选修加深）
│   ├── 01-OpenRUA/
│   ├── 02-JustRUA/
│   ├── 03-Fast-RUA/
│   ├── 04-PEAR/
│   └── 05-Extended-Projects/
├── extras/                   # 原二维机械臂与 Studio 完整源码
├── advanced/                 # 可选 MCP / SFT
├── examples/                 # 实测 JSON、SFT、测试日志
├── references/               # 论文索引
├── exercises/                # 练习导航
├── docs/                     # 静态教材、回放、图片
├── scripts/                  # 构建网页与数据
├── tests/                    # 核心自动化测试
└── .github/workflows/ci.yml
```

## 十一、安装与运行

Python 3.10+，从仓库根目录运行。无需安装依赖。Windows 若 `python` 不可用，改为 `py -3`。

```bash
git clone https://github.com/Xbotics-Embodied-AI-club/Dive-into-RUA.git
cd Dive-into-RUA
python -m labs.run 00
python -m labs.run 08
python -m labs.run 13
python -m labs.run 14
python -m robot_agent.benchmark
python -m robot_agent.cli train --groups 400
python -m unittest discover -s tests -v
```

Git clone 命令仅在仓库上传后可用；ZIP 用户直接解压即可。模型接口选修需设置 `LLM_BASE_URL`、`LLM_MODEL`、`LLM_API_KEY`（见 `.env.example`），API 实际连接未测试。`advanced/` 的 MCP/LoRA 示例需要额外依赖；不要在基础阶段统一安装。重建网页教材可选 `pip install mistune`，再 `python scripts/build_portal.py`。已提交生成的静态页面，阅读不需要 mistune。

## 十二、学习计划

快速路线 7–10天（Part 01–02）；工程路线 4–6周（Part 01–04）；完整路线 8–12周（全部模块）。学习时间仅为建议。开源项目路线可并行穿插，见 [hands-on-rua](hands-on-rua/README.md)。

- [ ] 第1周：Agent 基础、工具调用、ReAct
- [ ] 第2周：机器人观测、几何接地、技能
- [ ] 第3–4周：Harness、Memory、Context、MCP；开始阅读 JustRUA / X-Harness
- [ ] 第5–6周：Direct Robot Use、有限程序、混合宏与 Studio；选修 OpenRUA 仿真闭环
- [ ] 第7–8周：Benchmark、SFT、RL 与回归；选修 Fast-RUA 数据/权重，研究向看 PEAR
- [ ] 第9–12周：论文阅读和毕业项目

## 十三、实验评测与质量验证

| 匹配网格协议 | 成功 | 平均基础动作 | 平均高层决策 |
|---|---:|---:|---:|
| Primitive / normal | 40/40 | 11 | 11 |
| Primitive / slip | 40/40 | 12 | 12 |
| Hybrid analytic / normal | 40/40 | 11 | 6.775 |
| Hybrid analytic / slip | 40/40 | 12 | 7.775 |

20个布局种子100–119 × 2目标 × 2故障条件 × 2策略，共160次；双方均是规则策略。宏降低高层决策数，不降低底层动作数。独立验收只证明该教学任务，非真实机器人或大模型性能。详见 [评测 JSON](examples/matched_benchmark.json)。核心22项测试与23个逐章实验已在本地运行通过；CI 已配置，远端未运行。

## 十四、Roadmap

| 状态 | 能力 |
|---|---|
| 已实现 | 23章教材、轻量仿真、合同、记忆、GSSC、离散 RUA、有限 DSL、混合宏、CPU 学习 |
| 已实现 | Hands-on RUA 专区文档（OpenRUA / JustRUA / Fast-RUA / PEAR / 扩展项目路径） |
| 已实现、仅离线 mock 验证 | 原生模型 Tool Calling 协议 |
| 选修未实测 | 外部 LLM API、MCP SDK、PyBullet、GPU LoRA、上述开源项目的完整安装复现 |
| 后续 | 真实 RGB-D/VLM 接地、成熟物理环境、真实 VLA、完整多轮 GRPO、真机安全适配、Hands-on 最小可运行镜像 |

## 十五、社区与贡献

由 Xbotics 学习项目维护，欢迎补充教材、实验、论文解读、翻译与测试。请阅读 [贡献指南](CONTRIBUTING.md)。

### 一起把 Dive-into-RUA 做得更好

Dive-into-RUA 想做成一条能真正上手的 Robot-Use Agent 学习路线：23 章轻量实验打底，Hands-on 专区对接 OpenRUA、JustRUA、Fast-RUA、PEAR 等开源系统。这件事靠一个人不够，欢迎一起建设。

如果你也关心具身智能、Agent Harness、仿真评测或开源 RUA 实战，欢迎加入：

1. **先给仓库点个 Star**，让更多人看见这条路线  
2. **提一个 Issue**，标题可写：`申请加入贡献 · 模块名`  
3. **在 Issue 里简单自我介绍**，并写明你想负责的模块，例如：
   - 某几章教材改写 / 配图 / 译校  
   - `labs/` 或 `robot_agent/` 实验与测试  
   - Hands-on：OpenRUA / JustRUA / Fast-RUA / PEAR / 扩展项目文档  
   - 评测、论文导航、门户页或阶段项目指南  

不用一次承诺整条路线。哪怕只认领一章、一个实验、一篇开源项目导读，都非常有价值。我们更看重：能写清边界、能跑通命令、愿意把失败和限制也写进文档。

**Star → Issue → 认领模块。** 我们在 Issue 区等你。
