# Robot-Use Agent 研究导航

按课程学习，不要求复现全部论文。近期核心资料于 2026-12-16 核对公开入口；其他历史条目沿用原教材。没有运行这些论文的模型或完整 benchmark。实战路径见 [Hands-on RUA](../hands-on-rua/README.md)。

| 主题 | 论文 / 项目 | 阅读重点 |
|---|---|---|
| 基础 | [ReAct](https://arxiv.org/abs/2210.03629)、[SayCan](https://say-can.github.io/)、[Inner Monologue](https://innermonologue.github.io/) | 工具、可行性、反馈 |
| RUA 系统 | [OpenRUA](https://arxiv.org/abs/2610.02459)、[JustRUA](https://arxiv.org/abs/2611.16009)、[Fast-RUA](https://arxiv.org/abs/2612.06021)、[PEAR](https://arxiv.org/abs/2611.18562)、[ORA](https://github.com/fast-rua/ORA)、[uni-robot-agent](https://arxiv.org/abs/2611.01560) | 使用、Harness 消融、SFT/RL、后训练引擎 |
| Harness | [X-Harness](https://github.com/google-research/x-as-policies)、[Harness VLA](https://arxiv.org/abs/2607.08448) | 工具粒度、编排、恢复 |
| Code | [Code as Policies](https://arxiv.org/abs/2209.07753) | 生成程序、受限执行 |
| Memory | [ReMEmbR](https://github.com/NVIDIA-AI-IOT/remembr)、[LongContextVLA](https://arxiv.org/abs/2612.03534) | 空间记忆、视觉历史 |
| Learning | [Embodied Planner-R1](https://github.com/OpenMOSS/Embodied-Planner-R1)、[SimpleVLA-RL](https://arxiv.org/abs/2509.09674)、[RLinf](https://github.com/RLinf/RLinf) | 规划及 VLA 的 RL |
| Benchmark | [RoboDojo](https://arxiv.org/abs/2607.04434)、[LIBERO](https://github.com/Lifelong-Robot-Learning/LIBERO) | 评测协议和特权状态 |
| Runtime | [Dimos](https://github.com/dimensionalOS/dimos)、[PhyAgentOS](https://github.com/PhyAgentOS/PhyAgentOS-core) | 接口与 Session |
| 教材基础 | [HelloAgents](https://github.com/datawhalechina/hello-agents)、[Xbotics Handbook](https://github.com/Xbotics-Embodied-AI-club/Xbotics-Embodied-AI-Handbook) | 知识组织及具身系统 |

更完整的阅读清单见[第20章](../chapters/part06-frontier/20-frontier-research.md)和[第21章](../chapters/part06-frontier/21-agentic-vla-os.md)。每篇论文记录：问题、工具与观测、控制权、训练/测试划分、预算、verifier、消融、局限和一个可复用实验。预印本不等于同行评审结论。
