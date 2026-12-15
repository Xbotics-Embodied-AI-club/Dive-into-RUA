# Personal Robot Agent

[课程首页](../../README.md) · 第20–22章

## 目标

选择家庭取水、网格探索或二维分拣的一个任务，完成可运行扩展。

## 预备知识

[20 Robot-Use Agent 前沿研究](../../chapters/part06-frontier/20-frontier-research.md) · [21 Agentic VLA 与 Robot Agent OS](../../chapters/part06-frontier/21-agentic-vla-os.md) · [22 Graduation Project](../../chapters/part06-frontier/22-graduation-project.md)

## 实验步骤

从仓库根目录执行（包含 cd 的命令请在新终端单独运行）。

```bash
python -m labs.run 22
python -m robot_agent.rua --seed 42 --target blue --slip
python -m robot_agent.benchmark
python -m unittest discover -s tests -v
```

## 验收

提交 README、架构、演示、trace、匹配评测、失败案例及复盘。

## 能力边界

毕业项目模板；真实模型、物理和真机不是必修。

## 作业

- 保存一次正常 trace 与一次失败 trace。
- 修改一个非安全参数，运行相同测试，报告前后差异。
- 写出不能由本实验得出的结论。
