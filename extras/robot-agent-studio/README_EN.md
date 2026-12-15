# Robot Agent Studio

A visual, low-code learning platform for embodied agents. Builds on Robot Agent Lab and demonstrates editable skill graphs, bounded execution, rule-based recovery and a live Python 2-DOF kinematic simulator.

![Running studio](docs/assets/studio.png)

## Quick start

Python 3.10+, standard library only for the core runtime:

```bash
python -m studio.server
```

Open http://127.0.0.1:8765. Select **Skill workflow** or **Agent loop**, toggle slip injection, validate and run. Drag nodes, click output ports then destination nodes, and import/export workflow JSON. The right panel animates live Python-generated frames. This is a local app, not a static GitHub Pages site.

## Tests

```bash
python -m unittest discover -s tests -v
python -m studio.evaluate
```

80 seeded rule-based episodes passed across two templates and two fault conditions. Six unit tests passed. HTTP endpoints and browser DOM interaction with a bridge to the local HTTP API were tested; direct browser navigation was blocked in the build environment. Real LLM requests, optional MCP integration and the preserved PyBullet backend have not been validated. The simulator assumes ideal attachment and oracle state; it is not a contact-physics or real-robot benchmark.

See [Chinese README](README.md), [tutorial](docs/tutorial.md) and [integrations](docs/integration.md). Local educational use only; authentication and physical safety are not implemented. License not yet selected.
