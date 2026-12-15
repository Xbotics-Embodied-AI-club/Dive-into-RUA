"""Chapter 00: Python basics using a symbolic robot. Standard library only."""
import argparse
import json
from pathlib import Path


def choose(state):
    """Select a next action from an observed state; do not execute it."""
    if state['placed']:
        return 'finish'
    if state['holding']:
        return 'place'
    if state['visible']:
        return 'pick'
    return 'observe'


def parse_request(text):
    """Decode a deliberately small JSON tool protocol."""
    request = json.loads(text)
    if not isinstance(request, dict) or set(request) != {'skill', 'arguments'}:
        raise ValueError('expected skill and arguments')
    skill, args = request['skill'], request['arguments']
    if not isinstance(skill, str) or skill not in ('observe', 'pick', 'place', 'finish'):
        raise ValueError('unknown skill')
    expected = {'object_id': 'bottle'} if skill in ('pick', 'place') else {}
    if args != expected:
        raise ValueError('invalid arguments')
    return skill


class Robot:
    def __init__(self, slip=False, missing=False):
        self.state = {'visible': False, 'holding': False, 'placed': False}
        self.slip = slip
        self.missing = missing

    def execute(self, skill):
        if skill == 'observe':
            self.state['visible'] = not self.missing and not self.state['holding'] and not self.state['placed']
            return 'observed'
        if skill == 'pick' and self.state['visible'] and not self.state['holding'] and not self.state['placed']:
            if self.slip:
                self.slip = False
                self.state['visible'] = False
                return 'grasp_missed'
            self.state.update(holding=True, visible=False)
            return 'picked'
        if skill == 'place' and self.state['holding']:
            self.state.update(holding=False, placed=True)
            return 'placed'
        if skill == 'finish' and self.state['placed'] and not self.state['holding']:
            return 'success'
        return 'precondition_failed'


def run(scenario='normal', max_steps=8):
    if scenario not in ('normal', 'slip', 'missing'):
        raise ValueError('unknown scenario')
    robot = Robot(slip=scenario == 'slip', missing=scenario == 'missing')
    trace = []
    for step in range(1, max_steps + 1):
        skill = choose(robot.state)
        args = {'object_id': 'bottle'} if skill in ('pick', 'place') else {}
        request = json.dumps({'skill': skill, 'arguments': args})
        result = robot.execute(parse_request(request))
        trace.append({'step': step, 'skill': skill, 'result': result, 'state': dict(robot.state)})
        if result == 'success':
            return {'status': 'success', 'trace': trace}
    return {'status': 'budget_exhausted', 'trace': trace}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--scenario', choices=['normal', 'slip', 'missing'], default='normal')
    parser.add_argument('--max-steps', type=int, default=8)
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    report = run(args.scenario, args.max_steps)
    text = json.dumps(report, ensure_ascii=False, indent=2)
    print(text)
    if args.out:
        args.out.write_text(text, encoding='utf-8')


if __name__ == '__main__':
    main()
