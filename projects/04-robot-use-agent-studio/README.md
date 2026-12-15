# Robot-Use Agent Studio

[课程首页](../../README.md) · 第12–15章

## 目标

直接动作、有限 DSL、解析式混合宏、工作流编排。

## 预备知识

[12 Direct Robot Use](../../chapters/part04-robot-use-agent/12-direct-robot-use.md) · [13 Code as Policy](../../chapters/part04-robot-use-agent/13-code-as-policy.md) · [14 Hybrid Agent & VLA](../../chapters/part04-robot-use-agent/14-hybrid-vla.md) · [15 低代码与 Agent 框架](../../chapters/part04-robot-use-agent/15-agent-frameworks.md)

## 实验步骤

从仓库根目录执行（包含 cd 的命令请在新终端单独运行）。

```bash
python -m labs.run 13
python -m labs.run 14
python -m robot_agent.benchmark
cd extras/robot-agent-studio
python -m studio.server
```

## 验收

对比基础动作与宏；本地打开 http://127.0.0.1:8765 编辑流程。

## 能力边界

Studio 保留原二维后端；新增网格实验独立运行，未合并进 Studio 实时执行器。

## 作业

- 保存一次正常 trace 与一次失败 trace。
- 修改一个非安全参数，运行相同测试，报告前后差异。
- 写出不能由本实验得出的结论。
