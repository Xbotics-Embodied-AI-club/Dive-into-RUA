# ORA · Open Robot-Use Agents

[GitHub](https://github.com/fast-rua/ORA) · 建议章节：第08、13章；连接 JustRUA 与 Fast-RUA。

ORA 是面向开源模型的 Robot-Use **Harness**：相机观测 + 工具调用，可选 code mode；强调零样本、无 VLA 训练亦可操作。公开结果覆盖 LIBERO-Pro、RoboTwin、RoboLab、RoboDojo 等（以官方表为准）。文档提到与 **PEAR** 后训练结合可进一步抬升开源模型表现。

## 学习价值

- 开源模型 + Harness 优化的可运行案例  
- Code mode 与单步工具调用的效率对比  
- 作为 JustRUA（消融思维）与 Fast-RUA（训练）之间的桥梁  

## 最小学习任务

1. 阅读 How it works：supervisor、密封回放、成功判据来自 benchmark。  
2. 对照第13章有限 JSON DSL：ORA code mode 更强，但也更需要隔离与审计。  
3. 若环境允许，按官方 `ora setup` 跑一个合成或 RoboDojo 任务；否则只做架构笔记。
