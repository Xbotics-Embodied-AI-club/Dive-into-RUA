# 第21章 · Agentic VLA 与 Robot Agent OS

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](20-frontier-research.md) · [下一章](22-graduation-project.md)

> 本章必修实验：在仓库根目录执行 `python -m labs.run 21`。仅需 Python 3.10+；选修依赖另行说明。

## 21.1 VLA 内部能力和外部 Harness 的区别

外部 Robot-Use Agent 通过工具、程序与技能编排完成开放目标。Agentic VLA 则把更多历史、子目标、推理或主动感知能力引入视觉语言动作模型或其配套运行系统。这两种技术可以结合，但模型拥有历史与推理不代表自动具备权限、可追溯状态、任务验收和可靠的停机机制。

| 方向 | 主要变化 | 仍需解决 |
|---|---|---|
| Hierarchical VLA | 高层产生语义子任务、低层动作 | 子任务终止与恢复 |
| Memory VLA | 结合过去观测与动作 | 信息选择、陈旧状态 |
| World model | 预测未来状态或子目标图像 | 预测误差与真实证据 |
| Robot Agent OS | 统一模型、技能、任务、设备接口 | 并发、资源、权限、硬件安全 |

## 21.2 从 Hi Robot 到长历史模型

用户提供的第19讲描述 Hi Robot 高层 VLM 产生当前语言子命令，低层 VLA 输出连续动作；π0.7 引入视觉历史、语义子任务、Episode Metadata 和子目标图像。这里的子目标图像表示期望状态，不是已经发生的状态。模型训练使用失败数据也不表示运行时每次失败都会自动更新权重。

[LongContextVLA](https://arxiv.org/abs/2612.03534)（2026年12月2日预印本）研究长视觉历史与推理，任务中存在必须依赖过去观测的信息。外部 Memory/RAG 则在模型之外检索摘要或证据。两种记忆有不同成本：内部历史保留视觉细节但消耗上下文，外部检索可以压缩但可能遗漏信息。不能把本项目字符预算实验当作视觉 token 方法复现。

## 21.3 World Model 不是独立验收器

World Model 学习预测给定状态和动作后的未来状态，可辅助计划、反事实推理或生成子目标。预测只是模型的假设。机器人抓取以后，即使预测图像显示杯子已在夹爪中，也必须用真实或仿真传感器证据确认。若预测与观测不一致，应重新规划或降低置信度，不能将想象作为事实。

```mermaid
flowchart TD
    A[User task] --> B[High-level policy]
    B --> C[Subgoal / prediction]
    C --> D[VLA or analytic skill]
    D --> E[Runtime / world]
    E --> F[Actual observation]
    F --> G[Independent evaluator]
    G -->|Not satisfied| B
    F --> H[Memory and context]
    H --> B
```

## 21.4 Robot Agent OS 的职责

OS/Runtime 一类项目通常强调 Session、模型服务、能力发现、设备适配和状态管理。要关注的是接口和执行所有权，而不是把每个组件都称为 OS。可以将任务 Session 绑定到一个环境 Adapter，Skill Runtime 保存请求、取消、超时及结果；ModelService 负责模型生命周期；Evaluator 读取证据；控制器维护独立运动安全。不同机器人并发操作还需要资源锁和冲突解决。

参考用户第19讲介绍的 Xbotics Hey Robot、[PhyAgentOS](https://github.com/PhyAgentOS/PhyAgentOS-core)、[Dimos](https://github.com/dimensionalOS/dimos)。沿一个仿真任务追踪目标保存在哪里、谁拥有执行、工具如何注册、反馈怎样传回。不能因为仓库有 MCP 接口就认定它具备硬件安全认证。

## 21.5 教学实验：终止与证据

```bash
python -m labs.run 21
```

运行 missing-evidence 场景，观察 `place` 后第一次 verify 返回 inconclusive，随后再次观察验证，直到 satisfied 才 finish。这个实验展示外部 Harness 如何决定交接和结束；不运行 VLA、不预测图像、不复现上述模型。对照第08章合同与第14章混合技能，画出未来可替换模型的位置。

选修设计：先选择官方支持的 VLA+仿真任务，验证输入/输出维度和模型版本；再添加局部技能 Adapter，记录观察、动作、终止条件和独立验收；最后比较有无外部规划的长任务表现。当前没有已测试 GPU 权重或成熟物理后端接入，初学者无需执行此步骤。

## 21.6 练习与答案

1. 预测的子目标图像能否作为完成证据？不能，需要实际观测。2. 内部记忆是否替代任务状态？不能，状态所有权应明确。3. VLA 返回一段动作是否等于结束？不等于，终止由成功检测/超时/安全边界确定。4. 设计机器人 OS 的 Session 对象，至少记录 task_id、target、policy_version、skill registry、budget、trace 与 termination；并定义状态恢复前重新感知。5. 比较外部检索与视觉历史：前者可按需选信息，后者保留更多视觉细节；两者均需评估遗漏、噪声与时效。

**验收：** 提交一张分层系统图和一页研究对比，明确本课程已实现与拟扩展模块。模型能力和 Harness 是互补的，不需要为了“全端到端”而删除安全和验收。本地推理与部署清单见 [Fast-RUA deployment](../../hands-on-rua/03-Fast-RUA/deployment.md)；分布式训练基础设施见 [PEAR](../../hands-on-rua/04-PEAR/distributed-rl.md)。

---

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](20-frontier-research.md) · [下一章](22-graduation-project.md)
