# Agent2Robot: Hands-on Robot-Use Agent

**From Agent Fundamentals to Robot-Use Intelligence**

An beginner-friendly open course that bridges AI Agent Engineering and Robotics Engineering. Start from LLM agents, learn how a general agent perceives, understands, and uses a robot, and build embodied agents with planning, reliable execution, recovery, and continual learning.

**Motto: Think · Act · Verify · Remember · Learn**

![A robot carries a bottle from an open fridge toward the living room](docs/assets/banner.jpg)

[Read it and watch it run](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/) · [中文](README.md) · [Curriculum outline](curriculum/OUTLINE.md)

**v0.2** ships 14 runnable lessons, light simulation, harness, memory/context, Studio, and CPU policy learning. The planned ~23-chapter curriculum is in the outline; items not marked delivered are not claimed as implemented.

No GPU, API key, or real robot for the main track. ROS / MuJoCo not required.

---

## Contents

1. [Project overview](#01-project-overview)
2. [Quick start](#02-quick-start)
3. [Course design and learning path](#03-course-design-and-learning-path)
4. [Full syllabus](#04-full-syllabus)
5. [Repository layout](#05-repository-layout)
6. [Install and run](#06-install-and-run)
7. [30-day study plan](#07-30-day-study-plan)
8. [Evaluation and quality](#08-evaluation-and-quality)
9. [Roadmap](#09-roadmap)
10. [Community and contributing](#10-community-and-contributing)

---

## 01 Project overview

### Positioning

Tasks such as “fridge → table” turn **Model + Harness + Skills + Runtime** into experiments: policies propose, the Gateway adjudicates, the Evaluator trusts independent evidence only. Models must not bypass the execution layer to drive motors.

### Three pillars

1. **Robot Agent Harness Engineering** — contracts, gateway, evidence, safety, budgets  
2. **Robot-Use Agent Engineering** — how a general model uses a robot (workflows / Studio; VLA routes reserved)  
3. **Robot Agent Evaluation & Learning** — evaluation, rollouts, reward, policy improvement  

### Who it is for

Embodied-AI beginners, students and researchers; LLM-agent builders moving to robots; robotics engineers who need harness and planning; open-source learners interested in VLA and agentic RL.

---

## 02 Quick start

### Web demo

Open the [course site](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/). Lab [`#home`](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#home), lessons [`#00`](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#00) … [`#12`](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#12). Or open `docs/index.html` locally.

### The route goes wrong

![Six beats: living room, fridge, look, slip, look again, place](docs/assets/route.jpg)

At step 4 the bottle drops. Stale observations are refused. Reactive finishes; the fixed plan ends in help.

### One local command

```bash
python -m robot_agent.cli run --scenario slip
python -m unittest discover -s tests -v
```

### Stage projects

| Project | Path | One line |
|---|---|---|
| Hello Robot Agent | [projects/01-hello-robot-agent](projects/01-hello-robot-agent/) | Minimal agent loop |
| Robot Skill Lab | [projects/02-robot-skill-lab](projects/02-robot-skill-lab/) | Planar sort + GIF |
| Robot Harness Lab | [projects/03-robot-harness-lab](projects/03-robot-harness-lab/) | Fetch contracts |
| Robot-Use Agent Studio | [projects/04-robot-use-agent-studio](projects/04-robot-use-agent-studio/) | Visual workflows |
| Embodied Agent RL Lab | [projects/05-embodied-agent-rl-lab](projects/05-embodied-agent-rl-lab/) | CPU policy learning |
| Personal Robot Agent | [projects/06-personal-robot-agent](projects/06-personal-robot-agent/) | Capstone checklist |

---

## 03 Course design and learning path

```text
Part 01 Agent Fundamentals     Hello Robot Agent (lessons 00–02)
Part 02 Robot Fundamentals     Robot Skill Lab (planar project)
Part 03 Harness Engineering    Robot Harness Lab (03, 05–09)
Part 04 Robot-Use Agent        Studio + workflows (04)
Part 05 Learning               Embodied Agent RL Lab (10)
Part 06 Research & Frontier    Personal Robot Agent (11–12)
```

See [curriculum/OUTLINE.md](curriculum/OUTLINE.md) for delivered vs planned chapters.

---

## 04 Full syllabus

| Lesson | Part | Topics | Lab | Level |
|---|---|---|---|---|
| [00 Environment and Python](lessons/00-start.md) · [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#00) | 01 | Dict = state | `normal` | ★☆☆ |
| [01 Agents and embodied models](lessons/01-agent.md) · [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#01) | 01 | Chat vs agent; four layers | `empty-fridge` | ★☆☆ |
| [02 ReAct and a fixed plan](lessons/02-loop.md) · [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#02) | 01 | Closed vs open loop | `slip` | ★★☆ |
| [03 Skill contracts and acceptance](lessons/03-harness.md) · [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#03) | 03 | Contracts, evidence, e-stop | `contracts` | ★★☆ |
| [04 Workflows](lessons/04-workflow.md) · [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#04) | 04 | Sequences and verify | workflow JSON | ★★☆ |
| [05 Multi-agent teams](lessons/05-frameworks.md) · [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#05) | 03 | Observer/Planner/Reviewer | `--mode team` | ★★☆ |
| [06 Memory](lessons/06-memory.md) · [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#06) | 03 | Store and retrieve | memory CLI | ★★☆ |
| [07 Context](lessons/07-context.md) · [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#07) | 03 | Budget and safety fields | `context` | ★★☆ |
| [08 MCP and protocols](lessons/08-protocol.md) · [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#08) | 03 | Capabilities via Gateway | optional MCP | ★★★ |
| [09 Simulation and evaluation](lessons/09-simulation.md) · [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#09) | 03 | Ten scenarios × two policies | `benchmark` | ★★☆ |
| [10 Policy learning](lessons/10-rl.md) · [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#10) | 05 | BC + group-advantage REINFORCE | `train` | ★★★ |
| [11 Capstone](lessons/11-capstone.md) · [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#11) | 06 | Recovery + zero-motion safety | tests | ★★★ |
| [12 Frontier reading](lessons/12-frontier.md) · [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#12) | 06 | Map papers back | reading table | ★★☆ |

---

## 05 Repository layout

```text
Agent2Robot/
├── curriculum/OUTLINE.md
├── lessons/                     # v0.2 lessons 00–12
├── robot_agent/                 # Harness Lab runtime
├── projects/01…06-…             # Six stage projects
├── docs/ · tests/ · examples/ · scripts/ · advanced/
└── .github/workflows/
```

---

## 06 Install and run

```bash
python -m robot_agent.cli run --scenario normal
python -m robot_agent.cli run --scenario slip --mode react
python -m robot_agent.cli benchmark
python -m unittest discover -s tests -v
```

```bash
cd projects/02-robot-skill-lab
python main.py --backend planar --mode hybrid --slip --out trace.json

cd projects/04-robot-use-agent-studio
python -m studio.server
```

Optional LLM via `.env.example`; MCP/training via `advanced/requirements.txt`. Symbolic simulation does not connect to hardware.

---

## 07 30-day study plan

| Phase | Days | Focus |
|---|---|---|
| Part 01 | D1–D7 | Lessons 00–02 |
| Part 02 | D8–D11 | Skill Lab modes + slip |
| Part 03 | D12–D20 | Lessons 03, 05–09 |
| Part 04 | D21–D23 | Lesson 04 + Studio |
| Part 05 | D24–D26 | `train` vs `examples/training.json` |
| Part 06 | D27–D30 | Capstone checklist |

---

## 08 Evaluation and quality

11 unit tests · CI on 3.10/3.12 · training sample random 0% → BC 63% → RL 92% (tabular; **not** full GRPO). Safety refusals are not capability failures.

---

## 09 Roadmap

**v0.2 done:** 14 lessons, symbolic harness, memory/context, Skill Lab, Studio, CPU learning, Pages.

**Next:** ~23 chapters, robot fundamentals chapters, live tool-calling, spatial grounding, Code as Policy, optional MuJoCo, hybrid VLA behind harness, unified eval, living paper index.

---

## 10 Community and contributing

Do not bypass independent acceptance or safety zero-motion. Mark outline rows when chapters move from planned to delivered. Before PRs: tests + `benchmark`.

Site: [Dive-into-RUA Pages](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/). Thanks to HelloAgents, Xbotics, and cited open work—this is a teaching distillate, not a reproduction claim.

---

Symbolic simulation. No hardware.
