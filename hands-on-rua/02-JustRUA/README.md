# 02 · JustRUA · Build a RUA

[专区首页](../README.md) · [GitHub](https://github.com/ZefanW/JustRUA) · [中文主页](https://zefanw.github.io/JustRUA/zh/) · [论文](https://arxiv.org/abs/2611.16009)

**定位：** 第08章 Harness 核心源码案例；贯穿第05、06、10、13、16章。  
**学习问题：** 固定模型时，Harness 的哪些设计真正提高 RoboDojo 表现？

JustRUA 做的是控制变量实验：从官方 L3 harness 出发，逐项加入完整历史、动作提前停止、紧凑本体读数、RGB 预测深度、代码求解坐标等，在 111 个评测 Episode 上把平均评分从 **29.7 提高到 50.3**。这是累积消融轨迹上的评分，不是各模块独立贡献，也不是简单“任务成功率”口径。

## 章节映射

| 章节 | JustRUA 学习内容 |
|---|---|
| 05 Observation 与 Action | 夹爪/腕部反馈、视觉观测 |
| 06 Spatial Grounding | 深度预测、三维坐标 |
| 08 Harness 与 Runtime | 动作接口、执行循环、提前停止 |
| 10 Context Engineering | 完整 Episode 历史 |
| 13 Code as Policy | 用代码做空间计算 |
| 16 Evaluation | 控制变量与消融实验设计 |

## 文档

- [architecture.md](architecture.md) · 决策循环与信息流  
- [source-analysis.md](source-analysis.md) · 源码阅读顺序  
- [ablation.md](ablation.md) · 消融表解读与作业  

## 实践目标

学会在不训练模型权重的前提下，通过优化 Harness（观测、上下文、动作接口、预算、几何工具）改善机器人任务表现。

## 边界

- 依赖 RoboDojo / 相关评测栈与模型服务；按官方安装，本仓库未复现其 50.3 分数。
- 论文保留/丢弃的设计都有成本与代价；复用演示或技能库未必免费提升。
- 评分口径以论文与项目页为准，勿与本仓库匹配网格协议混用。
