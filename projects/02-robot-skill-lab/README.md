<div align="center">

# Robot Skill Lab

### Agent2Robot Part 02 · 从零构建具身智能体 · ReAct / Planning / Reflection

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white) ![Simulation](https://img.shields.io/badge/Simulation-Planar%20%7C%20PyBullet-0D9488) ![Baseline](https://img.shields.io/badge/Baseline-120%20episodes-2563EB) ![GPU](https://img.shields.io/badge/Baseline-no%20GPU%20required-475569)

**一个面向具身智能开发者的可复现教学项目，从机器人技能调用到闭环任务规划、失败恢复与轨迹评测。**

[快速开始](#-快速开始) · [在线演示说明](#-交互演示) · [完整教程](docs/tutorial.md) · [English](README_EN.md)

<img src="docs/assets/demo.gif" width="740" alt="Recorded Python simulation: hybrid agent recovers from an injected slip and sorts four objects" />

*真实二维仿真轨迹回放：抓取滑落 → 重新观测 → 重规划 → 完成分拣。*

</div>

## ✨ 项目亮点

- **三种 Agent Loop**：静态 Plan-and-Solve、闭环 ReAct、融合 Reflection 与 Replanning 的 Hybrid。
- **统一机器人技能**：Observe / Grasp / Place / Finish，结构化参数、前置与后置条件验证。
- **可复现的仿真**：双关节解析逆运动学、关节插值、随机初始位置、一次性滑落故障注入。
- **可选 LLM 接入**：兼容 OpenAI Chat Completions 的接口；默认规则基线无需 API Key。
- **可视化实验台**：浏览器中切换三种模式、故障开关，查看实际运行轨迹、技能调用和结果。

## 🚀 快速开始

Python 3.10+。下载或克隆仓库，进入根目录。二维基线无第三方依赖：

```bash
python main.py --backend planar --mode hybrid --slip --out trace.json
python evaluate.py
python -m unittest -v
```

对比不同决策范式：

```bash
python main.py --mode plan --slip
python main.py --mode react --slip
python main.py --mode hybrid --slip
```

生成 GIF：`python -m pip install Pillow`，然后 `python render.py trace.json demo.gif`。

## 🖥 交互演示

下载仓库后直接双击 `docs/index.html` 即可使用，无需 Python、服务器、API Key 或网络。网页是 **真实 Python 仿真轨迹的离线回放**，而非浏览器现场调用 LLM。支持六种实验配置、单步/播放/暂停、速度调整、技能日志和状态查看。

![交互实验台预览](docs/assets/dashboard.png)

在 GitHub 上发布交互演示：进入仓库 **Settings → Pages → Deploy from a branch → main /docs → Save**。部署成功后打开 GitHub 显示的站点地址。

## 🧠 系统架构

```mermaid
flowchart TD
  G[Language goal] --> P[Planner / ReAct]
  P --> S[Skill Executor]
  S --> V[Schema + Preconditions]
  V --> B[Planar / PyBullet Backend]
  B --> W[World State + Evaluator]
  W -->|Next action| P
  W -->|Failure| R[Reflection + Replanner]
  R --> P
  W -->|Verified success| F[Finish]
  W --> T[Rollout Trace]
```

| 模块 | 文件 | 作用 |
|---|---|---|
| Agent Runtime | `agent.py` | 模型适配、技能执行、规划、重规划 |
| Environment | `sim.py` | 二维运动学与可选三维后端 |
| CLI | `main.py` | 实验入口与轨迹记录 |
| Evaluation | `evaluate.py` | 120 次可复现实验 |
| Tests | `test_agent.py` | 技能参数、任务验证、故障恢复、模拟模型 |
| Replay | `docs/index.html` | 交互演示与实验对比 |
| Trace export | `scripts/build_demo.py` | 从真实 Python 运行重新生成网页数据 |

## 📊 基线实验

20 个随机种子 × 3 种范式 × 2 种故障条件 = 120 次实验。

| 模式 | 正常成功率 | 滑落故障成功率 | 正常平均步数 | 故障平均步数 |
|---|---:|---:|---:|---:|
| Plan-and-Solve | 100% (20/20) | 0% (0/20) | 9 | 1 |
| ReAct | 100% (20/20) | 100% (20/20) | 9 | 10 |
| Hybrid | 100% (20/20) | 100% (20/20) | 9 | 11 |

规则基线、理想化二维运动学、单次人为故障；以上结果验证控制流程，不代表真实 LLM、VLA 或机器人的性能。Hybrid 的额外一步是显式重新观测，并未证明其优于 ReAct。

## 🔌 接入 LLM 与三维仿真

通过环境变量配置 `LLM_BASE_URL`（含供应商所需 API 前缀）、`LLM_MODEL_ID`、`LLM_API_KEY`。不要提交真实密钥。

```bash
python main.py --mode hybrid --llm --slip
python -m pip install pybullet
python main.py --backend bullet --mode hybrid --gui --slip
```

详细环境配置见 [完整教程](docs/tutorial.md)。LLM 接口通过 mock 模型测试，尚未验证真实 API；PyBullet 后端提供源码但尚未实际运行验证，其固定约束模拟理想抓持，并非真实夹爪接触动力学。二维环境使用 oracle state，不包含视觉识别或避障。

## 🗺 Roadmap

- [x] 结构化技能调用、ReAct / Plan / Hybrid
- [x] 故障注入、任务验证、轨迹记录、基线评测
- [x] GitHub Pages 离线轨迹演示
- [ ] PyBullet 后端实际运行验证
- [ ] RGB-D 感知与真实 LLM 实验
- [ ] RoboTwin / OrcaLab 环境适配
- [ ] VLA / RL 技能后端与 Robot Rollout SDK

## 📚 参考

[SayCan](https://say-can.github.io/) · [Inner Monologue](https://innermonologue.github.io/) · [Code as Policies](https://arxiv.org/abs/2209.07753) · [PyBullet](https://github.com/bulletphysics/bullet3) · [RoboTwin](https://github.com/RoboTwin-Platform/RoboTwin)

本项目用于仿真教学，不可直接用于真机控制。正式公开前请维护者确认开源许可证。
