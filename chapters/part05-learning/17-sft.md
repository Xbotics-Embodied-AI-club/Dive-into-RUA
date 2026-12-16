# 第17章 · SFT 与模仿学习

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](16-evaluation.md) · [下一章](18-agentic-rl.md)

> 本章必修实验：在仓库根目录执行 `python -m labs.run 17`。仅需 Python 3.10+；选修依赖另行说明。

## 17.1 从写规则到学习规则

规则策略由开发者编写：看到瓶子就抓，持有就放。监督学习让模型从专家的观测与正确动作中学习。Behavior Cloning（BC）是模仿学习的一种，用专家示范拟合动作分布；SFT 常用于大语言模型的指令和工具调用微调；VLA 的监督训练则可能回归连续动作或优化生成目标。三者不等同于同一种损失函数。

## 17.2 训练数据如何组织

一条完整 Episode 包含目标、初始状态、时间有序观测、动作、结果、独立评测、模型版本。训练高层 Agent 时，可将当前可见状态、最近错误、技能目录放入 prompt，专家选择的结构化工具请求作为 completion。真实 VLA 还需要图像、本体状态与时间对齐动作，数据量和模型接口完全不同。

```json
{"prompt":[{"role":"user","content":"goal + visible state + allowed tools"}],"completion":[{"role":"assistant","content":"{"skill":"observe","arguments":{}}"}]}
```

这是简化结构示意。环境返回的 Observation 是输入，而不是模型应该预测的动作。在多轮训练时，要用正确 loss mask，仅训练目标 assistant token，不能让模型学会伪造执行反馈。数据拆分按 episode、场景或任务族，而不是随机拆相邻帧，否则测试泄漏。

## 17.3 CPU 行为克隆原理

本项目 `robot_agent/rl.py` 用离散状态 key 与动作表表示高层策略。每种状态有一组 logits z，softmax 把它转成概率 p(a|s)。专家选择 a* 时，损失是 -log p(a*|s)，对每个 logit 的梯度为 p(j|s)-1[j=a*]。梯度下降等价于 z_j += η(1[j=a*]-p_j)。这是真实参数更新，不是把专家动作硬编码到推理函数。

```python
from robot_agent.rl import Policy
p=Policy()
k=('demo',)
print(p.probs(k))
probs=p.probs(k)
for j in range(len(probs)):
    p.logits[k][j] += .25*((j==0)-probs[j])
print(p.probs(k))
```

第0个动作的概率上升，其他动作的概率略降。概率不是成功率；只有运行独立环境 episode 才能评估任务完成情况。

## 17.4 实际实验与数据导出

```bash
python -m labs.run 17
python -m advanced.export_sft
```

第一条只执行行为克隆，不运行强化学习。它通过 `episode(...,expert=True)` 采集正常、滑落、空冰箱的专家决策，重复12轮更新，输出 before、after_bc 与状态数量。第二条生成 `examples/sft.jsonl`，从已通过验收的轨迹提取请求和上一步状态，并排除 `bottle_location` 特权字段。数据只包含三个简单教学场景，不足以训练通用机器人模型。

## 17.5 LoRA 与真实语言模型选修

LoRA 在冻结大部分预训练参数的情况下，将可训练低秩矩阵加到线性变换：W' = W + (α/r)BA。r 是秩，α 是缩放超参数。它降低可训练参数和优化器状态，但不自动消除激活、基模型和推理显存。选择小模型可降低实验门槛；24GB 显存能否运行依赖序列长度、batch、量化、精度和实现。当前 `advanced/train_sft.py` 是可选 TRL/PEFT 示例，未实际 GPU 运行，需按所用版本核对接口。基础实验只需 CPU。

先阅读 [TRL SFT Trainer](https://huggingface.co/docs/trl/sft_trainer)、[PEFT LoRA](https://huggingface.co/docs/peft/main/en/conceptual_guides/lora)。用独立验证集检查 JSON 合法率、工具正确率、完整任务成功率和安全拒绝，不要只看 loss。训练模型不得绕过 Gateway。

## 17.6 模仿学习的局限

专家只展示正确路径时，学生犯错后会进入训练分布外的状态。DAgger 通过在当前策略访问的状态收集专家纠正，减少分布偏移；它不同于在线 RL 的奖励更新。第18章介绍环境反馈和策略梯度。本课程 RL 的状态表示很粗糙，测试任务族有重叠，不能外推为开放任务泛化。

练习：1. 为什么同一 episode 相邻状态不能拆到训练与测试？相关性强造成泄漏。2. 行为克隆能否消除未知状态？不能，需收集失败恢复示范。3. 什么是 LoRA 的 rank？低秩更新的瓶颈维度。4. 从 JSONL 抽查5条，核对 prompt 中无隐藏位置。5. 将专家数据限制为正常场景，观察 slip 条件，解释分布偏移。

**验收：** 运行 BC、导出训练样本、解释交叉熵及动作概率变化、描述真实 SFT 所需新增数据和验证。

## 17.7 开源项目路线 · Fast-RUA（SFT 段）

CPU 行为克隆之后，进阶可读 [Fast-RUA](../../hands-on-rua/03-Fast-RUA/README.md)：公开教师轨迹、数据组织与 SFT 检查点。官方推荐推理约 RTX 4090/5090，完整后训练常需多节点；基础课以数据卡与已有权重部署为主，不要求复现全量训练。专区总览：[hands-on-rua](../../hands-on-rua/README.md)。

---

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](16-evaluation.md) · [下一章](18-agentic-rl.md)
