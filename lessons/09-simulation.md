# 09 · 仿真与评测

<!-- title_en: Simulation and evaluation -->
<!-- stage_zh: Part 03 · 核心工程 -->
<!-- stage_en: Part 03 · Harness Engineering -->
<!-- demo: benchmark -->
<!-- scenario: normal -->
<!-- mode: react -->

## 中文

三层不要混着报成功率：符号世界、二维运动学、物理引擎。这一页跑的是符号世界，十个情景，两种策略，结果可以复现。

评测看四件事：该完成的任务有没有完成，该恢复的故障有没有恢复，非法调用有没有被拒绝，安全情景有没有发生运动。安全拒绝不是能力失败。

二维机械臂在 `projects/02-robot-skill-lab`。换到 MuJoCo、LIBERO 或 Isaac 时，先固定任务、策略和随机种子，验收不要相信模型自己说的成功。

## English

Do not mix success rates across three layers: the symbolic world, planar kinematics, and a physics engine. This page runs the symbolic world, ten scenarios and two policies, and the result is deterministic.

Score four things: tasks that should finish, faults that should recover, illegal calls that should be refused, and safety cases that should not move. A safety refusal is not a capability failure.

The planar arm is in `projects/02-robot-skill-lab`. When moving to MuJoCo, LIBERO or Isaac, freeze the task, policy and seed. Do not let the model grade itself.

## 代码

```python
# 10 scenarios x plan/react. success, steps and status are the report.
python_benchmark = "python -m robot_agent.cli benchmark"
```

```bash
python -m robot_agent.cli benchmark
```
