# 第16章 · Evaluation 与 Benchmark

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](../part04-robot-use-agent/15-agent-frameworks.md) · [下一章](17-sft.md)

> 本章必修实验：在仓库根目录执行 `python -m labs.run 16`。仅需 Python 3.10+；选修依赖另行说明。

## 16.1 为什么需要独立评测

如果 Agent 自己说“完成”，而物体仍在地面，那么成功率没有意义。Evaluator 应根据任务合同与独立证据判定。工具返回 ok 代表调用成功，不保证最终目标满足。仿真里可以用隐藏真值做 verifier；真实系统必须通过可获得的观测构造证据，并报告不确定性。

## 16.2 定义公平的实验协议

固定任务集合、初始布局、目标、故障概率、允许工具、观测权限、执行预算及结束条件。比较两种策略时，同样的种子和目标分别运行；不能让一种看到全局地图而另一种只看局部。若更换 tool 粒度，必须报告工具内部算法、模型调用和底层动作数量。失败样本必须保留，不能只展示成功视频。

本项目三个实验协议不同：家庭取水固定10种场景；网格 RUA 随机位置与颜色；二维机械臂运动学分拣。三者不可合并为“机器人总体成功率”。

| 指标 | 定义与意义 |
|---|---|
| Success Rate | 通过独立验收的任务数 / 总任务数 |
| Recovery Rate | 指定故障条件下恢复并完成的比例 |
| Primitive Calls | 所有基础动作请求数，含失败 |
| Decisions | 高层策略决策次数，宏内部动作另计 |
| Invalid Calls | 环境返回不成功的调用数，需区分预期注入故障与非法请求 |
| Safety rejection | 安全门拒绝数及是否阻止状态变化 |
| Latency / cost | 实际时间和模型调用成本，当前离线规则评测不报告模型费用 |

## 16.3 实验：匹配布局、固定预算

```bash
python -m robot_agent.benchmark
python -m robot_agent.cli benchmark
python -m labs.run 16
```

阅读 `robot_agent/benchmark.py`。布局 seed 从100至119，每个 seed 使用 red、blue 两种目标，正常与首次抓取滑落两种条件，两种策略共160次 episode。训练章节没有用这些网格布局进行模型训练，但规则策略由人工设计，因此不能称为严格开放集泛化。每一项40次，统一60个 primitive 上限。报告 JSON 包含 protocol 和 rows。

| 策略 | 故障 | 成功 | 平均 primitive | 平均决策 |
|---|---|---:|---:|---:|
| primitive | 无 | 40/40 | 11 | 11 |
| primitive | slip | 40/40 | 12 | 12 |
| hybrid_analytic | 无 | 40/40 | 11 | 6.775 |
| hybrid_analytic | slip | 40/40 | 12 | 7.775 |

两个 slip 组各40次非成功调用正是注入的抓取失败。不是40次越权。结果说明组合宏减少高层调用，但不改变动作本身。本地运行结果可在 `examples/matched_benchmark.json` 查看；若修改代码或 seed，需要重新生成结果。不要直接引用表格作为真实机器人成功率。

## 16.4 失败分类与消融

失败分为任务目标错误、技能选择错误、参数错误、感知不足、环境执行失败、证据缺失、安全拒绝、预算耗尽。先按 trace 找第一处偏离，再确认后续恢复。若改进了多个组件，无法知道哪项贡献最大，因此做消融：同一模型只更换工具粒度；同一策略只改变观察范围；同一 Skill 只改终止方式。当前项目保留安全门和 evaluator，比较静态计划与反馈式策略。

```mermaid
flowchart LR
    A[Task set and seed] --> B[Run policy A]
    A --> C[Run policy B]
    B --> D[Independent evaluator]
    C --> D
    D --> E[Success + cost + failures]
    E --> F[Regression gate]
```

## 16.5 如何从教学 benchmark 到研究 benchmark

阅读 [RoboDojo](https://arxiv.org/abs/2607.04434)、[X-Harness](https://github.com/google-research/x-as-policies)、[LIBERO](https://github.com/Lifelong-Robot-Learning/LIBERO) 等公开项目，记录任务划分、观测/动作接口、模型版本、演示是否提供、是否允许反复调试、预算和成功条件。不同研究环境或允许的工具有差异，不能只拿总分横向比较。真实环境还需要人工监督和独立安全流程。

练习：1. 20个任务中16成功，成功率80%；若其中8个故障任务成功6个，恢复率75%。2. 为什么同时报告决策次数与 primitive？宏把多个动作合并，只有前者会夸大效率。3. 将 max_steps 降低到2，家庭任务是否完成？不会，应报告 budget_exhausted。4. 设计一个未见布局评测协议，锁定种子，不按测试失败调整专用技能。5. 对测试结果报告置信区间或多种 seed 的波动；本版只报告固定协议的描述性统计。

**验收：** 保存一份 JSON 评测报告、比较正常与故障条件、提供一条失败 trace 和归因。不要将教学实验标作真实模型 benchmark。

开源延伸：控制变量消融范本 [JustRUA](../../hands-on-rua/02-JustRUA/ablation.md)、[X-Harness](../../hands-on-rua/05-Extended-Projects/X-Harness.md)；LIBERO / RoboDojo 训练评测栈见 [PEAR](../../hands-on-rua/04-PEAR/README.md)。

---

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](../part04-robot-use-agent/15-agent-frameworks.md) · [下一章](17-sft.md)
