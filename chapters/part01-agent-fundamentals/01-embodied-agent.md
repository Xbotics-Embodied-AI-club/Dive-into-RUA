# 第01章 · 从 Chatbot 到 Embodied Agent

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](00-python.md) · [下一章](02-tool-calling.md)

> 本章必修实验：在仓库根目录执行 `python -m labs.run 01`。仅需 Python 3.10+；选修依赖另行说明。

> 目标：能解释 Agent、LLM/VLM/VLA、快慢系统和 Harness 的关系，并读懂第一次取水任务。建议 90 分钟。依据用户提供第19讲的能力视角和工程视角重构。

## 1.1 一个会回答的模型与会做事的系统

向 Chatbot 提问“怎样从冰箱拿水”，它可以输出步骤。但冰箱有没有打开、水瓶是否存在、手是否抓住水瓶，都没有被真正检查。Agent 则在程序提供的权限内调用工具，每执行一步获得结果，再决定下一步。自主不等于不受限制；它只在已注册能力和预算内做选择。

能力视角可以记成 Agent ≈ Model + Planning + Memory + Tools + Action。工程视角则是 Model + Harness。第一种表达列出所需能力，第二种说明怎样组织它们。Harness 负责管理工作流、状态、工具验证、预算、记录与验收，模型只提出决策。规则也能作为策略，因此课程第一版不依赖 LLM。它是用于理解架构的规则驱动代理，不把规则冒充大模型推理。

## 1.2 LLM、VLM、VLA 分别做什么

| 类型 | 典型输入 | 典型输出 | 取水例子 |
|---|---|---|---|
| LLM | 文本、结构化状态、工具描述 | 文本、计划、技能请求 | 决定去厨房、打开冰箱 |
| VLM | 图像/视频与文本 | 场景描述、物体识别、视觉判断 | 判断水瓶在哪、是否被遮挡 |
| VLA | 图像、指令、本体状态 | 动作或动作块 | 把“拿起水瓶”变成操作策略输出 |
| Controller | 目标轨迹、关节反馈 | 受控执行指令 | 执行关节运动与力限制 |

VLA 不是“会聊天的机械臂”，其输出空间可能是关节、末端位姿或其他动作表示；不同模型和本体的定义不同。动作块是若干未来动作的序列，运行时要决定何时执行、何时重新推理。VLM 不天然具备厘米级准确定位能力，通常还要结合深度、标定、位姿估计。课程中的 World 不使用相机，直接模拟结构化观测。它不是 VLM，也不是 VLA。

## 1.3 四层系统：为什么模型不能直接驱动电机

```mermaid
flowchart TD
  T[任务目标与验收条件] --> A[Agent / Cognition]
  A --> H[Harness / Runtime]
  H --> S[Skill / Model]
  S --> C[Robot Runtime / Controller]
  C --> W[Physical World / Simulation]
  W --> E[Observation / Evidence]
  E --> H
  H --> A
```

| 层 | 主要问题 | 本仓库 |
|---|---|---|
| Agent | 下一步做什么 | RulePolicy、PlanPolicy、LLMPolicy |
| Harness | 请求是否允许，如何推进任务 | Runtime、Gateway、Evaluator |
| Skill | 如何完成局部行为 | CATALOG、World.execute 的技能 mock |
| 控制与环境 | 动作执行与真实反馈 | World 符号状态；extras 二维运动学 |

快慢系统是时间尺度划分，不必固定推理频率。慢系统决定子目标，快系统根据当前观测完成局部动作。机器人控制通常要求比高层决策更及时、更确定；具体周期取决于设备和控制架构。安全控制器应独立于模型，不因模型变强而移除。

## 1.4 三种状态与 Evidence

任务状态回答做到哪一步；机器人状态回答所在区域、持物、电量及故障；环境状态回答物体及容器位置。Agent 所见的 observation 只是当前可获得的信息，不是物理世界全知状态。这里用 `World.state()` 提供决策输入，用 `World.snapshot()` 给回放界面展示模拟器特权信息。Evaluator 通过 `sense_evidence()` 获得独立模拟证据。

```python
from robot_agent.core import World
w = World("empty-fridge")
print(w.state())
print(w.snapshot()["bottle_location"])
```

第一行输出没有 `bottle_location`；第二行显示 `storage`。如果把 snapshot 原样提供给 Planner，就泄露了目标真实位置，破坏了主动寻找的实验意义。在真机中也不能把仿真器的特权标签当作可用传感器。

## 1.5 一次完整取水任务

```bash
python -m labs.run 01
python -m robot_agent.cli run --scenario normal
```

正常任务链：navigate(kitchen) → open_fridge → observe → pick → navigate(living) → place → verify → finish。观察返回 `visible` 才尝试 pick；place 只代表技能正常执行，verify 才采集 evidence；finish 检查验收。`empty-fridge` 会在厨房 observe 得到 `not_found`，重新前往 storage 搜索，最终成功。`missing-object` 则在两个候选区域都未发现水瓶后主动求助。

阅读 `robot_agent/core.py`：先读 `World.__init__`，确认每种故障只改变哪些初始条件；然后看 `state`、`execute`、`sense_evidence`，最后看 `RulePolicy` 和 `Runtime.run`。不要从最复杂的模型训练代码开始。

## 1.6 如何迁移到真实机器人

真实抓取 Skill 通常会组织目标检测、可达性判断、轨迹规划、动作执行、结果检查；可用传统算法、VLA 或二者混合。高层 Agent 不需要为每个电机输出角度。若要替换 World，优先定义同样的接口语义、坐标系、状态时效和错误码，然后在真实物理仿真验证。现有 mock 不能直接接入硬件。

## 1.7 练习与参考答案

1. 机器人收到“整理桌面”任务，拆成至少五个技能。参考：observe、select、pick、place、verify；若需要跨区域，还要 navigate。
2. 如果相机看到杯子，是否一定能抓取？不能；还需要确认身份、位姿、可达性、夹爪与安全条件。
3. 为什么 `finish` 不能由模型自行决定？模型可能误判；应由独立任务验收条件检查最新证据。
4. 将 `empty-fridge` 改为 `missing-object`，比较轨迹。参考：先搜索厨房，再搜索储物间，最后 help；不无限寻找。

**本课交付**：四层架构图和一份取水 trace，能标出任务状态、本体状态、环境观测和验收结果。

---

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](00-python.md) · [下一章](02-tool-calling.md)
