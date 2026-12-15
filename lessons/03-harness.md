# 03 · 技能合同与验收

<!-- title_en: Skill contracts and acceptance -->
<!-- stage_zh: Part 03 · 核心工程 -->
<!-- stage_en: Part 03 · Harness Engineering -->
<!-- demo: contracts -->
<!-- scenario: missing-evidence -->
<!-- mode: react -->

## 中文

SkillContract 规定参数、前提和这个技能会不会移动机器人。SkillIntent 只是请求。Gateway 决定放不放行。Evidence 来自模拟传感器，Evaluator 对照证据和当前状态版本。

放上桌子不等于任务完成。第一次 verify 可能没有证据，或证据版本过期；第二次才是新证据。没有证据时 finish 会被拒绝。

急停、碰撞、低电量和离线会挡住运动技能。反馈策略会主动求助，一步都不动。安全条件不交给模型自己改。

## English

A skill contract fixes the arguments, the precondition and whether the skill moves the robot. An intent is only a request. The gateway allows or refuses it. Evidence comes from the simulated sensor. The evaluator compares that evidence with the current state version.

Placing the bottle is not the same as finishing. The first verify can miss evidence or return a stale version. Finish is refused until fresh evidence says the bottle is on the table.

E-stop, collision, low battery and offline block motion skills. The reactive policy asks for help and does not move. Those checks stay outside the model.

## 代码

```python
from robot_agent.core import World, Gateway, intent
g = Gateway(World())
print(g.invoke(intent("finish"))["code"])          # not_verified
print(g.invoke(intent("pick", object_id="bottle"))["code"])  # pick_precondition
```

```bash
python -m robot_agent.cli contracts
```
