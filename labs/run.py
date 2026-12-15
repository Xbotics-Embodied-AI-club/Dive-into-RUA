"""23 lesson entrypoints; run at repository root: python -m labs.run 06."""
import argparse, json, runpy
from pathlib import Path
from . import legacy as old
from robot_agent.rua import GridWorld, FeedbackPolicy, run
from robot_agent.rua_tools import Session, execute_program, hybrid_run, pick_visible
from robot_agent.native_tools import run_native, schemas
from robot_agent.grounding import unproject, camera_to_base, planar_reachable
from robot_agent.benchmark import benchmark
from robot_agent.core import World, Runtime

ROOT=Path(__file__).resolve().parents[1]

def lab02():
    p=FeedbackPolicy(); previous=None
    def mock(messages,tools):
        nonlocal previous
        last=json.loads(messages[-1]['content']); obs=last.get('observation',last)
        name,args=p.choose(obs,previous); previous=last
        return {'tool_calls':[{'id':f'call_{len(messages)}','function':{'name':name,'arguments':json.dumps(args)}}]}
    r=run_native(Session(4,'blue',True),mock)
    old.show({'schema':schemas()[1],'success':r['success'],'turns':r['turns'],'first_messages':r['messages'][:4],'reason':r['reason']})
    assert r['success']

def lab04():
    Sim=runpy.run_path(str(ROOT/'extras/robot-agent-lab-github/sim.py'))['PlanarSim']
    s=Sim(); before=s.fk(); reached=s.move((.45,.20)); old.show({'before':before,'after':s.fk(),'reachable':reached,'frames':len(s.frames),'unreachable':s.move((2.,2.))})

def lab05():
    w=GridWorld(4,'blue'); old.show({'observation':w.observation(),'action':{'direction':'right'},'result':w.act('move',{'direction':'right'}),'after':w.observation()}); old.show({'bad_action':w.act('move',{'direction':'northwest'})})

def lab06():
    p=unproject(420,240,1,500,500,320,240,version=3); q=camera_to_base(p,0,(.1,.2,0),3)
    old.show({'camera':p.__dict__,'base':q.__dict__,'planar_reachable':planar_reachable(*q.xyz[:2]),'far':planar_reachable(1,1)})
    try: camera_to_base(p,0,(0,0,0),4)
    except ValueError as e: old.show({'stale_rejected':str(e)})

def lab07():
    s=Session(4,'blue'); old.show({'not_visible':pick_visible(s,'not_present'),'hybrid':{k:v for k,v in hybrid_run(4,'blue',True).items() if k!='trace'}})

def lab13():
    # Offline program from the first two moves; errors stop execution.
    s=Session(4,'blue'); program=[{'tool':'move','arguments':{'direction':'right'}},{'tool':'move','arguments':{'direction':'down'}},{'tool':'finish','arguments':{}}]
    old.show(execute_program(s,program)); s=Session()
    try: execute_program(s,[{'tool':'move','arguments':{'direction':'right'}},{'tool':'exec','arguments':{}}])
    except ValueError as e: old.show({'rejected':str(e),'moves_executed':s.world.steps})

def lab14():
    for f in (False,True):
        a=run(4,'blue',f); b=hybrid_run(4,'blue',f); old.show({'slip':f,'primitive':{'success':a['success'],'calls':a['steps']},'hybrid':{k:v for k,v in b.items() if k!='trace'}})

def lab15(): old.lab04(); old.lab05()
def lab16(): old.show(benchmark()); old.lab09()
def lab17():
    from robot_agent.rl import Policy,episode, evaluate
    import random
    p=Policy(); rng=random.Random(7); _,_,records=episode(p,'normal',rng,expert=True)
    before=evaluate(p)
    for _ in range(12):
        for scenario in ('normal','slip','empty-fridge'):
            _,_,records=episode(p,scenario,rng,expert=True)
            for k,probs,a in records:
                for j in range(len(probs)): p.logits[k][j]+=.25*((j==a)-probs[j])
    old.show({'before':before,'after_bc':evaluate(p),'states':len(p.logits)})
def lab19(): old.lab11()
def lab20(): old.lab12()
def lab21():
    # Show a model/runtime hand-off from the outside, not a VLA run.
    report=Runtime(World('missing-evidence')).run(); old.show({'handoff':old.compact(report),'note':'symbolic evidence-guided handoff, not model inference'})
def lab22(): old.lab11(); old.show({'capstone':old.compact(Runtime(World('empty-fridge')).run())})

LABS={0:old.lab00,1:old.lab01,2:lab02,3:old.lab02,4:lab04,5:lab05,6:lab06,7:lab07,8:old.lab03,9:old.lab06,10:old.lab07,11:old.lab08,12:old.lab13,13:lab13,14:lab14,15:lab15,16:lab16,17:lab17,18:old.lab10,19:lab19,20:lab20,21:lab21,22:lab22}
def main():
    p=argparse.ArgumentParser(); p.add_argument('lesson',type=int,choices=range(23)); args=p.parse_args(); LABS[args.lesson]()
if __name__=='__main__': main()
