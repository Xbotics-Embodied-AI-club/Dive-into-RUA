"""Robot-use teaching sandbox: bounded grid actions, local observations, external scoring.
Not a physical simulator, camera model, VLA or hardware controller.
"""
import argparse
import json
import random
from copy import deepcopy

TOOLS = {'observe': {}, 'move': {'direction': ('up','down','left','right')},
         'close_gripper': {}, 'open_gripper': {}, 'finish': {}}
DIRECTIONS = {'up':(0,-1),'down':(0,1),'left':(-1,0),'right':(1,0)}

class GridWorld:
    def __init__(self, seed=0, target='red', slip=False):
        if target not in ('red','blue'): raise ValueError('target')
        self.target=target; self.pos=(0,0); self.bin=(3,3); self.held=None
        cells=[(x,y) for x in range(4) for y in range(4) if (x,y) not in (self.pos,self.bin)]
        self.objects=dict(zip(('red','blue'),random.Random(seed).sample(cells,2)))
        self.slip=slip; self.steps=0; self.done=False
    def observation(self):
        # Only cells within Manhattan distance 1 are observed. No hidden global object map.
        x,y=self.pos
        visible=[{'id':k,'xy':list(v)} for k,v in self.objects.items() if k!=self.held and abs(v[0]-x)+abs(v[1]-y)<=1]
        return {'goal':f'put {self.target} in bin','position':list(self.pos),'bin':list(self.bin),'holding':self.held,'visible':visible}
    def score(self):
        return self.held is None and self.objects[self.target]==self.bin
    def act(self, name, args):
        if self.done or self.steps>=60: return {'ok':False,'code':'terminated'}
        self.steps+=1
        spec=TOOLS.get(name) if isinstance(name,str) else None
        if spec is None or not isinstance(args,dict) or set(args)!=set(spec) or any(not isinstance(args[k],str) or args[k] not in v for k,v in spec.items()):
            return {'ok':False,'code':'bad_request'}
        code='ok'
        if name=='move':
            dx,dy=DIRECTIONS[args['direction']]; x,y=self.pos; p=(x+dx,y+dy)
            if not all(0<=v<4 for v in p): code='out_of_bounds'
            else:
                self.pos=p
                if self.held: self.objects[self.held]=p
        elif name=='close_gripper':
            if self.held: code='occupied'
            else:
                candidates=[k for k,v in self.objects.items() if v==self.pos]
                if len(candidates)!=1: code='no_unique_object'
                elif self.slip: self.slip=False; code='grasp_missed'
                else: self.held=candidates[0]
        elif name=='open_gripper':
            if not self.held: code='empty'
            else: self.held=None
        elif name=='finish':
            if self.score(): self.done=True
            else: code='not_verified'
        return {'ok':code=='ok','code':code}

def move_toward(p,q):
    if p[0]!=q[0]: return 'right' if p[0]<q[0] else 'left'
    return 'down' if p[1]<q[1] else 'up'

class FeedbackPolicy:
    """Rule policy used as a reproducible stand-in for a model, not model inference."""
    def __init__(self): self.visited=set(); self.known=None
    def choose(self,o,last):
        p=tuple(o['position']); target=o['goal'].split()[1]; self.visited.add(p)
        if o['holding']==target:
            q=tuple(o['bin'])
            return ('open_gripper',{}) if p==q else ('move',{'direction':move_toward(p,q)})
        for obj in o['visible']:
            if obj['id']==target: self.known=tuple(obj['xy'])
        if self.known is not None:
            if self.known==tuple(o['bin']): return ('finish',{})
            if p==self.known: return ('close_gripper',{})
            return ('move',{'direction':move_toward(p,self.known)})
        unseen=[(x,y) for x in range(4) for y in range(4) if (x,y) not in self.visited]
        if not unseen: return ('finish',{})
        q=min(unseen,key=lambda c:(abs(c[0]-p[0])+abs(c[1]-p[1]),c))
        return ('move',{'direction':move_toward(p,q)})

def run(seed=0,target='red',slip=False):
    w=GridWorld(seed,target,slip); p=FeedbackPolicy(); trace=[]; last=None
    for _ in range(60):
        obs=w.observation(); name,args=p.choose(obs,last); last=w.act(name,args)
        trace.append({'observation':obs,'tool':name,'arguments':args,'result':last,'after':w.observation()})
        if w.done: break
    return {'seed':seed,'target':target,'slip':slip,'success':w.done and w.score(),'steps':w.steps,'trace':trace}

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--seed',type=int,default=0); parser.add_argument('--target',choices=['red','blue'],default='red'); parser.add_argument('--slip',action='store_true'); parser.add_argument('--benchmark',action='store_true'); a=parser.parse_args()
    if a.benchmark:
        rs=[run(s,t,f) for s in range(20) for t in ('red','blue') for f in (False,True)]
        result={'episodes':len(rs),'successes':sum(r['success'] for r in rs),'mean_steps':sum(r['steps'] for r in rs)/len(rs)}
    else: result=run(a.seed,a.target,a.slip)
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__': main()
