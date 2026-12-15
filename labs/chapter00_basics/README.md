# Dive-into-RUA · 第00章补充实验

目标：掌握 Python 中与机器人 Agent 直接相关的最少知识。仅使用标准库，Python 3.10+；无需网络、GPU、API Key、机器人。此处机器人是布尔状态模拟，不是物理仿真或 LLM Agent。

教材见 [第00章](../../chapters/part01-agent-fundamentals/00-python.md)。主线入口 `python -m labs.run 00` 保持不变；本目录提供可独立运行的完整状态循环与单元测试。

## 推荐学习资源

| 资源 | 建议内容 |
|---|---|
| [Datawhale 聪明方法学 Python](https://github.com/datawhalechina/learn-python-the-smart-way) | 主教材：基础语法、数据结构、函数、模块 |
| [廖雪峰 Python 教程](https://liaoxuefeng.com/books/python/) | 中文补充：函数、类、异常、文件 |
| [CS50P](https://cs50.harvard.edu/python/) | 函数、条件、循环、异常、单元测试、文件 |
| [Helsinki Python MOOC 2026](https://programming-26.mooc.fi/part-1/) | 补充练习 |
| [Python 官方教程](https://docs.python.org/zh-cn/3/tutorial/) | 查阅控制流、数据结构、模块、输入输出、异常、类 |
| [venv 官方文档](https://docs.python.org/zh-cn/3/library/venv.html) | 虚拟环境 |
| [Pro Git 中文版](https://git-scm.com/book/zh/v2) | 起步、Git 基础 |
| [unittest](https://docs.python.org/zh-cn/3/library/unittest.html) | 自动化测试 |

资源均为外链，不复制第三方教材；免费阅读不等同于允许任意再分发，引用时遵守各自许可。

## 环境检查

在仓库根目录或本目录终端执行：

```bash
python --version
python -m pip --version
git --version
python -m venv .venv
```

Python 3.10 或以上；Git 可选。Windows PowerShell 激活：`.\.venv\Scripts\Activate.ps1`；macOS/Linux：`source .venv/bin/activate`。如果 Windows 禁止激活，可以使用 `.\.venv\Scripts\python.exe` 代替 `python`；不用修改系统安全策略。若系统只有 `py` 或 `python3`，相应替换。实验不用安装第三方包。

## 从最小状态到执行循环

阅读 `robot_basics.py`，依次看 `choose`、`parse_request`、`Robot.execute`、`run`、`main`。

1. **字典**：`state = {'visible': True, 'holding': False, 'placed': False}`；字段描述当前环境。
2. **条件与函数**：`choose(state)` 返回 `pick`；把 holding 改为 True，返回 `place`。函数只选择动作，不改变世界。
3. **JSON 与异常**：`parse_request` 将 JSON 字符串恢复为字典并校验工具名和参数；合法 JSON 不代表可执行请求。
4. **类**：`Robot` 保存自己的状态；`execute` 检查前置条件再更新状态。
5. **循环与停止**：`run` 每次重新选择动作，收到反馈，写入轨迹；达上限停止，不误报成功。
6. **文件与命令行**：`main` 使用 argparse 读取参数，pathlib 写入 JSON 文件。
7. **单元测试**：用 unittest 验证每个环节，而不是只看终端输出。

## 动手验证

在本目录执行：

```bash
python robot_basics.py --scenario normal --out normal.json
python robot_basics.py --scenario slip --out slip.json
python robot_basics.py --scenario missing --max-steps 3 --out missing.json
python -m unittest -v
```

实际结果：normal success 4 步；slip success 6 步（首次抓空后重新观察）；missing budget_exhausted 3 步。10 个测试应全部通过。

## 练习

- 将 `choose` 的 holding 判断与 visible 判断交换，再运行测试，理解动作优先级。恢复代码。
- 将正常任务的 max-steps 改为 2，解释为什么未完成。
- 在 parse_request 中传入不存在的工具和缺少参数的请求，确认均被拒绝。
- 给 Robot 新增 `battery` 字段，设计低电量拒绝运动的规则，并新增测试。此项由学员完成，非当前已实现功能。
- 将正常、失败、预算耗尽三个 JSON 轨迹读入 Python，输出动作次数和失败次数。

## 验收

能解释字典与 JSON 的区别、动作选择与执行的区别；能运行正常/失败/停止三个场景；能修改一个条件并编写测试；提交 Python 源码、轨迹和测试结果。完成后进入第01章。熟悉 Python 的学员可直接进行验收。
