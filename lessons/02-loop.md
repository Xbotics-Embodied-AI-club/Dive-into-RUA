# 02 · ReAct 与固定计划

<!-- title_en: ReAct and a fixed plan -->
<!-- stage_zh: Part 01 · 智能体基础 -->
<!-- stage_en: Part 01 · Agent Fundamentals -->
<!-- demo: compare -->
<!-- scenario: slip -->
<!-- mode: react -->

## 中文

ReAct 每步先看状态再选技能。固定计划把整段序列写死。Reflection 只产生候选修复，验收仍由 Evaluator 做。

抓取滑落会让状态版本前进，旧观测作废，必须再 observe 才能 pick。反馈策略因此多走两步并成功。固定计划按原列表继续，最后求助。

真实模型可能不按格式输出。Gateway 只接受登记过的技能。密钥放在环境变量里，不要写进仓库。

## English

ReAct reads the state, then chooses. A fixed plan commits to the whole sequence. A reflection note is only a candidate fix. The evaluator still accepts or rejects the task.

A missed grasp bumps the state version, so the old observation is stale and pick is refused until the robot observes again. The reactive policy spends two extra steps and finishes. The fixed plan walks the original list and then asks for help.

A live model may ignore the JSON format. The gateway accepts only registered skills. Keep API keys in the environment, not in the repo.

## 代码

```python
# slip: the first pick returns grasp_missed and does not update the gripper.
python_react = "python -m robot_agent.cli run --scenario slip --mode react"
python_plan = "python -m robot_agent.cli run --scenario slip --mode plan"
```

```bash
python -m robot_agent.cli run --scenario slip --mode react
```
