import argparse
import json
from pathlib import Path
from sim import PlanarSim, BulletSim
from agent import RobotAgent, ChatModel

GOAL='Sort every red object into the red bin and every blue object into the blue bin.'

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--backend',choices=['planar','bullet'],default='planar')
    p.add_argument('--mode',choices=['react','plan','hybrid'],default='hybrid')
    p.add_argument('--llm',action='store_true',help='Use API for decision, planning or reflection')
    p.add_argument('--slip',action='store_true'); p.add_argument('--gui',action='store_true')
    p.add_argument('--seed',type=int,default=0); p.add_argument('--out',default='trace.json')
    a=p.parse_args()
    if a.gui and a.backend!='bullet': p.error('--gui requires --backend bullet')
    env=(PlanarSim if a.backend=='planar' else BulletSim)(a.seed,a.slip,a.gui)
    try:
        report=RobotAgent(env,a.mode,ChatModel() if a.llm else None).run(GOAL)
        report.update(backend=a.backend,mode=a.mode,seed=a.seed,inject_slip=a.slip,frames=env.frames)
        Path(a.out).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps({k:report[k] for k in ('success','steps','llm_calls','reflections')},indent=2))
    finally: env.close()
if __name__=='__main__': main()
