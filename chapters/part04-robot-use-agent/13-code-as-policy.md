# 第13章 · Code as Policy

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](12-direct-robot-use.md) · [下一章](14-hybrid-vla.md)

> 本章必修实验：在仓库根目录执行 `python -m labs.run 13`。仅需 Python 3.10+；选修依赖另行说明。

## 13.1 从一次动作到一段程序

直接控制由模型每轮选择一个动作，Code as Policy 让模型生成可复用的程序，例如根据物体位置移动、抓取、放置，并以条件和循环组织子任务。它可以减少模型往返，也可能引入程序错误、无限循环和越权。这里的 policy 指程序表达的行为，不一定是神经网络。

[Code as Policies](https://arxiv.org/abs/2209.07753) 研究语言模型生成机器人控制代码。OpenRUA、X-Harness 等进一步关注通用模型使用机器人接口、何时生成程序、何时重新决策。真实论文系统的环境和接口不同，不能将本章 JSON 程序实验当作复现。

## 13.2 为什么教学不执行模型生成的任意 Python

直接 `exec(model_output)` 会允许文件、网络、进程、反射和不可预测副作用；即使简单过滤字符串也不能构成可靠沙箱。生产级代码执行需要隔离进程、资源限额、文件系统/网络权限和机器人 API 代理。本教程选择一个有限 JSON DSL，只表达已注册的顺序调用，不允许 Python、Shell、动态导入、文件路径或任意函数。它牺牲表达力换取可检查性。

程序示例：

```json
[
  {"tool":"move","arguments":{"direction":"right"}},
  {"tool":"move","arguments":{"direction":"down"}},
  {"tool":"finish","arguments":{}}
]
```

JSON 不是算法本身。程序先经过 schema 验证，再由解释器逐条执行。此例最后通常无法通过验收，因为移动不等于抓取和放置。正确的程序必须满足目标条件。

## 13.3 解释器设计

阅读 `robot_agent/rua_tools.py` 的 `validate_program()`、`execute_program()`。前者先检查长度1—60、每条指令字段、工具名及参数枚举，若任何一项无效，整个程序不执行。后者按顺序调用 Session；运行中出现越界、抓取失败等状态错误立即停止，并保留已经执行的 trace。预验证并不等于事务回滚：执行前合法的动作可能执行时失败，之前移动不能自动撤销。

```python
from robot_agent.rua_tools import Session,execute_program
s=Session()
p=[{'tool':'move','arguments':{'direction':'right'}},
   {'tool':'exec','arguments':{}}]
try:
    execute_program(s,p)
except ValueError as e:
    print(e,s.world.steps)
```

应看到 unknown tool or argument 与 0 步。这个例子是预检原子性，不是物理操作原子性。

## 13.4 编排时机：Offline、Online、Event-triggered

Offline 先生成完整程序，之后不调用模型；适合确定性较强的场景。Online 每次观察后重新请求；适合未知环境但成本较高。Event-triggered 平时运行已验证技能，仅在失败、停滞、新指令或目标变化时调用模型。没有一种方式适合所有任务。安全控制必须在三者之外持续运行。

```mermaid
flowchart TD
    A[Generated JSON program] --> B[Validate entire program]
    B -->|Invalid| S[Reject before motion]
    B -->|Valid| C[Execute next primitive]
    C --> D{Result OK?}
    D -->|No| R[Stop and return trace]
    D -->|Yes| E{More instructions?}
    E -->|Yes| C
    E -->|No| V[Check task evidence]
```

## 13.5 实验与扩展

```bash
python -m labs.run 13
```

实验先执行两次移动并尝试 finish，独立评测拒绝；再测试包含未知工具的程序，执行步数为0。修改第一条 direction 为 left，预检仍通过，但运行时越界，后续指令不执行。对照第12章的反馈策略，说明为什么固定程序不一定能处理随机布局与故障。

扩展题：从正常 RUA 的 trace 提取一段有效程序，在同 seed 与不同 seed 下重放。参考：构造 `{'tool':t['tool'],'arguments':t['arguments']}` 列表，分别创建 Session，调用 execute_program；同布局可通过，不同布局可能失败。不要使用 trace 的 after 状态直接改变世界。这个实验体现离线程序的泛化边界。

若要增加 if/repeat，应定义有限语法树、只允许查询白名单状态谓词、最大嵌套深度、最大循环次数、统一执行预算，并新增拒绝与停止测试。本版本未实现通用条件/循环 DSL，也不提供任意代码沙箱。将代码生成扩展到真实 Python、ROS 2 或硬件不是本章必修。

练习答案：1. schema 正确就一定安全？否，运行状态变化仍需验证。2. 为什么执行失败后不能简单回滚机械臂？物体和环境可能已改变，恢复必须依赖当前感知。3. 程序完成等于任务完成？否，需要独立验收。4. 如何避免无限循环？静态限制与运行时预算均需要。

**验收：** 能运行有限程序、解释预检和执行检查的区别、设计一项可控扩展。阅读 [X-Harness](https://github.com/google-research/x-as-policies) 比较研究系统和教学解释器的边界。开源对照：[JustRUA](../../hands-on-rua/02-JustRUA/README.md) 的代码求坐标、[ORA](../../hands-on-rua/05-Extended-Projects/ORA.md) 的 code mode、[Fast-RUA](../../hands-on-rua/03-Fast-RUA/README.md) 的 Code-as-Action。

---

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [上一章](12-direct-robot-use.md) · [下一章](14-hybrid-vla.md)
