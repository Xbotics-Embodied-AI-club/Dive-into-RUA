# Hands-on RUA Projects · 开源项目实战路线

本专区把公开的 **RUA 开源项目 / 系统**（不是统一意义上的“模型”）串成第二条学习主线：从使用现有系统、拆解 Harness，到本地后训练与研究级强化学习基础设施。

| 路线 | 项目 | 建议时机 | 主归属章节 | 目标 |
|---|---|---|---|---|
| 01 Run a RUA | [OpenRUA](01-OpenRUA/README.md) | 完成第00–07章后 | 第12章 · 辅 02、04 | 跑通真实模型 / Coding Agent、机器人接口与仿真最小闭环 |
| 02 Build a RUA | [JustRUA](02-JustRUA/README.md) | 完成第08–16章后 | 第08章 · 辅 05、06、10、13、16 | 控制变量拆解 Harness，不训练模型也能提升表现 |
| 03 Train a RUA | [Fast-RUA](03-Fast-RUA/README.md) | 完成第17–18章后 | 第17–18章 · 辅 06、13、21、22 | 教师轨迹、SFT、仿真 RL、本地部署 |
| 04 Scale a RUA | [PEAR](04-PEAR/README.md) | 研究级选修 | 第18章 · 辅 16、19、21 | GRPO、异步 Rollout、分布式训练与仿真评测 |
| 05 Extended | [ORA / uni-robot-agent / X-Harness](05-Extended-Projects/) | 按兴趣穿插 | 第08、12、13、16、20章 | 统一 Runtime、开源 Harness、控制变量实验 |

```text
知识学习主线：23 章教材（CPU 轻量实验）
开源项目主线：OpenRUA → JustRUA → Fast-RUA → PEAR
```

## 与本仓库主线的关系

- **必修主线**仍是 `chapters/` + `labs/` + `robot_agent/`：零 API、CPU 即可完成。
- **本专区是选修加深**：外链官方仓库与文档，提供阅读顺序、环境边界、最小实验清单与章节映射；**未把上述项目源码 vendoring 进本仓库，也未在本仓库完成完整环境复现**。
- 论文数字、官方 demo 与本仓库 CPU 教学结果不可直接横向比较。
- 推理常需高端 GPU；完整后训练常需多节点。基础课优先做文档阅读、架构对照、数据分析与已有权重部署，不要求初学者完整复现训练。

## 章节交叉索引

| 章节 | 主要关联项目 |
|---|---|
| 02 Tool Calling / 04 仿真 | OpenRUA |
| 05 Observation · 06 Grounding | JustRUA、Fast-RUA |
| 08 Harness · 10 Context · 13 Code as Policy | JustRUA、ORA、X-Harness、uni-robot-agent |
| 12 Direct Robot Use | OpenRUA、uni-robot-agent |
| 16 Benchmark | JustRUA、PEAR、X-Harness |
| 17 SFT · 18 Agentic RL | Fast-RUA、PEAR |
| 19 数据回流 · 21 系统 · 22 综合 | Fast-RUA、PEAR |
| 20 前沿研究 | 全谱系阅读入口 |

## Fast-RUA 与 PEAR 对照

| 维度 | Fast-RUA | PEAR |
|---|---|---|
| 核心目标 | 高效、低延迟、可本地部署的 RUA 全流程 | 仿真强化学习后训练引擎，让推理模型原生使用机器人 |
| 专家示范 | 公开教师轨迹 | 原始研究路线强调无示范仿真 RL |
| 主要训练 | SFT + Simulation RL | Simulation RL（GRPO 等） |
| Harness | 代码动作与 3D 感知工具 | Agent Loop 与机器人交互环境；也可被其他项目复用 |
| 教学重点 | 完整后训练与部署 | RL 基础设施与规模化 |
| 推荐定位 | 进阶实战 | 研究级选修 |

## 使用约定

1. 先完成本仓库对应章节的 CPU 实验，再进入本专区。
2. 安装与运行一律以各项目官方 README / Docs 为准；本目录只给学习路径与边界说明。
3. 每个项目目录尽量包含：介绍、架构、环境、源码阅读、最小案例、实验验证、常见问题、扩展作业。
4. 不要把密钥、私有权重路径或未授权真机操作写进提交。

返回 [课程首页](../README.md) · [研究导航](../references/README.md)
