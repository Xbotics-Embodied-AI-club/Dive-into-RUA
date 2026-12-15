# Robot Skill Lab

[课程首页](../../README.md) · 第04–07章

## 目标

二维机械臂、几何接地与局部技能。

## 预备知识

[04 机器人系统与仿真入门](../../chapters/part02-robot-fundamentals/04-robot-simulation.md) · [05 Observation 与 Action](../../chapters/part02-robot-fundamentals/05-observation-action.md) · [06 空间理解与 Grounding](../../chapters/part02-robot-fundamentals/06-spatial-grounding.md) · [07 Robot Primitive 与 Skill](../../chapters/part02-robot-fundamentals/07-primitive-skill.md)

## 实验步骤

从仓库根目录执行（包含 cd 的命令请在新终端单独运行）。

```bash
python -m labs.run 04
python -m labs.run 06
cd extras/robot-agent-lab-github
python main.py --backend planar --mode hybrid --slip
```

## 验收

展示可达性拒绝、抓取失败恢复和分类结果。

## 能力边界

运动学与理想抓附；非接触物理。

## 作业

- 保存一次正常 trace 与一次失败 trace。
- 修改一个非安全参数，运行相同测试，报告前后差异。
- 写出不能由本实验得出的结论。
