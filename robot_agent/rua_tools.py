"""Bounded program and hybrid tool examples on the same GridWorld.
No arbitrary Python execution, real VLA, network or hardware access.
"""
from .rua import GridWorld, FeedbackPolicy, TOOLS, move_toward
from copy import deepcopy

class Session:
    def __init__(self,seed=0,target='red',slip=False):
        self.world=GridWorld(seed,target,slip); self.trace=[]
    def call(self,name,args):
        before=self.world.observation(); result=self.world.act(name,args)
        after=self.world.observation(); self.trace.append({'observation':before,'tool':name,'arguments':deepcopy(args),'result':result,'after':after})
        return {**result,'observation':after}
    def report(self):
        return {'success':self.world.done and self.world.score(),'steps':self.world.steps,'trace':self.trace}

def validate_program(program):
    """Finite JSON list of primitive calls, validated completely before any execution."""
    if not isinstance(program,list) or not 1<=len(program)<=60: raise ValueError('program length')
    for inst in program:
        if not isinstance(inst,dict) or set(inst)!= {'tool','arguments'}: raise ValueError('instruction schema')
        name,args=inst['tool'],inst['arguments']
        spec=TOOLS.get(name) if isinstance(name,str) else None
        if spec is None or not isinstance(args,dict) or set(args)!=set(spec) or any(not isinstance(args[k],str) or args[k] not in v for k,v in spec.items()):
            raise ValueError('unknown tool or argument')
    return program

def execute_program(session,program):
    validate_program(program)
    for inst in program:
        if session.world.done: break
        if not session.call(inst['tool'],inst['arguments'])['ok']: break
    return session.report()

def move_to(session,xy):
    if not isinstance(xy,(tuple,list)) or len(xy)!=2 or any(type(v)!=int or not 0<=v<4 for v in xy):
        return {'ok':False,'code':'invalid_pose'}
    while tuple(session.world.observation()['position'])!=tuple(xy):
        if not session.call('move',{'direction':move_toward(session.world.pos,xy)})['ok']:
            return {'ok':False,'code':'move_failed'}
    return {'ok':True,'code':'arrived'}

def pick_visible(session,object_id):
    """Geometric + analytic primitive macro. No hidden object map or learned weights."""
    obs=session.world.observation(); match=next((v for v in obs['visible'] if v['id']==object_id),None)
    if not match or obs['holding'] is not None: return {'ok':False,'code':'precondition'}
    r=move_to(session,match['xy'])
    if not r['ok']: return r
    return session.call('close_gripper',{})

def hybrid_run(seed=0,target='red',slip=False):
    s=Session(seed,target,slip); p=FeedbackPolicy(); decisions=0; last=None; route=[]
    for _ in range(60):
        if s.world.done or s.world.steps>=60: break
        obs=s.world.observation(); decisions+=1
        if obs['holding']==target:
            route.append('analytic_place'); r=move_to(s,obs['bin'])
            if r['ok']: last=s.call('open_gripper',{})
            else: last=r
        elif any(v['id']==target and tuple(v['xy'])!=tuple(obs['bin']) for v in obs['visible']) and obs['holding'] is None:
            route.append('analytic_pick'); last=pick_visible(s,target)
        else:
            name,args=p.choose(obs,last); route.append(name); last=s.call(name,args)
    return {**s.report(),'decisions':decisions,'route':route,'seed':seed,'target':target,'slip':slip}
