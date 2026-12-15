# Embodied Agent RL Lab

[课程首页](../../README.md) · 第16–19章

## 目标

CPU 表格策略行为克隆、组内标准化 REINFORCE、回归测试。

## 预备知识

[16 Evaluation 与 Benchmark](../../chapters/part05-learning/16-evaluation.md) · [17 SFT 与模仿学习](../../chapters/part05-learning/17-sft.md) · [18 Embodied Agentic RL](../../chapters/part05-learning/18-agentic-rl.md) · [19 数据回流与 RSI](../../chapters/part05-learning/19-self-improvement.md)

## 实验步骤

从仓库根目录执行（包含 cd 的命令请在新终端单独运行）。

```bash
python -m labs.run 17
python -m robot_agent.cli train --groups 400 --out examples/my_training.json
python -m labs.run 19
```

## 验收

导出训练曲线、说明训练与测试重叠及安全边界。

## 能力边界

不是完整 LLM GRPO 或 VLA 训练；GPU SFT 未实测。

## 作业

- 保存一次正常 trace 与一次失败 trace。
- 修改一个非安全参数，运行相同测试，报告前后差异。
- 写出不能由本实验得出的结论。
