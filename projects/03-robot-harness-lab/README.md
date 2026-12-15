# Robot Harness Lab

[课程首页](../../README.md) · 第08–11章

## 目标

任务合同、独立验收、持久记忆与上下文预算。

## 预备知识

[08 Harness 与 Runtime](../../chapters/part03-harness-engineering/08-harness.md) · [09 Memory 与 RAG](../../chapters/part03-harness-engineering/09-memory-rag.md) · [10 Context Engineering](../../chapters/part03-harness-engineering/10-context-engineering.md) · [11 MCP、Skills 与 A2A](../../chapters/part03-harness-engineering/11-mcp-skills-a2a.md)

## 实验步骤

从仓库根目录执行（包含 cd 的命令请在新终端单独运行）。

```bash
python -m robot_agent.cli contracts
python -m robot_agent.cli run --scenario missing-evidence --out examples/my_trace.json
python -m labs.run 09
python -m labs.run 10
```

## 验收

解释证据不足、过期、低电量及重试预算。

## 能力边界

状态版本是教学模拟，MCP SDK 可选未实测。

## 作业

- 保存一次正常 trace 与一次失败 trace。
- 修改一个非安全参数，运行相同测试，报告前后差异。
- 写出不能由本实验得出的结论。
