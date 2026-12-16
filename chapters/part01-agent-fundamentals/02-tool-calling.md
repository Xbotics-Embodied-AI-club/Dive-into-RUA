# 第02章 · Structured Output 与 Tool Calling

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](01-embodied-agent.md) · [下一章](03-agent-patterns.md)

> 本章必修实验：在仓库根目录执行 `python -m labs.run 02`。仅需 Python 3.10+；选修依赖另行说明。

## 2.1 为什么自然语言不能直接执行

用户说“把蓝色物体放进箱子”，模型可能回答“我会先找到蓝色物体”。这是建议，并没有改变环境。执行器需要一个明确请求，例如 `{"tool":"move","arguments":{"direction":"right"}}`。语言描述允许同义词与省略；程序接口必须满足确定的名称、字段、类型和取值。机器人尤其不能把似是而非的语言直接发给电机。

Structured Output 是约束输出结构的办法，JSON mode 仅保证语法正确，Schema 约束还描述必填字段、枚举及额外字段。Tool Calling 则把结构化请求与实际工具和反馈绑定。模型只提出意图；Host 决定是否执行。即使模型返回合法 JSON，也不保证物体存在、方向可行或任务已完成。

## 2.2 工具的合同与消息

本项目 `robot_agent/rua.py` 的 `TOOLS` 是最小目录：`observe`、`move`、`close_gripper`、`open_gripper`、`finish`。move 只有上下左右，不能接收任意坐标或系统命令。`robot_agent/native_tools.py` 的 `schemas()` 从同一目录生成 OpenAI-compatible function schemas，减少文档和实际执行器不一致的风险。

```python
from robot_agent.native_tools import schemas
print(schemas()[1])
```

| 字段 | 职责 |
|---|---|
| name | 唯一工具标识，不允许模型发明 |
| description | 描述用途，不作为权限依据 |
| parameters | 参数 schema，字段和枚举 |
| required | 必须提供的参数 |
| additionalProperties | 是否允许额外参数 |

原生工具调用中，assistant 消息携带 `tool_calls`，每个请求有唯一 id，函数参数通常是 JSON 字符串。Host 解析后调用本地工具，再以 `role: tool`、匹配的 `tool_call_id` 返回结果。不要把 tool 结果拼成伪造的用户消息，也不要把模型输出当成 Python 运行。

```mermaid
sequenceDiagram
    participant M as Model
    participant H as Host
    participant W as GridWorld
    H->>M: goal + observation + tool schemas
    M->>H: tool_calls (id, name, arguments)
    H->>W: validated request
    W-->>H: status + next observation
    H-->>M: tool result with same id
```

## 2.3 从一次调用到闭环

阅读 `run_native(session, transport, max_turns)`。`Session` 维护环境与 trace；transport 是可替换的模型请求函数。每轮要求恰好一个调用，避免在不知道前一动作结果时并行操作。解析失败或响应格式不符，停止并记录 reason。合法的工具名还要交给 GridWorld 检查参数和状态。越界会返回 out_of_bounds，提前 finish 会返回 not_verified。后续决策依据新的 Observation，而不是基于旧位置继续执行。

```python
from robot_agent.rua_tools import Session
s=Session(seed=4,target='blue')
print(s.call('move',{'direction':'left'}))
print(s.call('finish',{}))
```

起点是 (0,0)，向左越界，位置不变；未完成时 finish 不通过。注意请求被拒绝仍消耗执行预算。这可以防止模型通过不断错误调用绕过步数限制。

本课选择单工具调用是教学决策，不是所有 Agent 的标准。搜索资料等无副作用工具可以并行；两个修改同一机器人状态的请求则需要资源锁、顺序、取消机制与明确的冲突处理。模型的推理轮数也不同于机器人底层控制频率。

## 2.4 实验：离线模拟原生调用，再可选真实模型

```bash
python -m labs.run 02
```

入口用一个确定性规则 transport 生成与模型 API 相同形状的响应，返回真实环境结果。输出应有 `success: true`、`reason: verified` 和示例 tool 消息。它验证消息协议，不验证大模型智能。对应测试 `tests/test_new_modules.py` 同时检查错误参数与轮数停止。

选修：如果有支持 OpenAI-compatible tool_calls 的模型服务，设置 `LLM_BASE_URL`（包含服务要求的 `/v1`）、`LLM_MODEL` 与 `LLM_API_KEY`，执行：

```bash
python -m robot_agent.native_tools --seed 4 --target blue --slip
```

PowerShell 使用 `$env:LLM_MODEL='你的模型ID'`，Bash 使用 `export LLM_MODEL='你的模型ID'`。密钥不写入仓库。真实 API 未在本次交付中测试；不支持工具调用的服务可能无法运行。没有服务不影响必修实验。请求超时为30秒，每次任务最多30次模型调用、60次环境动作。此适配器仅允许模拟网格，不连接硬件。

## 2.5 排错与练习

1. JSON 合法但方向为 northwest？答案：枚举不合法，由环境拒绝，不能通过修改提示词当作安全措施。
2. 模型说“已经完成”但没有 tool_calls？答案：停止为 expected_one_tool，不算成功。
3. 为什么回传 tool_call_id？答案：将响应与特定请求对应，尤其防止并行任务串线。
4. 修改离线 mock，让其第一次故意返回 `move(left)`，观察下一轮收到错误；不要移除边界。参考：在 mock 中根据 `len(messages)==2` 返回该请求，后续使用 FeedbackPolicy。
5. 阅读 [ReAct](https://arxiv.org/abs/2210.03629) 与 [MCP](https://modelcontextprotocol.io/)，前者描述交替推理行动，后者规范能力连接，不是同一种机制。

**验收：** 能解释模型、Host、Tool、环境、Evaluator 各自职责；能运行 mock；能展示一次错误请求和恢复。下一章讨论怎样选择下一步。后续真实 Coding Agent 工具闭环见 [OpenRUA](../../hands-on-rua/01-OpenRUA/README.md)。

---

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](01-embodied-agent.md) · [下一章](03-agent-patterns.md)
