"""Bounded skill execution, ReAct, plan-and-solve, hybrid replanning."""
import json
import os
import urllib.request

TOOLS = {
    'observe': {},
    'grasp': {'object_id':'string','slow':'boolean'},
    'place': {'object_id':'string','bin_id':'red|blue'},
    'finish': {},
}

def done(state): return state['held'] is None and all(o['in_bin'] for o in state['objects'].values())

def validate(action, state):
    if not isinstance(action,dict) or set(action)!= {'tool','args'}: raise ValueError('Expected tool and args')
    t,a=action['tool'],action['args']
    if not isinstance(t,str) or t not in TOOLS or not isinstance(a,dict) or set(a)!=set(TOOLS[t]): raise ValueError('Invalid tool or argument keys')
    if t in ('grasp','place') and (not isinstance(a['object_id'],str) or a['object_id'] not in state['objects']): raise ValueError('Unknown object_id')
    if t=='grasp' and type(a['slow']) is not bool: raise ValueError('slow must be boolean')
    if t=='place' and a['bin_id'] not in ('red','blue'): raise ValueError('Unknown bin')
    return t,a

class SkillExecutor:
    def __init__(self,env): self.env=env
    def execute(self,action):
        state=self.env.observe()
        try: t,a=validate(action,state)
        except (ValueError,TypeError) as e: return {'ok':False,'error':'INVALID_ACTION','detail':str(e),'state':state}
        if t=='observe': error=None
        elif t=='finish': error=None if done(state) else 'GOAL_NOT_REACHED'
        elif t=='grasp': error=self.env.grasp(a['object_id'],a['slow'])
        else: error=self.env.place(a['object_id'],a['bin_id'])
        state=self.env.observe()
        if not error and t=='grasp' and state['held']!=a['object_id']: error='GRASP_NOT_VERIFIED'
        if not error and t=='place' and not state['objects'][a['object_id']]['in_bin']: error='PLACE_NOT_VERIFIED'
        return {'ok':error is None,'error':error,'state':state}

def action(tool,**args): return {'tool':tool,'args':args}

def make_plan(state,slow_ids=()):
    plan=[]
    if state['held']:
        k=state['held']; plan.append(action('place',object_id=k,bin_id=state['objects'][k]['color']))
    for k,o in state['objects'].items():
        if not o['in_bin'] and k!=state['held']:
            plan.extend([action('grasp',object_id=k,slow=k in slow_ids),action('place',object_id=k,bin_id=o['color'])])
    return plan+[action('finish')]

class ChatModel:
    """OpenAI-compatible API via standard library; key is never written to trace."""
    def __init__(self):
        self.base=os.environ['LLM_BASE_URL'].rstrip('/')
        self.model=os.environ['LLM_MODEL_ID']; self.key=os.environ['LLM_API_KEY']
    def request(self,system,payload):
        body={'model':self.model,'messages':[{'role':'system','content':system},{'role':'user','content':json.dumps(payload)}],'temperature':0}
        req=urllib.request.Request(self.base+'/chat/completions',data=json.dumps(body).encode(),headers={'Content-Type':'application/json','Authorization':'Bearer '+self.key})
        with urllib.request.urlopen(req,timeout=30) as response: raw=json.load(response)
        return json.loads(raw['choices'][0]['message']['content'])
    def choose(self,goal,state,history):
        system=('You are a robot skill selector in a simulated color sorting task. '
                'Sort all red and blue objects into matching bins. Select exactly one action. '
                'Return a JSON object with keys tool and args, no markdown. '
                'Tools and required arguments: '+json.dumps(TOOLS)+'. '
                'If holding an object, place it in the correct bin. On failure use current state, '
                'avoid repeating invalid actions. Finish only when every object is in_bin and held is null.')
        return self.request(system,{'goal':goal,'state':state,'history':history[-4:]})
    def plan(self,goal,state,history,reflections):
        return self.request('Create a remaining skill plan for color sorting. Return only {"plan": [action, ...]}. '
            'Every action has keys tool and args. Available tools: '+json.dumps(TOOLS)+'. '
            'Place held object first. For each unsorted object, grasp then place in matching bin. '
            'Use slow=true for recovered slip when relevant. End with exactly one finish.',
            {'goal':goal,'state':state,'history':history[-4:],'reflections':reflections[-3:]})['plan']
    def reflect(self,goal,state,failure):
        return self.request('Analyze a simulated robot failure based on the evidence. '
            'Return only {"diagnosis":"...", "advice":"..."}. Do not invent sensor readings or issue motor commands.',
            {'goal':goal,'state':state,'failure':failure})

class RobotAgent:
    def __init__(self,env,mode='hybrid',model=None,max_steps=30):
        self.env=env; self.executor=SkillExecutor(env); self.mode=mode; self.model=model; self.max_steps=max_steps
        self.history=[]; self.reflections=[]; self.slow_ids=set(); self.calls=0
    def build_plan(self,goal,state):
        if self.model and self.mode!='react':
            try:
                self.calls+=1
                p=self.model.plan(goal,state,self.history,self.reflections)
                if not isinstance(p,list) or not 1<=len(p)<=self.max_steps: raise ValueError('Bad plan length')
                for a in p: validate(a,state)
                if p[-1]['tool']!='finish' or any(a['tool']=='finish' for a in p[:-1]): raise ValueError('Bad finish')
                return p
            except Exception as e:
                self.history.append({'planner_fallback':type(e).__name__})
        return make_plan(state,self.slow_ids)
    def run(self,goal):
        # Fixed sort objective; rule planner does not interpret arbitrary language.
        state=self.env.observe(); plan=self.build_plan(goal,state); consecutive_fail=0
        for step in range(1,self.max_steps+1):
            if self.mode=='react':
                try:
                    if self.model:
                        self.calls+=1; a=self.model.choose(goal,state,self.history)
                    else: a=make_plan(state)[0]
                except Exception as e:
                    # Do not expose credentials or raw server payload in logs.
                    a=action('invalid_model_output'); self.history.append({'step':step,'model_error':type(e).__name__})
            else: a=plan.pop(0) if plan else action('finish')
            result=self.executor.execute(a); state=result['state']
            self.history.append({'step':step,'action':a,'result':result})
            print(f'{step:02d} {a} -> {"OK" if result["ok"] else result["error"]}')
            if isinstance(a,dict) and a.get('tool')=='finish' and result['ok']: break
            if result['ok']:
                
                if a.get('tool') != 'observe': consecutive_fail=0
                continue
            consecutive_fail+=1
            if self.mode=='plan' or consecutive_fail>=3: break
            if self.mode=='hybrid':
                err=result['error']; k=a.get('args',{}).get('object_id')
                if err=='OBJECT_SLIPPED' and k:
                    self.slow_ids.add(k)
                    advice='Re-observe, recompute pose, and retry with slow approach.'
                elif err in ('IK_FAILED','NOT_ALIGNED','PLACE_FAILED','GRASP_NOT_VERIFIED','PLACE_NOT_VERIFIED'):
                    advice='Re-observe; rebuild remaining plan from actual world state.'
                else: advice='Discard stale plan and revalidate remaining actions.'
                reflection={'step':step,'error':err,'advice':advice}
                if self.model:
                    try:
                        self.calls+=1; review=self.model.reflect(goal,state,self.history[-1])
                        if not isinstance(review,dict) or not all(isinstance(review.get(k),str) for k in ('diagnosis','advice')): raise ValueError('Bad reflection')
                        reflection['model_review']=review
                    except Exception as e: reflection['model_error']=type(e).__name__
                self.reflections.append(reflection)
                # Observation already refreshed by the executor; observe is an explicit trace step.
                plan=[action('observe')]+self.build_plan(goal,state)
        return {'success':done(self.env.observe()),'steps':sum('action' in h for h in self.history),
                'llm_calls':self.calls,'reflections':self.reflections,'history':self.history,'final_state':self.env.observe()}
