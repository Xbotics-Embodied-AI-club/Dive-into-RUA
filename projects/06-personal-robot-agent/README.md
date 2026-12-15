# Personal Robot Agent

**模块：** Part 06 前沿研究与综合实践  
**阶段交付：** 个人 Robot-Use Agent 毕业项目材料包。

## 交付清单

1. 完整项目源码及 README  
2. Robot Agent 系统架构图（四层 + 学习闭环可选）  
3. 可运行的仿真 Demo（符号世界 / Skill Lab / Studio 任选）  
4. Agent 决策、技能执行与环境反馈日志  
5. 任务评测结果及失败案例分析  
6. 后续优化方案  

参考分值见 `lessons/11-capstone.md`。前沿阅读入口见 `lessons/12-frontier.md`。

## 最低验收（本仓库主线）

```bash
python -m unittest discover -s tests -v
python -m robot_agent.cli benchmark
```

正常与可恢复情景应完成；缺证据不算成功；四种安全状态零运动。
