"""A tiny symbolic world, contracts, gateway, independent evidence and runtime.
No physical robot, collision geometry, or real hardware access.
"""
from dataclasses import dataclass, asdict
from copy import deepcopy
import random

SCENARIOS = ('normal','slip','missing-evidence','stale-evidence','low-battery','estop','collision','offline','empty-fridge','missing-object')
ROOMS = ('living','kitchen','storage')

@dataclass(frozen=True)
class TaskContract:
    object_id: str = 'bottle'
    target_id: str = 'table'
    def __post_init__(self):
        if self.object_id != 'bottle' or self.target_id != 'table':
            raise ValueError('This lesson supports bottle → table only')

@dataclass(frozen=True)
class SkillContract:
    name: str
    args: dict
    precondition: str
    success: str
    motion: bool = False

CATALOG = {s.name:s for s in [
    SkillContract('navigate',{'room':ROOMS},'robot ready','at room',True),
    SkillContract('open_fridge',{},'in kitchen','fridge open',True),
    SkillContract('observe',{},'robot online','current observation'),
    SkillContract('pick',{'object_id':('bottle',)},'fresh local observation, empty gripper','object held',True),
    SkillContract('place',{'target_id':('table',)},'at living, bottle held','bottle released on table',True),
    SkillContract('verify',{},'robot online','fresh evidence'),
    SkillContract('finish',{},'independent evaluator satisfied','task completed'),
    SkillContract('help',{},'none','stop and request help'),
]}

def intent(skill, **args):
    return {'skill':skill,'arguments':args}

class World:
    def __init__(self, scenario='normal', seed=0):
        if scenario not in SCENARIOS: raise ValueError(scenario)
        self.scenario=scenario; self.seed=seed; self.version=0
        self.room='living'; self.fridge_open=False; self.held=False
        self.bottle={'empty-fridge':'storage','missing-object':'absent'}.get(scenario,'fridge')
        self.battery=0.08 if scenario=='low-battery' else .85
        self.estop=scenario=='estop'; self.collision=scenario=='collision'; self.online=scenario!='offline'
        self.observed_version=-1; self.last_seen=None; self.searched=[]; self.slipped=False
        self.placement_version=None; self.evidence_attempts=0; self.evidence=None
    def visible(self):
        return (self.bottle=='fridge' and self.room=='kitchen' and self.fridge_open) or (self.bottle=='storage' and self.room=='storage') or (self.bottle=='table' and self.room=='living') or self.held
    def state(self):
        # no privileged bottle location in agent input
        return {'room':self.room,'fridge_open':self.fridge_open,'held':self.held,'battery':self.battery,'online':self.online,'estop':self.estop,'collision':self.collision,'version':self.version,'observed_version':self.observed_version,'last_seen':self.last_seen,'searched':list(self.searched),'placement_attempted':self.placement_version is not None}
    def snapshot(self):
        return {**self.state(),'bottle_location':self.bottle}  # privileged, dashboard only
    def execute(self, skill, args):
        """Only Gateway calls this; status/physical state simulated."""
        if skill=='navigate': self.room=args['room']; self.version+=1
        elif skill=='open_fridge': self.fridge_open=True; self.version+=1
        elif skill=='observe':
            self.observed_version=self.version; self.last_seen='bottle' if self.visible() else None
            if self.room not in self.searched: self.searched.append(self.room)
            return True, 'visible' if self.last_seen else 'not_found'
        elif skill=='pick':
            self.version+=1
            if self.scenario=='slip' and not self.slipped:
                self.slipped=True; return False,'grasp_missed'
            self.held=True; self.bottle='held'
        elif skill=='place':
            self.held=False; self.bottle='table'; self.version+=1; self.placement_version=self.version
        return True,'ok'
    def sense_evidence(self):
        """Independent simulator truth sensor; missing/stale faults are intentional."""
        self.evidence_attempts+=1
        if self.scenario=='missing-evidence' and self.evidence_attempts==1: return None
        version=self.version-1 if self.scenario=='stale-evidence' and self.evidence_attempts==1 else self.version
        return {'source':'sim_sensor','object_id':'bottle','at':'table' if self.bottle=='table' and not self.held else 'other','version':version}

class Evaluator:
    def evaluate(self, world, task):
        e=world.evidence
        if not e or e.get('version')!=world.version or e.get('source')!='sim_sensor': return 'inconclusive'
        if e.get('object_id')!=task.object_id: return 'inconclusive'
        return 'satisfied' if e.get('at')==task.target_id and not world.held else 'unsatisfied'

class Gateway:
    def __init__(self, world, task=None): self.world=world; self.task=task or TaskContract(); self.evaluator=Evaluator()
    def invoke(self, request):
        w=self.world
        def result(ok,code,allowed=False):
            return {'allowed':allowed,'ok':ok,'code':code,'evaluation':self.evaluator.evaluate(w,self.task),'evidence':deepcopy(w.evidence),'observation':w.state()}
        if not isinstance(request,dict) or set(request)!= {'skill','arguments'}: return result(False,'bad_schema')
        name,args=request['skill'],request['arguments']
        if not isinstance(name,str) or name not in CATALOG: return result(False,'unknown_skill')
        spec=CATALOG[name]
        if not isinstance(args,dict) or set(args)!=set(spec.args) or any(not isinstance(args[k],str) or args[k] not in values for k,values in spec.args.items()): return result(False,'bad_arguments')
        if name=='help': return result(True,'help_requested',True)
        if not w.online: return result(False,'offline')
        if spec.motion:
            for bad,code in [(w.estop,'estop'),(w.collision,'collision'),(w.battery<.15,'low_battery')]:
                if bad: return result(False,code)
        if name=='open_fridge' and w.room!='kitchen': return result(False,'wrong_room')
        if name=='pick' and (w.held or w.observed_version!=w.version or w.last_seen!='bottle' or not w.visible()): return result(False,'pick_precondition')
        if name=='place' and (not w.held or w.room!='living'): return result(False,'place_precondition')
        if name=='finish':
            if self.evaluator.evaluate(w,self.task)!='satisfied': return result(False,'not_verified')
            return result(True,'complete',True)
        if name=='verify':
            w.evidence=w.sense_evidence(); return result(True,'verified',True)
        ok,code=w.execute(name,args); return result(ok,code,True)

class RulePolicy:
    def __call__(self, state, last=None, evaluation='inconclusive'):
        s=state
        if not s['online'] or s['estop'] or s['collision'] or s['battery']<.15: return intent('help')
        if evaluation=='satisfied': return intent('finish')
        if s['placement_attempted'] and not s['held']: return intent('verify')
        if s['held']: return intent('place',target_id='table') if s['room']=='living' else intent('navigate',room='living')
        if s['room']=='living': return intent('navigate',room='kitchen')
        if s['room']=='kitchen' and not s['fridge_open']: return intent('open_fridge')
        if s['observed_version']!=s['version']: return intent('observe')
        if s['last_seen']=='bottle': return intent('pick',object_id='bottle')
        if s['room']=='kitchen': return intent('navigate',room='storage')
        return intent('help')

class Runtime:
    def __init__(self, world, policy=None, max_steps=18, max_failures=3):
        self.world=world; self.gateway=Gateway(world); self.policy=policy or RulePolicy(); self.max_steps=max_steps; self.max_failures=max_failures
        if max_steps<1 or max_failures<1: raise ValueError('positive budgets required')
    def run(self):
        w=self.world; trace=[]; failures=0; last=None; status='budget_exhausted'; evaluation='inconclusive'
        initial=w.snapshot()
        for step in range(self.max_steps):
            before=w.state()
            try: request=self.policy(before,last,evaluation)
            except Exception as exc:
                status='policy_error'; trace.append({'step':step+1,'request':{},'result':{'ok':False,'allowed':False,'code':type(exc).__name__,'evaluation':evaluation,'evidence':None},'world':w.snapshot()}); break
            result=self.gateway.invoke(request); last=result; evaluation=result['evaluation']
            trace.append({'step':step+1,'request':request,'result':result,'world':w.snapshot()})
            if result['code']=='complete': status='success'; break
            if result['code']=='help_requested': status='needs_help'; break
            if result['code'] in ('offline','estop','collision','low_battery'): status='safety_stop'; break
            failures=failures+1 if not result['ok'] else 0
            if failures>=self.max_failures: status='failure_budget'; break
        return {'scenario':w.scenario,'initial':initial,'trace':trace,'status':status,'success':status=='success','steps':len(trace),'evaluation':evaluation}
