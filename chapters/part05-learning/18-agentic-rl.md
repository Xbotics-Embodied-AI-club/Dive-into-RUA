# 第18章 · Embodied Agentic RL

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](17-sft.md) · [下一章](19-self-improvement.md)

> 本章必修实验：在仓库根目录执行 `python -m labs.run 18`。仅需 Python 3.10+；选修依赖另行说明。

第十一章的 GSM8K 用最终答案算奖励；机器人用任务成功条件。MDP 包含状态、动作、转移、奖励、折扣；机器人通常是部分可观测。区分高层技能决策 RL、VLA 后训练、底层控制 RL，三者动作空间与数据不同。

核心实验：`python -m robot_agent.cli train --groups 400 --out examples/my_training.json`。`robot_agent/rl.py` 用真实参数更新训练小型表格 softmax 策略，先由规则专家行为克隆（最大化专家动作概率），再每组采样4条轨迹，按 `(R-mean)/(std+eps)` 计算优势，以 REINFORCE 更新 logit。每步 -0.02，无效调用额外 -0.1，验收通过 +1；不奖励反复工具调用。不使用完整 GRPO 的旧策略比例裁剪与参考策略 KL，所以明确称组内标准化 REINFORCE。所有组奖励一样时优势为零。

固定种子结果：随机0%，BC63%，RL92%，贪心100%。评估包含5种情景、100次随机采样、与训练独立的随机数流；其中 normal/slip/empty-fridge 与训练任务类型重叠，missing/stale 为未训练故障类型，但共享简化状态结构。不是严格未见世界泛化。训练曲线并非保证单调；不能用这些数字外推真实模型。改变 seed、组数、奖励；对比多次均值和方差。

## 选修：真实 LLM SFT

```bash
python -m advanced.export_sft
# 选择匹配系统/CUDA的 PyTorch，安装前检查 upstream 文档
python -m pip install trl peft datasets transformers
python -m advanced.train_sft
```

导出 28 条专家决策（prompt/completion，隐藏物体位置不进入模型输入），用于演示 LoRA SFT 接线。10步仅是 smoke test，非有用模型。训练依赖/模型下载、显存、TRL 版本未实测。原始 HelloAgents 章节使用 Qwen3-0.6B，LoRA 冻结原参数、训练低秩增量。可先扩展任务生成器再按任务而非行随机分割 train/val/test。

## 选修：真正多轮 GRPO 扩展（设计任务）

参考 [TRL GRPO](https://huggingface.co/docs/trl/grpo_trainer) 的 environment_factory（每条 rollout 独立环境）或 rollout_func（自有 Runtime）。重置世界，模型输出技能调用，Gateway 执行，Observation 回模型，直到预算/结束；reward_funcs 从独立环境验收计算奖励，工具返回 token 不参与策略损失，组内样本共享任务条件。完成 GPU 试验后单独报告 baseline/SFT/GRPO、评估随机种子、显存、生成批次、失败和 KL。完整多轮 LLM GRPO 训练脚本未交付，CPU 实验不可冒充。

PPO 常用价值估计与比例裁剪；GRPO 用组内相对奖励省去独立 critic，但多 rollout 可能更昂贵。RLAIF/奖励模型需检查偏差；安全限制是独立硬约束。24GB 单卡可尝试小 LLM LoRA，具体显存必须实测；VLA 多环境后训练通常需要更多资源。

阅读 Embodied Planner-R1、SimpleVLA-RL、RLinf、HIL-SERL。练习：增加课程难度和失败情景；把每次 observe 加奖励会鼓励刷分，应该使用去重子目标或真实进度。

## 开源项目路线 · Fast-RUA 与 PEAR

CPU 表格 RL 之后，进阶对照两条公开系统（二者都是 **RUA 开源项目 / 训练基础设施**，不要只当“又一个模型”）：

| 项目 | 专区 | 教学重点 |
|---|---|---|
| [Fast-RUA](../../hands-on-rua/03-Fast-RUA/README.md) | SFT + 仿真 RL + 本地部署 | 完整后训练流程；RL 代码可对接 PEAR |
| [PEAR](../../hands-on-rua/04-PEAR/README.md) | 第18章研究级选修 | GRPO、异步 Rollout、分布式仿真强化学习 |

PEAR 不宜只放在第20章当论文链接；它是后训练引擎。扩展评测与数据回流见第16、19章；推理加速见第21章。专区总览：[hands-on-rua](../../hands-on-rua/README.md)。

## 18.1 为什么需要 RL？

规则专家可以在已知场景中写出正确顺序，但场景和技能数量增大后，规则覆盖成本越来越高。SFT/行为克隆利用专家示例学习动作；RL 利用执行后反馈改善决策。二者并不相互排斥，通常先建立基础能力，再通过试错优化。此课从技能级决策开始，不要求机械臂低层控制知识。

MDP 的五个核心元素：状态 s、行动 a、状态转移 P、奖励 r、折扣 γ。策略 π(a|s) 表示在给定状态下选择各行动的概率。一次 Episode 是从重置到任务终止的完整经历，Rollout 是实际采样的轨迹；Return 是累计（可折扣）奖励。机器人经常看不到全部环境，因此观测 o 只是状态的一部分，必要时需使用记忆。课程策略使用可观测状态编码，不把 `snapshot` 中的真实隐藏位置用于决策。

## 18.2 先区分三类机器人训练

| 层级 | 输入 | 输出 | 代表方法 |
|---|---|---|---|
| 高层 Agent | 任务、结构化状态、历史、技能 | 工具选择与参数 | LLM SFT、PPO、GRPO |
| VLA | 图像、语言、本体状态 | 机器人动作块 | 模仿学习、VLA RL |
| 控制策略 | 关节、速度、接触等 | 连续控制量 | PPO、SAC 等 |

本课 CPU 实验训练的是第一层的离散表格策略；它不含 Transformer、不使用图像、不执行 VLA 动作，也不是机器人动力学强化学习。它允许学习者先理解策略更新，再学习真实模型训练。

## 18.3 逐步读懂 `robot_agent/rl.py`

`ACTIONS` 列举十种合法候选请求；`key(s,e)` 将观测编码成小状态元组，例如所在房间、冰箱开关、是否持物、观测是否新鲜、是否尝试放置及评测是否满足。`Policy.logits` 是每个状态的一组可训练实数。Softmax 将它们变成概率：p_i = exp(z_i)/sum_j exp(z_j)。实现中先减去最大 logit 防止指数溢出。初始所有 logits 为零，所以十个动作等概率。

```python
from robot_agent.rl import Policy, key
from robot_agent.core import World
p = Policy()
k = key(World().state(), 'inconclusive')
print(p.probs(k))
```

`episode` 每轮读取状态、选动作、调用 Gateway、记录概率及奖励。专家模式把动作替换成 RulePolicy 的选择，用于收集监督样本。训练时以独立的 finish 验收为成功奖励依据，不能通过模型口头宣布成功拿到奖励。

## 18.4 SFT 与行为克隆原理

有了专家动作 a*，可以最小化负对数概率损失 `-log p(a*|s)`。对 logit 的梯度为 `p_j - 1[j=a*]`。所以更新 `z_j += lr*(1[j=a*]-p_j)` 将提高正确动作倾向，并降低其他动作。源码中 12 次循环遍历 normal/slip/empty-fridge 专家示范。对于真实 LLM，交叉熵作用于 Assistant token；LoRA 在冻结大部分参数的情况下学习低秩权重增量，SFT 不是 RL，LoRA 也不是 RL 算法。

真实 VLA 的监督目标通常是示教动作，而不是 JSON 工具调用；不能将两种数据直接混成同一标签。

## 18.5 为什么组内奖励能提供学习信号？

同一任务生成四条轨迹，假设累计奖励为 0.94、-0.18、0.85、-0.06。先求均值和标准差，再计算标准化优势 A_i=(R_i-mean)/(std+eps)。高于组均值的轨迹获得正信号，低于均值获得负信号。下面亲手运行：

```python
from robot_agent.rl import advantages
print(advantages([.94,-.18,.85,-.06]))
print(advantages([1,1,1,1]))
```

第二组全部相同，优势均为零，无法从这组奖励差异学习。故任务太难、初始策略太弱或奖励太粗糙，都可能造成训练停滞。源码按 `A*(1[j=a]-p_j)/4` 汇总同组每条轨迹的动作梯度，再更新 logits。标准 GRPO 还需策略概率比、裁剪等，部分配置有参考策略 KL；本实现只是组内标准化 REINFORCE。不能因为计算了组内优势就称已完整复现 GRPO。

## 18.6 Reward 设计与奖励欺骗

稀疏奖励只奖励最终任务成功；密集奖励还奖励有效中间进度。不要把工具次数当成进度，否则 Agent 可能反复 observe 刷奖励。一次性子目标奖励应去重，最终必须检查目标物体在指定区域且已释放。效率奖励不能覆盖安全硬约束。现实评测还需要独立证据来源、置信度与有效期。

本课程每步扣 0.02、无效技能另扣 0.1，任务通过加 1；正常八步示例总回报为 0.84。没有奖励就不可能依靠强化学习自动发现业务期望。安全场景不包含于当前 RL 训练任务族，实际部署仍须由 Gateway 拦截。

## 18.7 实验结果如何阅读

```bash
python -m labs.run 18
python -m robot_agent.cli train --groups 400 --out examples/my_training.json
```

第一条运行较短 100 组实验与优势示例；第二条运行完整 400 组。查看 `base`、`bc`、`rl`、`greedy`、`history`。随机抽样策略的成功率与贪心策略不同，不能将后者作为唯一成绩。固定 seed=7 的 400 组结果是 0%→63%→92%；不要要求任意随机种子都单调提高。测试任务类型部分重叠，不能据此声称开放任务泛化。要研究泛化需新增独立物体、布局与目标，锁定 test，训练阶段不能看测试评分逐次调参。

## 18.8 练习与参考答案

1. 所有组奖励相同时会发生什么？组内优势为零；需要增加探索差异或课程难度调整。
2. 为什么监督训练工具返回 token 是错误的？环境反馈不是模型应该生成的行动，必须在真实 LLM 损失中正确掩码。
3. 离线轨迹能否直接替代当前策略在线 Rollout？不一定；取决于算法对行为策略和数据分布的要求。
4. 如何防止刷 observe 奖励？只奖励首次经独立证据验证的有效进度，并设置步数成本。
5. 训练分数变高就可以接真机吗？不可以，独立任务、控制器、硬件保护和监督仍不可缺少。

**本课交付**：训练 JSON、曲线说明、一个奖励设计消融方案。真实 LLM SFT/GRPO 属选修，不计入 CPU 必修验收。

---

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](17-sft.md) · [下一章](19-self-improvement.md)
