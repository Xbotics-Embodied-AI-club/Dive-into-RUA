"""Bounded graph runtime for a simulated color-sorting robot."""
from copy import deepcopy
from .sim import PlanarSim
from .agent import SkillExecutor, action, done

TYPES = {
    'start': ('ok',), 'observe': ('ok',), 'select': ('ok','done'),
    'grasp': ('ok','fail'), 'place': ('ok','fail'), 'verify': ('ok','fail'),
    'reflection': ('ok','fail'), 'finish': (), 'stop': (),
    'agent': ('ok','fail'),
}
LABELS = {'start':'Task input','observe':'Observe scene','select':'Select object','grasp':'Grasp object','place':'Place object','verify':'Verify goal','reflection':'Failure reflection','finish':'Finish','stop':'Safe stop','agent':'Agent decision'}

def default_graph():
    specs = [
        ('start','start',40,35,{'ok':'observe'}),('observe','observe',245,35,{'ok':'select'}),
        ('select','select',450,35,{'ok':'grasp','done':'verify'}),
        ('grasp','grasp',450,175,{'ok':'place','fail':'reflection'}),
        ('place','place',245,175,{'ok':'observe','fail':'reflection'}),
        ('reflection','reflection',40,175,{'ok':'observe','fail':'stop'}),
        ('stop','stop',40,325,{}),('verify','verify',450,325,{'ok':'finish','fail':'reflection'}),
        ('finish','finish',245,325,{})]
    return {'nodes':[{'id':i,'type':t,'x':x,'y':y,'next':n} for i,t,x,y,n in specs]}

def agent_graph():
    return {'nodes':[
        {'id':'start','type':'start','x':40,'y':35,'next':{'ok':'observe'}},
        {'id':'observe','type':'observe','x':245,'y':35,'next':{'ok':'agent'}},
        {'id':'agent','type':'agent','x':450,'y':35,'next':{'ok':'verify','fail':'reflection'}},
        {'id':'verify','type':'verify','x':450,'y':175,'next':{'ok':'finish','fail':'agent'}},
        {'id':'reflection','type':'reflection','x':245,'y':175,'next':{'ok':'observe','fail':'stop'}},
        {'id':'finish','type':'finish','x':450,'y':325,'next':{}},
        {'id':'stop','type':'stop','x':40,'y':325,'next':{}}]}

def validate_graph(graph):
    if not isinstance(graph,dict) or not isinstance(graph.get('nodes'),list) or not 1<=len(graph['nodes'])<=50:
        raise ValueError('Graph must contain 1–50 nodes')
    nodes={}
    for n in graph['nodes']:
        if not isinstance(n,dict): raise ValueError('Invalid node')
        i,t=n.get('id'),n.get('type')
        if not isinstance(i,str) or not i or len(i)>64 or i in nodes or not isinstance(t,str) or t not in TYPES: raise ValueError('Invalid/duplicate node id or type')
        if not isinstance(n.get('next'),dict) or set(n['next'])!=set(TYPES[t]): raise ValueError(f'{i}: required ports {TYPES[t]}')
        for target in n['next'].values():
            if not isinstance(target,str): raise ValueError(f'{i}: target must be a node id')
        nodes[i]=n
    starts=[i for i,n in nodes.items() if n['type']=='start']
    if len(starts)!=1: raise ValueError('Exactly one start node required')
    for i,n in nodes.items():
        for v in n['next'].values():
            if v not in nodes: raise ValueError(f'{i}: missing target {v}')
    seen=set(); todo=starts.copy()
    while todo:
        i=todo.pop()
        if i in seen: continue
        seen.add(i); todo.extend(nodes[i]['next'].values())
    if not any(nodes[i]['type']=='finish' for i in seen): raise ValueError('Finish must be reachable')
    if len(seen)!=len(nodes): raise ValueError('All nodes must be reachable from start')
    return nodes,starts[0]

class Workflow:
    def __init__(self, graph=None, seed=0, slip=False, max_steps=80, model=None):
        if type(seed) is not int or type(slip) is not bool: raise ValueError('seed must be integer and slip boolean')
        self.nodes,self.current=validate_graph(deepcopy(graph if graph is not None else default_graph()))
        self.env=PlanarSim(seed=seed,inject_slip=slip); self.executor=SkillExecutor(self.env)
        self.trace=[]; self.target=None; self.error=None; self.retries=0; self.finished=False; self.success=False
        self.max_steps=max_steps; self.model=model; self.slow=set(); self.last_action=None
    def snapshot(self):
        return {'current':self.current,'finished':self.finished,'success':self.success,'state':self.env.observe(),'trace':self.trace,'frame':self.env.frames[-1],'retries':self.retries}
    def step(self):
        if self.finished: return self.snapshot()|{'frames':[]}
        n=self.nodes[self.current]; t=n['type']; state=self.env.observe(); port='ok'; detail=''; start=len(self.env.frames); a=None
        if t=='start': detail='Sort four objects into matching bins'
        elif t=='observe': detail='World state refreshed'
        elif t=='select':
            self.target=state['held'] or next((k for k,o in state['objects'].items() if not o['in_bin']),None)
            port='ok' if self.target else 'done'; detail=self.target or 'All objects sorted'
        elif t=='grasp':
            if state['held']==self.target and self.target is not None: detail='Already holding target'
            else: a=action('grasp',object_id=self.target,slow=self.target in self.slow)
        elif t=='place': a=action('place',object_id=self.target,bin_id=state['objects'].get(self.target,{}).get('color'))
        elif t=='verify': port='ok' if done(state) else 'fail'; detail='Goal verified' if port=='ok' else 'Remaining objects'
        elif t=='reflection':
            self.retries+=1
            if self.target: self.slow.add(self.target)
            port='ok' if self.retries<=3 else 'fail'; detail=f'{self.error or "Goal incomplete"}: refresh scene and retry (budget {self.retries}/3)'
        elif t=='agent':
            from .agent import make_plan
            try:
                a=self.model.choose('Sort all objects by color',state,self.trace) if self.model else make_plan(state,self.slow)[0]
                if not isinstance(a,dict): raise ValueError('Invalid model action')
                self.target=a.get('args',{}).get('object_id',self.target) if isinstance(a.get('args'),dict) else self.target
            except Exception: a=None; port='fail'; self.error='MODEL_ERROR'; detail='Model request or output failed'
        elif t in ('finish','stop'):
            self.finished=True; self.success=t=='finish' and done(state); detail='Goal achieved' if self.success else 'Stopped without verified goal'
            port='ok' if self.success else 'fail'
        if a is not None:
            r=self.executor.execute(a); self.last_action=a; port='ok' if r['ok'] else 'fail'; self.error=r['error']; detail=a['tool']+' '+str(a['args']) if isinstance(a,dict) and 'tool' in a and 'args' in a else 'Invalid action'
            if self.error: detail+=' → '+self.error
        self.trace.append({'step':len(self.trace)+1,'id':n['id'],'type':t,'status':port,'detail':detail,'action':a})
        if not self.finished:
            self.current=n['next'][port]
            if len(self.trace)>=self.max_steps:
                self.finished=True; self.success=False; self.trace.append({'step':len(self.trace)+1,'id':self.current,'type':'stop','status':'fail','detail':'Step budget exhausted','action':None})
        return self.snapshot()|{'frames':self.env.frames[start:]}
    def run(self):
        while not self.finished: self.step()
        return self.snapshot()|{'frames':self.env.frames}
