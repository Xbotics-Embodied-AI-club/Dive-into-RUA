# Embodied Agent RL Lab

**模块：** Part 05 学习与持续改进  
**阶段交付：** 从 Rollout 到奖励、模仿与策略更新的教学闭环（CPU，非完整 GRPO）。

## 能力边界

- Robot Rollout 与独立任务奖励
- 专家轨迹 / SFT 导出（`advanced/`）
- CPU 行为克隆 + 组内优势 REINFORCE
- 训练前后成功率对比（见 `examples/training.json`）
- 不外推到大模型或真机

## 怎么跑

```bash
python -m robot_agent.cli train --groups 400 --out examples/my_training.json
python -m advanced.export_sft
```

配套课文：`lessons/10-rl.md`。选修训练栈见 `advanced/requirements.txt`。
