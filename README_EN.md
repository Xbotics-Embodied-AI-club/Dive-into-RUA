# Dive-into-RUA

![Dive-into-RUA](docs/assets/banner.svg)

[简体中文](README.md) · [Course portal](docs/index.html) · [Interactive RUA replay](docs/rua.html)

A beginner-friendly Chinese hands-on curriculum for Robot-Use Agents, from agent fundamentals to robot tools, harness engineering, evaluation, and learning. No hardware, GPU or API key is required for the core labs. The 23 chapters and six milestone projects are written primarily in Chinese.

## Quick start

```bash
python -m labs.run 00
python -m robot_agent.cli run --scenario slip
python -m robot_agent.rua --seed 4 --target blue --slip
python -m robot_agent.benchmark
python -m unittest discover -s tests -v
```

Open `docs/index.html` locally for static chapter pages and recorded traces. The local Studio has its own Python server.

## Curriculum

- Part 1: Agent Fundamentals (00–03)
- Part 2: Robot Fundamentals (04–07)
- Part 3: Agent Harness Engineering (08–11)
- Part 4: Robot-Use Agent (12–15)
- Part 5: Learning & Self-Improvement (16–19)
- Part 6: Frontier & Graduation Project (20–22)

See the [Chinese curriculum table](README.md#四完整课程目录), [six projects](projects/), and the elective [Hands-on RUA](hands-on-rua/README.md) track (OpenRUA → JustRUA → Fast-RUA → PEAR, plus ORA / uni-robot-agent / X-Harness). These are open RUA systems and training stacks mapped into chapters; this repo does not vendor or fully reproduce them. Core runtime, grid tools, synthetic spatial grounding, bounded JSON DSL and analytic macro routing are implemented. The native function-calling adapter is offline-mock tested, not live API tested. CPU policy learning is tabular group-normalized REINFORCE, not LLM GRPO. No real VLA, physics-engine or hardware results are claimed. External LLM, MCP, GPU training and physical simulation remain optional/unverified extensions.

The matched grid benchmark runs 160 rule-policy episodes. Both policies succeed on this toy protocol; macros reduce high-level decisions without reducing primitive calls. See [results](examples/matched_benchmark.json). Twenty-two core tests and 23 lab entrypoints were run locally. Remote CI and GitHub Pages have not yet been deployed.

[Research references](references/README.md) · [Contributing](CONTRIBUTING.md). License selection requires maintainer approval before public release.
