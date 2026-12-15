"""CPU policy learning: tabular softmax, group-normalized REINFORCE.
Not LLM GRPO (no ratio clipping/reference KL). Real parameter updates.
"""
import math,random
from .core import World,Gateway,RulePolicy,intent
ACTIONS=[intent('navigate',room='kitchen'),intent('open_fridge'),intent('observe'),intent('pick',object_id='bottle'),intent('navigate',room='living'),intent('place',target_id='table'),intent('verify'),intent('finish'),intent('navigate',room='storage'),intent('help')]

def key(s,e): return (s['room'],s['fridge_open'],s['held'],s['observed_version']==s['version'],s['last_seen']=='bottle',s['placement_attempted'],e=='satisfied')
def advantages(rs):
    m=sum(rs)/len(rs); sd=math.sqrt(sum((r-m)**2 for r in rs)/len(rs)); return [(r-m)/(sd+1e-8) for r in rs]
class Policy:
    def __init__(self): self.logits={}
    def probs(self,k):
        z=self.logits.setdefault(k,[0.0]*len(ACTIONS)); m=max(z); p=[math.exp(v-m) for v in z]; return [v/sum(p) for v in p]
    def choose(self,s,e,rng,greedy=False):
        k=key(s,e); p=self.probs(k); a=max(range(len(p)),key=lambda i:p[i]) if greedy else rng.choices(range(len(p)),p)[0]; return k,p,a

def episode(policy,scenario,rng,greedy=False,expert=False):
    w=World(scenario); g=Gateway(w); e='inconclusive'; records=[]; ret=0; success=False; last=None
    for _ in range(18):
        s=w.state(); k,p,a=policy.choose(s,e,rng,greedy)
        if expert: a=ACTIONS.index(RulePolicy()(s,last,e))
        r=g.invoke(ACTIONS[a]); last=r; e=r['evaluation']; records.append((k,p,a)); ret-=.02
        if not r['ok']: ret-=.10
        if r['code']=='complete': ret+=1; success=True; break
        if r['code']=='help_requested': break
    return ret,success,records

def evaluate(policy,seed=900,n=100,greedy=False):
    rng=random.Random(seed); results=[episode(policy,['normal','slip','empty-fridge','missing-evidence','stale-evidence'][i%5],rng,greedy) for i in range(n)]
    return {'success_rate':sum(x[1] for x in results)/n,'mean_return':sum(x[0] for x in results)/n,'episodes':n}

def train(groups=400,seed=7):
    rng=random.Random(seed); p=Policy(); before=evaluate(p); history=[]
    # Behavioral cloning on expert decisions (tabular cross entropy).
    for _ in range(12):
        for scenario in ['normal','slip','empty-fridge']:
            _,_,records=episode(p,scenario,rng,expert=True)
            for k,probs,a in records:
                for j in range(len(probs)): p.logits[k][j]+=.25*((j==a)-probs[j])
    sft=evaluate(p); history.append({'group':0,**sft})
    for i in range(groups):
        scenario=rng.choice(['normal','slip','empty-fridge']); roll=[episode(p,scenario,rng) for _ in range(4)]
        adv=advantages([x[0] for x in roll]); updates={}
        for A,(_,_,records) in zip(adv,roll):
            for k,probs,a in records:
                u=updates.setdefault(k,[0.0]*len(ACTIONS))
                for j in range(len(probs)): u[j]+=A*((j==a)-probs[j])/4
        for k,u in updates.items():
            for j,v in enumerate(u): p.logits[k][j]+=.07*v
        if (i+1)%50==0 or i+1==groups: history.append({'group':i+1,**evaluate(p)})
    return {'algorithm':'tabular group-normalized REINFORCE (not full GRPO)','seed':seed,'groups':groups,'base':before,'bc':sft,'rl':evaluate(p),'greedy':evaluate(p,greedy=True),'history':history}
