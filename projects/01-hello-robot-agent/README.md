# Hello Robot Agent

**模块：** Part 01 智能体基础  
**阶段交付：** 一个可通过 Python 直接运行的最小 Robot Agent。

## 你在练什么

- 规则策略与可选大模型策略
- 结构化工具 / 技能调用
- 多轮 Agent Loop
- 失败后的重试与重规划（见 ReAct vs 计划）
- 任务轨迹日志（CLI JSON 输出）

## 怎么跑

在仓库根目录：

```bash
python -m robot_agent.cli run --scenario normal
python -m robot_agent.cli run --scenario slip --mode react
python -m robot_agent.cli run --scenario slip --mode plan
```

配套课文：`lessons/00-start.md` · `01-agent.md` · `02-loop.md`  
网页：仓库 `docs/` 或 GitHub Pages 第 00–02 课。
