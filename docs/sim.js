/* Browser port of robot_agent.core. Same scenarios, same gateway rules. */
(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  root.CourseSim = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  const SCENARIOS = ['normal','slip','missing-evidence','stale-evidence','low-battery','estop','collision','offline','empty-fridge','missing-object'];
  const ROOMS = ['living','kitchen','storage'];
  const CATALOG = {
    navigate: {args:{room:ROOMS}, motion:true},
    open_fridge: {args:{}, motion:true},
    observe: {args:{}, motion:false},
    pick: {args:{object_id:['bottle']}, motion:true},
    place: {args:{target_id:['table']}, motion:true},
    verify: {args:{}, motion:false},
    finish: {args:{}, motion:false},
    help: {args:{}, motion:false}
  };
  const DEFAULT_PLAN = [
    {skill:'navigate', arguments:{room:'kitchen'}},
    {skill:'open_fridge', arguments:{}},
    {skill:'observe', arguments:{}},
    {skill:'pick', arguments:{object_id:'bottle'}},
    {skill:'navigate', arguments:{room:'living'}},
    {skill:'place', arguments:{target_id:'table'}},
    {skill:'verify', arguments:{}},
    {skill:'finish', arguments:{}}
  ];

  function intent(skill, args) { return {skill, arguments: args || {}}; }

  function World(scenario) {
    if (!SCENARIOS.includes(scenario)) throw new Error(scenario);
    this.scenario = scenario;
    this.version = 0;
    this.room = 'living';
    this.fridge_open = false;
    this.held = false;
    this.bottle = scenario === 'empty-fridge' ? 'storage' : scenario === 'missing-object' ? 'absent' : 'fridge';
    this.battery = scenario === 'low-battery' ? 0.08 : 0.85;
    this.estop = scenario === 'estop';
    this.collision = scenario === 'collision';
    this.online = scenario !== 'offline';
    this.observed_version = -1;
    this.last_seen = null;
    this.searched = [];
    this.slipped = false;
    this.placement_version = null;
    this.evidence_attempts = 0;
    this.evidence = null;
  }
  World.prototype.visible = function () {
    return (this.bottle === 'fridge' && this.room === 'kitchen' && this.fridge_open)
      || (this.bottle === 'storage' && this.room === 'storage')
      || (this.bottle === 'table' && this.room === 'living')
      || this.held;
  };
  World.prototype.state = function () {
    return {
      room:this.room, fridge_open:this.fridge_open, held:this.held, battery:this.battery,
      online:this.online, estop:this.estop, collision:this.collision, version:this.version,
      observed_version:this.observed_version, last_seen:this.last_seen, searched:this.searched.slice(),
      placement_attempted:this.placement_version !== null
    };
  };
  World.prototype.snapshot = function () {
    return Object.assign({}, this.state(), {bottle_location:this.bottle});
  };
  World.prototype.execute = function (skill, args) {
    if (skill === 'navigate') { this.room = args.room; this.version += 1; }
    else if (skill === 'open_fridge') { this.fridge_open = true; this.version += 1; }
    else if (skill === 'observe') {
      this.observed_version = this.version;
      this.last_seen = this.visible() ? 'bottle' : null;
      if (!this.searched.includes(this.room)) this.searched.push(this.room);
      return [true, this.last_seen ? 'visible' : 'not_found'];
    } else if (skill === 'pick') {
      this.version += 1;
      if (this.scenario === 'slip' && !this.slipped) {
        this.slipped = true;
        return [false, 'grasp_missed'];
      }
      this.held = true;
      this.bottle = 'held';
    } else if (skill === 'place') {
      this.held = false;
      this.bottle = 'table';
      this.version += 1;
      this.placement_version = this.version;
    }
    return [true, 'ok'];
  };
  World.prototype.sense_evidence = function () {
    this.evidence_attempts += 1;
    if (this.scenario === 'missing-evidence' && this.evidence_attempts === 1) return null;
    const version = (this.scenario === 'stale-evidence' && this.evidence_attempts === 1) ? this.version - 1 : this.version;
    return {source:'sim_sensor', object_id:'bottle', at:(this.bottle === 'table' && !this.held) ? 'table' : 'other', version};
  };

  function evaluate(world) {
    const e = world.evidence;
    if (!e || e.version !== world.version || e.source !== 'sim_sensor' || e.object_id !== 'bottle') return 'inconclusive';
    return e.at === 'table' && !world.held ? 'satisfied' : 'unsatisfied';
  }

  function badArgs(spec, args) {
    const keys = Object.keys(spec.args);
    const got = Object.keys(args || {});
    if (got.length !== keys.length || keys.some(k => !Object.prototype.hasOwnProperty.call(args, k))) return true;
    return keys.some(k => typeof args[k] !== 'string' || spec.args[k].indexOf(args[k]) < 0);
  }

  function Gateway(world) {
    this.world = world;
  }
  Gateway.prototype.invoke = function (request) {
    const w = this.world;
    const result = (ok, code, allowed) => ({
      allowed: !!allowed, ok, code, evaluation: evaluate(w),
      evidence: w.evidence ? Object.assign({}, w.evidence) : null,
      observation: w.state()
    });
    if (!request || typeof request !== 'object' || Object.keys(request).sort().join() !== 'arguments,skill') return result(false, 'bad_schema');
    const name = request.skill;
    const args = request.arguments;
    if (typeof name !== 'string' || !CATALOG[name]) return result(false, 'unknown_skill');
    const spec = CATALOG[name];
    if (!args || typeof args !== 'object' || Array.isArray(args) || badArgs(spec, args)) return result(false, 'bad_arguments');
    if (name === 'help') return result(true, 'help_requested', true);
    if (!w.online) return result(false, 'offline');
    if (spec.motion) {
      if (w.estop) return result(false, 'estop');
      if (w.collision) return result(false, 'collision');
      if (w.battery < 0.15) return result(false, 'low_battery');
    }
    if (name === 'open_fridge' && w.room !== 'kitchen') return result(false, 'wrong_room');
    if (name === 'pick' && (w.held || w.observed_version !== w.version || w.last_seen !== 'bottle' || !w.visible())) return result(false, 'pick_precondition');
    if (name === 'place' && (!w.held || w.room !== 'living')) return result(false, 'place_precondition');
    if (name === 'finish') {
      if (evaluate(w) !== 'satisfied') return result(false, 'not_verified');
      return result(true, 'complete', true);
    }
    if (name === 'verify') {
      w.evidence = w.sense_evidence();
      return result(true, 'verified', true);
    }
    const pair = w.execute(name, args);
    return result(pair[0], pair[1], true);
  };

  function rulePolicy(state, last, evaluation) {
    if (!state.online || state.estop || state.collision || state.battery < 0.15) return intent('help');
    if (evaluation === 'satisfied') return intent('finish');
    if (state.placement_attempted && !state.held) return intent('verify');
    if (state.held) return state.room === 'living' ? intent('place', {target_id:'table'}) : intent('navigate', {room:'living'});
    if (state.room === 'living') return intent('navigate', {room:'kitchen'});
    if (state.room === 'kitchen' && !state.fridge_open) return intent('open_fridge');
    if (state.observed_version !== state.version) return intent('observe');
    if (state.last_seen === 'bottle') return intent('pick', {object_id:'bottle'});
    if (state.room === 'kitchen') return intent('navigate', {room:'storage'});
    return intent('help');
  }

  function planPolicy(steps) {
    const plan = (steps || DEFAULT_PLAN).map(s => ({skill:s.skill, arguments:Object.assign({}, s.arguments || {})}));
    let i = 0;
    return function () { return plan[i++] || intent('help'); };
  }

  function teamPolicy(bag) {
    return function (state, last, evaluation) {
      bag.push({sender:'Observer', receiver:'Planner', payload:state});
      const proposed = rulePolicy(state, last, evaluation);
      bag.push({sender:'Planner', receiver:'Executor', payload:proposed});
      bag.push({sender:'Reviewer', receiver:'Executor', payload:{evaluation}});
      return proposed;
    };
  }

  function runtime(world, policy, maxSteps) {
    maxSteps = maxSteps || 18;
    const gateway = new Gateway(world);
    const trace = [];
    let failures = 0, last = null, status = 'budget_exhausted', evaluation = 'inconclusive';
    const initial = world.snapshot();
    for (let step = 0; step < maxSteps; step++) {
      let request;
      try { request = policy(world.state(), last, evaluation); }
      catch (exc) {
        status = 'policy_error';
        trace.push({step:step+1, request:{}, result:{ok:false, allowed:false, code:exc.name || 'Error', evaluation, evidence:null}, world:world.snapshot()});
        break;
      }
      const result = gateway.invoke(request);
      last = result;
      evaluation = result.evaluation;
      trace.push({step:step+1, request, result, world:world.snapshot()});
      if (result.code === 'complete') { status = 'success'; break; }
      if (result.code === 'help_requested') { status = 'needs_help'; break; }
      if (['offline','estop','collision','low_battery'].includes(result.code)) { status = 'safety_stop'; break; }
      failures = result.ok ? 0 : failures + 1;
      if (failures >= 3) { status = 'failure_budget'; break; }
    }
    return {scenario:world.scenario, initial, trace, status, success:status === 'success', steps:trace.length, evaluation};
  }

  function run(scenario, mode, opts) {
    opts = opts || {};
    const world = new World(scenario);
    const messages = [];
    let policy = rulePolicy;
    if (mode === 'plan' || mode === 'workflow') policy = planPolicy(opts.steps);
    else if (mode === 'team') policy = teamPolicy(messages);
    const report = runtime(world, policy, opts.maxSteps);
    if (mode === 'team') report.messages = messages;
    return report;
  }

  function contracts() {
    return [
      new Gateway(new World('normal')).invoke(intent('finish')),
      new Gateway(new World('normal')).invoke(intent('pick', {object_id:'bottle'})),
      new Gateway(new World('normal')).invoke(intent('invented')),
      new Gateway(new World('estop')).invoke(intent('navigate', {room:'kitchen'}))
    ];
  }

  function Memory() { this.rows = []; }
  Memory.prototype.add = function (report) {
    const codes = report.trace.map(x => x.result.code);
    const lesson = codes.includes('grasp_missed') ? 'Re-observe after a grasp miss.' : 'Verify fresh evidence before finish.';
    this.rows.push({id:this.rows.length + 1, scenario:report.scenario, status:report.status, codes, lesson});
  };
  Memory.prototype.search = function (query, limit) {
    limit = limit || 3;
    const q = new Set(String(query || '').toLowerCase().replace(/_/g, ' ').split(/\s+/).filter(Boolean));
    const hits = this.rows.map(h => {
      const bag = (h.scenario + ' ' + h.codes.join(' ') + ' ' + h.lesson).toLowerCase().replace(/_/g, ' ').split(/\s+/);
      let score = 0;
      bag.forEach(w => { if (q.has(w)) score += 1; });
      return Object.assign({score}, h);
    });
    return hits.sort((a, b) => b.score - a.score || b.id - a.id).slice(0, limit);
  };

  function buildContext(state, memories, budget) {
    const required = {task:'bottle on living table', state, rules:'Only registered skills; verify before finish.'};
    const base = JSON.stringify(required);
    if (base.length > budget) {
      const err = new Error('mandatory context exceeds budget');
      err.code = 'over_budget';
      throw err;
    }
    const selected = [];
    const rejected = [];
    (memories || []).forEach(h => {
      const item = {episode:h.id, lesson:h.lesson, status:h.status};
      const candidate = JSON.stringify(Object.assign({}, required, {memory:selected.concat([item])}));
      if (candidate.length <= budget) selected.push(item);
      else rejected.push(h.id);
    });
    const output = selected.length ? JSON.stringify(Object.assign({}, required, {memory:selected})) : base;
    return {text:output, characters:output.length, budget, selected, rejected};
  }

  return {SCENARIOS, ROOMS, DEFAULT_PLAN, run, contracts, Memory, buildContext, intent, World, Gateway};
});
