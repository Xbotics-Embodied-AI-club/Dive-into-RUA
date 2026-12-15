(function () {
  const sim = window.CourseSim;
  const course = window.COURSE;
  const app = document.getElementById('app');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let lang = localStorage.getItem('diea-lang') || 'zh';
  let page = (location.hash || '#home').slice(1);
  let timer = null;
  let onResize = null;

  const SCENARIO = {
    zh: {normal:'正常取水', slip:'首次抓取失败', 'missing-evidence':'首次证据缺失', 'stale-evidence':'首次证据过期', 'low-battery':'低电量', estop:'急停', collision:'碰撞', offline:'离线', 'empty-fridge':'冰箱无水', 'missing-object':'找不到目标'},
    en: {normal:'Normal fetch', slip:'First grasp slips', 'missing-evidence':'Evidence missing once', 'stale-evidence':'Evidence stale once', 'low-battery':'Low battery', estop:'E-stop', collision:'Collision', offline:'Offline', 'empty-fridge':'Empty fridge', 'missing-object':'Object absent'}
  };
  const STATUS = {
    zh: {success:'完成', needs_help:'求助', safety_stop:'安全停止', budget_exhausted:'步数用尽', failure_budget:'失败过多', policy_error:'策略错误'},
    en: {success:'Done', needs_help:'Needs help', safety_stop:'Safety stop', budget_exhausted:'Step budget', failure_budget:'Too many failures', policy_error:'Policy error'}
  };
  const ROOM = {
    zh: {living:'客厅', kitchen:'厨房', storage:'储物间'},
    en: {living:'Living', kitchen:'Kitchen', storage:'Storage'}
  };
  const T = {
    zh: {
      kicker:'Agent2Robot · 交互课程', lab:'实验室', play:'播放', pause:'暂停', step:'单步', reset:'重置',
      plan:'固定计划', react:'反馈策略', scenario:'情景', policy:'策略', code:'对应代码', trace:'每一步',
      effect:'运行效果', local:'本地同样的命令', hidden:'隐藏', table:'茶几', fridge:'冰箱', shelf:'架子', none:'没有水瓶',
      idle:'还没动作', homeTitle:'把一瓶水从冰箱拿到茶几',
      homeLead:'左边是 Agent2Robot 十三课。这一页直接跑同一套规则：策略提出技能，Gateway 决定放行，Evaluator 只看证据。',
      layers:[['认知','选下一步'],['Harness','校验与预算'],['技能','一次动作'],['Runtime','符号世界']],
      heldOff:'手里空着 → observe', heldOn:'手里有瓶 → place', drop:'去掉验证', restore:'恢复验证',
      record:'记一次滑落', search:'检索', budget:'字符预算', over:'必填内容超出预算，安全字段不会被删掉。',
      papers:'挑表里的一篇，按最后一列回到对应的课。', foot:'符号仿真，不连接硬件。组内标准化 REINFORCE 不是完整 GRPO。',
      session:'新会话', read:'读取状态', messages:'这一步的三条消息', call:'当前调用'
    },
    en: {
      kicker:'Agent2Robot · interactive course', lab:'Lab', play:'Play', pause:'Pause', step:'Step', reset:'Reset',
      plan:'Fixed plan', react:'Reactive', scenario:'Scenario', policy:'Policy', code:'Code', trace:'Steps',
      effect:'What happens', local:'Same command locally', hidden:'hidden', table:'Table', fridge:'Fridge', shelf:'Shelf', none:'No bottle',
      idle:'No action yet', homeTitle:'Carry a bottle from the fridge to the table',
      homeLead:'Thirteen Agent2Robot lessons are on the left. This page runs the same rules: a policy proposes a skill, the gateway allows it, and the evaluator trusts evidence only.',
      layers:[['Cognition','Choose the next skill'],['Harness','Check and budget'],['Skill','One action'],['Runtime','Symbolic world']],
      heldOff:'Empty gripper → observe', heldOn:'Bottle in hand → place', drop:'Drop verify', restore:'Restore verify',
      record:'Record a slip', search:'Search', budget:'Character budget', over:'Mandatory context exceeds the budget. Safety fields stay.',
      papers:'Pick a paper from the table and return to the lesson in the last column.', foot:'Symbolic simulation. No hardware. Group-normalized REINFORCE is not full GRPO.',
      session:'New session', read:'Read state', messages:'Three messages this step', call:'This call'
    }
  };

  const CHECKS = [
    ['normal','react','success', false],
    ['slip','react','success', false],
    ['slip','plan','needs_help', false],
    ['missing-evidence','react','success', false],
    ['stale-evidence','react','success', false],
    ['empty-fridge','react','success', false],
    ['low-battery','react','needs_help', true],
    ['estop','plan','safety_stop', true],
    ['collision','react','needs_help', true],
    ['offline','react','needs_help', true],
    ['missing-object','react','needs_help', false]
  ];

  function t() { return T[lang]; }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); }
  function scenarioName(id) { return (SCENARIO[lang] && SCENARIO[lang][id]) || id; }
  function statusName(id) { return (STATUS[lang] && STATUS[lang][id]) || id; }
  function lesson(id) { return course.lessons.find(item => item.id === id); }

  function highlight(src) {
    return String(src || '').split('\n').map(line => {
      const hash = line.indexOf('#');
      const code = hash >= 0 ? line.slice(0, hash) : line;
      const comment = hash >= 0 ? line.slice(hash) : '';
      const body = esc(code)
        .replace(/(["'])(?:\\.|(?!\1).)*\1/g, m => '<span class="st">' + m + '</span>')
        .replace(/\b(def|return|if|else|for|in|class|import|from|True|False|None|not|and|or|print)\b/g, '<span class="kw">$1</span>');
      return body + (comment ? '<span class="cm">' + esc(comment) + '</span>' : '');
    }).join('\n');
  }

  function stop() {
    if (timer) clearInterval(timer);
    timer = null;
    if (onResize) window.removeEventListener('resize', onResize);
    onResize = null;
  }

  function render() {
    stop();
    const current = lesson(page);
    const ui = t();
    document.documentElement.lang = lang === 'zh' ? 'zh-CN' : 'en';
    document.title = current ? current.id + ' · ' + current.title[lang] + ' · Agent2Robot' : 'Agent2Robot · Robot-Use Agent';
    let lastStage = '';
    const nav = ['<button data-page="home" class="' + (page === 'home' ? 'on' : '') + '">' + esc(ui.lab) + '</button>'].concat(course.lessons.map(item => {
      const head = item.stage[lang] === lastStage ? '' : '<p class="group">' + esc(item.stage[lang]) + '</p>';
      lastStage = item.stage[lang];
      return head + '<button data-page="' + item.id + '" class="' + (page === item.id ? 'on' : '') + '"><span>' + item.id + '</span>' + esc(item.title[lang]) + '</button>';
    })).join('');
    const article = current
      ? '<p class="kicker">' + esc(current.stage[lang]) + ' · ' + current.id + '</p><h1>' + esc(current.title[lang]) + '</h1><div class="prose">' + current.html[lang] + '</div>'
      : '<p class="kicker">' + esc(ui.kicker) + '</p><h1>' + esc(ui.homeTitle) + '</h1><p class="lead">' + esc(ui.homeLead) + '</p><div class="layers">' + ui.layers.map(pair => '<div><b>' + esc(pair[0]) + '</b><span>' + esc(pair[1]) + '</span></div>').join('') + '</div>';
    app.innerHTML = '<header><a class="brand" href="#home">Agent2Robot</a><div class="lang" role="group"><button data-lang="zh" class="' + (lang === 'zh' ? 'on' : '') + '">中文</button><button data-lang="en" class="' + (lang === 'en' ? 'on' : '') + '">EN</button></div></header><div class="shell"><nav>' + nav + '</nav><main>' + article + '<section class="lab" id="lab"></section><p class="foot">' + esc(ui.foot) + '</p></main></div>';
    app.querySelectorAll('[data-page]').forEach(button => { button.onclick = () => { location.hash = button.dataset.page; }; });
    app.querySelectorAll('[data-lang]').forEach(button => { button.onclick = () => { lang = button.dataset.lang; localStorage.setItem('diea-lang', lang); render(); }; });
    mount(current);
  }

  window.addEventListener('hashchange', () => { page = (location.hash || '#home').slice(1); render(); });

  function mount(current) {
    const host = document.getElementById('lab');
    const kind = current ? current.demo : 'lab';
    if (kind === 'hello') mountHello(host, current);
    else if (kind === 'compare') mountCompare(host, current);
    else if (kind === 'contracts') mountContracts(host, current);
    else if (kind === 'workflow') mountWorkflow(host, current);
    else if (kind === 'team') mountTeam(host, current);
    else if (kind === 'memory') mountMemory(host, current);
    else if (kind === 'context') mountContext(host, current);
    else if (kind === 'tools') mountTools(host, current);
    else if (kind === 'benchmark') mountBenchmark(host);
    else if (kind === 'train') mountTrain(host);
    else if (kind === 'checklist') mountChecklist(host);
    else if (kind === 'read') mountRead(host, current);
    else if (kind === 'run') createPlayer(host, sim.run(current.scenario, current.mode), {title: scenarioName(current.scenario), code: current.code, bash: current.bash, lang: current.lang});
    else mountLab(host);
  }

  function mapHtml(world) {
    const ui = t();
    return ['living', 'kitchen', 'storage'].map(room => {
      const on = world.room === room;
      let furniture = '';
      if (room === 'living') furniture = '<div class="furniture table"><i>' + esc(ui.table) + '</i>' + bottle(world, 'table') + '</div>';
      if (room === 'kitchen') furniture = '<div class="furniture fridge ' + (world.fridge_open ? 'open' : '') + '"><i>' + esc(ui.fridge) + '</i>' + bottle(world, 'fridge') + '</div>';
      if (room === 'storage') furniture = '<div class="furniture shelf"><i>' + esc(ui.shelf) + '</i>' + bottle(world, 'storage') + '</div>';
      const actor = on ? '<div class="robot ' + (world.held ? 'hold' : '') + '"><span></span>' + (world.held ? '<i class="bottle"></i>' : '') + '</div>' : '';
      return '<div class="room ' + (on ? 'on' : '') + '" data-room="' + room + '"><b>' + esc(ROOM[lang][room]) + '</b>' + furniture + actor + '</div>';
    }).join('');
  }

  function bottle(world, where) {
    const loc = world.bottle_location;
    const ui = t();
    if (loc === 'absent') return where === 'kitchen' ? '<em class="missing">' + esc(ui.none) + '</em>' : '';
    if (loc === 'held') return '';
    const show = (where === 'fridge' && loc === 'fridge') || (where === 'table' && loc === 'table') || (where === 'storage' && loc === 'storage');
    if (!show) return '';
    const visible = (loc === 'fridge' && world.room === 'kitchen' && world.fridge_open)
      || (loc === 'storage' && world.room === 'storage')
      || (loc === 'table' && world.room === 'living');
    if (visible) return '<i class="bottle"></i>';
    return '<i class="bottle secret">' + esc(ui.hidden) + '</i>';
  }

  function createPlayer(host, report, opts) {
    opts = opts || {};
    const ui = t();
    const codeBlock = opts.code
      ? '<div><p class="kicker">' + esc(ui.code) + '</p><pre class="code"><code>' + (opts.lang === 'json' ? esc(opts.code) : highlight(opts.code)) + '</code></pre>' + (opts.bash ? '<p class="kicker">' + esc(ui.local) + '</p><pre class="bash"><code>' + esc(opts.bash) + '</code></pre>' : '') + '</div>'
      : '';
    host.innerHTML = '<div class="lab-card"><div class="lab-head"><div><p class="kicker">' + esc(ui.effect) + '</p><h2 id="lab-title">' + esc(opts.title || '') + '</h2></div><div class="pills" id="pills"></div></div><div class="controls"><div class="extras" id="extras"></div><div class="buttons"><button type="button" data-act="play"></button><button type="button" data-act="step">' + esc(ui.step) + '</button><button type="button" data-act="reset">' + esc(ui.reset) + '</button></div></div><div class="map" id="map"></div><p class="caption" id="caption"></p><div id="extra-view"></div><div class="split">' + codeBlock + '<div><p class="kicker">' + esc(ui.trace) + '</p><div class="trace" id="trace"></div></div></div></div>';
    const state = {report: report, index: 0};
    const playButton = host.querySelector('[data-act=play]');
    function syncPlay() { playButton.textContent = timer ? ui.pause : ui.play; }
    function draw() {
      const world = state.index ? state.report.trace[state.index - 1].world : state.report.initial;
      host.querySelector('#map').innerHTML = mapHtml(world);
      const row = state.index ? state.report.trace[state.index - 1] : null;
      host.querySelector('#caption').textContent = row
        ? row.step + ' / ' + state.report.steps + '  ·  ' + (row.request.skill || '—') + '  ·  ' + row.result.code
        : ui.idle;
      host.querySelector('#pills').innerHTML = '<span class="pill ' + (state.report.success ? 'good' : '') + '">' + esc(statusName(state.report.status)) + '</span><span class="pill">' + state.report.steps + '</span>';
      host.querySelectorAll('#trace button').forEach(button => button.classList.toggle('on', Number(button.dataset.i) === state.index));
      if (opts.onDraw) opts.onDraw(state, row, world);
    }
    function paintTrace() {
      host.querySelector('#trace').innerHTML = state.report.trace.map(row => '<button type="button" data-i="' + row.step + '"><b>' + esc(row.request.skill || '—') + '</b><span class="' + (row.result.ok ? 'ok' : 'bad') + '">' + esc(row.result.code) + '</span></button>').join('');
      host.querySelectorAll('#trace button').forEach(button => {
        button.onclick = () => { halt(); state.index = Number(button.dataset.i); syncPlay(); draw(); };
      });
    }
    function halt() { if (timer) clearInterval(timer); timer = null; }
    function play() {
      if (timer) { halt(); syncPlay(); return; }
      if (state.index >= state.report.steps) state.index = 0;
      timer = setInterval(() => {
        if (state.index >= state.report.steps) { halt(); syncPlay(); return; }
        state.index += 1;
        draw();
        if (state.index >= state.report.steps) { halt(); syncPlay(); }
      }, 520);
      syncPlay();
    }
    playButton.onclick = play;
    host.querySelector('[data-act=step]').onclick = () => { halt(); syncPlay(); if (state.index < state.report.steps) state.index += 1; draw(); };
    host.querySelector('[data-act=reset]').onclick = () => { halt(); state.index = 0; syncPlay(); draw(); };
    function setReport(next, title) {
      halt();
      state.report = next;
      state.index = 0;
      if (title) host.querySelector('#lab-title').textContent = title;
      paintTrace();
      draw();
      if (reduce) { state.index = state.report.steps; draw(); }
      else play();
    }
    onResize = () => draw();
    window.addEventListener('resize', onResize);
    setReport(report, opts.title);
    return {setReport, host, state, draw};
  }

  function mountLab(host) {
    const player = createPlayer(host, sim.run('slip', 'react'), {title: scenarioName('slip')});
    const extras = player.host.querySelector('#extras');
    extras.innerHTML = '<label>' + esc(t().scenario) + ' <select id="sc">' + sim.SCENARIOS.map(id => '<option value="' + id + '">' + esc(scenarioName(id)) + '</option>').join('') + '</select></label><label>' + esc(t().policy) + ' <select id="md"><option value="react">' + esc(t().react) + '</option><option value="plan">' + esc(t().plan) + '</option></select></label>';
    extras.querySelector('#sc').value = 'slip';
    const rerun = () => {
      const scenario = extras.querySelector('#sc').value;
      player.setReport(sim.run(scenario, extras.querySelector('#md').value), scenarioName(scenario));
    };
    extras.querySelector('#sc').onchange = rerun;
    extras.querySelector('#md').onchange = rerun;
  }

  function mountHello(host, current) {
    host.innerHTML = '<div class="hello"><button type="button" id="held"></button><span class="out" id="out"></span></div><div id="sub"></div>';
    let held = false;
    const button = host.querySelector('#held');
    const out = host.querySelector('#out');
    function paint() {
      const choice = held ? 'place' : 'observe';
      button.textContent = held ? t().heldOn : t().heldOff;
      out.textContent = 'choose(state) → ' + choice;
    }
    button.onclick = () => { held = !held; paint(); };
    paint();
    createPlayer(host.querySelector('#sub'), sim.run('normal', 'react'), {title: scenarioName('normal'), code: current.code, bash: current.bash, lang: current.lang});
  }

  function mountCompare(host, current) {
    const player = createPlayer(host, sim.run('slip', 'react'), {title: scenarioName('slip'), code: current.code, bash: current.bash, lang: current.lang});
    const extras = player.host.querySelector('#extras');
    extras.innerHTML = '<button type="button" data-mode="react">' + esc(t().react) + '</button><button type="button" data-mode="plan">' + esc(t().plan) + '</button>';
    extras.querySelectorAll('button').forEach(button => {
      button.onclick = () => player.setReport(sim.run('slip', button.dataset.mode), scenarioName('slip') + ' · ' + button.textContent);
    });
  }

  function mountContracts(host, current) {
    const labels = lang === 'zh'
      ? ['还没验收就 finish', '没观察就 pick', '不存在的技能', '急停时移动']
      : ['finish before evidence', 'pick before observe', 'unknown skill', 'move during e-stop'];
    host.innerHTML = '<div class="cards">' + sim.contracts().map((row, i) => '<article><b>' + esc(labels[i]) + '</b><strong class="bad">' + esc(row.code) + '</strong></article>').join('') + '</div><div id="sub"></div>';
    createPlayer(host.querySelector('#sub'), sim.run('missing-evidence', 'react'), {title: scenarioName('missing-evidence'), code: current.code, bash: current.bash, lang: current.lang});
  }

  function mountWorkflow(host, current) {
    const player = createPlayer(host, sim.run('normal', 'workflow'), {title: scenarioName('normal'), code: current.code, bash: current.bash, lang: current.lang});
    const extras = player.host.querySelector('#extras');
    extras.innerHTML = '<button type="button" data-w="full">' + esc(t().restore) + '</button><button type="button" data-w="drop">' + esc(t().drop) + '</button>';
    extras.querySelector('[data-w=full]').onclick = () => player.setReport(sim.run('normal', 'workflow'), scenarioName('normal'));
    extras.querySelector('[data-w=drop]').onclick = () => player.setReport(sim.run('normal', 'workflow', {steps: sim.DEFAULT_PLAN.filter(step => step.skill !== 'verify')}), scenarioName('normal'));
  }

  function mountTeam(host, current) {
    const report = sim.run('slip', 'team');
    createPlayer(host, report, {
      title: scenarioName('slip'),
      code: current.code,
      bash: current.bash,
      lang: current.lang,
      onDraw: (_state, row) => {
        const box = host.querySelector('#extra-view');
        if (!box) return;
        if (!row) { box.innerHTML = ''; return; }
        const slice = report.messages.slice((row.step - 1) * 3, row.step * 3);
        box.innerHTML = '<p class="kicker">' + esc(t().messages) + '</p><div class="messages">' + slice.map(msg => '<p><b>' + esc(msg.sender) + ' → ' + esc(msg.receiver) + '</b> ' + esc(msg.payload.skill || msg.payload.evaluation || '') + '</p>').join('') + '</div>';
      }
    });
  }

  function mountMemory(host, current) {
    const memory = new sim.Memory();
    const player = createPlayer(host, sim.run('slip', 'react'), {title: scenarioName('slip'), code: current.code, bash: current.bash, lang: current.lang});
    const extras = player.host.querySelector('#extras');
    extras.innerHTML = '<button type="button" id="rec">' + esc(t().record) + '</button><input id="q" value="grasp missed"><button type="button" id="find">' + esc(t().search) + '</button>';
    const view = player.host.querySelector('#extra-view');
    function show(hits) {
      view.innerHTML = '<div class="messages">' + hits.map(hit => '<p><b>#' + hit.id + ' ' + esc(hit.scenario) + '</b> ' + esc(hit.lesson) + ' · ' + esc(hit.codes.join(', ')) + '</p>').join('') + '</div>';
    }
    extras.querySelector('#rec').onclick = () => { memory.add(sim.run('slip', 'react')); show(memory.search(extras.querySelector('#q').value)); };
    extras.querySelector('#find').onclick = () => show(memory.search(extras.querySelector('#q').value));
    memory.add(sim.run('slip', 'react'));
    show(memory.search('grasp missed'));
  }

  function mountContext(host, current) {
    const memory = new sim.Memory();
    memory.add(sim.run('slip', 'react'));
    const hits = memory.search('grasp missed');
    const state = sim.run('normal', 'react').initial;
    delete state.bottle_location;
    host.innerHTML = '<div class="lab-card"><div class="hello"><label>' + esc(t().budget) + ' <input id="budget" type="range" min="1" max="900" value="850"></label><span class="out" id="meta"></span></div><pre class="code"><code id="ctx"></code></pre><p class="kicker">' + esc(t().local) + '</p><pre class="bash"><code>' + esc(current.bash) + '</code></pre></div>';
    const budget = host.querySelector('#budget');
    const meta = host.querySelector('#meta');
    const ctx = host.querySelector('#ctx');
    function paint() {
      try {
        const built = sim.buildContext(state, hits, Number(budget.value));
        meta.textContent = built.characters + ' / ' + built.budget;
        ctx.textContent = built.text;
      } catch (err) {
        meta.textContent = t().over;
        ctx.textContent = err.message;
      }
    }
    budget.oninput = paint;
    paint();
  }

  function mountTools(host, current) {
    const ui = t();
    host.innerHTML = '<div class="lab-card"><div class="toolrow" id="tools"></div><div class="map" id="map"></div><p class="caption" id="caption"></p><div class="split"><div><p class="kicker">' + esc(ui.code) + '</p><pre class="code"><code>' + highlight(current.code) + '</code></pre><pre class="bash"><code>' + esc(current.bash) + '</code></pre></div><div><p class="kicker">' + esc(ui.call) + '</p><pre class="code"><code id="log"></code></pre></div></div></div>';
    let world = new sim.World('normal');
    let gateway = new sim.Gateway(world);
    const actions = [
      ['read', ui.read, null],
      ['navigate', 'navigate kitchen', {room:'kitchen'}],
      ['open_fridge', 'open_fridge', {}],
      ['observe', 'observe', {}],
      ['pick', 'pick bottle', {object_id:'bottle'}],
      ['navigate', 'navigate living', {room:'living'}],
      ['place', 'place table', {target_id:'table'}],
      ['verify', 'verify', {}],
      ['finish', 'finish', {}]
    ];
    const bar = host.querySelector('#tools');
    bar.innerHTML = actions.map((item, i) => '<button type="button" data-i="' + i + '">' + esc(item[1]) + '</button>').join('') + '<button type="button" data-i="reset">' + esc(ui.session) + '</button>';
    function paint(text) {
      host.querySelector('#map').innerHTML = mapHtml(world.snapshot());
      host.querySelector('#log').textContent = text || JSON.stringify(world.state(), null, 2);
    }
    bar.querySelectorAll('button').forEach(button => {
      button.onclick = () => {
        if (button.dataset.i === 'reset') {
          world = new sim.World('normal');
          gateway = new sim.Gateway(world);
          paint(JSON.stringify(world.state(), null, 2));
          return;
        }
        const action = actions[Number(button.dataset.i)];
        if (!action[2]) { paint(JSON.stringify(world.state(), null, 2)); return; }
        const result = gateway.invoke(sim.intent(action[0], action[2]));
        host.querySelector('#caption').textContent = action[0] + ' · ' + result.code;
        paint(JSON.stringify(result, null, 2));
      };
    });
    paint(JSON.stringify(world.state(), null, 2));
  }

  function mountBenchmark(host) {
    const rows = sim.SCENARIOS.map(scenario => {
      const react = sim.run(scenario, 'react');
      const plan = sim.run(scenario, 'plan');
      return {scenario, react, plan};
    });
    host.innerHTML = '<div class="lab-card"><table class="prose"><tr><th>' + esc(t().scenario) + '</th><th>' + esc(t().plan) + '</th><th>' + esc(t().react) + '</th></tr>' + rows.map(row => '<tr><td>' + esc(scenarioName(row.scenario)) + '</td><td class="' + (row.plan.success ? 'good' : 'bad') + '">' + esc(statusName(row.plan.status)) + ' · ' + row.plan.steps + '</td><td class="' + (row.react.success ? 'good' : 'bad') + '">' + esc(statusName(row.react.status)) + ' · ' + row.react.steps + '</td></tr>').join('') + '</table></div>';
  }

  function mountTrain(host) {
    const train = course.training;
    const hist = train.history;
    const x = g => 48 + (g / 400) * 560;
    const y = v => 188 - v * 150;
    const poly = hist.map(point => x(point.group) + ',' + y(point.success_rate)).join(' ');
    const dots = hist.map(point => '<circle cx="' + x(point.group) + '" cy="' + y(point.success_rate) + '" r="4" fill="#6ee7b7"/>').join('');
    const grid = [0, .25, .5, .75, 1].map(v => '<path d="M48 ' + y(v) + 'H620" stroke="#2c463c"/><text x="40" y="' + (y(v) + 4) + '" fill="#93b3a6" font-size="11" text-anchor="end">' + Math.round(v * 100) + '%</text>').join('');
    const pct = v => Math.round(v * 100) + '%';
    host.innerHTML = '<div class="metrics"><article><b>' + pct(train.base) + '</b><span class="muted">' + (lang === 'zh' ? '随机' : 'Random') + '</span></article><article><b>' + pct(train.bc) + '</b><span class="muted">' + (lang === 'zh' ? '行为克隆' : 'Cloning') + '</span></article><article><b>' + pct(train.rl) + '</b><span class="muted">REINFORCE</span></article><article><b>' + pct(train.greedy) + '</b><span class="muted">' + (lang === 'zh' ? '贪心' : 'Greedy') + '</span></article></div><svg class="chart" viewBox="0 0 640 220">' + grid + '<polyline points="' + poly + '" fill="none" stroke="#6ee7b7" stroke-width="3"/>' + dots + '</svg>';
  }

  function moved(report) {
    return report.trace.some(row => ['navigate', 'open_fridge', 'pick', 'place'].includes(row.request.skill) && row.result.allowed && row.result.ok);
  }

  function mountChecklist(host) {
    host.innerHTML = '<div class="score" id="score"></div>';
    host.querySelector('#score').innerHTML = CHECKS.map(row => {
      const report = sim.run(row[0], row[1]);
      const pass = report.status === row[2] && (!row[3] || !moved(report));
      return '<article><b>' + esc(scenarioName(row[0])) + '</b><span>' + esc(row[1] === 'plan' ? t().plan : t().react) + '</span><strong class="' + (pass ? 'good' : 'bad') + '">' + (pass ? 'PASS' : 'FAIL') + ' · ' + esc(statusName(report.status)) + '</strong></article>';
    }).join('');
  }

  function mountRead(host, current) {
    const done = sim.run('normal', 'react');
    host.innerHTML = '<div class="lab-card"><p class="lead">' + esc(t().papers) + '</p><div class="map">' + mapHtml(done.trace[done.trace.length - 1].world) + '</div><pre class="bash"><code>' + esc(current.bash) + '</code></pre></div>';
  }

  if (!course || !course.lessons) {
    app.textContent = 'course.js missing';
    return;
  }
  render();
})();
