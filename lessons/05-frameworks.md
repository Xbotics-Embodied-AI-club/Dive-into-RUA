# 05 · 多智能体

<!-- title_en: Multi-agent teams -->
<!-- stage_zh: Part 03 · 核心工程 -->
<!-- stage_en: Part 03 · Harness Engineering -->
<!-- demo: team -->
<!-- scenario: slip -->
<!-- mode: team -->

## 中文

四个框架的差别主要在抽象，功能有重叠。入门不必安装它们。

| 框架 | 核心抽象 | 适合 |
|---|---|---|
| AutoGen | 对话 / 团队 | 讨论和规划 |
| AgentScope | 消息 / 流水线 | 协作通信 |
| CAMEL | 角色 / 任务 | 分工 |
| LangGraph | 状态 / 节点 / 边 | 条件路由 |

本课的 TeamPolicy 用规则扮演 Observer、Planner、Reviewer。Reviewer 只传递验收状态。真正放行的仍是 Gateway。

## English

The four frameworks differ mainly in their abstractions, and the features overlap. You do not need to install them to follow this lesson.

| Framework | Core abstraction | Fits |
|---|---|---|
| AutoGen | Conversation / team | Discussion and planning |
| AgentScope | Message / pipeline | Collaboration |
| CAMEL | Role / task | Division of work |
| LangGraph | State / node / edge | Conditional routing |

TeamPolicy role-plays Observer, Planner and Reviewer with rules. The reviewer only forwards the evaluation. The gateway is still the only component that may execute a skill.

## 代码

```python
# Each step appends three messages, then returns the reactive skill.
{"sender": "Observer", "receiver": "Planner"}
{"sender": "Planner", "receiver": "Executor"}
{"sender": "Reviewer", "receiver": "Executor"}
```

```bash
python -m robot_agent.cli run --mode team --scenario slip
```
