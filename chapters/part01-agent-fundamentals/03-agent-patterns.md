# 第03章 · 经典 Agent 范式

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](02-tool-calling.md) · [下一章](../part02-robot-fundamentals/04-robot-simulation.md)

> 本章必修实验：在仓库根目录执行 `python -m labs.run 03`。仅需 Python 3.10+；选修依赖另行说明。

> 目标：理解三种决策范式的差异，亲手比较静态计划与反馈式恢复。建议 90–120 分钟。对应 HelloAgents 第四章的经典范式，而不是把完整机器人控制交给 LLM。

## 3.1 Agent Loop 到底是什么

普通脚本可以固定执行 A→B→C。Agent Loop 的外层仍然是程序，但下一步可由模型或策略根据目标、状态和执行反馈决定。一个教学版循环如下（实际实现见 `Runtime.run`）：

```python
from robot_agent.core import World, Gateway, RulePolicy
w = World("normal")
g = Gateway(w)
policy = RulePolicy()
last, evaluation = None, "inconclusive"
for step in range(18):
    request = policy(w.state(), last, evaluation)
    last = g.invoke(request)
    evaluation = last["evaluation"]
    print(step + 1, request["skill"], last["code"])
    if last["code"] in ("complete", "help_requested", "estop", "collision", "offline", "low_battery"):
        break
```

这里循环首先获取 state，再由 policy 生成一个结构化意图，Gateway 验证与执行，返回 observation、error 和 evaluation。循环根据结果决定是否继续。这个缩短版没有 Runtime 的连续失败预算、异常捕获与完整 trace，只适合理解调用关系；工程应用使用 `Runtime`。

## 3.2 ReAct：边观察边行动

ReAct 将 Reasoning 与 Acting 交替组织：当前任务和历史反馈影响下一次动作，动作带来新的 Observation。典型流程是选择下一步 → 调工具 → 读取结果 → 更新状态。机器人例子：首次 pick 返回 `grasp_missed`，不能继续 place；重新 observe 后再尝试。不是无条件重试，而是因为新观测满足了前置条件。

```mermaid
flowchart LR
  O[Observe state] --> P[Choose skill]
  P --> G[Validate]
  G --> A[Execute]
  A --> E[Verify and update]
  E --> O
  E --> F[Finish / help]
```

本项目的 `RulePolicy` 是确定性反馈式基线，借鉴 ReAct 循环，不产生 LLM Thought，也不是原论文实现。使用规则先验证系统更容易定位错误；后面可将决策器换成 LLM。日志保存可观察的请求和结果，不要求获取模型隐藏推理。

## 3.3 Plan-and-Solve：先计划再执行

Plan-and-Solve 的教学思想是先形成完整计划，再按计划逐步推进。计划能表达任务依赖，让复杂任务有全局结构。`PlanPolicy` 用 Python iterator 保存预先定义的 8 个请求；`next(self.plan, intent('help'))` 每次取下一项，结束就请求帮助。该实现不自动修复计划，因此只是静态基线。更成熟的 Plan-and-Solve 系统可以有条件检查、局部 replanning 和动态任务图。

比如抓取失败时，预先排好的 navigate(living) 和 place(table) 仍会被尝试，place 因未持物被拒绝。相比反馈式策略，这个例子清楚说明计划依赖环境前提，不是静态真理。

## 3.4 Reflection：根据失败证据修改策略

Reflection 的基本循环是 Execution → Evaluation → Reflection → Refinement。先获得实际结果，再对照目标分析差距，提出修改并验证。它可以修改 Prompt、恢复策略、任务图或记忆，不必更新模型权重。

| 原始失败 | 可核验事实 | 恢复候选 | 验证 |
|---|---|---|---|
| grasp_missed | 未持有物体，观测版本过期 | 重新 observe | 新 pick 返回成功 |
| not_found | 当前区域未检测到目标 | 搜索候选区域 | 新观测确认目标 |
| inconclusive | 验收证据缺失/陈旧 | 再 verify | 最新 Evidence 满足 |
| estop | 急停状态激活 | 停止并求助 | 不再尝试运动 |

主线反馈规则包含这些恢复行为，并没有额外 LLM 自评步骤。独立的 `extras/robot-agent-lab-github/` 包含 hybrid 反思重规划实现（规则或可选模型）；第19章会基于评测做更系统的改进。

## 3.5 动手对比：同一个故障，不同策略

```bash
python -m labs.run 03
python -m robot_agent.cli run --scenario slip --mode plan --out examples/plan_slip.json
python -m robot_agent.cli run --scenario slip --mode react --out examples/react_slip.json
```

实际预期：固定计划 9 步后 needs_help，反馈式规则 10 步后 success。打开两个文件，查找 grasp_missed、pick_precondition、place_precondition、not_verified。固定计划失败后并非每个后续动作都非法，例如导航本身可以合法；关键是任务最终未完成。动态策略的恢复轨迹则出现 observe → pick。两个策略共享同一个 Gateway、环境与任务验收条件，因此可以公平观察编排差异（仍只是确定性教学场景）。

## 3.6 模型接入：从 JSON 意图到工具调用

`LLMPolicy` 接收 state、last_result、evaluation，调用 `build_context` 与可用技能 schema，再请求 OpenAI-compatible `/chat/completions`。模型返回单条 JSON：

```json
{"skill":"pick","arguments":{"object_id":"bottle"}}
```

此版本使用 JSON 文本解析，不是模型供应商原生 tool calling。即便输出符合 JSON 格式，Gateway 还要检查技能名、参数及状态。可选配置（示例地址仅适用于已经启动的兼容服务）：

```bash
# bash
export LLM_BASE_URL=http://localhost:8000/v1
export LLM_MODEL=YOUR_MODEL_ID
# 如服务要求鉴权，再设置 LLM_API_KEY
python -m robot_agent.cli run --mode llm --scenario slip
```

PowerShell 用 `$env:LLM_BASE_URL="http://localhost:8000/v1"` 与 `$env:LLM_MODEL="YOUR_MODEL_ID"`。不要把密钥提交 Git。真实 API 尚未联机测试；模型可能产生 Markdown 围栏、无效 JSON 或超时，当前 Runtime 将异常记为 policy_error，不会执行异常请求。生产系统可加有限格式修复与原生 schema 支持，而不是无限重试。

## 3.7 练习与答案

- 在固定计划中删除 observe，为什么 pick 被拒绝？因为没有当前状态版本的目标观测。
- 在 slip 之后插入 observe、pick 能否修复所有故障？不能。empty-fridge 需要换区域，急停需要停止。应依据错误类型选择恢复策略。
- 设计停止条件：最大步骤、连续失败、显式 help、独立验收。当前 Runtime 实现步数与连续失败预算，不包含真机墙钟中断。
- 为什么反思不能自行修改 Evaluator？因为修改验收条件可能制造虚假进步。应让策略与评测独立。

**本课交付**：两份 trace、一张失败恢复图，以及一段说明 ReAct 与固定计划各自优点的文字。

---

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](02-tool-calling.md) · [下一章](../part02-robot-fundamentals/04-robot-simulation.md)
