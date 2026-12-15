'use strict';

const SVG_W = 680;
const SVG_H = 460;
const ORIGIN_X = 340;
const ORIGIN_Y = 230;
const SCALE = 220;
const STEPS = 40;

const $ = (id) => document.getElementById(id);

const state = {
  pA: [0.35, 0.30],
  pB: [0.45, -0.25],
  l1: 0.42,
  l2: 0.38,
  mode: 'joint',      // 'joint' | 'cartesian'
  profile: 'linear',  // 'linear' | 'cubic'
  stepIdx: 0,
  playing: false,
  timer: null,
};

function fk(q1, q2, l1, l2) {
  const elbow = [l1 * Math.cos(q1), l1 * Math.sin(q1)];
  const tip = [elbow[0] + l2 * Math.cos(q1 + q2), elbow[1] + l2 * Math.sin(q1 + q2)];
  return { elbow, tip };
}

function ikAnalytic(x, y, l1, l2) {
  const c = (x * x + y * y - l1 * l1 - l2 * l2) / (2 * l1 * l2);
  if (c < -1 - 1e-12 || c > 1 + 1e-12) return null;
  const clamped = Math.max(-1, Math.min(1, c));
  const q2 = Math.acos(clamped);
  const q1 = Math.atan2(y, x) - Math.atan2(l2 * Math.sin(q2), l1 + l2 * Math.cos(q2));
  return [q1, q2];
}

function blend(s, profile) {
  return profile === 'cubic' ? 3 * s * s - 2 * s * s * s : s;
}

function buildTrajectories() {
  const qa = ikAnalytic(state.pA[0], state.pA[1], state.l1, state.l2);
  const qb = ikAnalytic(state.pB[0], state.pB[1], state.l1, state.l2);
  const jointFrames = [];
  const cartFrames = [];

  for (let i = 0; i <= STEPS; i++) {
    const u = blend(i / STEPS, state.profile);
    const q1 = qa[0] + (qb[0] - qa[0]) * u;
    const q2 = qa[1] + (qb[1] - qa[1]) * u;
    jointFrames.push({ q: [q1, q2], ...fk(q1, q2, state.l1, state.l2) });

    const x = state.pA[0] + (state.pB[0] - state.pA[0]) * u;
    const y = state.pA[1] + (state.pB[1] - state.pA[1]) * u;
    const qc = ikAnalytic(x, y, state.l1, state.l2);
    if (qc) {
      cartFrames.push({ q: qc, ...fk(qc[0], qc[1], state.l1, state.l2) });
    }
  }
  return { jointFrames, cartFrames };
}

function stepSpeedsDeg(frames) {
  const out = [];
  for (let i = 1; i < frames.length; i++) {
    const dq1 = Math.abs(frames[i].q[0] - frames[i - 1].q[0]);
    const dq2 = Math.abs(frames[i].q[1] - frames[i - 1].q[1]);
    out.push((Math.max(dq1, dq2) * 180) / Math.PI);
  }
  return out;
}

function toSvg(x, y) {
  return [ORIGIN_X + x * SCALE, ORIGIN_Y - y * SCALE];
}

function renderChart(jSpeeds, cSpeeds) {
  const W = 420, H = 150, padL = 34, padR = 12, padT = 14, padB = 22;
  const plotW = W - padL - padR;
  const plotH = H - padT - padB;
  const maxV = Math.max(1, ...jSpeeds, ...cSpeeds) * 1.15;

  const toLine = (arr) =>
    arr.map((v, i) => {
      const x = padL + (i / Math.max(1, arr.length - 1)) * plotW;
      const y = padT + plotH - (v / maxV) * plotH;
      return `${x.toFixed(1)},${y.toFixed(1)}`;
    }).join(' ');

  const curX = padL + (Math.max(0, state.stepIdx - 1) / Math.max(1, STEPS - 1)) * plotW;

  $('chart').innerHTML = `
    <line x1="${padL}" y1="${padT}" x2="${padL}" y2="${padT + plotH}" stroke="#35506a"/>
    <line x1="${padL}" y1="${padT + plotH}" x2="${W - padR}" y2="${padT + plotH}" stroke="#35506a"/>
    <line x1="${curX.toFixed(1)}" y1="${padT}" x2="${curX.toFixed(1)}" y2="${padT + plotH}" stroke="#f1ce97" stroke-dasharray="3 3"/>
    <polyline points="${toLine(jSpeeds)}" fill="none" stroke="#69a9ff" stroke-width="2"/>
    <polyline points="${toLine(cSpeeds)}" fill="none" stroke="#5ed9b1" stroke-width="2"/>
    <text x="6" y="${padT + 8}" fill="#a2b3c9" font-size="10">${maxV.toFixed(1)}°</text>
    <text x="12" y="${padT + plotH}" fill="#a2b3c9" font-size="10">0°</text>
    <text x="${padL + 6}" y="${H - 6}" fill="#69a9ff" font-size="10">蓝: 关节空间</text>
    <text x="${padL + 96}" y="${H - 6}" fill="#5ed9b1" font-size="10">绿: 笛卡尔直线</text>
  `;
}

function render() {
  const { jointFrames, cartFrames } = buildTrajectories();
  const activeFrames = state.mode === 'joint' ? jointFrames : cartFrames;
  const frame = activeFrames[Math.min(state.stepIdx, activeFrames.length - 1)];

  const jSpeeds = stepSpeedsDeg(jointFrames);
  const cSpeeds = stepSpeedsDeg(cartFrames);
  const jMax = Math.max(...jSpeeds);
  const cMax = Math.max(...cSpeeds);

  $('seek').value = state.stepIdx;
  $('step-val').textContent = `${state.stepIdx} / ${STEPS}`;
  $('m-frame').textContent = `${state.stepIdx} / ${STEPS}`;
  $('m-mode').textContent = state.mode === 'joint' ? '关节空间' : '笛卡尔直线';
  $('m-tip').textContent = `(${frame.tip[0].toFixed(3)}, ${frame.tip[1].toFixed(3)})`;
  $('m-maxdq').textContent = `${(state.mode === 'joint' ? jMax : cMax).toFixed(2)}°`;

  $('traj-note').textContent =
    `关节空间最大单步转角: ${jMax.toFixed(2)}°/step\n` +
    `笛卡尔直线最大单步转角: ${cMax.toFixed(2)}°/step\n` +
    `时间曲线: ${state.profile === 'cubic' ? '三次多项式（起止平稳）' : '线性匀速'}`;

  renderChart(jSpeeds, cSpeeds);

  const [bx, by] = toSvg(0, 0);
  const [ex, ey] = toSvg(frame.elbow[0], frame.elbow[1]);
  const [tx, ty] = toSvg(frame.tip[0], frame.tip[1]);
  const [ax, ay] = toSvg(state.pA[0], state.pA[1]);
  const [px, py] = toSvg(state.pB[0], state.pB[1]);

  const jPath = jointFrames.map((f) => toSvg(f.tip[0], f.tip[1]).map((v) => v.toFixed(1)).join(',')).join(' ');
  const cPath = cartFrames.map((f) => toSvg(f.tip[0], f.tip[1]).map((v) => v.toFixed(1)).join(',')).join(' ');

  const rMin = Math.abs(state.l1 - state.l2);
  const rMax = state.l1 + state.l2;

  $('scene').innerHTML = `
    <defs>
      <pattern id="grid" width="44" height="44" patternUnits="userSpaceOnUse" patternTransform="translate(${ORIGIN_X % 44} ${ORIGIN_Y % 44})">
        <path d="M 44 0 L 0 0 0 44" fill="none" stroke="#1b2d42" stroke-width="1"/>
      </pattern>
    </defs>
    <rect x="0" y="0" width="${SVG_W}" height="${SVG_H}" fill="url(#grid)"/>
    <line x1="20" y1="${ORIGIN_Y}" x2="${SVG_W - 20}" y2="${ORIGIN_Y}" stroke="#35506a" stroke-dasharray="5 5"/>
    <line x1="${ORIGIN_X}" y1="20" x2="${ORIGIN_X}" y2="${SVG_H - 20}" stroke="#35506a" stroke-dasharray="5 5"/>
    <circle cx="${bx}" cy="${by}" r="${(rMax * SCALE).toFixed(1)}" fill="none" stroke="#5ed9b1" stroke-opacity="0.35" stroke-dasharray="5 5"/>
    <circle cx="${bx}" cy="${by}" r="${(rMin * SCALE).toFixed(1)}" fill="#0e1929" fill-opacity="0.65" stroke="#f98085" stroke-opacity="0.55" stroke-dasharray="4 4"/>

    <polyline points="${jPath}" fill="none" stroke="#69a9ff" stroke-width="2.5" stroke-opacity="${state.mode === 'joint' ? 0.95 : 0.45}"/>
    <polyline points="${cPath}" fill="none" stroke="#5ed9b1" stroke-width="2.5" stroke-dasharray="5 4" stroke-opacity="${state.mode === 'cartesian' ? 0.95 : 0.45}"/>

    <line x1="${bx}" y1="${by}" x2="${ex.toFixed(1)}" y2="${ey.toFixed(1)}" stroke="#4e6b87" stroke-width="13" stroke-linecap="round"/>
    <line x1="${bx}" y1="${by}" x2="${ex.toFixed(1)}" y2="${ey.toFixed(1)}" stroke="#8fb0cb" stroke-width="4" stroke-linecap="round"/>
    <line x1="${ex.toFixed(1)}" y1="${ey.toFixed(1)}" x2="${tx.toFixed(1)}" y2="${ty.toFixed(1)}" stroke="#3f5d7a" stroke-width="10" stroke-linecap="round"/>
    <line x1="${ex.toFixed(1)}" y1="${ey.toFixed(1)}" x2="${tx.toFixed(1)}" y2="${ty.toFixed(1)}" stroke="#69a9ff" stroke-width="3.5" stroke-linecap="round"/>

    <circle cx="${bx}" cy="${by}" r="9" fill="#23374d" stroke="#9bb5ca" stroke-width="2.5"/>
    <circle cx="${ex.toFixed(1)}" cy="${ey.toFixed(1)}" r="7.5" fill="#23374d" stroke="#f1ce97" stroke-width="2.5"/>
    <circle cx="${tx.toFixed(1)}" cy="${ty.toFixed(1)}" r="6" fill="#5ed9b1" stroke="#09251d" stroke-width="2"/>

    <circle cx="${ax.toFixed(1)}" cy="${ay.toFixed(1)}" r="5" fill="#f1ce97"/>
    <text x="${ax + 9}" y="${ay - 6}" fill="#f1ce97" font-size="11" font-weight="700">起点 A</text>
    <circle cx="${px.toFixed(1)}" cy="${py.toFixed(1)}" r="5" fill="#f98085"/>
    <text x="${px + 9}" y="${py + 12}" fill="#f98085" font-size="11" font-weight="700">终点 B</text>
  `;
}

function stopAnim() {
  state.playing = false;
  clearTimeout(state.timer);
  $('btn-play').textContent = '▶ 播放';
}

function tick() {
  if (!state.playing) return;
  if (state.stepIdx >= STEPS) {
    stopAnim();
    return;
  }
  state.stepIdx++;
  render();
  state.timer = setTimeout(tick, 55);
}

$('btn-joint').addEventListener('click', () => {
  state.mode = 'joint';
  $('btn-joint').classList.add('primary');
  $('btn-cart').classList.remove('primary');
  render();
});
$('btn-cart').addEventListener('click', () => {
  state.mode = 'cartesian';
  $('btn-cart').classList.add('primary');
  $('btn-joint').classList.remove('primary');
  render();
});

$('btn-linear').addEventListener('click', () => {
  state.profile = 'linear';
  $('btn-linear').classList.add('primary');
  $('btn-cubic').classList.remove('primary');
  render();
});
$('btn-cubic').addEventListener('click', () => {
  state.profile = 'cubic';
  $('btn-cubic').classList.add('primary');
  $('btn-linear').classList.remove('primary');
  render();
});

document.querySelectorAll('[data-seg]').forEach((btn) => {
  btn.addEventListener('click', () => {
    stopAnim();
    const [x1, y1, x2, y2] = btn.dataset.seg.split(',').map(Number);
    state.pA = [x1, y1];
    state.pB = [x2, y2];
    state.stepIdx = 0;
    render();
  });
});

$('seek').addEventListener('input', (e) => { stopAnim(); state.stepIdx = Number(e.target.value); render(); });
$('btn-reset').addEventListener('click', () => { stopAnim(); state.stepIdx = 0; render(); });
$('btn-play').addEventListener('click', () => {
  if (state.playing) { stopAnim(); return; }
  if (state.stepIdx >= STEPS) state.stepIdx = 0;
  state.playing = true;
  $('btn-play').textContent = '❚❚ 暂停';
  tick();
});

render();
