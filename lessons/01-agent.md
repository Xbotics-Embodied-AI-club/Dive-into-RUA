# 01 · Agent 与具身模型

<!-- title_en: Agents and embodied models -->
<!-- stage_zh: Part 01 · 智能体基础 -->
<!-- stage_en: Part 01 · Agent Fundamentals -->
<!-- demo: run -->
<!-- scenario: empty-fridge -->
<!-- mode: react -->

## 中文

聊天机器人给出答案。Agent 调用工具把任务往前推。工程上分成四层：认知层选择下一步，Harness 负责校验、预算和验收，Skill 组织局部动作，Runtime 执行。本课的 Runtime 是符号世界，不是电机控制器。

LLM 读文字和状态，VLM 读图像，VLA 输出动作。动作仍要经过控制器。

取水顺序：客厅 → 厨房 → 开冰箱 → 观察 → 抓取 → 回客厅 → 放置 → 验证 → 完成。`state()` 不包含瓶子的真实位置。冰箱是空的时，策略会改去储物间。

## English

A chatbot answers. An agent calls tools to move a task forward. Four layers: cognition chooses the next skill, the harness checks arguments, budget and acceptance, a skill packages one action, and the runtime executes it. This runtime is a symbolic world, not a motor controller.

An LLM reads text and state, a VLM reads images, a VLA emits actions. Actions still pass through a controller.

Fetch order: living room, kitchen, open fridge, observe, pick, return, place, verify, finish. `state()` hides the bottle's true location. An empty fridge sends the policy to storage.

## 代码

```python
# state() is what the agent may read. snapshot() is for the picture only.
{"room": "kitchen", "fridge_open": True, "held": False, "last_seen": None}
```

```bash
python -m robot_agent.cli run --scenario empty-fridge
```
