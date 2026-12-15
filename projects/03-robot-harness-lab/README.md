# Robot Harness Lab

**模块：** Part 03 智能体核心工程  
**阶段交付：** 带任务合同、技能网关、独立验收、安全检查、记忆与失败恢复的家庭取水 Agent。

## 核心能力

- Task / Skill Contract 与 Skill Gateway
- Observation、Skill Result、Evidence
- Independent Evaluator（模型不能自证成功）
- Safety、Permission、Execution Budget
- Memory 与 Context 预算

## 怎么跑

在仓库根目录（运行时包为 `robot_agent/`）：

```bash
python -m robot_agent.cli run --scenario missing-evidence
python -m robot_agent.cli contracts
python -m robot_agent.cli benchmark
python -m unittest discover -s tests -v
```

配套课文：`lessons/03` · `05`–`09`。
