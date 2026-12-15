# Dive into RUA（Robot Use Agent）

一瓶水，要从冰箱拿到客厅的茶几上。

手会滑一次。写死的计划就停在那里。会看现场的 Agent 再观察一次，重新抓住，放上去，再用一份证据证明自己做完了。十三课都挂在这一瓶水上。

![机器人端着水瓶，从打开的冰箱走向客厅](docs/assets/banner.jpg)

[在浏览器里边读边看它跑](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/) · [English](README_EN.md)

不用 GPU，不用 API Key，也不用一台真的机器人。

---

## 目录

1. [项目介绍](#01-项目介绍)
2. [快速体验](#02-快速体验)
3. [课程设计与学习路线](#03-课程设计与学习路线)
4. [完整课程目录](#04-完整课程目录)
5. [统一技术架构](#05-统一技术架构)
6. [核心实战项目](#06-核心实战项目)
7. [Agentic RL 与持续学习](#07-agentic-rl-与持续学习)
8. [前沿技术与开源生态](#08-前沿技术与开源生态)
9. [项目目录结构](#09-项目目录结构)
10. [安装与运行](#10-安装与运行)
11. [30 天学习计划](#11-30-天学习计划)
12. [评测与项目质量](#12-评测与项目质量)
13. [Roadmap](#13-roadmap)
14. [社区与贡献指南](#14-社区与贡献指南)

---

## 01 项目介绍

### 项目定位

**Dive into RUA** 是一门可在浏览器与本机同时跑通的具身 Agent 课程：用「冰箱取水 → 放到茶几」这一条任务，把 **Model（决策）+ Harness（合同与网关）+ Skills（技能）+ Runtime（符号世界）** 串成可复现实验，而不是只讲概念或只贴论文摘要。

主线仓库是符号仿真（房间、冰箱、状态版本、独立验收），不接电机与真机。`extras/` 里另有二维机械臂 Lab 与可视化 Studio，作为同一套思路的物理感与低代码延伸。

### 学习目标

学完后你应能：

- 说清 Agent 与聊天机器人的差别，以及四层各自管什么
- 对比固定计划与 ReAct：在滑落等故障下谁能恢复、谁会求助
- 用技能合同、独立证据与安全停机定义「做完」和「不许动」
- 搭工作流、多智能体消息与记忆检索，并知道 Gateway 仍是唯一执行入口
- 在 CPU 上跑完表格策略学习（模仿 → 组内优势更新），理解奖励与验收如何闭环
- 对照第 12 课论文表，把前沿工作映射回本课的某一层，而不是空谈趋势

### 适用人群

| 人群 | 适合程度 | 说明 |
|---|---|---|
| Python 入门以上的学生 / 工程师 | 主线 | 字典即状态、函数即决策即可跟上 |
| 机器人 / 具身智能初学者 | 主线 | 先建立 Agent 系统观，再碰真机与 VLA |
| 做 Agent / LLM 应用、想补「身体」一侧 | 主线 | Harness、证据、预算与协议可直接迁移 |
| 有仿真 / 机械臂经验、想补决策与评测 | 主线 + extras | Lab / Studio 提供二维运动学与工作流编辑 |
| 只想看网页演示、暂不写代码 | 可体验 | 打开在线 Demo 或本地 `docs/index.html` |

**不要求**：GPU、云端 API、真实机器人、ROS、MuJoCo（主线）。选修 LLM / MCP / 训练栈见 [安装与运行](#10-安装与运行)。

---

## 02 快速体验

### 网页 Demo（推荐第一步）

打开 [在线课程页](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/)，左侧选课，课文在上、仿真在下。也可改地址栏哈希：实验室 [`#home`](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#home)，第 00–12 课 [`#00`](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#00) … [`#12`](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#12)。本地双击或用浏览器打开 `docs/index.html`，锚点相同。

### 这条路会出事（看懂再往下跑）

![六步：客厅、打开冰箱、观察、瓶子滑落、再看一眼、放到茶几](docs/assets/route.jpg)

第 4 步瓶子掉了。旧观察立刻过期，Gateway 不允许拿过期观察去抓。反馈策略多走两步后成功；固定计划按原列表走完，最后求助。

### 本机一条命令

```bash
# Python 3.10+，仓库根目录，无第三方依赖
python -m robot_agent.cli run --scenario slip
python -m unittest discover -s tests -v
```

Windows 若无 `python`，用 `py -3`；macOS / Linux 可用 `python3`。

期望：`slip` + 默认 ReAct 约 10 步 `status=success`；测试 11 项通过。

### 仿真 GIF / 延伸演示

主线是符号状态机 + 网页回放，不是视频渲染。需要「看得见机械臂」时：

| 资源 | 位置 | 说明 |
|---|---|---|
| 二维滑落恢复 GIF | `extras/robot-agent-lab-github/docs/assets/demo.gif` | 抓取滑落 → 再观测 → 重规划 → 分拣完成 |
| Lab 交互台 | `extras/robot-agent-lab-github/docs/index.html` | 离线回放真实 Python 轨迹 |
| Studio 实时仿真 | `extras/robot-agent-studio` | 本地起服务，拖节点跑工作流 |

---

## 03 课程设计与学习路线

三阶段递进：**基础 → 实践 → 前沿（含进阶实验）**。

```text
基础（00–03）     状态、Agent、ReAct vs 计划、合同与验收、安全停机
      ↓
实践（04–09）     工作流、多智能体、记忆、上下文预算、MCP、仿真评测
      ↓
进阶 / 前沿（10–12）  策略学习、综合交付、论文与开源映射
```

| 阶段 | 课次 | 你在练什么 |
|---|---|---|
| 基础 | 00–03 | 跑通取水；看懂四层；对比两种策略；用证据定义完成 |
| 实践 | 04–09 | 把技能排成流程；多智能体只提议；记忆与预算；协议与基准表 |
| 进阶 / 前沿 | 10–12 | 奖励接验收；交一份可测 Agent；用论文表回指本课 |

extras 不占用主线课号：先完成符号世界闭环，再进入 Lab（二维臂）与 Studio（可视化编排）。

---

## 04 完整课程目录

| 课 | 阶段 | 知识点 | 实验 / 演示 | 难度 |
|---|---|---|---|---|
| [00 环境与 Python](lessons/00-start.md) · [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#00) | 基础 | 字典=状态，函数=决策 | `run --scenario normal`，约 8 步成功 | ★☆☆ |
| [01 Agent 与具身模型](lessons/01-agent.md) · [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#01) | 基础 | 聊天 vs Agent；四层分工 | `empty-fridge` 改去储物间 | ★☆☆ |
| [02 ReAct 与固定计划](lessons/02-loop.md) · [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#02) | 基础 | 反馈闭环 vs 开环列表 | `slip`：ReAct 成功 / Plan 求助 | ★★☆ |
| [03 技能合同与验收](lessons/03-harness.md) · [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#03) | 基础 | 前置/后置、独立证据、急停 | 无证据禁止 `finish`；低电量零运动 | ★★☆ |
| [04 工作流](lessons/04-workflow.md) · [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#04) | 实践 | 技能序列与 verify | 删掉 verify → 任务不完成 | ★★☆ |
| [05 多智能体](lessons/05-frameworks.md) · [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#05) | 实践 | Observer / Planner / Reviewer | 每步三条消息；Gateway 才执行 | ★★☆ |
| [06 记忆](lessons/06-memory.md) · [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#06) | 实践 | 失败入库与检索 | 查询 `grasp missed` | ★★☆ |
| [07 上下文](lessons/07-context.md) · [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#07) | 实践 | 目标/状态/规则预算 | 放不下则报错，不悄悄删 | ★★☆ |
| [08 MCP 与协议](lessons/08-protocol.md) · [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#08) | 实践 | 能力交换与 `call_skill` | 工具请求仍走 Gateway | ★★★ |
| [09 仿真与评测](lessons/09-simulation.md) · [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#09) | 实践 | 十情景 × 两策略 | `cli benchmark`；安全拒绝 ≠ 能力失败 | ★★☆ |
| [10 策略学习](lessons/10-rl.md) · [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#10) | 进阶 | 模仿 + 组内优势 REINFORCE | 随机 0% → BC 63% → 学完 92%（非完整 GRPO） | ★★★ |
| [11 综合交付](lessons/11-capstone.md) · [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#11) | 进阶 | 可恢复完成 + 安全零运动 | 测试 + benchmark 作为验收 | ★★★ |
| [12 前沿阅读](lessons/12-frontier.md) · [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#12) | 前沿 | 论文/框架映射回本课 | 阅读表最后一列指回 01–11 | ★★☆ |

课文中英双语写在同一文件的 `lessons/*.md` 中。

---

## 05 统一技术架构

![四层：Cognition 选下一步，Harness 校验与预算，Skill 一次动作，Runtime 符号世界](docs/assets/layers.jpg)

| 层 | 本仓库对应 | 职责 |
|---|---|---|
| **Model / Cognition** | `policies.py`（ReAct / Plan / Team / 可选 LLM） | 只提出下一步技能与参数 |
| **Harness** | Gateway、预算、独立 Evaluator | 能不能做、证据是否够、安全是否允许 |
| **Skills** | `CATALOG` 中 navigate / observe / pick / place / verify / finish / help 等 | 一次动作的合同：前置、成功条件、是否运动 |
| **Runtime** | `World` 符号世界 | 房间、冰箱、持握、状态版本；无电机 |

原则：上层提议，中间裁决，下层执行。聊天模型不能绕过 Gateway 直接改世界。验收来自独立传感器语义（`sense_evidence`），不是模型自说自话。

选修扩展：`advanced/mcp_server.py`（协议侧）、`LLMPolicy` + `.env.example`（兼容 OpenAI 的接口）、extras 中的二维 Runtime 与工作流运行时。

---

## 06 核心实战项目

| 项目 | 位置 | 你练什么 |
|---|---|---|
| **家庭取水（主线）** | `robot_agent/` + `lessons/` + `docs/` | 十种情景、合同、记忆、评测、表格 RL |
| **二维机械臂 Lab** | `extras/robot-agent-lab-github/` | Plan / ReAct / Hybrid；滑落注入；轨迹与 GIF |
| **Robot Agent Studio** | `extras/robot-agent-studio/` | 可视化节点编排、分支与重试、HTTP / MCP 扩展点 |
| **RUA 课程本体** | 本仓库根目录 | 把上述能力收成「一门课 + 一套可测运行时」 |

建议顺序：主线 00–09 → 第 10–11 课 →（可选）Lab → Studio → 第 12 课阅读。

Lab 快速命令：

```bash
cd extras/robot-agent-lab-github
python main.py --backend planar --mode hybrid --slip --out trace.json
python evaluate.py
```

Studio 快速命令：

```bash
cd extras/robot-agent-studio
python -m studio.server
# 浏览器打开 http://127.0.0.1:8765
```

---

## 07 Agentic RL 与持续学习

第 10 课在 **CPU 表格策略** 上演示「Agentic」学习闭环，刻意不做完整 GRPO：

1. **奖励**：每步 −0.02；无效调用再 −0.1；独立验收通过 +1（不奖励空转 observe）
2. **数据**：规则专家轨迹做行为克隆，再按组（默认 4 条）算组内标准化优势
3. **更新**：softmax 上做 REINFORCE；无 ratio clip、无参考策略 KL
4. **固定种子结果**（见 `examples/training.json`）：随机 0% → BC 63% → RL 92% → 贪心 100%

```bash
python -m robot_agent.cli train --groups 400 --out examples/my_training.json
```

可选进阶：`advanced/export_sft.py`、`advanced/train_sft.py`（需按 `advanced/requirements.txt` 自行安装训练栈）。数字不能外推到大模型或真机；missing / stale 等故障类型未必进入训练混合，评估时仍要单独看。

持续学习在本课的落点是：**轨迹入库（记忆）→ 评测表 → 改合同/流程/策略 → 再 benchmark**，Evaluator 与安全检查留在改进循环之外（第 11 课）。

---

## 08 前沿技术与开源生态

第 12 课给出阅读入口（非本仓库复现声明）。两条线在靠拢：外面用 Harness 编排冻结或可训练的 VLA；模型内吸收历史、子目标与世界模型——**权限、独立验收、安全停机仍由系统保证**。

| 方向 | 代表入口 | 回指课次 |
|---|---|---|
| 技能可行性与反馈 | SayCan / Inner Monologue | 02 |
| 分层场景与失败摘要 | SayPlan / REFLECT | 06 |
| 代码组合机器人 API | Code as Policies | 04 |
| 高低层与子目标 | Hi Robot / π0.7 | 01 |
| 时空 / 模型内记忆 | ReMEmbR、RoboMemory、MemoryVLA | 06 |
| 多轮交互 RL / 训练基建 | Planner-R1、SimpleVLA-RL、RLinf | 10 |
| 真机在线与人工干预 | HIL-SERL | 11 |
| 编排、证据、冻结低层 | Hi-VLA、Harness VLA | 03 |
| Runtime 与 MCP harness | PhyAgentOS、OpenETA | 08 |
| 长视觉上下文 | LongContextVLA | 07 |

课程整理脉络参考 HelloAgents 与 [Xbotics 手册第 19 讲](https://xbotics-embodied-ai-club.github.io/Xbotics-Embodied-AI-Handbook/part6-agent-world-model/19-embodied-agent.html)。完整表见 [lessons/12-frontier.md](lessons/12-frontier.md)。

---

## 09 项目目录结构

```text
Robot-Agent-Course/
├── README.md / README_EN.md     # 本说明
├── lessons/                     # 00–12 中英课文
├── robot_agent/                 # 主线运行时：World / Gateway / 策略 / 记忆 / RL / CLI
├── docs/                        # 网页课程与仿真前端（GitHub Pages）
├── tests/                       # 课程单元测试
├── examples/                    # benchmark、workflow、training、SFT 样例等
├── scripts/                     # 构建 demo / 站点、仿真检查
├── advanced/                    # 选修：MCP、SFT 导出与训练脚本
├── extras/
│   ├── robot-agent-lab-github/  # 二维机械臂 Lab
│   └── robot-agent-studio/      # 可视化 Studio
└── .github/workflows/           # CI（多版本 Python）与 Pages
```

| 类型 | 路径 |
|---|---|
| 教程 | `lessons/`、`docs/`、extras 内 `docs/tutorial.md` |
| 源码 | `robot_agent/`、`advanced/`、`extras/*/…` |
| 测试 | `tests/`、extras 内 `test_*.py` / `tests/` |
| 实验资源 | `examples/`、`docs/demo-data.js`、extras 的 `examples/` 与 GIF |

---

## 10 安装与运行

### 基础环境（主线必装）

- Python **3.10+**
- 克隆或下载本仓库，在**仓库根目录**执行命令
- 主线 **零第三方依赖**（标准库即可）

```bash
python -m robot_agent.cli run --scenario normal
python -m robot_agent.cli run --scenario slip --mode plan
python -m robot_agent.cli run --scenario slip --mode react
python -m robot_agent.cli benchmark
python -m unittest discover -s tests -v
```

常用子命令：`run` / `train` / `memory` / `benchmark` / `contracts` / `context`。情景包括：`normal`、`slip`、`missing-evidence`、`stale-evidence`、`low-battery`、`estop`、`collision`、`offline`、`empty-fridge`、`missing-object`。

### 选修环境

| 用途 | 做法 |
|---|---|
| 可选 LLM 策略 | 参考 `.env.example`（`LLM_BASE_URL` / `LLM_MODEL` / `LLM_API_KEY`），以环境变量注入，勿提交密钥 |
| MCP / 训练栈 | 见 `advanced/requirements.txt`（mcp、trl、peft、transformers、torch 等），按需安装，勿默认全装 |
| Lab GIF | `pip install Pillow` 后于 Lab 目录 `python render.py trace.json demo.gif` |
| Studio | 标准库 HTTP 服务即可；第三方集成见其 `docs/integration.md` |

### 常见问题

| 现象 | 处理 |
|---|---|
| 找不到 `python` | Windows：`py -3`；macOS/Linux：`python3` |
| `ModuleNotFoundError: robot_agent` | 确认当前目录是仓库根，而不是 `extras/` 子项目 |
| Plan 在 `slip` 失败 | 预期行为；改用 `--mode react` 或对照第 02 课 |
| 想接真机 / GPU 训练 | 超出主线范围；先读第 11–12 课边界说明，再换外部 Runtime / 训练器 |
| Pages 与本地不一致 | 以仓库 `docs/` 为准；CI 会跑 `scripts/build_site.py` |

符号仿真**不连接硬件**。安全相关情景用于教学停机，不是工业功能安全认证。

---

## 11 30 天学习计划

按每天约 1–2 小时设计；可按周压缩或拉长。

| 阶段 | 天数 | 目标 | 作业 |
|---|---|---|---|
| 第 1 周 · 基础 | D1–D2 | 环境 + 第 00–01 课 | 本地跑通 `normal`；用自己的话画四层图 |
| | D3–D4 | 第 02–03 课 | 对比 `slip` 下 plan/react；写出「无证据不能 finish」的测试想法 |
| | D5–D7 | 复习 + 情景扫盲 | 至少手跑 `empty-fridge`、`estop`、`low-battery` |
| 第 2 周 · 实践上 | D8–D10 | 第 04–05 课 | 改 `examples/workflow.json`；读懂 team 三消息 |
| | D11–D14 | 第 06–07 课 | 建 memory DB 并检索；故意触碰上下文预算上限 |
| 第 3 周 · 实践下 | D15–D17 | 第 08–09 课 | 读 MCP 选修代码路径；提交一份自己的 `benchmark` 输出解读 |
| | D18–D21 | extras（可选） | Lab 三种 mode + 滑落；或 Studio 导出一条自改工作流 |
| 第 4 周 · 进阶交付 | D22–D25 | 第 10–11 课 | 跑 `train`；对照 `examples/training.json`；整理轨迹与测试截图 |
| | D26–D28 | 第 12 课 | 精读表中 2–3 篇，每篇映射回一层/一课 |
| | D29–D30 | **毕业项目** | 见下 |

### 毕业项目（第 11 课标准）

交付一份「可靠取水 Agent」材料包，建议包含：

1. 一条成功恢复轨迹（如 `slip`）与一条安全零运动轨迹（如 `estop`）
2. `unittest` 与 `benchmark` 结果
3. 四层结构说明（可手绘）
4. 一次失败复盘：改的是流程 / 合同 / 记忆，而不是先改权重

参考分值：任务闭环 30 · 合同与安全 20 · 失败恢复 20 · 日志与评测 15 · 可复现说明 15。

---

## 12 评测与项目质量

### 自动化结果（主线）

- 单元测试：11 项（预算、过期观察、安全停机、记忆、训练优势、plan vs react 等），见 `examples/test-results.txt`
- CI：Python 3.10 / 3.12 上跑测试、`benchmark`、demo/site 构建与 `check_sim.js`
- 训练样例：`examples/training.json`（算法标注为 tabular group-normalized REINFORCE，**不是**完整 GRPO）

### 能力边界（请写进你的报告）

| 能说明什么 | 不能说明什么 |
|---|---|
| 合同、证据、Gateway 对失败模式的约束 | 真机抓取成功率或力控质量 |
| 符号情景下策略对比与表格 RL 趋势 | 大模型 / VLA 的同样数字 |
| 安全情景下「零运动」教学语义 | 通过功能安全或产品认证 |
| 网页与 CLI 行为一致（构建脚本约束） | 浏览器内现场调用真实 LLM（默认离线规则/回放） |

安全拒绝、求助停机在评测里应与「能力失败」区分（第 09 课）。

---

## 13 Roadmap

已完成（课程主线）：

- [x] 符号家庭取水 Runtime + 十三课网页
- [x] 合同 / 证据 / 安全情景与 benchmark
- [x] 记忆、上下文预算、工作流与多智能体演示
- [x] CPU 表格策略学习与测试门禁
- [x] extras：二维 Lab 与 Studio

计划中 / 欢迎贡献：

- [ ] 主线与 Lab / Studio 的情景与指标更打通（同一套「完成」定义）
- [ ] 更清晰的选修 LLM 轨迹对照（规则 vs 模型，默认仍可离线）
- [ ] 第 12 课阅读列表随社区更新（附本课映射，不做未验证的「已复现」声明）
- [ ] 文档与许可证信息补全；贡献模板（Issue / PR）
- [ ] 可选：导出更多面向外部训练器的轨迹格式（在不稀释教学主线的前提下）

硬件闭环、完整 GRPO/VLA 训练、工业安全栈：**明确不在本仓库默认范围**，留给上游框架与真机项目。

---

## 14 社区与贡献指南

### 你可以怎么贡献

- 修课文笔误、补英文对齐、改进示例输出解读
- 新增测试或情景前：保持「独立验收 + 安全零运动」不被绕过
- extras 的缺陷与教程补丁：优先在对应子目录提 PR，并注明是否影响主线课号
- 前沿阅读：欢迎增补链接，但需写清「看什么」与「回指哪一课」

提 PR 前建议本地执行：

```bash
python -m unittest discover -s tests -v
python -m robot_agent.cli benchmark
```

### 交流

- 在线课程与手册：[Dive into RUA](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/) · [Xbotics 手册第 19 讲](https://xbotics-embodied-ai-club.github.io/Xbotics-Embodied-AI-Handbook/part6-agent-world-model/19-embodied-agent.html)
- 通过仓库 Issue / Discussion 反馈实验复现与课设疑问（若社区渠道后续补充，将写回本节）

### 致谢

感谢 HelloAgents、Xbotics 具身智能俱乐部及相关开源论文与框架作者；本课程是教学向整理与可运行缩影，不代表对各论文结果的复现背书。

### 许可证

仓库若尚未放置 `LICENSE` 文件，使用前请与维护者确认授权范围；**本地教学与实验**是当前默认想定。extras 子项目可能单独说明许可，以各目录 README 为准。欢迎贡献者在 PR 中协助补全 SPDX 许可证声明。

---

符号仿真，不连接硬件。先让这一瓶水在合同与证据下被拿稳，再谈更大的世界。
