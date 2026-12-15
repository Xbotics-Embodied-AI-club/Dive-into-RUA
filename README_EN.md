# Dive into RUA (Robot Use Agent)

Get a bottle from the fridge to the living-room table.

The gripper slips once. A plan written in advance stops there. An agent that looks again observes, picks the bottle up, sets it down, and proves the task with evidence. All thirteen lessons hang on that one bottle.

![A robot carries a bottle from an open fridge toward the living room](docs/assets/banner.jpg)

[Read it and watch it run](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/) · [中文](README.md)

No GPU, no API key, and no physical robot.

---

## Contents

1. [Project overview](#01-project-overview)
2. [Quick start](#02-quick-start)
3. [Course design and learning path](#03-course-design-and-learning-path)
4. [Full syllabus](#04-full-syllabus)
5. [Unified architecture](#05-unified-architecture)
6. [Core projects](#06-core-projects)
7. [Agentic RL and continual learning](#07-agentic-rl-and-continual-learning)
8. [Frontier and open source](#08-frontier-and-open-source)
9. [Repository layout](#09-repository-layout)
10. [Install and run](#10-install-and-run)
11. [30-day study plan](#11-30-day-study-plan)
12. [Evaluation and quality](#12-evaluation-and-quality)
13. [Roadmap](#13-roadmap)
14. [Community and contributing](#14-community-and-contributing)

---

## 01 Project overview

### Positioning

**Dive into RUA** is an embodied-agent course that runs in the browser and on your machine. One task—fetch water from the fridge to the table—ties together **Model + Harness + Skills + Runtime** as reproducible experiments, not slide-only theory.

The main line is a symbolic simulator (rooms, fridge, state versions, independent acceptance). No motors. `extras/` adds a planar-arm Lab and a visual Studio as physical and low-code extensions of the same ideas.

### Learning goals

By the end you should be able to:

- Separate a chatbot from an agent, and name what each of the four layers owns
- Compare a fixed plan with ReAct under faults such as a slipped grasp
- Define “done” with skill contracts and independent evidence, and “no motion” under safety stops
- Build workflows, multi-agent messages, and memory search while keeping the Gateway as the only executor
- Run tabular policy learning on CPU (imitation → group-normalized advantage) and wire reward to acceptance
- Map frontier papers back to a concrete lesson layer instead of trend talk

### Who it is for

| Audience | Fit | Notes |
|---|---|---|
| Students / engineers past Python basics | Main track | Dict as state, function as decision is enough |
| Robotics / embodied beginners | Main track | Build an agent systems view before real robots or VLAs |
| Agent / LLM builders who need the “body” side | Main track | Harness, evidence, budgets, protocols transfer |
| People with sim / arm experience who need decision + eval | Main + extras | Lab / Studio add planar kinematics and workflow editing |
| Demo-only readers | Browse | Online Demo or local `docs/index.html` |

**Not required** for the main track: GPU, cloud API, real robot, ROS, MuJoCo. Optional LLM / MCP / training stacks are under [Install and run](#10-install-and-run).

---

## 02 Quick start

### Web demo (best first step)

Open the [course site](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/). Pick a lesson on the left; text sits above the live run. Jump by hash: lab [`#home`](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#home), lessons [`#00`](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#00) … [`#12`](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#12). Locally open `docs/index.html` with the same hashes.

### The route goes wrong

![Six beats: living room, fridge, look, slip, look again, place](docs/assets/route.jpg)

At step 4 the bottle hits the floor. The old observation expires; the gateway refuses a pick that relies on it. The reactive policy spends two extra steps and finishes. The fixed plan walks the original list, then asks for help.

### One local command

```bash
# Python 3.10+, repo root, no third-party deps
python -m robot_agent.cli run --scenario slip
python -m unittest discover -s tests -v
```

Use `py -3` on Windows or `python3` on macOS/Linux if needed.

Expect: `slip` + default ReAct ≈ 10 steps `status=success`; 11 tests pass.

### Simulation GIF / extensions

The main line is a symbolic state machine plus page playback, not video rendering. For a visible arm:

| Asset | Path | Notes |
|---|---|---|
| Planar recovery GIF | `extras/robot-agent-lab-github/docs/assets/demo.gif` | Slip → re-observe → replan → sort done |
| Lab dashboard | `extras/robot-agent-lab-github/docs/index.html` | Offline replay of real Python traces |
| Studio live sim | `extras/robot-agent-studio` | Local server, drag nodes, run workflows |

---

## 03 Course design and learning path

Three stages: **Basics → Practice → Frontier (with advanced labs)**.

```text
Basics (00–03)      State, agent, ReAct vs plan, contracts, safety stops
      ↓
Practice (04–09)    Workflows, multi-agent, memory, context budget, MCP, benchmarks
      ↓
Advanced / frontier (10–12)  Policy learning, capstone, paper mapping
```

| Stage | Lessons | Focus |
|---|---|---|
| Basics | 00–03 | Finish fetch; four layers; two policies; evidence as done |
| Practice | 04–09 | Sequences; multi-agent proposes only; memory and budget; protocol and tables |
| Advanced / frontier | 10–12 | Reward ↔ acceptance; ship a testable agent; map papers back |

Extras are outside the lesson numbers: finish the symbolic loop, then Lab, then Studio.

---

## 04 Full syllabus

| Lesson | Stage | Topics | Lab / demo | Level |
|---|---|---|---|---|
| [00 Environment and Python](lessons/00-start.md) · [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#00) | Basics | Dict = state, function = decision | `run --scenario normal`, ~8 steps | ★☆☆ |
| [01 Agents and embodied models](lessons/01-agent.md) · [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#01) | Basics | Chat vs agent; four layers | `empty-fridge` → storage | ★☆☆ |
| [02 ReAct and a fixed plan](lessons/02-loop.md) · [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#02) | Basics | Closed loop vs open list | `slip`: ReAct succeeds / Plan needs help | ★★☆ |
| [03 Skill contracts and acceptance](lessons/03-harness.md) · [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#03) | Basics | Pre/post, evidence, e-stop | No evidence → no `finish`; low battery → no motion | ★★☆ |
| [04 Workflows](lessons/04-workflow.md) · [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#04) | Practice | Skill sequences and verify | Drop verify → task incomplete | ★★☆ |
| [05 Multi-agent teams](lessons/05-frameworks.md) · [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#05) | Practice | Observer / Planner / Reviewer | Three messages/step; Gateway executes | ★★☆ |
| [06 Memory](lessons/06-memory.md) · [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#06) | Practice | Store and retrieve failures | Query `grasp missed` | ★★☆ |
| [07 Context](lessons/07-context.md) · [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#07) | Practice | Goal / state / rule budget | Overflow raises; never silent delete | ★★☆ |
| [08 MCP and protocols](lessons/08-protocol.md) · [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#08) | Practice | Capability exchange and `call_skill` | Tool calls still through Gateway | ★★★ |
| [09 Simulation and evaluation](lessons/09-simulation.md) · [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#09) | Practice | Ten scenarios × two policies | `cli benchmark`; safety refuse ≠ skill fail | ★★☆ |
| [10 Policy learning](lessons/10-rl.md) · [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#10) | Advanced | Imitation + group-advantage REINFORCE | Random 0% → BC 63% → learned 92% (not full GRPO) | ★★★ |
| [11 Capstone](lessons/11-capstone.md) · [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#11) | Advanced | Recoverable success + zero-motion safety | Tests + benchmark as acceptance | ★★★ |
| [12 Frontier reading](lessons/12-frontier.md) · [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/#12) | Frontier | Map papers/frameworks back | Last column points to lessons 01–11 | ★★☆ |

Bilingual lesson text lives in `lessons/*.md`.

---

## 05 Unified architecture

![Four layers: Cognition, Harness, Skill, Runtime](docs/assets/layers.jpg)

| Layer | In this repo | Role |
|---|---|---|
| **Model / Cognition** | `policies.py` (ReAct / Plan / Team / optional LLM) | Propose the next skill and args only |
| **Harness** | Gateway, budgets, independent evaluator | May it run? Is evidence enough? Is safety clear? |
| **Skills** | `CATALOG` navigate / observe / pick / place / verify / finish / help | One action with preconditions and success criteria |
| **Runtime** | `World` | Rooms, fridge, grip, versions; no motors |

Upper layers propose; the middle adjudicates; the bottom executes. A chat model must not bypass the Gateway. Acceptance comes from independent sensing semantics (`sense_evidence`), not model self-report.

Optional: `advanced/mcp_server.py`, `LLMPolicy` + `.env.example`, and planar / workflow runtimes in extras.

---

## 06 Core projects

| Project | Path | What you practice |
|---|---|---|
| **Home water fetch (main)** | `robot_agent/` + `lessons/` + `docs/` | Ten scenarios, contracts, memory, eval, tabular RL |
| **Planar arm Lab** | `extras/robot-agent-lab-github/` | Plan / ReAct / Hybrid; slip injection; traces and GIF |
| **Robot Agent Studio** | `extras/robot-agent-studio/` | Visual graphs, branches and retries, HTTP / MCP hooks |
| **RUA course itself** | Repo root | One course + one testable runtime |

Suggested order: main 00–09 → 10–11 → (optional) Lab → Studio → lesson 12.

Lab:

```bash
cd extras/robot-agent-lab-github
python main.py --backend planar --mode hybrid --slip --out trace.json
python evaluate.py
```

Studio:

```bash
cd extras/robot-agent-studio
python -m studio.server
# open http://127.0.0.1:8765
```

---

## 07 Agentic RL and continual learning

Lesson 10 shows an agentic learning loop on a **CPU tabular policy**, deliberately not full GRPO:

1. **Reward**: −0.02 per step; −0.1 more on invalid calls; +1 on independent acceptance (no reward for empty observes)
2. **Data**: behavior-clone the rule expert, then normalize advantage inside each group (default 4 rollouts)
3. **Update**: REINFORCE on a softmax; no ratio clip, no reference-policy KL
4. **Fixed-seed results** (`examples/training.json`): random 0% → BC 63% → RL 92% → greedy 100%

```bash
python -m robot_agent.cli train --groups 400 --out examples/my_training.json
```

Optional: `advanced/export_sft.py`, `advanced/train_sft.py` (install from `advanced/requirements.txt` as needed). Numbers do not transfer to large models or real robots.

Continual learning here means **trace → memory → benchmark → change contracts/flow/policy → benchmark again**, with evaluator and safety outside the improvement loop (lesson 11).

---

## 08 Frontier and open source

Lesson 12 is a reading list, not a reproduction claim. Two lines are meeting: a harness outside the model orchestrates a frozen or trainable VLA; history, subgoals, and world models move inside—**permission, independent acceptance, and hard stop still belong to the system**.

| Theme | Entry points | Lesson |
|---|---|---|
| Affordances and feedback | SayCan / Inner Monologue | 02 |
| Hierarchical scenes, failure summaries | SayPlan / REFLECT | 06 |
| Code composing robot APIs | Code as Policies | 04 |
| High/low levels, subgoals | Hi Robot / π0.7 | 01 |
| Spatiotemporal / in-model memory | ReMEmbR, RoboMemory, MemoryVLA | 06 |
| Multi-turn RL / training infra | Planner-R1, SimpleVLA-RL, RLinf | 10 |
| On-robot learning with intervention | HIL-SERL | 11 |
| Orchestration, evidence, frozen low level | Hi-VLA, Harness VLA | 03 |
| Runtime and MCP harness | PhyAgentOS, OpenETA | 08 |
| Long visual context | LongContextVLA | 07 |

Course lineage: HelloAgents and [Xbotics Handbook, lecture 19](https://xbotics-embodied-ai-club.github.io/Xbotics-Embodied-AI-Handbook/part6-agent-world-model/19-embodied-agent.html). Full table: [lessons/12-frontier.md](lessons/12-frontier.md).

---

## 09 Repository layout

```text
Robot-Agent-Course/
├── README.md / README_EN.md
├── lessons/                     # Lessons 00–12 (bilingual)
├── robot_agent/                 # World / Gateway / policies / memory / RL / CLI
├── docs/                        # Course site + sim frontend (GitHub Pages)
├── tests/                       # Course unit tests
├── examples/                    # benchmark, workflow, training, SFT samples
├── scripts/                     # Demo / site build, sim checks
├── advanced/                    # Optional MCP, SFT export/train
├── extras/
│   ├── robot-agent-lab-github/  # Planar Lab
│   └── robot-agent-studio/      # Visual Studio
└── .github/workflows/           # CI + Pages
```

| Kind | Paths |
|---|---|
| Tutorials | `lessons/`, `docs/`, extras `docs/tutorial.md` |
| Source | `robot_agent/`, `advanced/`, `extras/*/…` |
| Tests | `tests/`, extras tests |
| Experiment assets | `examples/`, `docs/demo-data.js`, extras examples and GIFs |

---

## 10 Install and run

### Baseline (required)

- Python **3.10+**
- Run commands from the **repo root**
- Main track needs **stdlib only**

```bash
python -m robot_agent.cli run --scenario normal
python -m robot_agent.cli run --scenario slip --mode plan
python -m robot_agent.cli run --scenario slip --mode react
python -m robot_agent.cli benchmark
python -m unittest discover -s tests -v
```

Subcommands: `run` / `train` / `memory` / `benchmark` / `contracts` / `context`. Scenarios: `normal`, `slip`, `missing-evidence`, `stale-evidence`, `low-battery`, `estop`, `collision`, `offline`, `empty-fridge`, `missing-object`.

### Optional

| Need | How |
|---|---|
| Optional LLM policy | `.env.example` (`LLM_*`); inject as env vars; never commit secrets |
| MCP / training stack | `advanced/requirements.txt`; install only what you use |
| Lab GIF | `pip install Pillow`, then `python render.py trace.json demo.gif` in Lab |
| Studio | Stdlib HTTP server; see `docs/integration.md` for third-party hooks |

### FAQ

| Symptom | Fix |
|---|---|
| No `python` | Windows: `py -3`; macOS/Linux: `python3` |
| `ModuleNotFoundError: robot_agent` | Stay at repo root, not under `extras/` |
| Plan fails on `slip` | Expected; use `--mode react` or lesson 02 |
| Real robot / GPU training | Out of main scope; read lessons 11–12 boundaries first |
| Pages ≠ local | Trust `docs/`; CI runs `scripts/build_site.py` |

Symbolic simulation does **not** connect to hardware. Safety scenarios teach stops; they are not industrial functional-safety certification.

---

## 11 30-day study plan

About 1–2 hours per day; compress or stretch by week.

| Phase | Days | Goal | Homework |
|---|---|---|---|
| Week 1 · Basics | D1–D2 | Setup + lessons 00–01 | Run `normal`; sketch the four layers |
| | D3–D4 | Lessons 02–03 | Compare plan/react on `slip`; draft a “no evidence → no finish” test |
| | D5–D7 | Review | Hand-run `empty-fridge`, `estop`, `low-battery` |
| Week 2 · Practice A | D8–D10 | Lessons 04–05 | Edit `examples/workflow.json`; read team messages |
| | D11–D14 | Lessons 06–07 | Build a memory DB; hit the context budget on purpose |
| Week 3 · Practice B | D15–D17 | Lessons 08–09 | Skim optional MCP path; interpret your own `benchmark` dump |
| | D18–D21 | Extras (optional) | Lab three modes + slip, or Studio export of a custom graph |
| Week 4 · Capstone | D22–D25 | Lessons 10–11 | Run `train`; compare to `examples/training.json`; keep traces and test output |
| | D26–D28 | Lesson 12 | Deep-read 2–3 papers; map each to a layer/lesson |
| | D29–D30 | **Graduation project** | Below |

### Graduation project (lesson 11 bar)

Ship a “reliable fetch agent” pack:

1. One successful recovery trace (e.g. `slip`) and one zero-motion safety trace (e.g. `estop`)
2. `unittest` and `benchmark` results
3. A four-layer diagram
4. A short failure review: change flow / contracts / memory before weights

Score split: task loop 30 · contracts and safety 20 · recovery 20 · logs and evaluation 15 · reproducibility 15.

---

## 12 Evaluation and quality

### Automated (main track)

- 11 unit tests (budget, stale observation, safety stops, memory, training advantage, plan vs react, …) — see `examples/test-results.txt`
- CI on Python 3.10 / 3.12: tests, `benchmark`, demo/site build, `check_sim.js`
- Training sample: `examples/training.json` (tabular group-normalized REINFORCE, **not** full GRPO)

### Capability boundary

| Supports claims about | Does not support |
|---|---|
| Contracts, evidence, Gateway under fault modes | Real-robot grasp rates or force control |
| Policy contrast and tabular RL trends in symbols | The same numbers for LLMs / VLAs |
| Teaching semantics of zero motion | Functional-safety product certification |
| Site and CLI consistency (build scripts) | Live LLM calls inside the browser by default |

Treat safety refusals and help-stops as distinct from capability failures (lesson 09).

---

## 13 Roadmap

Done:

- [x] Symbolic home-fetch runtime + thirteen-lesson site
- [x] Contracts / evidence / safety scenarios and benchmark
- [x] Memory, context budget, workflow and multi-agent demos
- [x] CPU tabular policy learning and test gate
- [x] Extras: planar Lab and Studio

Planned / welcome:

- [ ] Closer metric alignment across main, Lab, and Studio
- [ ] Clearer optional LLM vs rule trace comparison (still offline by default)
- [ ] Living lesson-12 reading list with mappings (no unverified “reproduced” claims)
- [ ] LICENSE and contribution templates
- [ ] Optional richer exports for external trainers without diluting the teaching core

Hardware loops, full GRPO/VLA training, industrial safety stacks are **out of default scope**.

---

## 14 Community and contributing

### How to contribute

- Fix lesson typos, keep EN/ZH aligned, improve example interpretation
- New tests or scenarios must not bypass independent acceptance or safety zero-motion
- Extras fixes: PR in the subfolder and note impact on main lesson numbers
- Frontier links: include “read for” and “maps to lesson”

Before a PR:

```bash
python -m unittest discover -s tests -v
python -m robot_agent.cli benchmark
```

### Talk

- Course and handbook: [Dive into RUA](https://xbotics-embodied-ai-club.github.io/Dive-into-RUA/) · [Xbotics Handbook, lecture 19](https://xbotics-embodied-ai-club.github.io/Xbotics-Embodied-AI-Handbook/part6-agent-world-model/19-embodied-agent.html)
- Issues / Discussions for repro and course questions

### Acknowledgments

Thanks to HelloAgents, the Xbotics embodied-AI club, and authors of the cited open work. This course is a teaching distillate and runnable miniature, not an endorsement that those papers are reproduced here.

### License

If no `LICENSE` file is present yet, confirm terms with maintainers before redistribution. **Local teaching and experiments** are the assumed default. Extras may state their own terms. SPDX license PRs are welcome.

---

Symbolic simulation. It does not connect to hardware. Get the bottle right under contracts and evidence first; then grow the world.
