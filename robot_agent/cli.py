import argparse,json
from pathlib import Path
from .core import World, Runtime, SCENARIOS, Gateway, intent
from .policies import PlanPolicy, TeamPolicy, LLMPolicy
from .memory import Memory,build_context
from .rl import train

def dump(obj,path=None):
    text=json.dumps(obj,indent=2,ensure_ascii=False)
    if path: Path(path).parent.mkdir(parents=True,exist_ok=True); Path(path).write_text(text,encoding='utf-8')
    print(text)

def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest='cmd',required=True)
    r=sub.add_parser('run'); r.add_argument('--scenario',choices=SCENARIOS,default='normal'); r.add_argument('--mode',choices=['react','plan','team','llm','workflow'],default='react'); r.add_argument('--out'); r.add_argument('--memory'); r.add_argument('--workflow',default='examples/workflow.json'); r.add_argument('--max-steps',type=int,default=18)
    t=sub.add_parser('train'); t.add_argument('--groups',type=int,default=400); t.add_argument('--out')
    m=sub.add_parser('memory'); m.add_argument('--db',default='examples/memory.sqlite'); m.add_argument('--query',default='grasp missed')
    sub.add_parser('benchmark'); sub.add_parser('contracts'); sub.add_parser('context')
    a=p.parse_args()
    if a.cmd=='train': dump(train(a.groups),a.out)
    elif a.cmd=='benchmark': dump([{'scenario':s,'mode':mode,**{k:v for k,v in Runtime(World(s),PlanPolicy() if mode=='plan' else None).run().items() if k in ('status','success','steps')}} for s in SCENARIOS for mode in ('plan','react')])
    elif a.cmd=='contracts':
        g=Gateway(World()); dump([g.invoke(intent('finish')),g.invoke(intent('pick',object_id='bottle')),g.invoke(intent('invented')),Gateway(World('estop')).invoke(intent('navigate',room='kitchen'))])
    elif a.cmd=='context':
        mem=Memory(); mem.add(Runtime(World('slip')).run()); dump(build_context(World().state(),mem.search('grasp missed'),850)); mem.close()
    elif a.cmd=='memory':
        mem=Memory(a.db); dump(mem.search(a.query)); mem.close()
    else:
        mem=Memory(a.memory) if a.memory else None
        policy={'react':lambda:None,'plan':PlanPolicy,'team':TeamPolicy,'llm':lambda:LLMPolicy(mem),'workflow':lambda:PlanPolicy(json.loads(Path(a.workflow).read_text(encoding='utf-8'))['steps'])}[a.mode]()
        report=Runtime(World(a.scenario),policy,a.max_steps).run()
        if isinstance(policy,TeamPolicy): report['messages']=policy.messages
        if mem: mem.add(report); mem.close()
        dump(report,a.out)
if __name__=='__main__': main()
