# Dive into Embodied Agents

[中文](README.md) · [English](README_EN.md) · [在线阅读和实验](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/)

用一个取水任务读完 Agent、Harness、技能合同、工作流、记忆、上下文和策略学习。网页里可以直接看每一课，并运行同一套规则仿真。不需要 GPU、API Key 或机器人。

```bash
python -m robot_agent.cli run --scenario slip
python -m unittest discover -s tests -v
```

本地页面在 `docs/index.html`。核心只用 Python 标准库。这是符号仿真，不连接硬件。CPU 上的策略学习是组内标准化 REINFORCE，不是完整 GRPO。

| 课 | 内容 |
|---|---|
| 00–03 | Python、四层结构、ReAct 与固定计划、技能合同 |
| 04–09 | 工作流、多智能体、记忆、上下文、MCP、评测 |
| 10–12 | 表格策略学习、综合交付、论文入口 |

`robot_agent/` 是运行时。`lessons/` 是中英对照课文。`docs/` 是网页。`extras/` 保留以前的二维机械臂和工作流画布，单独运行。
