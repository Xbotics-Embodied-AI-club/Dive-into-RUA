"""Export six deterministic real Python simulation traces for offline playback."""
import contextlib
import io
import json
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from agent import RobotAgent
from sim import PlanarSim

def generate():
    output = {}
    for mode in ('plan', 'react', 'hybrid'):
        for slip in (False, True):
            env = PlanarSim(seed=0, inject_slip=slip)
            runner = RobotAgent(env, mode)
            steps = []
            execute = runner.executor.execute
            def tracked(action):
                start = len(env.frames)-1
                result = execute(action)
                steps.append({'start': start, 'end': len(env.frames)-1, 'action': action, 'result': result})
                return result
            runner.executor.execute = tracked
            with contextlib.redirect_stdout(io.StringIO()):
                report = runner.run('Sort every red and blue object into matching bins.')
            output[f'{mode}-{int(slip)}'] = {'frames': env.frames, 'steps': steps, 'success': report['success'], 'reflections': report['reflections']}
    path = ROOT / 'docs' / 'demo-data.js'
    path.write_text('window.ROBOT_TRACES = ' + json.dumps(output, separators=(',', ':'), ensure_ascii=True) + ';\n', encoding='utf-8')
    print(f'Exported {len(output)} recorded episodes to {path.relative_to(ROOT)}')
if __name__ == '__main__':
    generate()
