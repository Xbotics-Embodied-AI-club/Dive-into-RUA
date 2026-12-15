# Dive into Embodied Agents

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

## Thirteen lessons

| | |
|---|---|
| 00–03 | Run the first program, separate the four layers, compare the two policies, see why finish is refused without evidence |
| 04–09 | Edit a workflow, watch three roles pass messages, retrieve one failure, and hit a context budget |
| 10–12 | Watch a CPU policy move from 0% to 92%, ship the fetch agent, then go read the papers |

Random 0%, imitating the expert 63%, after learning 92%. That is group-normalized REINFORCE, not full GRPO, and not a real-robot score.

## On your machine

```bash
python -m robot_agent.cli run --scenario slip
python -m unittest discover -s tests -v
```

`docs/index.html` is the same site. `lessons/` is the bilingual text. `robot_agent/` is the runtime. `extras/` still has the earlier planar arm and the workflow canvas. Open those on their own.

Symbolic simulation. It does not connect to hardware.
