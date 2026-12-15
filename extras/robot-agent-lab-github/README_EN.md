# Robot Agent Lab

A reproducible teaching project for embodied agents: ReAct, static planning, and reflection-driven replanning in a simulated color-sorting task.

![Recorded simulation](docs/assets/demo.gif)

## Quickstart

Requires Python 3.10+. The planar rule baseline has no third-party dependencies or GPU requirement.

```bash
python main.py --mode hybrid --slip --out trace.json
python evaluate.py
python -m unittest -v
```

Open `docs/index.html` locally to replay six recorded episodes. For GitHub Pages, select the main branch and `/docs` as the publishing source in repository settings. The browser viewer replays Python traces rather than running live LLM inference.

| Mode | Normal (20 seeds) | Injected slip (20 seeds) |
|---|---:|---:|
| Plan-and-Solve | 20/20 | 0/20 |
| ReAct | 20/20 | 20/20 |
| Hybrid | 20/20 | 20/20 |

The benchmark is a deterministic rule baseline with randomized initial object positions, idealized kinematics and a one-time injected fault. It is not evidence of real-robot or LLM performance. Optional OpenAI-compatible LLM and PyBullet backends are included; the real API and 3D backend have not been runtime-verified. The project is not intended for direct real-robot use.

See [Chinese README](README.md) and [full tutorial](docs/tutorial.md) for architecture, usage, evaluation and migration plans.
