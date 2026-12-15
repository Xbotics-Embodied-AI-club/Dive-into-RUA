# 第00章 · Python 与开发环境

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [下一章](01-embodied-agent.md)

> 本章必修实验：在仓库根目录执行 `python -m labs.run 00`。仅需 Python 3.10+；选修依赖另行说明。

> 本课不需要机器人、显卡、ROS、Docker 或大模型 API。目标不是先学完 Python，而是掌握读懂后面代码所需的最少知识。建议 60–90 分钟。

## 0.1 为什么用 Python 学 Robot Agent？

机器人系统的底层控制常使用 C++ 等语言，而高层任务规划、模型接口、数据处理和仿真往往可以使用 Python。我们先把机器人当成一个有状态、有能力目录的环境：程序发出请求，环境返回结果。这样可以先学 Agent 工程，不必同时学习机械臂动力学。课程有三个层次：符号状态世界（主线）、二维机械臂（extras）、真实物理仿真（选修参考）。第一层不会模拟真实接触和碰撞，但能验证任务逻辑。

## 0.2 安装与打开项目

从 [Python 官网](https://www.python.org/downloads/) 安装 3.10 或更高版本。Windows 安装时勾选 Add Python to PATH；macOS/Linux 可以用系统可用的 `python3`。下载本仓库 ZIP、解压，用 VS Code 或任意文本编辑器打开 **包含 README.md 的 Dive-into-RUA 目录**。终端是输入命令的窗口，不是 Python 的 `>>>` 交互提示符。

```bash
python --version
python -m labs.run 00
```

Windows 如果只有 `py`，可用 `py -3 -m labs.run 00`，后面命令同理。Linux/macOS 如没有 `python` 则换成 `python3`。不需要运行 pip。`-m` 的意思是运行一个可导入的模块；`labs.run` 对应 `labs/run.py`。Python 从当前工作目录寻找包，所以不要进入 `labs/` 后再照抄命令。

可选虚拟环境用于隔离后续 MCP、模型库依赖，基础实验不强制：

```bash
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
```

如果 PowerShell 策略不允许激活脚本，可以直接使用 `.venv\Scripts\python.exe`，无需修改系统策略。

## 0.3 必要的 Python 语法

把机器人状态写成字典（dict）：

```python
state = {"holding": False, "visible": True}
print(state["visible"])  # True
state["holding"] = True
```

字符串表示名称，布尔值表示是否满足某条件，整数可以表示版本和计数，列表记录多条行动。字典中的 key 是字段名，value 是该字段对应的值。Python 使用缩进表示程序块。

```python
def choose(state):
    if state["holding"]:
        return "place"
    if state["visible"]:
        return "pick"
    return "observe"

print(choose({"holding": False, "visible": True}))
```

逐行理解：`def` 定义函数；参数 `state` 是输入；`if` 先检查是否已经持物，避免重复抓取；`return` 返回下一步意图，不代表物理动作已经执行。把这段保存为项目根目录的 `hello.py` 并运行 `python hello.py`，应输出 `pick`。实验 `labs.run 00` 则会同时打印修改前后的 `pick`、`place`。

列表与循环让我们执行多个步骤：

```python
plan = ["observe", "pick", "place", "verify"]
for index, skill in enumerate(plan, start=1):
    print(index, skill)
```

这只是打印步骤，没有真的调用机器人。下一课把打印替换成受控执行，再下一课让反馈改变列表。

## 0.4 从 Python 字典到 JSON

模型、HTTP 接口和 MCP 常用 JSON 交换数据。Python dict 和 JSON 文本不是一回事：Python 用 `True`、`None`，JSON 用 `true`、`null`。不要自己用字符串替换。

```python
import json
request = {"skill": "pick", "arguments": {"object_id": "bottle"}}
wire = json.dumps(request, ensure_ascii=False)
print(wire)
print(json.loads(wire)["arguments"]["object_id"])
```

序列化把对象转换为文本，反序列化把文本恢复为对象。后续 Gateway 还需要检查字段类型、技能是否存在、参数是否有效。JSON 可解析并不意味着请求应该执行。

## 0.5 认识项目与运行结果

```text
robot_agent/core.py       世界、技能目录、验证、执行循环
robot_agent/policies.py   固定计划、消息协作、可选模型接口
robot_agent/memory.py     SQLite 记忆和上下文构建
robot_agent/rl.py         CPU 学习实验
labs/run.py              每课一个可独立执行的实验函数
examples/                工作流、轨迹和训练记录
extras/                  二维机械臂与 Studio 独立项目
```

```bash
python -m robot_agent.cli run --scenario normal --out examples/my_trace.json
```

终端打印 JSON，文件中也保存同一份报告。正常状态 `status=success`、`steps=8`；`initial` 是初始状态，`trace` 是逐步请求与结果，`evaluation` 是最终独立验收状态。浏览器打开 `docs/household.html` 可以观察已预生成的轨迹；它不会自动读取刚刚导出的 JSON，也不是实时物理仿真。

## 0.6 常见问题与自查

| 现象 | 原因及处理 |
|---|---|
| python not found | 安装 Python、检查 PATH 或使用 py/python3 |
| No module named robot_agent | 回到包含 README.md 的根目录 |
| SyntaxError | 不要在 `>>>` 中输入 shell 命令，检查引号与缩进 |
| 输出很长 | 使用 `--out` 保存文件，在编辑器中折叠 JSON |
| 网页没有变化 | 网页是录制数据；修改核心代码后执行 `python scripts/build_demo.py` |

练习 A：把示例中 `visible` 改为 False、holding 改为 False，预测输出。答案：observe。
练习 B：把 holding 和 visible 同时设为 True，为什么输出 place？答案：持物条件优先，避免抓取第二件物体。
练习 C：将正常任务的 `--max-steps` 改成 2。答案：输出 budget_exhausted；步骤预算耗尽不是任务完成。

**本课交付**：一份 hello.py、一份正常任务 trace、一段用自己的话解释“选择动作”和“执行动作”的区别。无需把全部代码背下来。

---

[课程首页](../../README.md) · [实验入口](../../labs/run.py) · [下一章](01-embodied-agent.md)
