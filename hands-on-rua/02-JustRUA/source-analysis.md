# JustRUA · 源码阅读顺序

1. 项目主页的配置表与保留/丢弃设计说明。  
2. 仓库中与 RoboDojo / XPolicyLab 的对接入口。  
3. Episode 历史如何写入下一轮提示。  
4. 运动执行与“最多 N 个控制步”的截断逻辑。  
5. 深度估计与坐标求解代码路径。  
6. 评测脚本与分数汇总方式。

边读边对照本仓库：`Gateway.invoke`、`Evaluator.evaluate`、`rua_tools` 有限程序。目标是迁移**设计问题**，不是复制其私有依赖树。
