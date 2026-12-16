# 第20章 · Robot-Use Agent 前沿研究

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](../part05-learning/19-self-improvement.md) · [下一章](21-agentic-vla-os.md)

> 本章必修实验：在仓库根目录执行 `python -m labs.run 20`。仅需 Python 3.10+；选修依赖另行说明。

本课不是必修安装清单。优先读方法、系统接口与实验条件，再尝试复现。两条路线正在汇合：外部 Agent/Harness 编排冻结或可训练 VLA；模型内部吸收历史、子目标和 World Model。权限、独立验收及确定性安全仍需系统保障。以下是公开研究及工程参考，不是本仓库的复现结果。

| 方向 / 项目 | 核心问题 | 课程对应 / 阅读入口 |
|---|---|---|
| SayCan / Inner Monologue (2022) | 语言技能可行性、反馈闭环 | [SayCan](https://say-can.github.io/) / [Inner Monologue](https://innermonologue.github.io/) |
| SayPlan / REFLECT (2023) | 分层场景检索、失败摘要 | [SayPlan](https://sayplan.github.io/) / [REFLECT](https://robot-reflect.github.io/) |
| Code as Policies (2022) | 代码组合机器人 API | [论文](https://arxiv.org/abs/2209.07753) · 13，受限执行 |
| Hi Robot (2025) | 高层视觉语言子指令、低层动作 | [PI 博客](https://www.pi.website/blog) |
| ReMEmbR (2024) / RoboMemory | 时空检索、多类型记忆 | [ReMEmbR](https://github.com/NVIDIA-AI-IOT/remembr) / [RoboMemory](https://arxiv.org/abs/2508.01415) |
| MemoryVLA / RoboMME | 模型内部记忆、记忆评测 | [MemoryVLA](https://arxiv.org/abs/2508.19236) / [RoboMME](https://robomme.github.io/) |
| Embodied Planner-R1 (2025) | LLM 多轮环境交互强化学习 | [代码](https://github.com/OpenMOSS/Embodied-Planner-R1) |
| SimpleVLA-RL (2025/ICLR 2026) | 仿真 Rollout 与 VLA RL | [论文](https://arxiv.org/abs/2509.09674) |
| RLinf | Agent/VLA 分布式训练基础设施 | [官方](https://www.rlinf.org/en/) |
| HIL-SERL | 真机在线学习、人工干预及 replay | [项目](https://hil-serl.github.io/) |
| π0.7 (2026-04) | 视觉历史、语义子任务、子目标与可引导策略 | [PI 官方博客](https://www.pi.website/blog) |
| Hi-VLA (2026-06) | 高低层编排、Observation、Memory、终止条件消融 | [论文](https://arxiv.org/abs/2606.10267) |
| Harness VLA (2026-07) | 冻结 VLA + 解析 Primitive + 记忆恢复 | [论文](https://arxiv.org/abs/2607.08448) / [项目](https://harnessvla.github.io/) |
| PhyAgentOS / Dimos | Session Runtime、Skill、目标适配、可验证执行 | [PhyAgentOS](https://github.com/PhyAgentOS/PhyAgentOS-core) / [Dimos](https://github.com/dimensionalOS/dimos) |
| OpenETA | 感知、行动、验证、学习及 MCP harness | [源码](https://github.com/OpenMOSS/OpenETA) |
| Toward Agentic Robotics (2026-11-25) | 系统性研究 Robot-use Agent Harness 设计 | [论文](https://arxiv.org/abs/2611.34778) |
| LongContextVLA (2026-12-02) | 扩展视觉历史上下文并推理 | [论文](https://arxiv.org/abs/2612.03534) |
| Observation-Guided Coordination (2026-12-08) | 几何工具与局部 VLA 的状态化交接 | [论文](https://arxiv.org/abs/2612.12633) |

2026年末的新趋势并不只是扩大 VLA 参数量，而是研究如何用明确接口、可验证反馈、记忆和技能交接提高长程可靠性。近期论文为预印本，结论需按其 benchmark、输入、模型版本、是否用仿真特权状态与真实硬件条件理解。NVIDIA 的 [ICLR 2027 研究综述](https://research.nvidia.com/labs/srl/projects/vla-iclr-2027/) 也讨论了 VLA/WAM 与 agent harness 的发展及评测协议差异；不是最终会议接收结果。

## 从论文到本课程
- Hi-VLA：将控制权切换从固定步数改成真实成功检测 → 第08章证据验证。
- Harness VLA：保持低层执行能力冻结，学习高层重定位和重试 → 第02/06课；当前只是符号 mock，不运行其 VLA。
- LongContextVLA：模型内历史表示 vs 外部 GSSC → 第10章；不声称本项目复现视觉 token 方法。
- Planner-R1/RLinf：从多轮工具交互到策略优化 → 第18章 CPU 入门，再换真实训练器。

## 产业及开源观察
用户提供的《第19讲 Embodied Agent》介绍了逐际动力 COSA 的认知/VLA/全身控制三层与 Xbotics Hey Robot 的快慢系统、Skill 合同及 ModelService 边界；这里将其作为架构阅读，不将企业演示视为独立评测。对应 [课程原文](https://xbotics-embodied-ai-club.github.io/Xbotics-Embodied-AI-Handbook/part6-agent-world-model/19-embodied-agent.html)。

## 来源与学习边界
课程综合用户提供的 HelloAgents 第4、5、6、8、9、11章及第19讲；协议部分结合前面讨论。原讲义配图及关联文件没有复制进主项目，新增代码和示意以统一教学任务重构。参考资料：[HelloAgents](https://github.com/datawhalechina/hello-agents)、[Xbotics Handbook](https://github.com/Xbotics-Embodied-AI-club/Xbotics-Embodied-AI-Handbook)、[TRL](https://huggingface.co/docs/trl/grpo_trainer)、[MCP](https://modelcontextprotocol.io/)。链接是公开阅读入口，未逐一安装或运行论文代码，不能保证未来版本不变。

## 20.1 Robot-Use Agent：2026 年值得跟踪的专门方向

Robot-Use Agent（RUA）强调通用 LLM/VLM 在受控接口下实际使用机器人能力，与 Coding Agent 操作文件、Computer-Use Agent 操作界面形成类比。Embodied Agent 是更宽的范畴；有些 RUA 以低层末端动作或代码程序为接口，有些使用高层 Skill 或冻结 VLA。不同研究对术语边界并不完全一致。

| 项目 | 学习问题 | 入口 | Hands-on |
|---|---|---|---|
| OpenRUA（2026-10） | Coding Agent + ROS 2 workspace-as-harness | [论文](https://arxiv.org/abs/2610.02459) · [源码](https://github.com/terminalworld/OpenRUA) | [01-OpenRUA](../../hands-on-rua/01-OpenRUA/) · 主归第12章 |
| JustRUA（2026-11） | 固定模型下 Harness 消融（公开报告 29.7→50.3） | [论文](https://arxiv.org/abs/2611.16009) · [源码](https://github.com/ZefanW/JustRUA) | [02-JustRUA](../../hands-on-rua/02-JustRUA/) · 主归第08章 |
| Fast-RUA（2026-12） | 教师轨迹、SFT、仿真 RL、本地部署 | [论文](https://arxiv.org/abs/2612.06021) · [源码](https://github.com/roboterax/Fast-RUA) | [03-Fast-RUA](../../hands-on-rua/03-Fast-RUA/) · 主归第17–18章 |
| PEAR（2026-11） | 仿真 RL 后训练引擎（GRPO / 异步 Rollout） | [论文](https://arxiv.org/abs/2611.18562) · [源码](https://github.com/mit-han-lab/pear) | [04-PEAR](../../hands-on-rua/04-PEAR/) · 主归第18章 |
| ORA | 开源模型 Harness、code mode | [源码](https://github.com/fast-rua/ORA) | [扩展](../../hands-on-rua/05-Extended-Projects/ORA.md) |
| uni-robot-agent | 统一仿真后端与模型运行时 | [源码](https://github.com/Open-RUA/uni-robot-agent) · [论文](https://arxiv.org/abs/2611.01560) | [扩展](../../hands-on-rua/05-Extended-Projects/uni-robot-agent.md) |
| X-Harness（2026-11） | 工具粒度、编排时机、回归验证 | [论文](https://arxiv.org/abs/2611.34778) · [源码](https://github.com/google-research/x-as-policies) | [扩展](../../hands-on-rua/05-Extended-Projects/X-Harness.md) |
| RoboDojo（2026-07） | 统一仿真/真机评测 | [论文](https://arxiv.org/abs/2607.04434) · [源码](https://github.com/robodojo-benchmark/RoboDojo) | 第16章 |
| RegenHarness（2026-09） | 证据门控的递归自我改进 | [论文](https://arxiv.org/abs/2609.27612) | 第19章 |
| Embodied-Harness（2026-11） | Actor/Reflector 改进执行 Harness | [论文](https://arxiv.org/abs/2611.27689) | 第08章 |

这些条目已根据 2026-12-16 可见公开资料核对，未安装复现。不要只把它们堆在本章当阅读清单：请走 [Hands-on RUA](../../hands-on-rua/README.md) 的 Run → Build → Train → Scale 路线，并回到对应主教材章节做 CPU 前置实验。研究结果不能离开其模型、任务、预算和验证器条件进行横向比较。

## 20.2 怎样读一篇 RUA 论文

先找任务输入、Agent 实际可见的 Observation、Action/Tool schema、每条轨迹的预算和独立 verifier。再找对照实验：同模型不同 Harness、同 Harness 不同模型、无 VLA 与有 VLA、全程在线与仅失败触发、是否有记忆。最后看训练/测试隔离及真机/仿真区别。特别警惕把仿真特权状态直接提供给 Agent、在测试任务上构造专用技能、用 verifier 中途提供答案，却报告为零样本自主能力。

将阅读结果转成小实验，而不是要求复现整篇论文：先用第12章改变动作工具粒度与局部观察；再尝试一个公开物理仿真任务；最后才考虑 VLA 混合调用和模型训练。




### 近期资料补充（2026-12-15 核对）

[X-Harness 官方仓库](https://github.com/google-research/x-as-policies) 提供模块化 Harness 和多仿真 benchmark；[OpenRUA 论文](https://arxiv.org/abs/2610.02459) 使用极简 workspace-as-harness，让 coding agent 自己组织 ROS 2 工具；[uni-robot-agent 论文](https://arxiv.org/abs/2611.01560) 关注开源模型及统一接口。阅读时比较工具权限、观测、模型调用时机和预算。

---

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](../part05-learning/19-self-improvement.md) · [下一章](21-agentic-vla-os.md)
