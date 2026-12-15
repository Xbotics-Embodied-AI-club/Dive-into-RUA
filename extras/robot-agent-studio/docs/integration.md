# Dify / n8n / MCP 接入指南

## 1. HTTP API（已验证）

先运行 `python -m studio.server`。本地默认端口 8765。所有 POST 请求必须使用 `Content-Type: application/json`。

```bash
curl -X POST http://127.0.0.1:8765/api/run -H "Content-Type: application/json" -d '{"seed":0,"slip":true}'
```

PowerShell:

```powershell
Invoke-RestMethod -Uri http://127.0.0.1:8765/api/run -Method Post -ContentType 'application/json' -Body '{"seed":0,"slip":true}'
```

| 路径 | 输入 | 返回 |
|---|---|---|
| GET /api/templates | 无 | 两套工作流和节点定义 |
| POST /api/validate | graph | valid 或错误 |
| POST /api/run | graph（可省略）、seed、slip、llm（默认 false） | success、state、trace、frames |
| POST /api/session | 同 run | session、当前状态 |
| POST /api/step | session | 下一节点执行结果与动画帧 |
| POST /api/robot/reset | seed、slip | 独立技能会话 ID 和状态 |
| POST /api/robot/skill | session、action | ok、error、state |

技能请求示例：

```json
{"session":"替换为 reset 返回的真实 ID","action":{"tool":"grasp","args":{"object_id":"red_1","slow":false}}}
```

`observe`、`finish` 参数为 `{}`；`place` 参数为 `object_id` 与 `bin_id`。会话最多保留32个，服务重启会清空。每个 workflow 有80节点执行预算，Reflection 最多允许3次恢复。HTTP 技能端点没有自动运行预算，由调用方限制次数。仅供本地仿真。

## 2. Dify（配置示例，未实际部署测试）

最快路线是使用 HTTP Request 节点，不必先开发插件。创建 Workflow：Start（seed、slip） → HTTP Request（POST /api/run，JSON body） → End（输出响应中的 success、trace）。也可加入 LLM 节点总结 trace。

进一步做 Agent Tool：将 reset、observe、grasp、place、finish 封装为自定义工具，保存 reset 返回的 session，每次技能执行返回 state，再让 Agent 决策。设置工具调用上限，不依赖模型自行保证终止。

如果 Dify 在 Docker 内运行，容器内的 127.0.0.1 并不是宿主机。需在受信任的私有网络中部署服务并使用容器可访问的地址；默认本机绑定不允许远程访问。不要为了绕过网络限制直接将无认证服务暴露公网。

## 3. n8n（示例 JSON，未在 n8n 安装验证）

导入 `examples/n8n-workflow.json`，检查 HTTP Request 节点 URL 是否可从 n8n 访问，按需要修改 seed 与 slip，点击执行。示例为 Manual Trigger → HTTP Request → 输出执行轨迹。可进一步加定时触发、条件判断和通知节点。不同 n8n 版本导入格式可能有差异，请以实际界面为准。

## 4. MCP（可选，未安装 SDK 验证）

```bash
pip install -r requirements-optional.txt
python -m studio.mcp_server
```

stdio 客户端配置示意：

```json
{"mcpServers":{"robot-studio":{"command":"python","args":["-m","studio.mcp_server"],"cwd":"替换为项目绝对路径"}}}
```

若客户端不支持 cwd，使用绝对路径的 Python 解释器，并把项目路径加入 PYTHONPATH，或在项目根目录启动客户端。

HTTP 模式：`python -m studio.mcp_server --http`，默认预期为 `http://127.0.0.1:8766/mcp`，以实际 SDK 启动日志为准。Dify 可以在网络可达且版本兼容时使用 Streamable HTTP MCP 客户端。

工具：reset、observe、grasp、place、verify、run_workflow。MCP 的单技能环境独立于网页；单个 MCP 进程内的技能共享状态，不适用于多租户。run_workflow 使用独立环境。MCP 是工具描述、发现及调用协议，不是实时运动控制协议。

官方参考（具体版本以安装文档为准）：[MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)、[Dify 文档](https://docs.dify.ai/)、[n8n 文档](https://docs.n8n.io/)。
