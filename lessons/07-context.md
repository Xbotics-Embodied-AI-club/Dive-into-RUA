# 07 · 上下文

<!-- title_en: Context -->
<!-- stage_zh: Part 03 · 核心工程 -->
<!-- stage_en: Part 03 · Harness Engineering -->
<!-- demo: context -->
<!-- scenario: normal -->
<!-- mode: react -->

## 中文

GSSC：汇集，选择，整理结构，再压缩。机器人上下文至少要有目标、当前状态和技能约束。

这里的预算按字符计，不是分词器的 token。目标、状态和规则必须完整保留。放不下就报错，不能悄悄删掉。可选的历史记忆按条加入，放不下的记入 rejected。

观测是否过期看状态版本。旧位姿不能当作恢复后的当前位置。

## English

GSSC means gather, select, structure, then compress. A robot context needs the goal, the current state and the skill constraints.

The budget here counts characters, not tokenizer tokens. Goal, state and rules stay intact. If they do not fit, the builder raises instead of dropping them. Optional memories are added one by one. The rest are marked rejected.

A stale observation is detected from the state version. An old pose is not the pose after recovery.

## 代码

```python
from robot_agent.memory import build_context
from robot_agent.core import World
print(build_context(World().state(), budget=850)["characters"])
```

```bash
python -m robot_agent.cli context
```
