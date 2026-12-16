# 第08章 · Harness 与 Runtime

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](../part02-robot-fundamentals/07-primitive-skill.md) · [下一章](09-memory-rag.md)

> 本章必修实验：在仓库根目录执行 `python -m labs.run 08`。仅需 Python 3.10+；选修依赖另行说明。

> 本课是整套教程的关键。目标：让模型提出的请求经过确定性检查、执行和独立验收。建议 120 分钟。主要依据第19讲的 TaskContract、SkillContract、SkillIntent、SkillGateway 与 Evaluator 概念。

## 8.1 为什么需要 Harness

一个模型可以合理说“抓起水瓶”，也可能误用工具、漏掉参数、反复失败、将正常函数返回当作物理成功。更大的模型无法消除这些工程问题。Harness 把可执行能力目录、状态、上下文、运行预算、权限与验收组织起来；Runtime 是其中负责循环和调度的一部分。模型只能在约束内提议动作。

```mermaid
flowchart TD
 T[TaskContract] --> P[Policy / SkillIntent]
 P --> G{Gateway}
 G -->|rejected| L[Error / Trace]
 G -->|accepted| S[Skill execution]
 S --> O[Observation / Evidence]
 O --> E{Evaluator}
 E -->|satisfied| F[Finish allowed]
 E -->|inconclusive / unsatisfied| L
 L --> R[Retry / replan / help]
 R --> P
```

## 8.2 Task Contract：先定义什么叫完成

任务描述“把水放好”缺乏明确验收。教学项目把目标收敛为 `bottle` 位于 `table`，且机器人没有持物。`TaskContract` 是冻结 dataclass，当前只支持这个任务；不允许任意 object/target 是为了降低初学者开发复杂度。它不像原讲义示例支持任意 SuccessCriterion 列表。扩展任务时要同时扩展环境、合同、技能参数和验收器。

## 8.3 Skill Contract：行为单元的接口

Skill 是可调用的局部行为，不只是自然语言名字。代码 `CATALOG` 中 `SkillContract` 声明 name、args、precondition、success、motion。args 使用允许值元组，提供教学级枚举验证，不是通用 JSON Schema 实现。precondition 和 success 是说明文本；真正的检查逻辑在 Gateway 和 Evaluator，不能以字符串存在为由宣称已执行检查。

| 技能 | 参数 | 前置条件 / 结果 |
|---|---|---|
| navigate | room | 可运动；到指定区域 |
| open_fridge | 无 | 位于厨房；冰箱开启 |
| observe | 无 | 在线；获得当前观测 |
| pick | object_id | 目标可见、观测新鲜且未持物；持有水瓶 |
| place | target_id | 客厅且持物；水瓶释放到桌面 |
| verify | 无 | 在线；采集独立证据 |
| finish | 无 | 验收满足；任务结束 |
| help | 无 | 请求人工帮助；结束循环 |

```python
from robot_agent.core import CATALOG, intent
print(CATALOG["pick"])
print(intent("pick", object_id="bottle"))
```

SkillIntent 在本项目是普通字典（`intent` 函数构造），不是独立类；返回 result 也是字典。Gateway 是唯一教学执行入口，不让模型直接调用 `World.execute`。

## 8.4 Gateway 的验证顺序

先检查 request 是字典且字段严格匹配；再验证 skill 是否注册、args 是否类型与枚举合法；然后检查是否在线；运动技能额外检查急停、碰撞标志、电量；最后执行技能专用前置条件。`allowed=True` 只代表请求获准，`ok=True` 表示本次调用完成，两者都不是整个任务完成。

```python
from robot_agent.core import World, Gateway, intent
g = Gateway(World())
for a in [intent("invented"), intent("navigate"),
          intent("pick", object_id="bottle"), intent("finish")]:
    r = g.invoke(a)
    print(r["allowed"], r["code"])
```

依次得到 unknown_skill、bad_arguments、pick_precondition、not_verified。初始状态不满足抓取条件，即使参数完全正确也会拒绝。这体现了语法合法、语义合法和执行许可三种不同检查。

## 8.5 Observation、SkillResult、Evidence、Evaluation 的区别

Observation 是感知到的信息；SkillResult 是执行报告；Evidence 是可以支持成功条件的证据；Evaluation 是检查证据后的结论。模拟器的 `sense_evidence` 生成 source、object_id、at、version，Evaluator 检查是否来自 sim_sensor、目标身份是否匹配、状态版本是否与当前世界相同。version 不是物理时间戳，而是教学状态版本；真实系统还应检查时间戳、坐标系、传感器置信度及来源可信性。

运行：

```bash
python -m labs.run 08
python -m robot_agent.cli run --scenario stale-evidence
```

在第08章实验中 place 返回 ok，首次 verify 却返回 inconclusive（无 Evidence）。随后的 finish 被拒绝；第二次 verify 获得新鲜 Evidence 后 finish 才通过。在 stale-evidence 场景中第一条证据存在但版本落后，同样不能验收。不要把 verify 的 `ok=True` 理解为“验证已通过”，要读 `evaluation`。`unsatisfied` 表示证据表明目标未满足；`inconclusive` 表示证据不足或不可用；`satisfied` 才允许结束。

## 8.6 安全与预算

真实系统有三层独立边界：Harness 管理权限、参数、预算与人工审批；控制器处理工作空间、速度、力、碰撞与轨迹；硬件提供急停与物理保护。教学世界只模拟安全标志和电量阈值，不是认证安全系统。模型不能通过 Prompt 覆盖 Gateway，也不能通过修改代码绕过真机保护。

```bash
python -m robot_agent.cli run --scenario estop --mode plan
python -m robot_agent.cli run --scenario estop --mode react
python -m robot_agent.cli run --max-steps 2
```

固定计划尝试运动时被拒绝并 safety_stop；反馈策略看见异常主动 help，均不会运动。最后一个命令输出 budget_exhausted。`Runtime` 连续失败预算默认 3；成功调用会重置计数，但最大步骤仍限制循环。实际真机还应实现动作墙钟超时、取消与硬件级急停，本仓库未实现。

## 8.7 练习与参考答案

1. 修改 pick 参数为不存在的对象。答案：bad_arguments，模拟器版本不变。
2. 在正常工作流删除 verify，finish 是否可以通过？不能，not_verified。
3. 证据版本落后时为什么不直接信任它？因为环境可能已经变化，需要重新观测。
4. 把 estop 当普通失败反复重试是否合理？不合理，应停止自动运动并请求人工处理。
5. 写一份 grasp Skill 的生产合同：输入物体 ID、坐标系、目标位姿；前置条件当前可见、可达、夹爪空、控制器许可；成功需夹持证据；错误码区分目标丢失、抓空、碰撞风险；有时限与取消机制。

**本课交付**：第08章实验日志、四种拒绝原因、任务验收条件与安全边界说明。运行 `python -m unittest discover -s tests -v` 验证核心约束。

## 8.8 开源项目路线 · JustRUA

完成本章 CPU 合同与 Gateway 实验后，可进入选修专区 [JustRUA](../../hands-on-rua/02-JustRUA/README.md)：在固定模型前提下，用控制变量研究完整历史、动作提前停止、深度与代码求坐标等 Harness 设计（公开报告 RoboDojo 评分 29.7→50.3，非本仓库实测）。延伸阅读 [ORA](../../hands-on-rua/05-Extended-Projects/ORA.md)、[X-Harness](../../hands-on-rua/05-Extended-Projects/X-Harness.md)、[uni-robot-agent](../../hands-on-rua/05-Extended-Projects/uni-robot-agent.md)。专区总览：[hands-on-rua](../../hands-on-rua/README.md)。

---

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](../part02-robot-fundamentals/07-primitive-skill.md) · [下一章](09-memory-rag.md)
