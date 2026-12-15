# Dive into RUA (Robot use agent)

Get a bottle from the fridge to the living-room table.

The gripper slips once. A plan written in advance stops there. An agent that looks again observes, picks the bottle up, sets it down, and proves the task with evidence. All thirteen lessons hang on that one bottle.

![A robot carries a bottle from an open fridge toward the living room](docs/assets/banner.jpg)

[Read it and watch it run](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/) · [中文](README.md)

No GPU, no API key, and no physical robot.

## The route goes wrong

![Six beats: living room, fridge, look, slip, look again, place](docs/assets/route.jpg)

At step 4 the bottle hits the floor. The old observation expires, and the gateway refuses a pick that relies on it. The reactive policy spends two extra steps and finishes. The fixed plan keeps walking the original list, then asks for help.

## Who decides

![Four layers: Cognition, Harness, Skill, Runtime](docs/assets/layers.jpg)

The top layer only proposes the next skill. The middle two decide whether that skill may run, and which skill it is. The bottom is a symbolic world: rooms, a fridge, and a state version. No motors.

## What each lesson covers

On the site, choose a lesson in the left column. The text sits above the live run. You can also jump by changing the hash: the lab is [`#home`](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#home), and the lessons are [`#00`](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#00) through [`#12`](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#12). Open `docs/index.html` locally and the same hashes work.

| Lesson | What it teaches | Open |
|---|---|---|
| 00 Environment and Python | A dict is state and a function is a decision. A normal fetch finishes in 8 steps. | [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#00) · [Text](lessons/00-start.md) |
| 01 Agents and embodied models | A chatbot answers. An agent calls tools. The four layers each own one job. An empty fridge sends the robot to storage. | [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#01) · [Text](lessons/01-agent.md) |
| 02 ReAct and a fixed plan | A slipped grasp expires the old observation. The reactive policy finishes in 10 steps. The fixed plan ends by asking for help. | [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#02) · [Text](lessons/02-loop.md) |
| 03 Skill contracts and acceptance | Placing the bottle is not finishing. Without fresh evidence, `finish` is refused. E-stop and low battery allow no motion. | [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#03) · [Text](lessons/03-harness.md) |
| 04 Workflows | Skills run as one ordered list. Delete verify and the task does not complete. | [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#04) · [Text](lessons/04-workflow.md) |
| 05 Multi-agent teams | Observer, Planner and Reviewer exchange three messages each step. The gateway is still the only part that may execute. | [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#05) · [Text](lessons/05-frameworks.md) |
| 06 Memory | A slip is stored and found with the query “grasp missed”. One failure is a candidate lesson, not a physical law. | [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#06) · [Text](lessons/06-memory.md) |
| 07 Context | The goal, the state and the rules must stay. If they do not fit the budget, the builder raises instead of deleting them. | [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#07) · [Text](lessons/07-context.md) |
| 08 MCP and protocols | The model asks for a tool. The protocol exchanges capabilities. `call_skill` still goes through the gateway. | [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#08) · [Text](lessons/08-protocol.md) |
| 09 Simulation and evaluation | Ten scenarios and two policies, scored on the page. A safety refusal is not a capability failure. | [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#09) · [Text](lessons/09-simulation.md) |
| 10 Policy learning | Imitate the expert, then update from the advantage inside each group. Random 0%, imitation 63%, learned 92%. Not full GRPO. | [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#10) · [Text](lessons/10-rl.md) |
| 11 Capstone | Recoverable tasks finish. Missing evidence is not success. The four safety states produce no motion. | [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#11) · [Text](lessons/11-capstone.md) |
| 12 Frontier reading | A paper table. The last column points back to one of the lessons above. | [Site](https://xbotics-embodied-ai-club.github.io/Dive-into-Embodied-Agents/#12) · [Text](lessons/12-frontier.md) |

## On your machine

```bash
python -m robot_agent.cli run --scenario slip
python -m unittest discover -s tests -v
```

`docs/index.html` is the same site. `lessons/` is the bilingual text. `robot_agent/` is the runtime. `extras/` still has the earlier planar arm and the workflow canvas. Open those on their own.

Symbolic simulation. It does not connect to hardware.
