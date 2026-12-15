# Hello Agents 第五章 · Robot Agent Studio 实战

## 1. 从第四章到第五章

第四章关注 ReAct、Plan-and-Solve、Reflection 等 Agent Loop；第五章关注平台化、工作流编排、工具集成与可观测性。本项目复用第四章的 simulator、SkillExecutor、ChatModel，将任务图、状态分支和节点执行独立成可视化运行时。

| 通用 Agent 平台 | 本项目 |
|---|---|
| 工作流 | JSON graph + Workflow.step |
| 插件 | SkillExecutor 预定义技能 |
| 模型节点 | Agent / ChatModel |
| 条件与循环 | 命名端口与有界图循环 |
| 可观测性 | Trace + Canvas + 活动节点 |
| 外部连接 | HTTP / MCP adapter |

## 2. 从 JSON 到执行图

查看 examples/skill-workflow.json，节点包含 id、type、布局 x/y 与 next。next 是命名分支的目标节点 ID。`validate_graph` 保证 ID 唯一、端口完整、目标存在、有唯一入口且所有节点可达。可达不代表一定终止，因此运行时还需步数预算。

例如抓取节点：

```json
{"id":"grasp","type":"grasp","x":450,"y":175,"next":{"ok":"place","fail":"reflection"}}
```

`Workflow.step()` 读取当前世界状态，调用技能，记录结果，选择下一条边。`finish` 必须重新验证目标；`stop` 不代表任务完成。每次物体滑落后 Reflection 增加重试计数，并将目标加入慢速抓取集合，刷新世界状态后再分拣。

## 3. 两套模板

Skill workflow 显式编排：Start → Observe → Select → Grasp → Place → Observe。全部放置后 Select 的 done 端口走 Verify → Finish。抓取或放置失败走 Reflection，达到重试限制后 Stop。

Agent loop：Start → Observe → Agent → Verify。目标未达成返回 Agent，技能失败走 Reflection，成功进入 Finish。默认 Agent 根据规则选择剩余计划的第一条技能；可配置 LLM API 替换选择函数。它不是任意语言任务规划器，目标固定为红/蓝两色四物体分拣。

## 4. 仿真执行

`PlanarSim` 使用双关节解析 IK、关节插值、理想抓持。仿真物体位置通过直接状态查询获取（oracle state），不是视觉模型检测。每个技能生成一组仿真帧，前端 Canvas 动画按帧绘制真实计算出的机械臂关节位置。

```python
from studio.workflow import Workflow, agent_graph
r = Workflow(agent_graph(), seed=4, slip=True).run()
print(r['success'], r['retries'], len(r['trace']))
```

本项目保留上一章 `BulletSim` 源码，但当前工作流和网页仅接入二维环境。MuJoCo / PyBullet 的碰撞、接触、夹爪和视觉需要另行适配及验证。

## 5. 动手练习

1. 删除 Grasp 的 fail 分支，点击 Validate，观察校验错误；恢复连线。
2. 将 Grasp fail 直接连接 Stop，同时删除变得不可达的节点或调整其他连线，比较有无恢复时的结果。
3. 将一个节点指向自己形成循环，观察80步执行预算；避免把 Finish 变成不可达节点。
4. 切换 Agent loop，先运行规则基线，再自行配置 LLM，比较成功率与节点数量。
5. 导出工作流 JSON；在 Python 中使用 `Workflow(graph=...)` 执行该图，检验编辑器与后端的解耦。
6. 将 /api/run 接入 Dify 或 n8n，输出执行报告；进一步使用独立技能会话构建 Agent 工具调用。

## 6. 下一步

先实现统一环境适配器，再接入真实三维仿真和感知，最后接入 VLA、RL 和 Rollout 采集。与物理机器人交互前必须设计独立安全控制与人工接管。平台前端不负责高频伺服。
