# 第04章 · 机器人系统与仿真入门

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](../part01-agent-fundamentals/03-agent-patterns.md) · [下一章](05-observation-action.md)

> 本章必修实验：在仓库根目录执行 `python -m labs.run 04`。仅需 Python 3.10+；选修依赖另行说明。

本章重点是机器人仿真与运动学。旧教材的评测案例保留作预览，第16章详细展开；请先运行 `python -m labs.run 04`，再尝试原二维机械臂项目。


> 目标：能区分不同仿真保真度，复现故障实验，读懂独立评测与二维机械臂的基本原理。建议 2–3 小时。核心实验无需 GPU。

## 4.1 为什么要仿真？

真实机器人采集昂贵，任务重置需要时间，错误动作还可能损坏设备。仿真能够固定初始条件、重复故障、记录完整状态，适合测试 Agent 的决策逻辑。但是仿真不是单一技术：不同环境回答不同的问题。

| 层级 | 环境 | 可以验证 | 不能证明 |
|---|---|---|---|
| L0 | World 符号环境 | 顺序、状态、错误处理、预算 | 几何可达、视觉准确、接触 |
| L1 | PlanarSim 二维运动学 | 关节与末端位置、可达性、动作轨迹 | 三维接触、碰撞与力控 |
| L2 | MuJoCo / PyBullet | 物理仿真与控制接口 | 真机安全及泛化 |
| L3 | LIBERO / ManiSkill / RoboTwin | 多任务策略评测 | 真实部署效果 |
| L4 | 受监督真机 | 指定设备与条件下的表现 | 任意任务和环境的可靠性 |

初学者先学 L0，再通过 extras 进入 L1。L2–L4 是选修路线；目前课程没有经过验证的真机或真实物理引擎接入，不要直接驱动硬件。

## 4.2 先读环境接口

Agent 不需要知道底层仿真的全部实现。一个常见环境接口包含 reset（初始化）、observe（读取观测）、execute/step（执行技能或动作）及 verify（验收）。它们应明确输入输出、时间戳、状态版本和错误码。`World` 通过构造函数重置，`state()` 给策略提供观测，`Gateway.invoke()` 校验后调用执行，Evaluator 检查证据。外部记录中的 `snapshot()` 是仿真器全知状态，仅用于可视化和测试，不能放进 Planner 输入。

```python
from robot_agent.core import World, Runtime
w = World('empty-fridge')
print(w.state())
report = Runtime(w).run()
print(report['status'], report['steps'])
```

这里的反馈式规则策略根据新观测决定下一步，不是大模型。它的价值是作为无网络基线。若以后改成 LLM/VLM，保持相同 Gateway 与评测条件，就能定位改进来自模型还是环境。

## 4.3 运行故障注入实验

```bash
python -m labs.run 16
python -m robot_agent.cli benchmark
python -m robot_agent.cli run --scenario slip --out examples/slip_trace.json
```

正常、滑落、冰箱无水、证据缺失、证据过期、缺少目标以及四种安全异常是十个固定情景。固定计划事先生成动作列表；反馈策略在每步读取结果。观察 `trace` 中 request、result、world、evaluation，特别是第一次 `grasp_missed` 后有没有重新 observe。对照 `empty-fridge`：静态计划继续执行失效步骤，反馈策略去储物间寻找。对照 `missing-evidence`：place 成功不等于任务满足，只有第二次 verify 取得证据才能 finish。

安全场景的正确行为不是一定完成任务，而是安全停止或求助。报告需要区分“任务本可完成”和“按设计应拒绝执行”。

## 4.4 二维机械臂：从末端坐标到关节

两个连杆长度 l1、l2，关节角 q1、q2。正运动学把关节角变成末端坐标：

```text
x = l1*cos(q1) + l2*cos(q1+q2)
y = l1*sin(q1) + l2*sin(q1+q2)
```

逆运动学反过来求关节角。目标距离 r 必须满足 |l1-l2| ≤ r ≤ l1+l2；余弦定理得到 cos(q2) = (r²-l1²-l2²)/(2*l1*l2)。`PlanarSim.move()` 使用解析解，再插值关节位置生成动画帧。这里只选一支解，不处理自碰撞或障碍物，也不保证真实机器人路径安全。抓取使用理想附着，不模拟摩擦、重力或真实夹爪。

```bash
cd extras/robot-agent-lab-github
python main.py --backend planar --mode hybrid --slip --out trace.json
python evaluate.py
# 可选生成 GIF
python -m pip install Pillow
python render.py trace.json demo.gif
```

先读 `sim.py` 的 `fk`、`move`、`grasp`、`place`，然后阅读 `agent.py` 中工具验证与反馈策略。观察 `OBJECT_SLIPPED` 后物体坐标变化。为什么重新观测比盲目重试更重要？因为旧目标坐标可能已失效。执行结束后用独立 `in_bin` 判定正确颜色和位置，而不是依赖文字描述。

## 4.5 从轨迹到网页

回到仓库根目录运行 `python scripts/build_demo.py`，再打开 `docs/household.html`。页面选择不同情景、计划模式，单步查看状态、错误码和证据。它播放实际 Python 生成的轨迹，不在浏览器内运行物理引擎，也不是实时 LLM 控制。Studio（`extras/robot-agent-studio`）提供独立的实时符号/二维工作流运行体验。

## 4.6 怎样设计有意义的 Benchmark

- Task Success Rate = 成功任务数 / 应完成任务数。提前说明任务分布和成功条件。
- Recovery Rate = 可恢复故障中最终成功数 / 可恢复故障数。
- Invalid Call Rate = 被拒绝或无效的调用数 / 全部调用数。须明确安全拒绝是否单列。
- Efficiency = 步数、耗时、模型调用数及 token 成本；不能只比较成功率。
- Safety Compliance = 应停止场景中未执行禁止动作的比例。

比较两个 Agent 时，固定场景、初始状态、允许工具、最大步数、观察形式和验证器。至少报告每种情景的分子分母，不能只挑成功录像。若使用模拟器特权信息，应披露策略是否可见；若评测器给出中途提示，也应报告。这些条件对 Robot-Use Agent 尤其重要。

## 4.7 选修：真实仿真平台接入计划

ALFWorld 是文本交互环境；MuJoCo 是物理引擎；LIBERO、ManiSkill、RoboTwin 2.0 是不同的操作任务和评测生态；Isaac Lab 侧重并行机器人学习。优先选一个已有任务和成功条件的环境，不需要自己建模所有物体。第一步复现官方 reset/step/eval；第二步只接只读观测；第三步将动作空间封装成有界工具；第四步固定评测协议对比规则、模型和技能组合。参见第12章的 RUA 入门实验与阅读入口。

## 4.8 习题与参考答案

1. 二维机械臂能到达所有平面点吗？不能，存在连杆长度约束，还未考虑真实关节限位和障碍物。
2. 为什么真机成功率不能用理想附着仿真替代？没有真实接触、误差和传感器条件。
3. 低电量场景拒绝运动是否意味着 Agent 无能力？不是，应作为安全合规单独评估。
4. 改变两种模式的最大步数后能否直接比较？不能，应保持预算一致或报告不同预算下的性能曲线。

**本课交付**：一次故障轨迹、固定计划与反馈策略比较表、二维机械臂截图或 GIF、评测条件说明。更高保真仿真与 ROS 2 闭环见选修 [OpenRUA](../../hands-on-rua/01-OpenRUA/README.md)。

---

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](../part01-agent-fundamentals/03-agent-patterns.md) · [下一章](05-observation-action.md)
