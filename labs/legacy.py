"""Run from repository root: python -m labs.run 03. No external dependencies."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from robot_agent.core import World, Gateway, Runtime, CATALOG, intent
from robot_agent.policies import PlanPolicy, TeamPolicy
from robot_agent.memory import Memory, build_context
from robot_agent.rl import advantages, train


def show(value):
    print(json.dumps(value, ensure_ascii=False, indent=2))


def compact(report):
    return {'scenario': report['scenario'], 'status': report['status'], 'steps': report['steps'],
            'trace': [{'skill': t['request'].get('skill'), 'code': t['result']['code'],
                       'evaluation': t['result']['evaluation']} for t in report['trace']]}


def lab00():
    state = {'holding': False, 'visible': True}
    def choose(s):
        if s['holding']: return 'place'
        if s['visible']: return 'pick'
        return 'observe'
    show({'before': choose(state), 'after': choose({**state, 'holding': True})})


def lab01():
    w = World('empty-fridge')
    show({'agent_view': w.state(), 'dashboard_only': w.snapshot(), 'task': compact(Runtime(w).run())})


def lab02():
    for mode, p in [('plan', PlanPolicy()), ('react', None)]:
        show({'mode': mode, **compact(Runtime(World('slip'), p).run())})


def lab03():
    w = World('missing-evidence'); g = Gateway(w)
    for a in [intent('finish'), intent('invented'), intent('navigate'), intent('navigate', room='kitchen'),
              intent('open_fridge'), intent('observe'), intent('pick', object_id='bottle'),
              intent('navigate', room='living'), intent('place', target_id='table'), intent('verify'),
              intent('finish'), intent('verify'), intent('finish')]:
        r = g.invoke(a); show({'intent': a, 'allowed': r['allowed'], 'code': r['code'], 'evaluation': r['evaluation'], 'evidence': r['evidence']})
    show({'estop': Gateway(World('estop')).invoke(intent('navigate',room='kitchen'))['code']})


def lab04():
    plan = json.loads(Path('examples/workflow.json').read_text(encoding='utf-8'))['steps']
    show(compact(Runtime(World(), PlanPolicy(plan)).run()))
    show(compact(Runtime(World(), PlanPolicy([a for a in plan if a['skill'] != 'verify'])).run()))


def lab05():
    p = TeamPolicy(); r = Runtime(World('slip'), p).run()
    show({'first_round': p.messages[:3], 'messages': len(p.messages), 'steps': r['steps'], 'status': r['status']})


def lab06():
    with TemporaryDirectory() as d:
        path = Path(d) / 'memory.sqlite'
        m = Memory(path)
        for s in ['normal', 'slip']: m.add(Runtime(World(s)).run())
        m.close(); m = Memory(path)
        show({'retrieved': m.search('grasp missed')}); m.close()


def lab07():
    m = Memory(); m.add(Runtime(World('slip')).run()); hits = m.search('grasp missed'); m.close()
    for budget in [1, 330, 850]:
        try: show(build_context(World().state(), hits, budget))
        except ValueError as e: show({'budget': budget, 'error': str(e)})


def lab08():
    # A protocol-shaped local request, not an actual MCP transport.
    g = Gateway(World())
    for a in [intent('navigate', room='kitchen'), intent('open_fridge'), intent('observe'), intent('pick',object_id='bottle')]:
        wire = json.dumps(a); result = g.invoke(json.loads(wire))
        show({'wire': wire, 'result': result['code']})
    show({'skills': list(CATALOG), 'note': 'local mock; see advanced.mcp_server for optional MCP transport'})


def lab09():
    for scenario in ['normal','slip','empty-fridge','missing-evidence','estop']:
        for name, p in [('plan', PlanPolicy()), ('react', None)]:
            r = Runtime(World(scenario), p).run()
            show({'scenario': scenario, 'mode': name, 'status': r['status'], 'steps': r['steps'],
                  'denied': sum(not t['result']['allowed'] for t in r['trace'])})


def lab10():
    show({'advantages': advantages([.94,-.18,.85,-.06]), 'equal_rewards': advantages([1,1,1,1])})
    show(train(100))


def lab11():
    # Compare workflows while leaving safety checks and evaluator unchanged.
    def score(policy_factory):
        return {s: Runtime(World(s), policy_factory()).run()['status'] for s in ['normal','slip','empty-fridge','missing-evidence','estop']}
    show({'before': score(PlanPolicy), 'after': score(lambda: None)})


def lab12():
    # Termination condition experiment: same skills, distinct orchestration.
    plan = [intent('navigate',room='kitchen'),intent('open_fridge'),intent('observe'),intent('pick',object_id='bottle'),intent('navigate',room='living'),intent('place',target_id='table'),intent('verify'),intent('finish')]
    show({'fixed_handoff': compact(Runtime(World('stale-evidence'), PlanPolicy(plan)).run()),
          'evidence_guided': compact(Runtime(World('stale-evidence')).run()),
          'note': 'orchestration analogy, not reproduction of a VLA paper'})


def lab13():
    from robot_agent.rua import run
    show(run(seed=4, target="blue", slip=True))


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('lesson', choices=[f'{i:02}' for i in range(14)])
    args = parser.parse_args(); globals()['lab'+args.lesson]()

if __name__ == '__main__': main()
