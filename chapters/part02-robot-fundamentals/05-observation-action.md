# 第05章 · Observation 与 Action

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](04-robot-simulation.md) · [下一章](06-spatial-grounding.md)

> 本章必修实验：在仓库根目录执行 `python -m labs.run 05`。仅需 Python 3.10+；选修依赖另行说明。

## 5.1 从机器人的身体理解输入和输出

一个 Robot Agent 不是只与文本对话。它需要知道自己在哪里、夹爪是否为空、目标能否看到以及上次动作是否成功。Observation 是在某时刻对世界的有限测量；State 是系统维护的事实与估计。相机拍到目标与目标真实存在并不完全等价，遮挡会使观测缺失，噪声会使坐标不准确。

| 数据 | 例子 | 用途 |
|---|---|---|
| RGB | H×W×3 图像 | 颜色、类别、场景语义 |
| Depth | H×W 深度 | 从像素估计三维位置 |
| Proprioception | 关节角、速度、夹爪宽度 | 判断本体状态 |
| Pose | 位置和姿态、frame、timestamp | 坐标转换和运动目标 |
| Contact/force | 接触标志、力矩 | 任务验收和安全监测 |
| Task state | 子任务、预算、证据版本 | 任务连续性 |

Observation 可以是原始传感器，也可以是检测器整理出的结构化数据。机器人内部控制器可能拥有更高频数据，而 LLM 只接收当前任务需要的部分。数据应声明坐标系、单位、时效和来源。世界真值只能给独立评测或诊断仪表盘，不能偷偷加入策略的输入。

## 5.2 Action Space 与时间尺度

动作空间规定可以做什么。离散动作如 `move(right)`；连续动作可能是关节目标、末端位姿或速度。相同的六维向量可能表示绝对位姿，也可能表示相对增量，必须定义坐标系、单位和控制周期。Action Chunk 是连续多个动作的序列，执行期间仍需要控制器处理新传感器、取消与硬件限制；不能把它当作不可中断的脚本。VLA 推理频率不等于实时控制频率。

```mermaid
flowchart LR
    O[Observation] --> P[Policy / Agent]
    P --> A[Action request]
    A --> G[Gateway / Controller]
    G --> W[World]
    W --> O
```

## 5.3 本章实验：有限观测而非全知地图

`GridWorld` 的环境是4×4格子。机器人初始位于(0,0)，箱子在(3,3)，红蓝物体随机布置。`observation()` 仅返回距离当前位置曼哈顿距离不超过1的物体。规则 Agent 不读取 `objects` 这个隐藏映射；`score()` 由环境独立判断指定目标是否在箱子里且已释放。

```python
from robot_agent.rua import GridWorld
w = GridWorld(seed=4,target='blue')
print(w.observation())
print(w.act('move',{'direction':'right'}))
print(w.observation())
```

前后 Observation 的位置从(0,0)变为(1,0)，可见列表可能不同。看不见不是不存在：主动移动是获取新信息的手段。这里 `observation()` 不消耗动作预算，显式 `observe` 调用会消耗一步；这项协议选择影响公平评测，真实系统还需要计算感知耗时。

## 5.4 为什么需要部分可观测决策

如果物体都在全局地图中标好，规划可以直接算最短路径；如果目标尚未看到，就需要搜索策略和历史位置。POMDP 用隐藏状态、动作、观测、转移与奖励描述这一问题。本章不要求推导信念更新，仅区分“状态存在”和“我能观测到”。保存上次看到的位置是记忆，不意味着现在仍然有效。若环境动态变化，必须重新观察。

## 5.5 动手实验与排错

```bash
python -m labs.run 05
python -m robot_agent.rua --seed 4 --target blue --slip
```

第一条显示合法移动、非法方向；第二条打印完整 trace，比较 observation 与 after，找出第一次 grasp_missed。不要将 `holding` 的字符串当布尔成功，也不要把 `ok: true` 当成整个任务成功。

练习：1. 将 seed 从4改为5，解释搜索路径变化。参考：布局由 seed 决定，局部感知使路径依赖发现顺序。2. 如果位置更新但视觉是上一时刻，怎样识别？参考：记录状态版本与时间戳，在执行前校验。3. Action Chunk 执行中急停怎么办？参考：低层控制器须独立响应，不能等模型再次推理。4. 为什么不让模型每毫秒生成关节动作？参考：网络和推理非确定延迟，不满足实时控制保证。

扩展阅读：[LeRobot](https://github.com/huggingface/lerobot) 的数据格式、[ManiSkill](https://github.com/haosulab/ManiSkill) 环境接口。阅读时检查输入观测、动作单位和 episode 终止条件，不能直接把仿真接口当作真机接口。

**验收：** 能解释 observation、state、action、result 四者；能通过 trace 找出错误动作；能说明局部观测和特权状态的区别。

开源延伸：夹爪反馈与视觉观测在 [JustRUA](../../hands-on-rua/02-JustRUA/README.md) 消融中同样关键；专区总览 [hands-on-rua](../../hands-on-rua/README.md)。

---

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](04-robot-simulation.md) · [下一章](06-spatial-grounding.md)
