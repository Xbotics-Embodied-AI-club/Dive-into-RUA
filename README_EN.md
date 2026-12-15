# Dive into Embodied Agents

[中文](README.md) · [English](README_EN.md) · [Read and run in the browser](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/)

One fetch-water task carries the lessons: agent loop, harness, skill contracts, workflows, memory, context and policy learning. The site lets you read every chapter in Chinese or English and run the same rules. No GPU, API key or robot.

```bash
python -m robot_agent.cli run --scenario slip
python -m unittest discover -s tests -v
```

Open `docs/index.html` locally. The core uses the Python standard library only. It is a symbolic simulation and does not connect to hardware. The CPU exercise is group-normalized REINFORCE, not full GRPO.

| Lessons | What you do |
|---|---|
| 00–03 | Python, four layers, ReAct versus a fixed plan, skill contracts |
| 04–09 | Workflows, teams, memory, context, MCP, evaluation |
| 10–12 | Tabular policy learning, the capstone, a reading list |

`robot_agent/` is the runtime. `lessons/` is the bilingual text. `docs/` is the site. `extras/` keeps the earlier planar arm and workflow canvas. Run those on their own.
