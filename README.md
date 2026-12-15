# Dive into RUA（Robot use agent）

一瓶水，要从冰箱拿到客厅的茶几上。

手会滑一次。写死的计划就停在那里。会看现场的 Agent 再观察一次，重新抓住，放上去，再用一份证据证明自己做完了。十三课都挂在这一瓶水上。

![机器人端着水瓶，从打开的冰箱走向客厅](docs/assets/banner.jpg)

[在浏览器里边读边看它跑](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/) · [English](README_EN.md)

不用 GPU，不用 API Key，也不用一台真的机器人。

## 这条路会出事

![六步：客厅、打开冰箱、观察、瓶子滑落、再看一眼、放到茶几](docs/assets/route.jpg)

第 4 步瓶子掉了。旧的观察立刻过期，Gateway 不允许拿这份过期观察去抓。反馈策略多走两步，然后成功。固定计划按原列表往下走，最后求助。

## 谁在做决定

![四层：Cognition 选下一步，Harness 校验与预算，Skill 一次动作，Runtime 符号世界](docs/assets/layers.jpg)

上面一层只提出下一步。中间两层规定这一步能不能做、做的是哪一个技能。最下面是一个符号世界：有房间、冰箱和状态版本，没有电机。

## 每一课讲什么

网页左侧点课名就进入那一课，课文在旁边，效果在下面接着跑。也可以改地址栏末尾的编号直接跳：实验室是 [`#home`](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#home)，第 00 课到第 12 课是 [`#00`](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#00) 到 [`#12`](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#12)。本地打开 `docs/index.html`，锚点相同。

| 课 | 这一课在讲 | 跳转 |
|---|---|---|
| 00 环境与 Python | 字典是状态，函数是决策。正常取水跑完是 8 步成功。 | [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#00) · [课文](lessons/00-start.md) |
| 01 Agent 与具身模型 | 聊天机器人只回答。Agent 调用工具。四层各管一件事。冰箱是空的，就改去储物间。 | [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#01) · [课文](lessons/01-agent.md) |
| 02 ReAct 与固定计划 | 抓取滑落让旧观察过期。反馈策略 10 步成功，固定计划最后求助。 | [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#02) · [课文](lessons/02-loop.md) |
| 03 技能合同与验收 | 放上桌子不等于做完。没有新证据，`finish` 会被拒绝。急停和低电量一步都不许动。 | [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#03) · [课文](lessons/03-harness.md) |
| 04 工作流 | 技能排成一条序列。删掉 verify 再跑，任务不会完成。 | [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#04) · [课文](lessons/04-workflow.md) |
| 05 多智能体 | Observer、Planner、Reviewer 每步传三条消息。真正放行的仍是 Gateway。 | [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#05) · [课文](lessons/05-frameworks.md) |
| 06 记忆 | 把一次滑落存下来，用 “grasp missed” 检索到。一次失败只是候选经验，不是物理定律。 | [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#06) · [课文](lessons/06-memory.md) |
| 07 上下文 | 目标、状态和规则必须留着。预算放不下就报错，不能悄悄删掉。 | [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#07) · [课文](lessons/07-context.md) |
| 08 MCP 与协议 | 模型提出工具请求，协议负责交换能力。`call_skill` 仍要走 Gateway。 | [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#08) · [课文](lessons/08-protocol.md) |
| 09 仿真与评测 | 十个情景、两种策略，当场出表。安全拒绝不算能力失败。 | [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#09) · [课文](lessons/09-simulation.md) |
| 10 策略学习 | 先模仿专家，再按组内优势更新。随机 0%，模仿 63%，学完 92%。不是完整 GRPO。 | [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#10) · [课文](lessons/10-rl.md) |
| 11 综合交付 | 该完成的要完成，缺证据不能算成功，四种安全状态必须零运动。 | [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#11) · [课文](lessons/11-capstone.md) |
| 12 前沿阅读 | 一张论文表，最后一列指回上面的某一课。 | [网页](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#12) · [课文](lessons/12-frontier.md) |

## 在自己电脑上

```bash
python -m robot_agent.cli run --scenario slip
python -m unittest discover -s tests -v
```

`docs/index.html` 是同一套页面。`lessons/` 是中英课文。`robot_agent/` 是运行时。`extras/` 里还有早先的二维机械臂和流程画布，单独打开。

符号仿真，不连接硬件。
