const sim = require('../docs/sim.js');
const expect = {
  'normal react': ['success', 8, true],
  'normal plan': ['success', 8, true],
  'slip react': ['success', 10, true],
  'slip plan': ['needs_help', 9, false],
  'missing-evidence react': ['success', 9, true],
  'missing-evidence plan': ['needs_help', 9, false],
  'stale-evidence react': ['success', 9, true],
  'stale-evidence plan': ['needs_help', 9, false],
  'low-battery react': ['needs_help', 1, false],
  'low-battery plan': ['safety_stop', 1, false],
  'estop react': ['needs_help', 1, false],
  'estop plan': ['safety_stop', 1, false],
  'collision react': ['needs_help', 1, false],
  'collision plan': ['safety_stop', 1, false],
  'offline react': ['needs_help', 1, false],
  'offline plan': ['safety_stop', 1, false],
  'empty-fridge react': ['success', 10, true],
  'empty-fridge plan': ['needs_help', 9, false],
  'missing-object react': ['needs_help', 6, false],
  'missing-object plan': ['needs_help', 9, false]
};
let failed = 0;
for (const [key, want] of Object.entries(expect)) {
  const [scenario, mode] = key.split(' ');
  const r = sim.run(scenario, mode);
  const got = [r.status, r.steps, r.success];
  if (got.join() !== want.join()) {
    failed += 1;
    console.error('MISMATCH', key, 'got', got, 'want', want);
  }
}
const team = sim.run('slip', 'team');
if (team.status !== 'success' || team.steps !== 10 || team.messages.length !== 30) {
  failed += 1;
  console.error('MISMATCH team', team.status, team.steps, team.messages.length);
}
const codes = sim.contracts().map(x => x.code);
if (codes.join() !== 'not_verified,pick_precondition,unknown_skill,estop') {
  failed += 1;
  console.error('MISMATCH contracts', codes);
}
const moved = sim.run('low-battery', 'react').trace.some(s => s.request.skill === 'navigate');
if (moved) { failed += 1; console.error('low-battery react moved'); }
if (failed) process.exit(1);
console.log('sim ok', Object.keys(expect).length, 'cases');
