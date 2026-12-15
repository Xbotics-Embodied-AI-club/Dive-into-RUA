# Dive into Embodied Agents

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

## 十三课

| | |
|---|---|
| 00–03 | 把程序跑起来，分清四层，对比两种决策，看没有证据时为什么不能结束 |
| 04–09 | 改一条工作流，看三个角色传话，检索一次失败，把上下文卡在预算里 |
| 10–12 | 在 CPU 上看策略从 0% 走到 92%，交一个取水 Agent，再去读论文 |

随机策略 0%，模仿专家 63%，学完 92%。这是组内标准化 REINFORCE，不是完整 GRPO，也不是真机成绩。

## 在自己电脑上

```bash
python -m robot_agent.cli run --scenario slip
python -m unittest discover -s tests -v
```

`docs/index.html` 是同一套页面。`lessons/` 是中英课文。`robot_agent/` 是运行时。`extras/` 里还有早先的二维机械臂和流程画布，单独打开。

符号仿真，不连接硬件。
