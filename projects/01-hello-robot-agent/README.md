# Hello Robot Agent

[课程首页](../../README.md) · 第00–03章

## 目标

通过 mock tool calling 与家庭取水反馈实验，学习任务、工具和环境闭环。

## 预备知识

[00 Python 与开发环境](../../chapters/part01-agent-fundamentals/00-python.md) · [01 从 Chatbot 到 Embodied Agent](../../chapters/part01-agent-fundamentals/01-embodied-agent.md) · [02 Structured Output 与 Tool Calling](../../chapters/part01-agent-fundamentals/02-tool-calling.md) · [03 经典 Agent 范式](../../chapters/part01-agent-fundamentals/03-agent-patterns.md)

## 实验步骤

从仓库根目录执行（包含 cd 的命令请在新终端单独运行）。

```bash
python -m labs.run 02
python -m robot_agent.cli run --scenario slip
```

## 验收

输出 success 或 verified、错误反馈与恢复 trace。

## 能力边界

不需要真实 LLM；真实 API 为选修。

## 作业

- 保存一次正常 trace 与一次失败 trace。
- 修改一个非安全参数，运行相同测试，报告前后差异。
- 写出不能由本实验得出的结论。
