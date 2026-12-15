import json
from .workflow import Workflow, default_graph, agent_graph

def evaluate():
    rows=[]
    for name,factory in [('skill-workflow',default_graph),('agent-loop',agent_graph)]:
        for slip in (False,True):
            runs=[Workflow(factory(),seed,slip).run() for seed in range(20)]
            rows.append({'template':name,'slip':slip,'episodes':len(runs),'successes':sum(r['success'] for r in runs),'mean_nodes':sum(len(r['trace']) for r in runs)/len(runs),'mean_retries':sum(r['retries'] for r in runs)/len(runs)})
    return rows
if __name__=='__main__': print(json.dumps(evaluate(),indent=2))
