# Dive-into-RUA · 第01章补充实验

同一个取水任务，三种系统，比较谁真正执行、谁根据反馈改变计划、谁验证结果。仅需 Python 3.10+，默认无第三方依赖、无需 GPU、API Key 或真机。

教材见 [第01章](../../chapters/part01-agent-fundamentals/01-embodied-agent.md)。主线入口 `python -m labs.run 01` 保持不变；本目录提供 chatbot / workflow / agent 对照实验与单元测试。

## 学习目标

- 区分模型、聊天应用、工作流与反馈式 Agent。
- 理解 Goal、Observation、Policy、Action、Tool、State、Memory 与 Harness 的关系。
- 解释 LLM、VLM、VLA 的输入输出及快慢系统的职责。
- 在相同任务上验证抓取失败、目标位置变化、证据缺失及安全停止。

## 推荐学习资源

必读：

- [Hello Agents](https://github.com/datawhalechina/hello-agents)：第一章初识智能体，重点关注 Agent 与 Workflow。
- [Hugging Face Agents Course Unit 1](https://huggingface.co/learn/agents-course/en/unit1/introduction)：What is an Agent、Tools、Actions、Observations、Agent Loop。源码在 [agents-course](https://github.com/huggingface/agents-course)。

参考阅读：

- [LLM Powered Autonomous Agents](https://lilianweng.github.io/posts/2023-06-23-agent/)：Planning、Memory、Tools 的能力分工。
- [SayCan](https://say-can.github.io/)（2022）：语言目标与机器人技能可行性；[代码](https://github.com/google-research/google-research/tree/master/saycan)。
- [Inner Monologue](https://innermonologue.github.io/)（2022 预印本）：执行结果、场景描述、主动询问成为下一次规划的输入。
- [Hi Robot](https://www.pi.website/research/hirobot)（2025）：高层 VLM 输出语言子目标，低层 VLA 输出动作。[论文](https://proceedings.mlr.press/v267/shi25d.html)。
- [LeRobot](https://huggingface.co/docs/lerobot/en/index)：实际机器人数据、策略与仿真教程，后续章节选修。
- [OpenRUA](https://github.com/terminalworld/OpenRUA)（2026）：通用 Coding Agent 使用机器人原生接口与工作区。[论文](https://arxiv.org/abs/2610.02459)。
- [X-Harness](https://github.com/google-research/x-as-policies)（2026）：模块化策略 Harness 与仿真评测。[论文](https://arxiv.org/abs/2611.34778)。

以上是学习资料与论文入口，不是本实验的依赖；本实验也不复现这些论文。

## 动手实验

在仓库根目录或本目录执行。无需 pip install。

### 一句话、三种系统

```bash
python lesson.py --mode chatbot --scenario normal
python lesson.py --mode workflow --scenario normal
python lesson.py --mode agent --scenario normal
```

Chatbot 只返回固定建议（不是实际模型回答），环境不变，工具调用 0 次。固定计划与规则 Agent 在正常场景均经 8 次调用完成任务。打开 `examples/comparison.txt` 查看轨迹。

### 第一次抓取失败

```bash
python lesson.py --mode workflow --scenario slip
python lesson.py --mode agent --scenario slip
```

固定计划未根据失败修改后续动作，最终求助；规则 Agent 在 `grasp_missed` 后重新观察，再次抓取并完成任务（10 次调用）。真实工作流也可以显式编写恢复分支，不能由此断言 Agent 总比 Workflow 强。

### 冰箱里没有水

```bash
python lesson.py --mode agent --scenario empty-fridge
python lesson.py --mode agent --scenario missing-object
```

第一种在厨房观察为空后去储物间寻找，成功（10 次调用）；第二种在两处都无目标后主动求助（6 次调用）。

### 证据不足时不能完成

```bash
python lesson.py --verify
python lesson.py --mode agent --scenario stale-evidence
```

第一次 verify 返回 inconclusive，即使 place 已返回 ok；强行 finish 被拒绝（not_verified）。第二次 verify 获得当前版本的证据，随后 finish 成功。

### 模型建议不等于允许执行

```bash
python lesson.py --safety
python lesson.py --mode agent --scenario low-battery
python lesson.py --mode agent --scenario normal --max-steps 2
```

低电量时 Gateway 拒绝运动请求，前后状态完全相同。步数为 2 时正常任务也会被预算终止。这是符号安全教学，而非经过认证的真机安全系统。

### 对照表与测试

| 场景 | Chatbot | 固定计划 | 反馈式规则 Agent |
|---|---|---|---|
| 正常 | 仅文本 0 | 成功 8 | 成功 8 |
| 首次抓取失败 | 仅文本 0 | 求助 9 | 成功 10 |
| 冰箱无水 | 仅文本 0 | 求助 9 | 成功 10 |
| 目标不存在 | 仅文本 0 | 求助 9 | 求助 6 |
| 缺失证据 | 仅文本 0 | 求助 9 | 成功 9 |
| 过期证据 | 仅文本 0 | 求助 9 | 成功 9 |
| 低电量 | 仅文本 0 | 安全停止 1 | 求助 1 |

```bash
python lesson.py --compare --out comparison.json
python -m unittest -v
```

12 项单元测试应全部通过。

### 可选真实 LLM

附带仓库的 `LLMPolicy`：调用 OpenAI-compatible `/chat/completions`，要求返回单个 JSON 技能请求。不是原生 function calling（第02章）。默认不发网络请求；模型接口未保证任意模型遵循 JSON 输出。不要将真实密钥提交 Git。

```powershell
$env:LLM_BASE_URL="http://localhost:8000/v1"
$env:LLM_MODEL="your-model-id"
$env:LLM_API_KEY="your-key"
python lesson.py --mode llm --scenario normal
```

## 验收

- 能解释四层架构并画出一次 Agent Loop。
- 能运行三个对照模式和缺失证据实验。
- 能从 trace 中找到第一次失败、恢复动作与最终证据。
- 能独立增加一个测试并通过 `python -m unittest -v`。
