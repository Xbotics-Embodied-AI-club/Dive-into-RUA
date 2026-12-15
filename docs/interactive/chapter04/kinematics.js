'use strict';

// ============================================================================
// 1. 核心数学模型（与 labs/chapter04_simulation/forward_kinematics.py 完全一致）
//    内部一律采用标准数学坐标系：y 轴朝上，角度为弧度，逆时针为正。
// ============================================================================

function forwardKinematics(q1, q2, l1, l2) {
  const elbow = [l1 * Math.cos(q1), l1 * Math.sin(q1)];
  const phi = q1 + q2;
  const tip = [elbow[0] + l2 * Math.cos(phi), elbow[1] + l2 * Math.sin(phi)];
  return { elbow, tip, phi };
}

function rotMat(theta) {
  const c = Math.cos(theta);
  const s = Math.sin(theta);
  return [
    [c, -s, 0],
    [s,  c, 0],
    [0,  0, 1],
  ];
}

function transMat(x, y) {
  return [
    [1, 0, x],
    [0, 1, y],
    [0, 0, 1],
  ];
}

function matMul3(a, b) {
  const out = [[0, 0, 0], [0, 0, 0], [0, 0, 0]];
  for (let i = 0; i < 3; i++) {
    for (let j = 0; j < 3; j++) {
      out[i][j] = a[i][0] * b[0][j] + a[i][1] * b[1][j] + a[i][2] * b[2][j];
    }
  }
  return out;
}

function forwardKinematicsMatrix(q1, q2, l1, l2) {
  const tElbow = matMul3(rotMat(q1), transMat(l1, 0));
  const tTip = matMul3(matMul3(tElbow, rotMat(q2)), transMat(l2, 0));
  return { tElbow, tTip };
}

function tipDistance(q2, l1, l2) {
  return Math.sqrt(Math.max(0, l1 * l1 + l2 * l2 + 2 * l1 * l2 * Math.cos(q2)));
}

function reachLimits(l1, l2, limitQ2) {
  const rMin = limitQ2 ? tipDistance(Math.PI / 2, l1, l2) : Math.abs(l1 - l2);
  const rMax = l1 + l2;
  return { rMin, rMax };
}

// ============================================================================
// 2. SVG 视图映射：只在绘图这一层做一次 y 轴翻转
//    数学坐标 (x, y) -> SVG 像素 (cx + x * scale, cy - y * scale)
// ============================================================================

const SVG_W = 680;
const SVG_H = 500;
const ORIGIN_X = 340;
const ORIGIN_Y = 250;
const SCALE = 230; // 1 米 = 230 像素

function toSvg(x, y) {
  return [ORIGIN_X + x * SCALE, ORIGIN_Y - y * SCALE];
}

function arcPath(cx, cy, r, startRad, endRad) {
  // SVG y 轴朝下，因此数学上的逆时针（+rad）对应 SVG 中角度减小
  const steps = 28;
  let d = '';
  for (let i = 0; i <= steps; i++) {
    const a = startRad + ((endRad - startRad) * i) / steps;
    const x = cx + r * Math.cos(a);
    const y = cy - r * Math.sin(a);
    d += (i === 0 ? 'M ' : ' L ') + x.toFixed(1) + ' ' + y.toFixed(1);
  }
  return d;
}

// ============================================================================
// 3. 交互状态与 DOM 绑定
// ============================================================================

const $ = (id) => document.getElementById(id);

const state = {
  q1Deg: 30,
  q2Deg: 45,
  l1: 0.42,
  l2: 0.38,
  limitQ2: false,
  showTrail: true,
  playing: false,
  trail: [],
  animId: null,
  animT: 0,
};

const PRESETS = {
  straight: { q1Deg: 0, q2Deg: 0 },
  right: { q1Deg: 0, q2Deg: 90 },
  folded: { q1Deg: 0, q2Deg: 180 },
  upright: { q1Deg: 90, q2Deg: 0 },
  planarsim: { q1Deg: 0, q2Deg: Number(((1.6 * 180) / Math.PI).toFixed(2)) },
};

function fmt(n, digits = 4) {
  const v = Math.abs(n) < 1e-9 ? 0 : n;
  return (v >= 0 ? ' ' : '') + v.toFixed(digits);
}

function fmtMat(m) {
  return m
    .map((row) => '[ ' + row.map((v) => fmt(v, 3)).join('  ') + ' ]')
    .join('\n');
}

function syncControlsFromState() {
  if (state.limitQ2) {
    state.q2Deg = Math.max(-90, Math.min(90, state.q2Deg));
    $('q2').min = -90;
    $('q2').max = 90;
  } else {
    $('q2').min = -180;
    $('q2').max = 180;
  }
  $('q1').value = state.q1Deg;
  $('q2').value = state.q2Deg;
  $('l1').value = state.l1;
  $('l2').value = state.l2;
}

function render() {
  syncControlsFromState();

  const q1 = (state.q1Deg * Math.PI) / 180;
  const q2 = (state.q2Deg * Math.PI) / 180;
  const { l1, l2 } = state;

  const { elbow, tip, phi } = forwardKinematics(q1, q2, l1, l2);
  const { tElbow, tTip } = forwardKinematicsMatrix(q1, q2, l1, l2);
  const { rMin, rMax } = reachLimits(l1, l2, state.limitQ2);
  const dist = Math.hypot(tip[0], tip[1]);

  if (state.showTrail) {
    const last = state.trail[state.trail.length - 1];
    if (!last || Math.hypot(last[0] - tip[0], last[1] - tip[1]) > 0.004) {
      state.trail.push(tip);
      if (state.trail.length > 260) state.trail.shift();
    }
  }

  // 更新标签数值
  $('q1-val').textContent = `${state.q1Deg.toFixed(1)}° (${q1.toFixed(3)} rad)`;
  $('q2-val').textContent = `${state.q2Deg.toFixed(1)}° (${q2.toFixed(3)} rad)`;
  $('l1-val').textContent = `${l1.toFixed(2)} m`;
  $('l2-val').textContent = `${l2.toFixed(2)} m`;

  // 更新状态指标卡
  $('m-elbow').textContent = `(${elbow[0].toFixed(3)}, ${elbow[1].toFixed(3)})`;
  $('m-tip').textContent = `(${tip[0].toFixed(3)}, ${tip[1].toFixed(3)})`;
  $('m-dist').textContent = `${dist.toFixed(3)} m`;
  $('m-phi').textContent = `${((phi * 180) / Math.PI).toFixed(1)}°`;

  // 更新代入数值后的公式
  $('formula-vector').textContent =
    `elbow = (l1·cos q1, l1·sin q1)\n` +
    `      = (${l1.toFixed(2)}·(${Math.cos(q1).toFixed(3)}), ${l1.toFixed(2)}·(${Math.sin(q1).toFixed(3)}))\n` +
    `      = (${elbow[0].toFixed(4)}, ${elbow[1].toFixed(4)}) m\n\n` +
    `tip   = elbow + (l2·cos(q1+q2), l2·sin(q1+q2))\n` +
    `      = (${elbow[0].toFixed(4)}, ${elbow[1].toFixed(4)}) + (${l2.toFixed(2)}·(${Math.cos(phi).toFixed(3)}), ${l2.toFixed(2)}·(${Math.sin(phi).toFixed(3)}))\n` +
    `      = (${tip[0].toFixed(4)}, ${tip[1].toFixed(4)}) m\n\n` +
    `可达半径范围: [${rMin.toFixed(3)}, ${rMax.toFixed(3)}] m   当前 |tip| = ${dist.toFixed(3)} m`;

  $('mat-elbow').textContent = fmtMat(tElbow);
  $('mat-tip').textContent = fmtMat(tTip);

  // 绘制 SVG
  const [bx, by] = toSvg(0, 0);
  const [ex, ey] = toSvg(elbow[0], elbow[1]);
  const [tx, ty] = toSvg(tip[0], tip[1]);

  let svg = `
    <defs>
      <pattern id="grid" width="46" height="46" patternUnits="userSpaceOnUse" patternTransform="translate(${ORIGIN_X % 46} ${ORIGIN_Y % 46})">
        <path d="M 46 0 L 0 0 0 46" fill="none" stroke="#1b2d42" stroke-width="1"/>
      </pattern>
    </defs>
    <rect x="0" y="0" width="${SVG_W}" height="${SVG_H}" fill="url(#grid)"/>
    <line x1="20" y1="${ORIGIN_Y}" x2="${SVG_W - 20}" y2="${ORIGIN_Y}" stroke="#35506a" stroke-dasharray="5 5"/>
    <line x1="${ORIGIN_X}" y1="20" x2="${ORIGIN_X}" y2="${SVG_H - 20}" stroke="#35506a" stroke-dasharray="5 5"/>
    <text x="${SVG_W - 34}" y="${ORIGIN_Y - 8}" fill="#7f9ab4" font-size="11">+x</text>
    <text x="${ORIGIN_X + 8}" y="30" fill="#7f9ab4" font-size="11">+y</text>
  `;

  // 工作空间圆环（外圈与内圈）
  svg += `
    <circle cx="${bx}" cy="${by}" r="${(rMax * SCALE).toFixed(1)}"
      fill="#5ed9b1" fill-opacity="0.05" stroke="#5ed9b1" stroke-opacity="0.45" stroke-dasharray="5 5"/>
    <circle cx="${bx}" cy="${by}" r="${(rMin * SCALE).toFixed(1)}"
      fill="#0e1929" fill-opacity="0.72" stroke="#f98085" stroke-opacity="0.65" stroke-dasharray="4 4"/>
  `;

  // 末端轨迹
  if (state.showTrail && state.trail.length > 1) {
    const pts = state.trail.map((p) => toSvg(p[0], p[1]).map((v) => v.toFixed(1)).join(',')).join(' ');
    svg += `<polyline points="${pts}" fill="none" stroke="#69a9ff" stroke-width="1.8" stroke-opacity="0.65"/>`;
  }

  // q1 角度弧线（在基座处）
  if (Math.abs(q1) > 0.02) {
    svg += `<path d="${arcPath(bx, by, 38, 0, q1)}" fill="none" stroke="#5ed9b1" stroke-width="2"/>`;
  }

  // 连杆 1 延长虚线 & q2 角度弧线（在肘部处，体现 q2 是相对角）
  const extX = ex + 52 * Math.cos(q1);
  const extY = ey - 52 * Math.sin(q1);
  svg += `<line x1="${ex.toFixed(1)}" y1="${ey.toFixed(1)}" x2="${extX.toFixed(1)}" y2="${extY.toFixed(1)}" stroke="#7f9ab4" stroke-width="1.5" stroke-dasharray="4 4"/>`;
  if (Math.abs(q2) > 0.02) {
    svg += `<path d="${arcPath(ex, ey, 34, q1, q1 + q2)}" fill="none" stroke="#f1ce97" stroke-width="2"/>`;
  }

  // 机械臂连杆
  svg += `
    <line x1="${bx}" y1="${by}" x2="${ex.toFixed(1)}" y2="${ey.toFixed(1)}" stroke="#4e6b87" stroke-width="14" stroke-linecap="round"/>
    <line x1="${bx}" y1="${by}" x2="${ex.toFixed(1)}" y2="${ey.toFixed(1)}" stroke="#8fb0cb" stroke-width="4" stroke-linecap="round"/>
    <line x1="${ex.toFixed(1)}" y1="${ey.toFixed(1)}" x2="${tx.toFixed(1)}" y2="${ty.toFixed(1)}" stroke="#3f5d7a" stroke-width="11" stroke-linecap="round"/>
    <line x1="${ex.toFixed(1)}" y1="${ey.toFixed(1)}" x2="${tx.toFixed(1)}" y2="${ty.toFixed(1)}" stroke="#69a9ff" stroke-width="3.5" stroke-linecap="round"/>
  `;

  // 末端局部坐标系朝向指示（x2 朝向 phi）
  const ax = tx + 28 * Math.cos(phi);
  const ay = ty - 28 * Math.sin(phi);
  svg += `<line x1="${tx.toFixed(1)}" y1="${ty.toFixed(1)}" x2="${ax.toFixed(1)}" y2="${ay.toFixed(1)}" stroke="#5ed9b1" stroke-width="2.2"/>`;

  // 关节与末端节点
  svg += `
    <circle cx="${bx}" cy="${by}" r="10" fill="#23374d" stroke="#9bb5ca" stroke-width="2.5"/>
    <circle cx="${ex.toFixed(1)}" cy="${ey.toFixed(1)}" r="8" fill="#23374d" stroke="#f1ce97" stroke-width="2.5"/>
    <circle cx="${tx.toFixed(1)}" cy="${ty.toFixed(1)}" r="6" fill="#5ed9b1" stroke="#09251d" stroke-width="2"/>
    <text x="${tx + 10}" y="${ty - 8}" fill="#edf4ff" font-size="11" font-weight="600">(${tip[0].toFixed(2)}, ${tip[1].toFixed(2)})</text>
    <text x="16" y="24" fill="#a2b3c9" font-size="11">L1 二维运动学平面 (米) · 内圈 |l1-l2| 红色 · 外圈 l1+l2 绿色</text>
  `;

  $('scene').innerHTML = svg;
}

// ============================================================================
// 4. 事件监听与自动扫描动画
// ============================================================================

function stopAnim() {
  state.playing = false;
  if (state.animId) cancelAnimationFrame(state.animId);
  state.animId = null;
  $('btn-play').textContent = '▶ 扫描演示';
}

function tick() {
  if (!state.playing) return;
  state.animT += 0.025;
  state.q1Deg = 120 * Math.sin(state.animT * 0.7);
  state.q2Deg = (state.limitQ2 ? 85 : 155) * Math.sin(state.animT * 1.9);
  render();
  state.animId = requestAnimationFrame(tick);
}

$('q1').addEventListener('input', (e) => { stopAnim(); state.q1Deg = Number(e.target.value); render(); });
$('q2').addEventListener('input', (e) => { stopAnim(); state.q2Deg = Number(e.target.value); render(); });
$('l1').addEventListener('input', (e) => { state.l1 = Number(e.target.value); state.trail = []; render(); });
$('l2').addEventListener('input', (e) => { state.l2 = Number(e.target.value); state.trail = []; render(); });
$('limit-q2').addEventListener('change', (e) => { state.limitQ2 = e.target.checked; state.trail = []; render(); });
$('show-trail').addEventListener('change', (e) => { state.showTrail = e.target.checked; if (!state.showTrail) state.trail = []; render(); });

document.querySelectorAll('[data-preset]').forEach((btn) => {
  btn.addEventListener('click', () => {
    stopAnim();
    const p = PRESETS[btn.dataset.preset];
    state.q1Deg = p.q1Deg;
    state.q2Deg = p.q2Deg;
    render();
  });
});

$('btn-play').addEventListener('click', () => {
  if (state.playing) {
    stopAnim();
  } else {
    state.playing = true;
    $('btn-play').textContent = '❚❚ 暂停';
    state.animId = requestAnimationFrame(tick);
  }
});

$('btn-clear').addEventListener('click', () => {
  state.trail = [];
  render();
});

$('btn-reset').addEventListener('click', () => {
  stopAnim();
  state.q1Deg = 30;
  state.q2Deg = 45;
  state.l1 = 0.42;
  state.l2 = 0.38;
  state.limitQ2 = false;
  state.trail = [];
  $('limit-q2').checked = false;
  render();
});

render();
