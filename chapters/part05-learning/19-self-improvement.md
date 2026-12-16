# 第19章 · 数据回流与 RSI

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](18-agentic-rl.md) · [下一章](../part06-frontier/20-frontier-research.md)

> 本章必修实验：在仓库根目录执行 `python -m labs.run 19`。仅需 Python 3.10+；选修依赖另行说明。

## 19.1 自我改进不只有模型训练

机器人任务失败可能来自目标理解、感知、工具粒度、任务规划、局部技能、控制器或评测器。每次失败都重新训练模型成本很高，也不一定针对根因。增加成功检测、改善工具 schema、检索经验、修改工作流或更换局部策略，都可以改善整体 Agent。RSI（Recursive Self-Improvement）强调迭代提出、验证和选择改进，而不是允许 Agent 任意修改自己。

## 19.2 统一 Rollout 数据

记录 episode_id、goal、scenario、policy_version、skill_version、observation、action、result、evidence、evaluation、timestamp、intervention、termination。原始传感器视频和高频状态应在独立存储中保存，日志仅引用数据路径与时间段；避免把整个视频塞进模型上下文。本仓库 trace 是符号状态与请求记录，不是完整真机数据采集 SDK。

| 改进对象 | 何时适用 | 验证方式 |
|---|---|---|
| Memory | 重复出现已知失败 | 新任务检索是否相关、是否过期 |
| Context | 模型遗漏当前限制 | 必须信息召回与预算 |
| Workflow/Harness | 缺少验收或恢复分支 | 固定任务集回归 |
| Skill | 局部执行失败 | 单技能评测与长任务回归 |
| Model | 规划/动作泛化不足 | 独立训练测试拆分与安全验证 |

## 19.3 证据驱动的改进闭环

Observe：保存失败前后状态；Diagnose：定位第一处异常；Propose：生成候选改进；Validate：静态检查及安全审查；Execute：在独立仿真复现；Select：通过回归门才接受；Export：保存版本、测试和回滚方式。Evaluator 和权限约束不能被候选策略自行修改。真实系统还需要人工审核，不自动部署到机器人。

```mermaid
flowchart LR
    O[Observe trace] --> D[Diagnose]
    D --> P[Propose]
    P --> V[Validate]
    V --> E[Execute in simulation]
    E --> S{Independent evaluation}
    S -->|Pass| A[Accept and version]
    S -->|Fail| P
    A --> O
```

## 19.4 教学改进实验：静态计划到反馈策略

```bash
python -m labs.run 19
python -m robot_agent.cli benchmark
```

实验沿用同一个 `Gateway` 和 `Evaluator`，把静态 PlanPolicy 替换为反馈 RulePolicy，比较 normal、slip、empty-fridge、missing-evidence、estop。正常任务保持通过；抓取失败、冰箱无水和缺失证据可恢复；急停仍必须失败并禁止运动。这是手工候选策略对比，不是自治 RSI 系统。阅读 `labs/legacy.py` 的 lab11，两个版本用同一 `score()`，检查安全边界没有因成功率而变化。

将改进方案写成记录：问题（slip 导致静态计划无持物就前往客厅）；证据（grasp_missed、held=false）；假设（重新观察再抓）；候选（反馈策略）；验证（全部正常/故障场景）；结论（通过教学测试）；版本（保留旧实现可比较）。真正发布时应冻结测试集、记录软件版本、增加未见场景，不能针对一个测试集反复调优。

## 19.5 DAgger、在线 RL 与 Shadow

DAgger 收集当前策略访问的状态，由专家补充正确动作；在线 RL 收集当前策略执行的真实转移与奖励并更新策略；离线 RL 使用固定历史数据；Shadow 模式只预测动作、不执行，不产生该预测动作导致的真实下一状态。四者的数据来源、风险和训练假设不同。机器人 rollout 必须记录人工干预、是否执行及策略版本，避免将影子动作误当真实动作。

## 19.6 工程化验收与前沿阅读

参考 [RegenHarness](https://arxiv.org/abs/2609.27612) 和 [X-Harness](https://github.com/google-research/x-as-policies)，关注如何产生候选修订、使用验证器、保存证据及回归选择。论文中的自治改进实验不代表可以放宽真机安全。本文采用人工确认的教学闭环；自动代码改写、自动训练与上线、完整数据血缘均是扩展目标。

练习：1. 模型连续抓空，第一步修改什么？先检查观测和错误码，再选择重新定位/重试或求助，不直接调高力度。2. 候选在成功率上更高但急停测试失败，是否接受？不接受。3. Shadow 产生的预测是否等价于 rollout？否，没有执行导致的转移。4. 设计回滚记录：策略 hash、合同版本、模型、数据、评测结果、旧版本路径。5. 修改候选的执行预算，复测，解释何时安全停止是正确结果。

**验收：** 一份有失败证据、根因假设、候选改进、对照结果和回滚计划的报告；不要求训练大模型或自动修改源码。在线交互数据与规模化迭代可对照 [PEAR](../../hands-on-rua/04-PEAR/README.md) / [Fast-RUA](../../hands-on-rua/03-Fast-RUA/README.md)。

---

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](18-agentic-rl.md) · [下一章](../part06-frontier/20-frontier-research.md)
