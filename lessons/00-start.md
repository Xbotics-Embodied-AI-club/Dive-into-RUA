# 00 · 环境与 Python

<!-- title_en: Environment and Python -->
<!-- stage_zh: Part 01 · 智能体基础 -->
<!-- stage_en: Part 01 · Agent Fundamentals -->
<!-- demo: hello -->
<!-- scenario: normal -->
<!-- mode: react -->

## 中文

安装 Python 3.10+。在仓库根目录运行实验命令，输出应包含 `status=success`、`steps=8`。

字典是状态，函数是决策。`held` 为假时选 observe，为真时选 place。这一课的策略是规则，环境是符号状态，不需要 GPU。

Windows 没有 `python` 时用 `py -3`，macOS/Linux 用 `python3`。

## English

Install Python 3.10+. From the repo root, the command should print `status=success` and `steps=8`.

A dict is state. A function is a decision: observe when nothing is held, place when it is. The policy here is rules over symbols, so no GPU is required.

Use `py -3` on Windows or `python3` on macOS/Linux when `python` is missing.

## 代码

```python
state = {"room": "living", "held": False}

def choose(state):
    if not state["held"]:
        return "observe"
    return "place"

print(choose(state))
```

```bash
python -m robot_agent.cli run --scenario normal
```
