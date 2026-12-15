# 第07章 · Robot Primitive 与 Skill

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](06-spatial-grounding.md) · [下一章](../part03-harness-engineering/08-harness.md)

> 本章必修实验：在仓库根目录执行 `python -m labs.run 07`。仅需 Python 3.10+；选修依赖另行说明。

## 7.1 工具粒度决定 Agent 要解决什么

同样的“把蓝块放到箱子”，可以让模型逐格移动，也可以只调用 pick 和 place。第一种让模型承担搜索和动作组合，第二种把定位、运动规划和局部控制放到工具里。如果直接给 `solve_task()`，就无法评估模型的规划能力；如果只给关节力矩，又增加大量低层控制负担。合理粒度应匹配任务、模型能力、控制频率与可验证性。

| 层次 | 输入 | 例子 | 责任 |
|---|---|---|---|
| Primitive | 离散方向、位姿增量 | move、close_gripper | 一次基础动作 |
| Geometric tool | 物体坐标、目标位置 | locate、move_to | 空间计算与路径组织 |
| Semantic skill | 对象标识、目标区域 | pick_visible、place | 多步局部操作与验收 |
| Learned policy | 图像、状态、语言子任务 | VLA、ACT、Diffusion Policy | 学习型动作生成 |

这些不是互斥的层；一个语义 skill 内部可以使用 geometric tool 和 VLA。实际运动权限必须由底层控制器保护。

## 7.2 Skill 不是一个裸函数

一个 Skill Contract 最少应包括名称、参数类型、前置条件、后置条件、执行预算、失败模式、风险等级和输出证据。例如 pick_visible 的参数是 object_id，要求目标位于当前局部可见集合、手为空，成功需要持有该物体；失败可能是 precondition、grasp_missed 或 move_failed。若物体不可见，应先搜索，不能读取评测用全局地图。

```python
from robot_agent.rua_tools import Session,pick_visible
s=Session(4,'blue')
print(pick_visible(s,'not_present'))
print(s.world.steps)
```

失败在前置条件阶段被拦截，不产生基础动作。注意本例的无效 macro 请求不计入 primitive 次数，但混合策略本身仍受高层决策循环限制。生产系统必须同时记录每种调用的数量、耗时与资源占用。

## 7.3 组合技能怎样实现

`move_to(session,xy)` 验证格点在工作空间内，每轮通过 `Session.call('move',...)` 调用同一个环境入口。`pick_visible()` 先从局部 Observation 找目标，再 move_to，最后 close_gripper。如果中途失败立即返回。`hybrid_run()` 根据持物状态、可见目标和任务进度选择组合技能或基础搜索动作。宏内部不直接修改世界属性，也没有访问隐藏物体映射。

```mermaid
flowchart TD
    A[Observation] --> B{Target visible?}
    B -->|No| C[Explore one step]
    B -->|Yes| D[Pick visible]
    D --> E[Move to target]
    E --> F[Close gripper]
    F --> G{Holding verified?}
    G -->|No| A
    G -->|Yes| H[Move to bin and release]
    C --> A
    H --> I[Independent finish check]
```

## 7.4 动手实验

```bash
python -m labs.run 07
python -m robot_agent.benchmark
```

实验输出组合技能执行路线、基础动作次数和高层决策数。固定评测种子上，两种规则策略均完成任务，混合宏减少高层决策次数，不减少底层移动次数。这是教学环境中对工具粒度的消融，不代表真实模型延迟提升。实际系统需计算模型调用成本、局部技能运行时间和故障恢复成本。

可在 `extras/robot-agent-lab-github` 内运行 `python main.py --mode hybrid --slip`，观察二维机械臂 grasp、place 如何由不同低层动作组成。注意它是理想附着、运动学模拟，不具备真实接触物理。

## 7.5 学习型策略的接口

VLA 可能输出 action chunk；ACT 或 Diffusion Policy 也可以实现局部技能。将模型封装进统一 Skill 时，应定义 observation schema、模型版本、控制周期、动作维度、归一化方式、终止条件与超时。不能只用 `run_vla(prompt)` 遮蔽模型与控制器之间的责任。第14章介绍如何在高层任务中组织它们，本仓库不加载 VLA 权重。

练习：1. 设计 `open_drawer` 的合同。参考：目标抽屉、当前可见且可达、手空、动作超时、打开程度证据、卡住/力限制错误；实际动作由合格控制器完成。2. 为什么宏不能直接写 world.held？这会绕过物理状态和独立评测。3. 把 pick_visible 的目标改为红色，若不可见应返回什么？precondition。4. 比较 primitive 次数与高层决策次数，解释为何不能只报告后者。

阅读 [SayCan](https://say-can.github.io/) 和 [Harness VLA](https://arxiv.org/abs/2607.08448)，分别理解技能可行性和冻结 VLA 与解析式工具组合。**验收：** 自己写一个技能合同、运行宏实验并分析失败反馈。

---

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](06-spatial-grounding.md) · [下一章](../part03-harness-engineering/08-harness.md)
