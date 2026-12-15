# 第01章 · 从 Chatbot 到 Embodied Agent

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [补充实验](../../labs/chapter01_intro/README.md) · [上一章](00-python.md) · [下一章](02-tool-calling.md)

> 本章必修实验：在仓库根目录执行 `python -m labs.run 01`。补充对照实验见 `labs/chapter01_intro/`。仅需 Python 3.10+；选修依赖另行说明。

> 目标：能解释 Agent、LLM/VLM/VLA、快慢系统和 Harness 的关系，并在同一取水任务上比较 Chatbot、固定 Workflow 与反馈式 Agent。建议 90 分钟。

## 1.1 从回答到行动

向 Chatbot 提问“怎样从冰箱拿水”，它可以输出步骤。但冰箱有没有打开、水瓶是否存在、手是否抓住水瓶，都没有被真正检查。Agent 则在程序提供的权限内调用工具，每执行一步获得结果，再决定下一步。自主不等于不受限制；它只在已注册能力和预算内做选择。

同一任务：从冰箱拿一瓶水，放到客厅茶几上。

| 系统 | 做什么 | 是否改变环境 |
|---|---|---|
| Chatbot | 输出任务建议 | 否 |
| 固定 Workflow | 依次调用预设技能 | 是 |
| 反馈式 Agent | 根据目标、当前状态与反馈选择技能 | 是 |
| Embodied Agent | 通过机器人身体感知并作用于环境 | 是，仿真或真实世界 |

Workflow 并不一定没有分支，Agent 也不一定使用 LLM。本课补充实验的反馈式 Agent 用人工规则模拟高层策略，固定 Workflow 只采用一条线性计划作为对照。二者使用相同 World 与 Gateway，避免把执行器差异误判为规划策略差异。

能力视角可以记成 Agent ≈ Model + Planning + Memory + Tools + Action。工程视角则是 Model + Harness。第一种表达列出所需能力，第二种说明怎样组织它们。Harness 负责管理工作流、状态、工具验证、预算、记录与验收，模型只提出决策。规则也能作为策略，因此课程第一版不依赖 LLM。它是用于理解架构的规则驱动代理，不把规则冒充大模型推理。

## 1.2 推荐学习资源

必读：

- [Hello Agents](https://github.com/datawhalechina/hello-agents)：第一章初识智能体，重点关注 Agent 与 Workflow。
- [Hugging Face Agents Course Unit 1](https://huggingface.co/learn/agents-course/en/unit1/introduction)：What is an Agent、Tools、Actions、Observations、Agent Loop。源码在 [agents-course](https://github.com/huggingface/agents-course)。

参考阅读：

- [LLM Powered Autonomous Agents](https://lilianweng.github.io/posts/2023-06-23-agent/)：Planning、Memory、Tools 的能力分工。
- [SayCan](https://say-can.github.io/)（2022）：语言目标与机器人技能可行性；[代码](https://github.com/google-research/google-research/tree/master/saycan)。
- [Inner Monologue](https://innermonologue.github.io/)（2022 预印本）：执行结果、场景描述、主动询问成为下一次规划的输入。
- [Hi Robot](https://www.pi.website/research/hirobot)（2025）：高层 VLM 输出语言子目标，低层 VLA 输出动作。[论文](https://proceedings.mlr.press/v267/shi25d.html)。
- [LeRobot](https://huggingface.co/docs/lerobot/en/index)：实际机器人数据、策略与仿真教程，后续章节选修。
- [OpenRUA](https://github.com/terminalworld/OpenRUA)（2026）：通用 Coding Agent 使用机器人原生接口与工作区。[论文](https://arxiv.org/abs/2610.02459)。
- [X-Harness](https://github.com/google-research/x-as-policies)（2026）：模块化策略 Harness 与仿真评测。[论文](https://arxiv.org/abs/2611.34778)。

以上是学习资料与论文入口，不是本实验的依赖；本实验也不复现这些论文。熟悉概念的学员可直接做 [补充实验验收](../../labs/chapter01_intro/README.md)。

## 1.3 LLM、VLM、VLA 分别做什么

| 类型 | 典型输入 | 典型输出 | 取水例子 |
|---|---|---|---|
| LLM | 文本、结构化状态、工具描述 | 文本、计划、技能请求 | 决定去厨房、打开冰箱 |
| VLM | 图像/视频与文本 | 场景描述、物体识别、视觉判断 | 判断水瓶在哪、是否被遮挡 |
| VLA | 图像、指令、本体状态 | 动作或动作块 | 把“拿起水瓶”变成操作策略输出 |
| Controller | 目标轨迹、关节反馈 | 受控执行指令 | 执行关节运动与力限制 |

VLA 不是“会聊天的机械臂”，其输出空间可能是关节、末端位姿或其他动作表示；不同模型和本体的定义不同。动作块是若干未来动作的序列，运行时要决定何时执行、何时重新推理。VLM 不天然具备厘米级准确定位能力，通常还要结合深度、标定、位姿估计。课程中的 World 不使用相机，直接模拟结构化观测。它不是 VLM，也不是 VLA。本补充实验没有运行 VLM、VLA、动力学或硬件。

## 1.4 四层系统：为什么模型不能直接驱动电机

```mermaid
flowchart TD
  A[Goal / Task Contract] --> B[Agent / Policy]
  B --> C[Harness / Gateway]
  C --> D[Skills]
  D --> E[Robot Runtime / World]
  E --> F[Observation / Evidence]
  F --> G[Evaluator / State Update]
  G --> B
```

| 层 | 主要问题 | 本仓库 |
|---|---|---|
| Agent | 下一步做什么 | RulePolicy、PlanPolicy、LLMPolicy |
| Harness | 请求是否允许，如何推进任务 | Runtime、Gateway、Evaluator |
| Skill | 如何完成局部行为 | CATALOG、World.execute 的技能 mock |
| 控制与环境 | 动作执行与真实反馈 | World 符号状态；extras 二维运动学 |

快慢系统是时间尺度划分，不必固定推理频率。慢系统决定子目标，快系统根据当前观测完成局部动作。机器人控制通常要求比高层决策更及时、更确定；具体周期取决于设备和控制架构。安全控制器应独立于模型，不因模型变强而移除。

## 1.5 三种状态与 Evidence

任务状态回答做到哪一步；机器人状态回答所在区域、持物、电量及故障；环境状态回答物体及容器位置。Agent 所见的 observation 只是当前可获得的信息，不是物理世界全知状态。这里用 `World.state()` 提供决策输入，用 `World.snapshot()` 给回放界面展示模拟器特权信息。Evaluator 通过 `sense_evidence()` 获得独立模拟证据。

```python
from robot_agent.core import World
w = World("empty-fridge")
print(w.state())
print(w.snapshot()["bottle_location"])
```

第一行输出没有 `bottle_location`；第二行显示 `storage`。如果把 snapshot 原样提供给 Planner，就泄露了目标真实位置，破坏了主动寻找的实验意义。在真机中也不能把仿真器的特权标签当作可用传感器。

## 1.6 一次完整取水任务与三种对照

```bash
python -m labs.run 01
python -m robot_agent.cli run --scenario normal
```

正常任务链：navigate(kitchen) → open_fridge → observe → pick → navigate(living) → place → verify → finish。观察返回 `visible` 才尝试 pick；place 只代表技能正常执行，verify 才采集 evidence；finish 检查验收。`empty-fridge` 会在厨房 observe 得到 `not_found`，重新前往 storage 搜索，最终成功。`missing-object` 则在两个候选区域都未发现水瓶后主动求助。

补充实验在 `labs/chapter01_intro/` 用同一任务、同一 World，只替换决策方式：

```bash
cd labs/chapter01_intro
python lesson.py --mode chatbot --scenario normal
python lesson.py --mode workflow --scenario normal
python lesson.py --mode agent --scenario normal
python lesson.py --mode workflow --scenario slip
python lesson.py --mode agent --scenario slip
python lesson.py --verify
python lesson.py --safety
python -m unittest -v
```

| 场景 | Chatbot | 固定计划 | 反馈式规则 Agent |
|---|---|---|---|
| 正常 | 仅文本 0 | 成功 8 | 成功 8 |
| 首次抓取失败 | 仅文本 0 | 求助 9 | 成功 10 |
| 冰箱无水 | 仅文本 0 | 求助 9 | 成功 10 |
| 目标不存在 | 仅文本 0 | 求助 9 | 求助 6 |
| 缺失证据 | 仅文本 0 | 求助 9 | 成功 9 |
| 过期证据 | 仅文本 0 | 求助 9 | 成功 9 |
| 低电量 | 仅文本 0 | 安全停止 1 | 求助 1 |

阅读顺序：先读 [`lesson.py`](../../labs/chapter01_intro/lesson.py) 的三种模式；再读 `robot_agent/core.py` 的 `World.state`、`execute`、`sense_evidence`、`Gateway.invoke`、`Evaluator.evaluate`、`RulePolicy` 与 `Runtime.run`；对照 `PlanPolicy` 理解固定计划为何在 slip 下失败。不要从最复杂的模型训练代码开始。

核心决策循环（简化教学伪代码）：

```python
for step in range(max_steps):
    state = world.state()
    request = policy(state, last_result, evaluation)
    result = gateway.invoke(request)
    last_result = result
    evaluation = result['evaluation']
    if result['code'] in ('complete', 'help_requested'):
        break
```

实际 Runtime 还有错误处理、失败预算、安全停止及日志。`pick` 成功代表局部技能结果；`finish` 必须经 Evaluator 确认目标满足。完整对照轨迹见 [`examples/comparison.txt`](../../labs/chapter01_intro/examples/comparison.txt)。

## 1.7 如何迁移到真实机器人

真实抓取 Skill 通常会组织目标检测、可达性判断、轨迹规划、动作执行、结果检查；可用传统算法、VLA 或二者混合。高层 Agent 不需要为每个电机输出角度。若要替换 World，优先定义同样的接口语义、坐标系、状态时效和错误码，然后在真实物理仿真验证。现有 mock 不能直接接入硬件。

可选 JSON LLM（非原生 Tool Calling，见第02章）：设置 `LLM_BASE_URL`、`LLM_MODEL`、`LLM_API_KEY` 后执行 `python lesson.py --mode llm --scenario normal`。默认不发网络请求；接口未保证任意模型遵循 JSON 输出。不要提交真实密钥。

## 1.8 练习与验收

1. 为什么 Chatbot 说完成了并不代表任务完成？参考：它未调用环境执行接口，更没有结果证据。
2. 修改固定计划，在抓取失败后补充观察与重试。参考：使用 Gateway 的 `grasp_missed` 反馈触发有限重试；这样 Workflow 也具备恢复能力。
3. 为什么不能把 snapshot 直接交给策略？参考：含隐藏真实位置，泄露了本应主动寻找的信息。
4. `verify` 返回 `ok=True` 是否意味着验收完成？参考：不一定，读取 `evaluation`，可能为 `inconclusive`。
5. 用 `--max-steps 2` 运行正常任务，解释结果。参考：达到执行预算，不得宣布任务成功。
6. 如果相机看到杯子，是否一定能抓取？不能；还需要确认身份、位姿、可达性、夹爪与安全条件。
7. 为什么 `finish` 不能由模型自行决定？模型可能误判；应由独立任务验收条件检查最新证据。

**本课交付**：四层架构图和一份取水 trace；能标出任务状态、本体状态、环境观测和验收结果；能运行三个对照模式，并从 trace 中找到第一次失败、恢复动作与最终证据。完成后进入第02章。

---

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [补充实验](../../labs/chapter01_intro/README.md) · [上一章](00-python.md) · [下一章](02-tool-calling.md)
