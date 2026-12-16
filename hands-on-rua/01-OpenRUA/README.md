# 01 · OpenRUA · Run a RUA

[专区首页](../README.md) · [GitHub](https://github.com/terminalworld/OpenRUA) · [官方教程](https://openrua.sh/quickstart) · [论文](https://arxiv.org/abs/2610.02459)

**定位：** 第12章核心开源实战；辅读第02章 Tool Calling、第04章仿真。  
**学习问题：** Coding Agent 如何通过机器人原生接口（ROS 2）感知并行动，而不是只调用预制 Skill。

OpenRUA 把机器人当作可探索的工程工作区：提供文档与基础工具，让现成 Coding Agent（如 Codex、Claude Code）自己组织感知与控制程序。它强调极简 **workspace-as-harness**，而不是再叠一层复杂自定义编排。

## 建议学习小节

| 小节 | 教学内容 | 本专区文档 |
|---|---|---|
| 12.A | Robot-Use Agent 基本原理 | 本页 |
| 12.B | 系统架构与源码地图 | 本页 + 官方仓库 |
| 12.C | Docker / ROS 2 / 仿真环境 | [installation.md](installation.md) |
| 12.D | 接入 Codex 或 Claude Code | [quickstart.md](quickstart.md) |
| 12.E | 视觉观测与状态读取 | [experiments.md](experiments.md) |
| 12.F | 自然语言控制仿真机器人 | [quickstart.md](quickstart.md) |
| 12.G | 轨迹、日志与视频分析 | [experiments.md](experiments.md) |
| 12.H | 完成第一个操作任务 | [experiments.md](experiments.md) |

## 实践目标

跑通 **模型 / Coding Agent ↔ Harness(workspace) ↔ 机器人接口 ↔ 仿真或真机** 的最小闭环。对照本仓库第12章网格 RUA：本仓库教接口粒度与独立评测；OpenRUA 教真实 ROS 2 与零样本 visuomotor 使用方式。

## 边界

- 需要按官方要求准备 Linux / Docker / ROS 2 / 仿真或真机；本仓库未内置其依赖。
- 官方论文数字来自其评测协议，不能与本仓库 CPU 规则基线混比。
- 真机操作须遵守实验室安全规范；本课程不提供未经现场评估的硬件指令。

## 验收建议

1. 画出 OpenRUA 与本仓库 `Runtime/Gateway` 的对照图。  
2. 在官方仿真中完成一个公开任务，保存日志与失败分析。  
3. 说明“零抽象 Harness”与第08章合同式 Harness 各自解决什么问题。
