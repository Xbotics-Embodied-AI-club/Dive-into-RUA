"""Export verified expert actions as prompt-completion JSONL for SFT."""
import json
from pathlib import Path
from robot_agent.core import Runtime,World,CATALOG

def main():
    samples=[]
    for scenario in ('normal','slip','empty-fridge'):
        report=Runtime(World(scenario)).run()
        assert report['success']
        previous=report['initial']; evaluation='inconclusive'; code=None
        for row in report['trace']:
            state={k:v for k,v in previous.items() if k!='bottle_location'}
            p={'task':'bring bottle to living table','state':state,'evaluation':evaluation,'last_result':code,'skills':{n:s.args for n,s in CATALOG.items()}}
            samples.append({'prompt':[{'role':'user','content':json.dumps(p)}],'completion':[{'role':'assistant','content':json.dumps(row['request'])}]})
            previous=row['world']; evaluation=row['result']['evaluation']; code=row['result']['code']
    path=Path('examples/sft.jsonl'); path.write_text('\n'.join(json.dumps(x) for x in samples)+'\n',encoding='utf-8'); print(len(samples),'samples',path)
if __name__=='__main__': main()
