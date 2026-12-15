# 04 · 工作流

<!-- title_en: Workflows -->
<!-- stage_zh: Part 04 · Robot-Use Agent -->
<!-- stage_en: Part 04 · Robot-Use Agent -->
<!-- demo: workflow -->
<!-- scenario: normal -->
<!-- mode: workflow -->

## 中文

工作流把技能排成序列。主线按顺序执行，不处理任意分支。失败后的改道在 ReAct 运行时里演示。

删掉 verify 再跑，finish 会被拒绝。恢复这个节点后，正常情景可以完成。重试必须有上限，不能写成死循环。

画布、n8n 和 MCP 示例在 `projects/04-robot-use-agent-studio`，用它自己的模拟器，不控制硬件。

## English

A workflow is an ordered list of skills. The main runtime executes that list. It does not grow into a general visual programming language. Recovery with conditions is what the reactive runtime already does.

Delete verify and finish is refused. Put the node back and the normal scenario completes. Retries need a budget.

The canvas, n8n export and MCP sample live in `projects/04-robot-use-agent-studio`. They drive that package's simulator, not hardware.

## 代码

```json
{"name":"Fetch water","steps":[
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

```bash
python -m robot_agent.cli run --mode workflow --workflow examples/workflow.json
```
