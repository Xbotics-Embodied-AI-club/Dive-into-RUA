# 04 · PEAR · Scale a RUA

[专区首页](../README.md) · [GitHub](https://github.com/mit-han-lab/pear) · [博客](https://mit-han-lab.github.io/pear-blog/) · [论文](https://arxiv.org/abs/2611.18562)

**定位：** 第18章强化学习专题 / 研究级选修；辅读第16、19、21章。不宜只放在第20章当“论文链接”。  
**学习问题：** 如何在仿真中用大规模 RL 后训练，让开源推理模型原生使用机器人？

PEAR（Post-training Engine for Agentic Robotics）提供面向 Robot-Use Agent 的后训练基础设施：异步 RL（verl）、GRPO 及相关技巧、长上下文、前缀缓存、与仿真器同集群的 Rollout 等。Fast-RUA 的训练栈可与之对照学习。

## 章节映射

| 章节 | 学习内容 |
|---|---|
| 16 Benchmark | LIBERO、RoboDojo 等评测环境 |
| 18 Agentic RL | GRPO、异步 Rollout、仿真 RL |
| 19 数据回流与 RSI | 在线交互数据与迭代 |
| 21 Agent 系统 | vLLM / Ray / 训练推理基础设施 |

## 文档

- [training-pipeline.md](training-pipeline.md)  
- [distributed-rl.md](distributed-rl.md)  

## 与 Fast-RUA 一起读

见 [专区首页对照表](../README.md#fast-rua-与-pear-对照)。简记：Fast-RUA 强调可复现的全流程与低延迟部署；PEAR 强调无示范仿真 RL 引擎与规模化。

## 边界

- 官方 recipe 常需大量 GPU 节点；本专区默认路径是**读架构与配置**，不是复现论文真机 60% 等数字。  
- “无 Harness / 原生输出末端位姿”的设定与 JustRUA、ORA 的工具型 Harness 不同，阅读时分开记。  
- 本仓库未运行 PEAR 训练。
