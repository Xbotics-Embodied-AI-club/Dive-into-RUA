# 第15章 · 低代码与 Agent 框架

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](14-hybrid-vla.md) · [下一章](../part05-learning/16-evaluation.md)

> 本章必修实验：在仓库根目录执行 `python -m labs.run 15`。仅需 Python 3.10+；选修依赖另行说明。

> 目标：理解低代码平台为何有效，亲手修改机器人工作流，区分流程图、行为树和自由 Agent。建议 90–120 分钟。对应 HelloAgents 第五章 Coze、Dify、FastGPT、n8n。

## 15.1 什么是低代码 Agent

在纯代码中，模型调用、工具、条件、循环和日志由开发者手写；低代码平台把这些组件变成可配置的节点与边。它降低原型验证和观察流程的门槛，并不意味着无需懂状态、异常、接口和部署。一个流程图只有在 Runtime 定义节点如何执行、边何时触发、变量如何传递之后才具备执行语义。

| 平台 | 典型学习重点 | 具身对应 |
|---|---|---|
| Coze | 智能体、插件、工作流 | 快速组合任务与技能 |
| Dify | LLM 应用、知识检索、条件路由 | 高层任务理解、技能服务 |
| FastGPT | 知识库与问答编排 | 操作规范、故障知识 |
| n8n | 触发器、集成、异步流程 | 任务触发、日志回流、告警 |

这些是第五章的设计映射，不表示每个产品原生具备机器人控制能力。机器人工作流应通过安全的技能网关连接环境，不能让普通 HTTP 节点直接获得底层控制权限。

## 15.2 工作流的四个要素

节点定义处理逻辑（observe、pick）；边定义依赖与下一步；变量保存数据（object_id、状态版本）；条件决定执行路径（成功→place，失败→恢复）。顺序、并行、条件、循环各有用途：抓取前必须观测是顺序依赖；独立日志记录可并发；失败处理需要分支；重试循环必须有预算。当前主线仅有顺序 JSON 工作流，完整有分支画布位于 extras Studio。

```json
{"steps":[
  {"skill":"navigate","arguments":{"room":"kitchen"}},
  {"skill":"open_fridge","arguments":{}},
  {"skill":"observe","arguments":{}},
  {"skill":"pick","arguments":{"object_id":"bottle"}},
  {"skill":"navigate","arguments":{"room":"living"}},
  {"skill":"place","arguments":{"target_id":"table"}},
  {"skill":"verify","arguments":{}},
  {"skill":"finish","arguments":{}}
]}
```

保存到 `examples/my_workflow.json`。CLI 读取 steps，使用 PlanPolicy 逐条生成意图，Gateway 仍验证每个请求。删除或添加 JSON 节点不会绕过合同，也不会让未注册技能出现。

```bash
python -m robot_agent.cli run --mode workflow --workflow examples/my_workflow.json
python -m labs.run 15
```

第15章工作流实验比较正常工作流与删除 verify 的版本：前者成功，后者未验收而 needs_help。它展示了一个常见陷阱：画布执行结束不等于物理任务完成。

## 15.3 机器人工作流与行为树

行为树（Behavior Tree）在机器人中常用于组合确定性行为。Sequence 依次执行子节点，遇失败停止；Fallback/Selector 依次尝试替代行为直到成功。实际实现还会处理 RUNNING 状态、tick 频率与取消。它与 DAG 的区别是行为树有树结构和固定控制语义；DAG 用节点依赖表达无环调度；Agent 状态图还可有循环。不能把三者完全等同。

```mermaid
flowchart TD
 A[Observe] --> B[Pick]
 B -->|success| C[Place]
 B -->|failure| D{Retry budget?}
 D -->|yes| A
 D -->|no| H[Help]
 C --> V[Verify]
 V -->|satisfied| F[Finish]
 V -->|inconclusive| D
```

该图是概念流程，实际抓取恢复和证据补采应有不同恢复动作；不能在 place 后盲目再次 pick。第08章的 Gateway 仍是最终执行边界。

## 15.4 实践二：打开真正的 Studio

```bash
cd extras/robot-agent-studio
python -m studio.server
```

浏览器访问 `http://127.0.0.1:8765`。左侧技能库、中间节点画布、右侧仿真与 trace。选择 Skill workflow 模板，运行正常任务；打开 slip，观察反思节点如何回到 observe。尝试拖动节点位置、通过节点端口连接目标、点击 Validate、导出 JSON、重新导入。画布节点位置不决定执行先后，边才决定。这个独立 Studio 使用红蓝物体分拣环境，不是主线取水程序的直接前端。

![Studio 实际界面](../../extras/robot-agent-studio/docs/assets/studio.png)

如果端口占用，查阅其 README/CLI 参数；如果浏览器无法连接，确认服务器仍在运行。该本地服务没有生产级鉴权，保持 localhost。其 `docs/integration.md` 有 Dify HTTP、n8n 与可选 MCP 的接入示例；第三方平台未实测。完成后 Ctrl+C 关闭服务器，返回仓库根目录。

## 15.5 低代码平台应该如何与 VLA 组合

工作流节点可以是传统感知、几何规划、VLA 或其他策略。建议定义统一 Skill 请求与结果，节点内部自行管理动作执行和取消。高层工作流只等待结构化结果、选择恢复，不直接承担实时控制。学习扩展可参考 [BehaviorTree.CPP](https://github.com/BehaviorTree/BehaviorTree.CPP)、[Intrinsic Flowstate](https://www.intrinsic.ai/flowstate)、Isaac Sim OmniGraph；它们的产品定位和许可证不同。

## 15.6 练习与参考答案

- 将 my_workflow 的 pick 提前到 observe 之前，找出拒绝原因。答案：pick_precondition。
- 修改 Studio 连线使失败分支不再回 observe，使用 slip 对比。答案：可能停止、验收失败或耗尽预算；恢复依赖正确控制流。
- 为什么不直接把所有任务写成固定流程？固定流程清晰可审核，但无法涵盖全部环境变化；可将高层动态选择与低层确定性流程结合。
- 写一个 n8n/Dify 接入设计：输入任务→HTTP 请求本地模拟 Skill API→读取结果→条件分支→日志与验收。实际网络配置和鉴权另行测试。

**本课交付**：一个自己修改的 JSON 工作流、一张 Studio 运行截图、一个失败分支说明。




## 多智能体框架扩展：四种架构详解


> 目标：理解为什么需要多 Agent、四种框架的设计哲学、同一机器人任务如何组织协作。先用纯 Python 理解机制，不要求安装四个 SDK。建议 2–3 小时。对应 HelloAgents 第六章 AutoGen、AgentScope、CAMEL、LangGraph。

## 15.B.1 一个 Agent 与多个 Agent 的区别

一个 Planner 可以接收场景、选择技能、诊断失败。如果所有信息和职责都交给同一个模型，随着任务增长，上下文、工具和权限会越来越复杂。多 Agent 把职责拆开：感知者提供结构化观测，规划者决定任务，执行者通过 Gateway 调用技能，评测者检查证据，协调者处理任务依赖和资源冲突。多个角色不等于多个模型，也不等于多台机器人。同一台机器人可以有多个软件 Agent；多台机器人也可由一个中央策略管理。

拆分的代价是消息开销、状态一致性、任务终止、错误传播以及重复推理。只有任务可分工、上下文隔离或独立验证有实际价值时才增加 Agent。不要让五个模型在每次毫秒级控制周期互相讨论。

## 15.B.2 AutoGen：Conversation-driven

AutoGen 将复杂协作组织为 Agent/Team、消息历史、发言者选择与终止条件。可以给 Planner、Executor、Reviewer 不同角色、模型与工具。RoundRobinGroupChat 按序发言，SelectorGroupChat 动态选择下一个参与者。课程原文以软件开发团队为例；具身版本可把产品经理换成任务规划者，工程师换成执行者，审查者换成结果分析者。

取水对话示例：Planner 提出抓取；Executor 调用受控 Skill，反馈 grasp_missed；Reviewer 指出旧位姿不能再用；Planner 提议重新 observe。关键不在于自然语言对话有多长，而在于最后生成的请求必须通过 Gateway。团队中某个模型说“任务完成”不能代替 Evaluator。

教学用伪代码（不是 SDK 的完整可执行示例）：

```text
Team = [Planner, Executor, Reviewer]
while not terminal and turns < budget:
    speaker = select_next_speaker(history)
    message = speaker.respond(history)
    if message contains a skill request: Gateway.validate_and_execute(...)
    history.append(message and verified result)
```

真实 AutoGen 的原生 Team、终止条件、模型客户端接口请按版本阅读 [官方源码](https://github.com/microsoft/autogen)。适合多专家讨论、任务协商和复杂策略生成；如果需要强确定性的流程，仍应将结果交给显式 Runtime。

## 15.B.3 AgentScope：Message-driven

AgentScope 强调 Agent 抽象、Msg、消息交互和异步 Pipeline。消息有发送者、内容、角色/元数据等，MsgHub 可组织参与者间消息广播。把相机事件、规划结果和执行结果抽象成消息，能减少组件直接调用关系。原文以游戏角色交互和结构化输出演示消息机制。

```json
{"sender":"Perception","receiver":"Planner","event":"OBJECT_DETECTED","state_version":3,"payload":{"object_id":"bottle","visible":true}}
```

机器人中，感知事件可以被规划、记忆与监控模块消费。与 ROS 2 节点、Topic、Action 在解耦思想上类似，但 AgentScope 并不是 ROS 2，也不自动提供机器人实时通信或跨服务持久一致性。跨机器人部署还需处理 ACK、超时、幂等、事件顺序、消息版本和可靠传输。结构化输出保证消息可解析，不保证内容是真实观测。

阅读 [AgentScope](https://github.com/agentscope-ai/agentscope) 时先看 AgentBase、Msg、MsgHub、顺序/并发 Pipeline，再看 Runtime/Studio。适合事件驱动集成与异步任务。

## 15.B.4 CAMEL：Role-playing 与 Workforce

CAMEL 最初通过 Inception Prompting 明确 AI User 与 AI Assistant 的互补角色、任务目标和交互规则，让双方自主协作。AI User 可扮演任务规划者，AI Assistant 扮演机器人技能执行者。原文的角色扮演案例主要是文本协作，机器人版本需要增加物理反馈和独立验收。

例如规划者要求“找到水瓶”，执行者报告冰箱无水，规划者修改目标区域；双方继续迭代直至任务条件满足或达到预算。Workforce 进一步将任务分解、协调、Worker 分工组织成层级，适合扩展为多机器人任务分配：先拆子目标，再按技能、位置、电量和资源状态选择 Worker。

不能用角色对话中的完成标记替代物理 Evidence。多个 Worker 也不能同时占用同一狭窄区域，需另设资源管理。阅读 [CAMEL](https://github.com/camel-ai/camel) 时从 RolePlaying 到 Workforce，不必直接复现大型团队。

## 15.B.5 LangGraph：State-driven

LangGraph 的核心抽象为 State、Node、Edge：State 保存共享任务数据；Node 是更新状态的函数，可以是模型、工具、规则或子图；Edge 决定下一节点，条件边允许分支与循环。Checkpoint 保存运行状态，Interrupt 可引入人工审批。它不是只有多 Agent 才能使用。

```mermaid
flowchart TD
 O[Observe] --> P[Planner]
 P --> A[Execute via Gateway]
 A --> V[Verify]
 V -->|satisfied| F[Finish]
 V -->|inconclusive| O
 V -->|budget exhausted| H[Help]
```

下面是不依赖 SDK 的条件路由示例，可以直接运行：

```python
def route(evaluation, attempts):
    if evaluation == "satisfied":
        return "finish"
    if attempts >= 3:
        return "help"
    return "verify"

print(route("inconclusive", 2))  # verify
print(route("inconclusive", 3))  # help
```

实际 LangGraph 可将 route 接到 `StateGraph.add_conditional_edges`。状态恢复不能等同于恢复真实世界，必须重新感知并检查任务执行许可。学习 [LangGraph](https://github.com/langchain-ai/langgraph) 时先实现单图，再考虑多 Agent 子图与持久化，避免初学就混合四个框架。

## 15.B.6 对比与框架选择

| 设计维度 | AutoGen | AgentScope | CAMEL | LangGraph |
|---|---|---|---|---|
| 关键抽象 | Team / Conversation | Agent / Message | Role / Task | State / Graph |
| 核心问题 | 谁发言 | 信息如何传递 | 谁承担任务 | 下一节点是什么 |
| 典型机器人用途 | 方案讨论 | 感知与任务事件 | 任务分配 | 技能闭环与恢复 |
| 风险 | 冗余讨论 | 状态不一致 | 角色冲突 | 状态图过度复杂 |

它们功能存在交集。工程中可用 LangGraph 思想组织执行，以 AgentScope 思想管理消息，以 CAMEL 思想分配任务，以 AutoGen 思想组织复杂协商；不必同时引入四个库。

## 15.B.7 实验：观察多角色消息

```bash
python -m labs.run 15
python -m robot_agent.cli run --mode team --scenario slip --out examples/team_trace.json
```

阅读 `TeamPolicy.__call__`。Observer 将 state 放入消息列表，Planner 用同一个 RulePolicy 生成请求，Reviewer 记录当前 evaluation，Runtime 再交给 Gateway 执行。每轮三条消息，slip 场景 10 步共 30 条消息，最终成功。这个实验只演示消息分工与可追踪性，不是实际并发、多模型讨论或四框架 SDK 集成；Reviewer 没有独立阻断权，真正的验证仍在 Gateway。

进阶练习：给第二台机器人设计 TaskManager（任务分配）、ResourceManager（锁与租约）、MessageBus（事件）、Shared World State（版本与观测）、Robot Worker（执行）。共享区同一时间只允许一个持有者，释放和异常超时都要处理。当前仓库不模拟真实并发运动；先画接口和状态机，不要直接接真机。

## 15.B.8 练习与答案

1. 四框架中哪种最适合显式闭环？LangGraph 的状态图便于表达条件与预算，但仍需独立执行器。
2. 感知更新后两个 Worker 同时抓同一个物体怎么办？协调者先为对象分配所有权并检查状态版本；运动安全还需底层系统负责。
3. 删除 TeamPolicy 的 Reviewer 消息是否影响主线成功？通常不会，因为实际判断在 Evaluator，说明消息记录与执行权不是同一件事。
4. 为什么多 Agent 不一定比单 Agent 好？多次模型调用、状态同步、错误传播和讨论开销可能超过协作收益。需固定任务、预算和模型做消融。

**本课交付**：四框架设计对比、Team 消息日志、双机器人资源冲突设计。选修只挑一个框架，将它的决策输出适配成 `intent`，不要改 Gateway。

---

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](14-hybrid-vla.md) · [下一章](../part05-learning/16-evaluation.md)
