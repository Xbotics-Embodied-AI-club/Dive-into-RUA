"""Chapter 01: one task, three architectures. Symbolic simulation only."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from robot_agent.core import World, Runtime, Gateway, RulePolicy, intent, SCENARIOS
from robot_agent.policies import PlanPolicy, LLMPolicy

TASK = '从冰箱拿一瓶水，放到客厅茶几上。'
MODES = ('chatbot', 'workflow', 'agent')
CASES = ('normal', 'slip', 'empty-fridge', 'missing-object', 'missing-evidence', 'stale-evidence', 'low-battery')


def chatbot_reply():
    # Fixed text, not an actual LLM response.
    return '去厨房，打开冰箱，找到水瓶，抓取，返回客厅，放在茶几上。'


def run(mode, scenario, max_steps=18):
    world = World(scenario)
    if mode == 'chatbot':
        return {'mode':mode, 'scenario':scenario, 'reply':chatbot_reply(),
                'status':'text_only', 'success':False, 'steps':0, 'trace':[],
                'initial':world.snapshot(), 'final':world.snapshot()}
    policies = {'workflow':PlanPolicy, 'agent':RulePolicy, 'llm':LLMPolicy}
    if mode not in policies:
        raise ValueError(mode)
    report = Runtime(world, policies[mode](), max_steps=max_steps).run()
    return {'mode':mode, **report, 'final':world.snapshot()}


def verify_demo():
    w = World('missing-evidence')
    g = Gateway(w)
    plan = [intent('navigate',room='kitchen'), intent('open_fridge'),
            intent('observe'), intent('pick',object_id='bottle'),
            intent('navigate',room='living'), intent('place',target_id='table'),
            intent('verify'), intent('finish'), intent('verify'), intent('finish')]
    return [{'request':a, 'result':g.invoke(a)} for a in plan]


def safety_demo():
    w = World('low-battery'); g = Gateway(w)
    before = w.snapshot()
    result = g.invoke(intent('navigate',room='kitchen'))
    return {'before':before,'request':intent('navigate',room='kitchen'),
            'result':result,'after':w.snapshot()}


def compare():
    return [run(mode,case) for case in CASES for mode in MODES]


def show(r):
    print(f"\n{r['scenario']} / {r['mode']}")
    if 'reply' in r: print(r['reply'])
    for e in r['trace']:
        a=e['request']; b=e['result']
        print(f"{e['step']:02} {a.get('skill','?'):13} {str(a.get('arguments',{})):28} {b['code']:20} {b['evaluation']}")
    print(f"status={r['status']}, steps={r['steps']}, bottle={r['final']['bottle_location']}")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--mode', choices=(*MODES,'llm'), default='agent')
    p.add_argument('--scenario', choices=SCENARIOS, default='normal')
    p.add_argument('--compare', action='store_true')
    p.add_argument('--verify', action='store_true')
    p.add_argument('--safety', action='store_true')
    p.add_argument('--max-steps',type=int,default=18)
    p.add_argument('--out', type=Path)
    a=p.parse_args()
    if a.verify:
        data=verify_demo()
        for e in data:
            r=e['result']; print(e['request']['skill'],r['code'],r['evaluation'],r['evidence'])
    elif a.safety:
        data=safety_demo(); print(json.dumps(data,ensure_ascii=False,indent=2))
    elif a.compare:
        data=compare()
        for r in data: show(r)
    else:
        data=run(a.mode,a.scenario,a.max_steps); show(data)
    if a.out:
        a.out.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')

if __name__ == '__main__':
    main()
