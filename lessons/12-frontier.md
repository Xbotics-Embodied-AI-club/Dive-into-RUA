# 12 · 前沿阅读

<!-- title_en: Frontier reading -->
<!-- stage_zh: Part 06 · 前沿与综合 -->
<!-- stage_en: Part 06 · Research & Frontier -->
<!-- demo: read -->
<!-- scenario: normal -->
<!-- mode: react -->

## 中文

两条线在靠拢：外面用 Harness 编排一个冻结或可训练的 VLA；模型里面吸收历史、子目标和世界模型。权限、独立验收和安全停机仍然要由系统保证。下表是阅读入口，不是本仓库的复现结果。预印本要连同它的基准、输入和硬件条件一起看。

| 工作 | 看什么 | 课 |
|---|---|---|
| [SayCan](https://say-can.github.io/) / [Inner Monologue](https://innermonologue.github.io/) | 技能可行性，反馈闭环 | 02 |
| [SayPlan](https://sayplan.github.io/) / [REFLECT](https://robot-reflect.github.io/) | 分层场景，失败摘要 | 06 |
| [Code as Policies](https://arxiv.org/abs/2209.07753) | 用代码组合机器人 API | 04 |
| [Hi Robot](https://www.pi.website/blog) / [π0.7](https://www.pi.website/blog) | 高低层与子目标 | 01 |
| [ReMEmbR](https://github.com/NVIDIA-AI-IOT/remembr) / [RoboMemory](https://arxiv.org/abs/2508.01415) | 时空记忆 | 06 |
| [MemoryVLA](https://arxiv.org/abs/2508.19236) / [RoboMME](https://robomme.github.io/) | 模型内记忆与评测 | 06 |
| [Planner-R1](https://github.com/OpenMOSS/Embodied-Planner-R1) | 多轮交互强化学习 | 10 |
| [SimpleVLA-RL](https://arxiv.org/abs/2509.09674) / [RLinf](https://www.rlinf.org/en/) | rollout 与训练基础设施 | 10 |
| [HIL-SERL](https://hil-serl.github.io/) | 真机在线学习与人工干预 | 11 |
| [Hi-VLA](https://arxiv.org/abs/2606.10267) / [Harness VLA](https://arxiv.org/abs/2607.08448) | 编排、证据、冻结低层 | 03 |
| [PhyAgentOS](https://github.com/PhyAgentOS/PhyAgentOS-core) / [OpenETA](https://github.com/OpenMOSS/OpenETA) | Runtime 与 MCP harness | 08 |
| [LongContextVLA](https://arxiv.org/abs/2612.03534) | 长视觉上下文 | 07 |

和本课的对应：第 03 课把“做完”定义成证据，而不是固定步数。第 10 课先在 CPU 上把奖励和验收接上，再换真实训练器。

课程整理自 HelloAgents 与 [Xbotics 手册第 19 讲](https://xbotics-embodied-ai-club.github.io/Xbotics-Embodied-AI-Handbook/part6-agent-world-model/19-embodied-agent.html)。

## English

Two lines are meeting. Outside the model, a harness orchestrates a frozen or trainable VLA. Inside the model, history, subgoals and a world model get absorbed. Permission, independent acceptance and a hard stop still belong to the system. The table is a reading list, not a claim that this repo reproduces the papers. Read a preprint together with its benchmark, inputs and hardware.

| Work | Read for | Lesson |
|---|---|---|
| [SayCan](https://say-can.github.io/) / [Inner Monologue](https://innermonologue.github.io/) | Skill affordances and a feedback loop | 02 |
| [SayPlan](https://sayplan.github.io/) / [REFLECT](https://robot-reflect.github.io/) | Hierarchical scenes, failure summaries | 06 |
| [Code as Policies](https://arxiv.org/abs/2209.07753) | Code that composes robot APIs | 04 |
| [Hi Robot](https://www.pi.website/blog) / [π0.7](https://www.pi.website/blog) | High and low levels, subgoals | 01 |
| [ReMEmbR](https://github.com/NVIDIA-AI-IOT/remembr) / [RoboMemory](https://arxiv.org/abs/2508.01415) | Spatiotemporal memory | 06 |
| [MemoryVLA](https://arxiv.org/abs/2508.19236) / [RoboMME](https://robomme.github.io/) | Memory inside the model, and how to score it | 06 |
| [Planner-R1](https://github.com/OpenMOSS/Embodied-Planner-R1) | Multi-turn RL | 10 |
| [SimpleVLA-RL](https://arxiv.org/abs/2509.09674) / [RLinf](https://www.rlinf.org/en/) | Rollouts and training infrastructure | 10 |
| [HIL-SERL](https://hil-serl.github.io/) | On-robot learning with human intervention | 11 |
| [Hi-VLA](https://arxiv.org/abs/2606.10267) / [Harness VLA](https://arxiv.org/abs/2607.08448) | Orchestration, evidence, a frozen low level | 03 |
| [PhyAgentOS](https://github.com/PhyAgentOS/PhyAgentOS-core) / [OpenETA](https://github.com/OpenMOSS/OpenETA) | Runtime and an MCP harness | 08 |
| [LongContextVLA](https://arxiv.org/abs/2612.03534) | Long visual context | 07 |

How it maps back: lesson 03 defines done as evidence, not as a fixed step count. Lesson 10 wires reward to that check on CPU before anyone swaps in a real trainer.

The course follows HelloAgents and [Xbotics Handbook, lecture 19](https://xbotics-embodied-ai-club.github.io/Xbotics-Embodied-AI-Handbook/part6-agent-world-model/19-embodied-agent.html).

## 代码

```python
# No local command. Read one paper against the lesson in the last column.
```

```bash
python -m robot_agent.cli run --scenario slip
```
