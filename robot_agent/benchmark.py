"""Matched grid benchmark; compares deterministic primitive and macro policies."""
import json
from .rua import run
from .rua_tools import hybrid_run

def benchmark():
    out=[]
    for name,fn in [('primitive',run),('hybrid_analytic',hybrid_run)]:
        for slip in (False,True):
            rows=[fn(seed,target,slip) for seed in range(100,120) for target in ('red','blue')]
            out.append({'policy':name,'slip':slip,'episodes':len(rows),'successes':sum(r['success'] for r in rows),'mean_primitive_calls':sum(r['steps'] for r in rows)/len(rows),'mean_decisions':sum(r.get('decisions',r['steps']) for r in rows)/len(rows),'invalid_calls':sum(not t['result']['ok'] for r in rows for t in r['trace'])})
    return {'protocol':'grid 4x4, seeds 100..119, red/blue, normal/slip, <=60 primitive calls, local visibility, verified finish','rows':out}
if __name__=='__main__': print(json.dumps(benchmark(),indent=2))
