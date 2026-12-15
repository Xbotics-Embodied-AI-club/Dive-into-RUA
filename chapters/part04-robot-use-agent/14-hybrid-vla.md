# 第14章 · Hybrid Agent & VLA

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](13-code-as-policy.md) · [下一章](15-agent-frameworks.md)

> 本章必修实验：在仓库根目录执行 `python -m labs.run 14`。仅需 Python 3.10+；选修依赖另行说明。

## 14.1 为什么混合控制值得学习

传统算法适合几何明确的移动、定位、可达性判断；学习型策略适合视觉条件下的复杂接触和操作。高层模型适合理解开放目标、拆解子任务、判断失败。把所有问题都交给一个模型或一个技能可能浪费已有能力。Hybrid Agent 让系统选择合适的执行器，而不是强制一条路线。

例如整理桌面：先用几何定位找到杯子，若规则抓取可靠就调用解析式抓取；若涉及复杂姿态或柔性物体，可由经过验证的局部 VLA 技能执行；释放后由独立传感器证据确认目标状态。高层模型不应负责实时电机控制。

## 14.2 层级接口和控制权交接

| 组件 | 输入 | 输出 |
|---|---|---|
| Planner | goal、最新 observation、失败经验 | 子任务或 skill 请求 |
| Skill Router | 请求、目录、可用执行器 | 经校验的具体后端 |
| Analytic skill | 坐标、对象、约束 | 运动请求及状态反馈 |
| VLA skill | 图像、本体状态、语言子目标 | action chunk 或局部结果 |
| Controller | 动作、硬件状态 | 实际执行与安全停止 |
| Evaluator | 独立证据、成功条件 | satisfied / unsatisfied / inconclusive |

什么时候把控制权交回高层？不能只依赖固定动作数。可以用成功检测、超时、失去目标、用户中断、控制器拒绝等事件。检查动作的时间尺度不同于高层模型推理频率；安全事件必须由控制器立即处理。

## 14.3 教学实现：解析式宏 + 基础动作

本章 `hybrid_run()` 实现一个可运行的混合粒度路由，不加载 VLA。局部目标可见且手为空时，调用 pick_visible；持有目标后调用 move_to 和 open_gripper；否则回到 primitive 探索。宏执行失败后返回高层，根据新状态恢复。两个策略都经过 `GridWorld.act()`，使用相同边界、目标、动作预算和 verifier。

```python
from robot_agent.rua import run
from robot_agent.rua_tools import hybrid_run
r=run(4,'blue',True)
h=hybrid_run(4,'blue',True)
print(r['success'],r['steps'])
print(h['success'],h['steps'],h['decisions'],h['route'])
```

```mermaid
flowchart TD
    G[Goal + observation] --> R{Skill Router}
    R -->|Not visible| P[Primitive exploration]
    R -->|Visible| A[Analytic pick macro]
    R -. future extension .-> V[VLA backend]
    P --> O[New observation]
    A --> O
    V -.-> O
    O --> E{Evidence / termination}
    E -->|Continue or recover| G
    E -->|Satisfied| F[Finish]
```

虚线 VLA 是扩展设计，不是已有功能。当前 macro 是确定性代码，也不模拟复杂接触。

## 14.4 如何接入真实模型（选修设计）

一个 VLA adapter 应明确：模型权重与版本；训练本体、观测通道和关节/末端动作维度；单位与归一化；推理频率、chunk 长度；动作限幅；允许的目标技能；成功检测与取消。通常需要先在官方支持的仿真任务上单独运行模型，然后封装接口，最后交给高层 Harness。不要将不同本体的动作向量直接复用。若模型结果是连续动作，控制器仍应验证每个动作，并在超时、故障与急停时独立停止。

第19讲资料介绍的 Hi Robot 使用高层视觉语言子指令与低层 VLA；Hi-VLA 研究高低层编排及终止条件；Harness VLA 将冻结 VLA 和解析式工具结合。论文中的仿真特权状态可能用于终止判定，真机须用真实可获得的证据。学习者应该先在可控仿真里完成接口，而不是试图一开始训练整个 VLA。

## 14.5 实验与评测

```bash
python -m labs.run 14
python -m robot_agent.benchmark
```

评测输出 primitive 和 hybrid_analytic 在正常、单次滑落条件下的高层决策数与 primitive 调用数。两者在同一160次任务协议下均成功。组合宏减少决策数是教学结论，不能推断 VLA 成功率。记录至少一次 slip 的 route，找到 analytic_pick 后再次调用的原因。思考如果抓取失败不改变观测，系统是否会无限重试；答案：预算必须独立存在，不能只依赖模型自己停止。

练习：1. 什么时候选择几何工具？目标姿态明确、算法可达性可靠时。2. VLA 返回正常是否等于任务完成？不等于，检查持物或放置证据。3. 修改高层决策预算，观察失败原因；不要更改底层工作空间保护。4. 写一个 mock VLA 接口合同，只描述输入输出和终止，不连接真实电机。

参考：[Hi Robot](https://www.pi.website/blog/hirobot)、[Harness VLA](https://arxiv.org/abs/2607.08448)、[Hi-VLA](https://arxiv.org/abs/2606.10267)。**验收：** 能解释 skill 路由、交接条件、模型与控制器分工，并复现混合宏对比。

---

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](13-code-as-policy.md) · [下一章](15-agent-frameworks.md)
