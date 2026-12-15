# 08 · MCP 与协议

<!-- title_en: MCP and protocols -->
<!-- stage_zh: Part 03 · 核心工程 -->
<!-- stage_en: Part 03 · Harness Engineering -->
<!-- demo: tools -->
<!-- scenario: normal -->
<!-- mode: react -->

## 中文

Function Calling 是模型提出一次工具请求。MCP 是 Host、Client、Server 之间发现和交换能力的协议。A2A 是 Agent 之间传递任务和消息的协议。机器人技能不是一份 SKILL.md。协议本身不授予安全许可。

可选服务只暴露 `read_state` 和 `call_skill`。后者必须走同一个 Gateway，调用次数有上限。完成或被安全拒绝后，这次会话关闭。

## English

Function calling is how a model asks for one tool. MCP is the protocol a host, client and server use to discover and exchange capabilities. A2A passes tasks and messages between agents. A robot skill is not a SKILL.md file. A protocol does not grant a safety permission.

The optional server exposes `read_state` and `call_skill`. The skill call goes through the same gateway and the session has a call budget. It closes after completion or a safety refusal.

## 代码

```python
# Host command: python -m advanced.mcp_server
# Tools: read_state(), call_skill(skill, arguments)
```

```bash
python -m pip install mcp
python -m advanced.mcp_server
```
