# 03 · Fast-RUA · Train a RUA

[专区首页](../README.md) · [GitHub](https://github.com/roboterax/Fast-RUA) · [项目主页](https://roboterax.github.io/Fast-RUA/) · [论文](https://arxiv.org/abs/2612.06021)

**定位：** 第17–18章进阶训练主线；辅读第06、13、21、22章。  
**学习问题：** 如何从使用现成 RUA，过渡到用公开数据与代码训练并本地部署自己的 RUA。

Fast-RUA 公开教师轨迹、VQA 共训数据、Harness（代码动作 + 3D 感知）、SFT/RL 代码与多尺寸检查点。其分布式 RL 部分构建于 **PEAR**；感知与控制 Harness 思路可与 HexaShell 等上游对照。

## 管线 ↔ 章节

| 阶段 | 内容 | 章节 |
|---|---|---|
| Teacher Model | 专家操作轨迹 | 17 |
| Training Dataset | 轨迹与视觉问答 | 17 |
| SFT | 推理与工具调用 | 17 |
| Simulation RL | 仿真奖励优化 | 18 |
| Inference Optimization | 本地部署与加速 | 21 |
| Robot-Use Agent 评测 | 仿真/真机任务 | 22 |

## 文档

- [dataset.md](dataset.md)  
- [sft.md](sft.md)  
- [reinforcement-learning.md](reinforcement-learning.md)  
- [deployment.md](deployment.md)  

## 资源边界（务必读）

官方推荐推理约 **RTX 4090 / 5090**；完整后训练常需 **多节点 GPU**。基础课建议路径：

1. 阅读方法与数据卡片；  
2. 抽样分析教师轨迹与工具调用；  
3. 在资源允许时加载已有权重做推理；  
4. **不要求**初学者完整复现多节点训练。

本仓库第17–18章 CPU 表格策略 / 小规模 SFT 接线是概念前置，不能冒充 Fast-RUA 训练结果。
