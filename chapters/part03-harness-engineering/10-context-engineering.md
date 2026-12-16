# 第10章 · Context Engineering

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](09-memory-rag.md) · [下一章](11-mcp-skills-a2a.md)

> 本章必修实验：在仓库根目录执行 `python -m labs.run 10`。仅需 Python 3.10+；选修依赖另行说明。

> 目标：理解 ContextBuilder 为何不是简单拼接 Prompt，能在信息预算内保留必要状态，筛除低价值信息。建议 2 小时。对应 HelloAgents 第九章的 GSSC、NoteTool、TerminalTool、JIT 和子代理设计。

## 10.1 Context 与 Prompt 的区别

Prompt Engineering 主要设计模型指令和输出要求；Context Engineering 更进一步，在每次调用前组织指令、当前状态、工具、历史经验和外部证据。长上下文容量大，并不保证模型能有效利用全部信息；机器人特别需要避免旧位姿、重复视频、冲突任务进度等干扰。状态、记忆和上下文各有职责：状态是真实或经确认的当前事实，记忆是可检索过去信息，上下文是本轮传入模型的数据包。

举例：寻找水瓶时重点是区域和历史位置；抓取时重点是当前目标位姿和夹爪状态；放置时重点是目标区域和持物状态；失败恢复时重点是错误码和相关经验。相同任务不同阶段的输入应该变化，而不是每轮传全量日志。

## 10.2 GSSC 四阶段

| 阶段 | 任务 | 机器人示例 |
|---|---|---|
| Gather | 汇集候选信息 | 当前感知、任务状态、记忆、技能目录 |
| Select | 硬过滤、相关性排序 | 拒绝过期位姿、本体不兼容技能，保留相关经验 |
| Structure | 组织可读结构 | Task、State、Evidence、Skills、Constraints |
| Compress | 满足预算 | 关键帧、事件摘要、候选技能简述 |

原文 ContextPacket 统一信息格式，并用相关性与新近性评分、Token 预算构造上下文。机器人信息包建议额外包含 timestamp、frame_id、state_version、confidence、source、evidence_uri 和 mandatory。真实系统首先执行硬约束，再按软相关性排序。例如语义相关性高的旧位置仍不能用于运动；坐标系不明也必须拒绝。原文 `0.7*relevance+0.3*recency` 是一种示例策略，不是机器人领域最优权重。

```json
{"source":"perception","object_id":"bottle","frame_id":"base_link","state_version":12,"confidence":0.94,"content":{"position_m":[0.4,0.1,0.2]},"mandatory":true}
```

该信息包是扩展设计，本仓库没有真实位姿、置信度和时间戳模块，使用离散状态版本模拟时效。不可把这个 JSON 当作实测传感器输出。

## 10.3 读懂 `build_context`

核心实现位于 `robot_agent/memory.py`：先构造 required 字典，包含任务、完整 state 与规则；序列化为紧凑 JSON；如果必要内容已经超预算则 ValueError，而不是偷偷删除字段。对 memory hits 逐条构造摘要 item，尝试加入候选 JSON；只有未超预算才加入 selected，其他记录放入 rejected。最后返回 text、characters、budget、selected、rejected。

注意这里预算是 Python `len` 字符数（Unicode 字符），不是 UTF-8 字节、也不是 tokenizer token；原代码 docstring 表述不够严谨，本版已按实际实现修正。LLMPolicy 还在这个结果外加入 skills、evaluation 与 last_result，所以该预算并非完整 API 请求总长度。真实系统需要用模型对应 tokenizer 计算全部消息、图像及工具描述的成本，并为输出预留预算。

```python
from robot_agent.memory import build_context
from robot_agent.core import World
ctx = build_context(World().state(), budget=850)
print(ctx["characters"], ctx["text"])
```

## 10.4 实验：预算与必要信息

```bash
python -m labs.run 10
python -m robot_agent.cli context
```

第10章实验使用同一条 slip 记忆，改变预算 1、330、850。实际输出如下：1 无法容纳必要上下文，明确报错；330 保留 302 字符的必要状态，拒绝历史摘要；850 可以加入该摘要，总计 388 字符。此实验说明优先级而非压缩模型效果。`selected` 与 `rejected` 提供可解释的选择记录。当前选择顺序来自 Memory.search 排序，未实现完整多模态打分和 LLM 摘要。

## 10.5 JIT Context 与 Progressive Disclosure

JIT 表示需要时才加载信息。例如先加载建筑/房间索引，发现当前区域没有水瓶才查询下一个区域；先给模型技能名称和简短描述，需要执行时再取参数 schema 与限制。主动感知更进一步，通过移动视角、改变观察位置来获取新信息（必须经过安全检查）。在模型外部维护可检索资源比每轮塞入完整数据库更有效。

主线 `RulePolicy` 在厨房找不到目标后转去 storage，演示按需搜索；并不是真实 Scene Graph 或主动视觉。参考 [SayPlan](https://sayplan.github.io/) 的层级场景子图搜索，将房间、物体与局部关系逐层展开；参考 [Statler](https://statler-lm.github.io/) 的显式世界状态维护；不要将模型的状态推测与传感器证据混为一谈。

## 10.6 压缩：不是把长视频直接交给模型

对于 10 分钟 30 FPS 视频，共 18,000 帧，任务级规划器通常只需与目标相关的帧或事件。可用滑动窗口、事件关键帧、轨迹分段、场景图、统计摘要以及 LLM 总结；低层策略的时序输入则由其训练和推理架构决定。原始轨迹需单独保留，摘要包含证据引用。安全状态、成功条件、对象身份和必要当前状态不能依赖有损摘要。REFLECT 的感知、事件与子目标分层摘要适合参考。

## 10.7 Task Journal、TerminalTool 与断点恢复

NoteTool 让长任务把进度、决策、阻塞和下一步行动持久化。机器人 Task Journal 可以记录 mission_id、目标、已验证子目标、最后状态版本、未决失败、证据 URI。它与 Episodic Memory 不同：前者关注如何继续当前任务，后者关注过去的经历可否用于其他任务。TerminalTool 在原文提供按需读取文件等能力；机器人应优先提供受控的日志与状态查询函数，不能开放任意 Shell 或直接运动权限。命令白名单也不是完整沙箱。

```yaml
mission_id: water_001
status: paused
completed: [navigate_kitchen, open_fridge]
last_state_version: 2
next_action: reobserve
blocker: target_not_confirmed
```

这是 Task Journal 设计示例。本仓库记录 trace，但未实现持久化 checkpoint 恢复。如果之后实现 resume，先恢复任务意图与已验收记录，再查询最新本体与环境状态，进行对账、重新规划和审批。恢复 JSON 不能让物理世界回到历史状态。

## 10.8 子代理上下文隔离

主 Planner 只需要全局目标、摘要、证据 ID 与可调用技能。Perception Agent 处理视觉数据；Reflection Agent 可读取失败视频和日志；执行器掌握当前运动状态。子代理只返回结构化结果，原始证据可按需取回。隔离可以节约预算，也可能丢失重要信息，因此必须约定返回 schema、状态版本、失败/不确定性和证据引用。TeamPolicy 仅演示角色消息，没有实际独立上下文窗口。

## 10.9 练习与答案

1. 为什么超长上下文不能解决旧位姿问题？容量不是时效性；仍需根据状态版本拒绝过期观测。
2. 将 `labs/legacy.py` 中 lab07 的 330 改为 1，会发生什么？报错，不能删除必要状态来强行调用模型。
3. 如何评价 GSSC？固定策略和任务，对比全历史、滑动窗口、RAG 与动态上下文；统计必要信息完整性、过期信息率、字符/Token 成本、构建延迟及任务表现。
4. VLA 内部视觉 Token 压缩与外部 ContextBuilder 相同吗？不同。前者通常在模型输入或内部特征层优化，后者在 Agent 软件层组织决策信息。

**本课交付**：三种预算输出、一个 ContextPacket 设计、一份任务恢复伪代码。前沿延伸到 [LongContextVLA](https://arxiv.org/abs/2612.03534) 时请区分模型内部历史与本课字符预算实验。完整 Episode 历史对 RUA 的收益见 [JustRUA](../../hands-on-rua/02-JustRUA/README.md)。

---

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](09-memory-rag.md) · [下一章](11-mcp-skills-a2a.md)
