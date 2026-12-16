# 第12章 · Direct Robot Use

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](../part03-harness-engineering/11-mcp-skills-a2a.md) · [下一章](13-code-as-policy.md)

> 本章必修实验：在仓库根目录执行 `python -m labs.run 12`。仅需 Python 3.10+；选修依赖另行说明。

> 目标：理解低粒度动作、空间接地、可变目标、局部观察与独立评测。CPU 实验必做；原生模型工具调用、真实相机和物理仿真为后续扩展。

## 12.1 从预制流程走向开放目标

前12课的主线任务固定为水瓶到茶几。它适合掌握 Harness，但不足以评估通用 robot-use 能力：模型无法在同一环境中处理任意目标，pick 本身也封装了定位和抓取。RUA 的重点是通用模型通过观察、动作、程序或技能接口解决物理任务。不同论文的工具粒度不同，没有唯一正确接口。

| 接口层次 | 示例 | 特点 |
|---|---|---|
| Primitive | move(direction)、close_gripper | 决策多，通用性强，需接地与控制边界 |
| Geometric tool | locate、move_to(pose) | 利用感知与几何，需要坐标和可达性检查 |
| Semantic skill | pick(object_id)、place(target) | 决策少，复用局部执行器 |
| Learned policy | run_vla(instruction) | 处理复杂视觉操作，需有界动作与终止条件 |
| Program | 受限代码组合上述工具 | 可表达循环、条件与复用，但执行必须隔离和限权 |

高级工具和低级动作可以组合；不要把所有任务直接封成一个 `solve_task()`，这样无法分析 Agent 本身的决策能力。

## 12.2 新实验：可变目标与局部观察

```bash
python -m robot_agent.rua --seed 4 --target blue --slip
python -m robot_agent.rua --benchmark
```

新模块 `robot_agent/rua.py` 是一个 4×4 网格环境，随机布置红蓝两个物体，指定本次目标为 red 或 blue，将其搬到固定料箱。Agent 只能看到自身位置、目标描述、料箱位置、持物状态及曼哈顿距离1以内的物体，没有全局物体地图。工具是 move、observe、close_gripper、open_gripper、finish。每次 move 仅允许一个格子的移动；参数非法或越界被拒绝；60步达到上限停止。可注入一次抓取失败。环境仍然只是符号空间模型，无接触、遮挡几何、相机或真实控制。

阅读 `GridWorld.observation()` 与 `GridWorld.score()`：前者给 Agent 提供有限观测，后者独立检查目标是否位于料箱且夹爪空。`FeedbackPolicy.choose()` 记录已经搜索的位置；看到目标后移动到它所在格子，夹爪闭合，带着物体到料箱释放。首次抓取失败时由最新持物状态判断下一步。它是规则基线而非 LLM 推理。`run()` 保存前后观测、工具请求与结果。

```python
from robot_agent.rua import GridWorld
w = GridWorld(seed=4,target='blue',slip=True)
print(w.observation())
print(w.act('move',{'direction':'left'}))  # 起始点左移越界，拒绝
print(w.act('finish',{}))                 # 未满足物理状态，拒绝
```

固定20个布局种子 × 2个目标 × 2种故障条件共80次测试。规则基线在此确定性教学环境中80/80成功，平均11.25次工具调用。数字只说明实现符合该环境设定；搜索任务简单，不代表未见复杂任务能力，也不代表真实模型表现。

## 12.3 空间接地与真实视觉的距离

真实相机观察是像素或深度数据，不是本例已经抽象出的格子坐标。一个可用的视觉工具通常需要相机内参、相机到机器人基座外参、深度/尺度、目标分割或关键点，以及时间戳和置信度。二维像素不能直接当作三维末端坐标；不同 frame 也不能混用。学习阶段先读相机输出，再用已验证的几何工具投影与转换，执行器独立检查目标位姿与可达性。不要通过直接让 LLM 生成随意关节角来解决接地问题。

本课程的 `PlanarSim` 提供二维末端运动学实践，第04章说明其限制；它不具备真实 RGB-D 感知。真实视觉和物理接地是下一版必要工程目标。

## 12.4 模型怎样真正使用工具

原主线的 `LLMPolicy` 使用 OpenAI-compatible chat completions 让模型返回一个 JSON 请求，仍经过 Gateway；实际 API 未实测。进阶可改用模型原生 Function Calling：将工具注册为 JSON Schema，保存 assistant 的 tool_calls，执行受控工具，将每个 tool result 用对应 ID 写回消息。保持最大步数、请求超时、输出验证和环境隔离，不能把模型原始文本当作可执行 Python。需要图像时按所选模型支持的格式传入最新观测，而不是隐式给它模拟器真值。模型应能拒绝无信息或不可行任务。

建议用同一网格场景和相同预算，将规则策略替换为真实模型；再选择一个成熟物理环境，运行官方示例，封装 observe/move/gripper，完成真实仿真闭环。这里没有提供已验证的原生 VLM 工具调用或物理后端，属于后续实验。

## 12.5 三种 Harness 编排模式

Offline：模型先产生计划或受限程序，运行阶段不持续调用模型。Online：每次有新观察都调用模型决定下一动作。Event-triggered：平时执行固定技能或流程，仅在失败、进度停滞或新任务时调用模型恢复。第03章的固定计划与反馈式规则实验可帮助理解前两者，但没有比较真实模型调用成本。X-Harness 论文对不同粒度、感知工具和模型介入时机开展系统实验，可作为进一步复现的依据。不要将规则基线的差异直接外推到论文性能。

## 12.6 评测协议与下一步

在同一环境上固定目标分布、布局、允许工具、观测权限、步数预算和 verifier，报告成功率、无效动作、模型调用数、耗时与安全拒绝。保留独立测试种子，禁止根据测试结果反复修改专用技能。比较 primitive-only、skill-only、hybrid 时须披露每个工具包含的算法和特权信息。

建议真实仿真阅读顺序：[RoboUse](https://github.com/benchflow-ai/robouse)（评测与工具接口）→ [OpenRUA](https://github.com/terminalworld/OpenRUA)（机器人使用接口）→ [X-Harness](https://github.com/google-research/x-as-policies)（设计消融）→ [RoboDojo](https://github.com/robodojo-benchmark/RoboDojo)（统一评测）。外部依赖和具体运行环境按官方 README 安装，本仓库未复现这些系统。

## 12.6.1 开源项目路线 · OpenRUA

本章网格实验负责“局部观测 + 低粒度动作 + 独立 finish”。若要第一次体验真实 Coding Agent ↔ ROS 2 / 仿真闭环，进入选修专区 [OpenRUA](../../hands-on-rua/01-OpenRUA/README.md)（辅读第02、04章）。统一多后端 Runtime 可对照 [uni-robot-agent](../../hands-on-rua/05-Extended-Projects/uni-robot-agent.md)。专区总览：[hands-on-rua](../../hands-on-rua/README.md)。

## 12.7 习题与答案

1. 为什么局部观测而非全局物体表？任务需要主动探索；全局真值会泄露答案。
2. 为什么 close_gripper 与 pick 不一样？前者只在当前位置操作，后者通常封装定位、运动、抓取与局部验证。
3. 如何判断粒度选择优劣？固定任务和模型，比较成功率、动作数、调用成本及信息权限，不能只比较执行速度。
4. 网格测试80/80能证明 VLM 能操作真实机器人吗？不能，当前使用规则策略、离散理想模型。
5. 要成为 RUA 专项完整实战，还需什么？真实模型工具调用、至少一个物理仿真适配器、可变任务与独立评测；本课提供过渡实验，不冒充已完成的真实机器人训练。

**交付物**：两种目标/多个 seed 的运行日志、一张工具粒度表、模型与物理环境的接入设计，以及明确注明仿真级别的评测报告。


**更新：** 本版新增 `robot_agent.native_tools` 的原生工具调用适配器（mock 已测，外部 API 未测）、`grounding.py` 的合成坐标转换和第13—14章的有限程序、混合宏。不是实际 VLM 或物理仿真。

---

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](../part03-harness-engineering/11-mcp-skills-a2a.md) · [下一章](13-code-as-policy.md)
