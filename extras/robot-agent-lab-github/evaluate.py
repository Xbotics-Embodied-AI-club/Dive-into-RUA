import contextlib
import io
from statistics import mean
from sim import PlanarSim
from agent import RobotAgent
from main import GOAL
for slip in (False,True):
    for mode in ('plan','react','hybrid'):
        rows=[]
        for seed in range(20):
            with contextlib.redirect_stdout(io.StringIO()):
                rows.append(RobotAgent(PlanarSim(seed,slip),mode).run(GOAL))
        print(f'{mode:7} slip={str(slip):5} success={sum(x["success"] for x in rows)}/20 mean_steps={mean(x["steps"] for x in rows):.1f}')
