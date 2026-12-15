# 11 · 综合交付

<!-- title_en: Capstone -->
<!-- stage_zh: Part 06 · 前沿与综合 -->
<!-- stage_en: Part 06 · Research & Frontier -->
<!-- demo: checklist -->
<!-- scenario: normal -->
<!-- mode: react -->

## 中文

交付一个可靠的取水 Agent，而不是一份演示文稿。正常情景和可恢复故障要完成。缺证据不能算成功。四种安全状态必须零运动。

建议带着这些材料收尾：一条轨迹、一份测试结果、一张四层结构图、一段失败复盘。先改流程、合同和记忆，再考虑模型权重。Evaluator 和安全检查放在改进循环外面。

参考分值：任务闭环 30，合同与安全 20，失败恢复 20，日志与评测 15，可复现说明 15。

## English

Ship a fetch agent that holds up, not a slide deck. Normal and recoverable cases finish. Missing evidence is not success. The four safety states produce no motion.

Close the project with a trace, a test report, the four-layer diagram and a short failure review. Change the flow, the contracts and the memory before touching model weights. The evaluator and the safety checks stay outside the improvement loop.

A usable score split: task loop 30, contracts and safety 20, recovery 20, logs and evaluation 15, reproducibility 15.

## 代码

```python
# Pass: success on normal, slip, missing evidence, stale evidence, empty fridge.
# Pass: help with no motion on low battery, e-stop, collision, offline.
# Pass: help when the object is absent.
```

```bash
python -m unittest discover -s tests -v
python -m robot_agent.cli benchmark
```
