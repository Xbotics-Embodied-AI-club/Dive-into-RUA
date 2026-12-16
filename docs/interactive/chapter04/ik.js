'use strict';

const SVG_W = 680;
const SVG_H = 500;
const ORIGIN_X = 340;
const ORIGIN_Y = 250;
const SCALE = 230;

const $ = (id) => document.getElementById(id);

const state = {
  tx: 0.45,
  ty: 0.20,
  l1: 0.42,
  l2: 0.38,
  elbow: 'down',
  mode: 'analytic',
  showGhost: true,
  dragging: false,
  dlsStepIdx: 0,
  dlsHistory: [],
  animId: null,
};

function fk(q1, q2, l1, l2) {
  const elbow = [l1 * Math.cos(q1), l1 * Math.sin(q1)];
  const tip = [elbow[0] + l2 * Math.cos(q1 + q2), elbow[1] + l2 * Math.sin(q1 + q2)];
  return { elbow, tip };
}

function ikAnalytic(x, y, l1, l2, elbow) {
  const c = (x * x + y * y - l1 * l1 - l2 * l2) / (2 * l1 * l2);
  if (c < -1 - 1e-12 || c > 1 + 1e-12) return null;
  const clamped = Math.max(-1, Math.min(1, c));
  const q2 = (elbow === 'up' ? -1 : 1) * Math.acos(clamped);
  const q1 = Math.atan2(y, x) - Math.atan2(l2 * Math.sin(q2), l1 + l2 * Math.cos(q2));
  return [q1, q2];
}

function ikNumericDls(tx, ty, l1, l2, qInit = [0.2, 0.9], damping = 0.06, maxIters = 60) {
  let [q1, q2] = qInit;
  const lam2 = damping * damping;
  const hist = [];
  for (let i = 0; i < maxIters; i++) {
    const { tip } = fk(q1, q2, l1, l2);
    const ex = tx - tip[0];
    const ey = ty - tip[1];
    const err = Math.hypot(ex, ey);
    hist.push({ q: [q1, q2], tip, err });
    if (err < 1e-4) return { q: [q1, q2], hist, converged: true };

    const s1 = Math.sin(q1), c1 = Math.cos(q1);
    const s12 = Math.sin(q1 + q2), c12 = Math.cos(q1 + q2);
    const j00 = -l1 * s1 - l2 * s12, j01 = -l2 * s12;
    const j10 =  l1 * c1 + l2 * c12, j11 =  l2 * c12;

    const a00 = j00 * j00 + j01 * j01 + lam2;
    const a01 = j00 * j10 + j01 * j11;
    const a11 = j10 * j10 + j11 * j11 + lam2;
    const det = a00 * a11 - a01 * a01;
    const y0 = (a11 * ex - a01 * ey) / det;
    const y1 = (-a01 * ex + a00 * ey) / det;

    let dq1 = j00 * y0 + j10 * y1;
    let dq2 = j01 * y0 + j11 * y1;
    const step = Math.hypot(dq1, dq2);
    if (step > 0.3) {
      dq1 *= 0.3 / step;
      dq2 *= 0.3 / step;
    }
    q1 += dq1;
    q2 += dq2;
  }
  const { tip } = fk(q1, q2, l1, l2);
  const err = Math.hypot(tx - tip[0], ty - tip[1]);
  hist.push({ q: [q1, q2], tip, err });
  return { q: [q1, q2], hist, converged: err < 1e-4 };
}

function toSvg(x, y) {
  return [ORIGIN_X + x * SCALE, ORIGIN_Y - y * SCALE];
}

function fromSvg(px, py) {
  return [(px - ORIGIN_X) / SCALE, (ORIGIN_Y - py) / SCALE];
}

function render() {
  $('tx').value = state.tx.toFixed(2);
  $('ty').value = state.ty.toFixed(2);
  $('tx-val').textContent = `${state.tx.toFixed(2)} m`;
  $('ty-val').textContent = `${state.ty.toFixed(2)} m`;

  const { tx, ty, l1, l2 } = state;
  const r = Math.hypot(tx, ty);
  const rMin = Math.abs(l1 - l2);
  const rMax = l1 + l2;
  const cosQ2 = (r * r - l1 * l1 - l2 * l2) / (2 * l1 * l2);
  const reachable = r >= rMin - 1e-9 && r <= rMax + 1e-9;

  let qActive = null;
  let qGhost = null;
  let note = '';

  if (state.mode === 'analytic') {
    qActive = ikAnalytic(tx, ty, l1, l2, state.elbow);
    qGhost = ikAnalytic(tx, ty, l1, l2, state.elbow === 'down' ? 'up' : 'down');
    if (!qActive) {
      // 不可达时将末端投影到最近边界用于示意
      const scale = r > rMax ? rMax / r : (r > 1e-6 ? rMin / r : 0);
      qActive = ikAnalytic(tx * scale, ty * scale, l1, l2, state.elbow) || [0, Math.PI];
      note = r > rMax
        ? `不可达：目标距离 r=${r.toFixed(3)} > l1+l2 (${rMax.toFixed(3)})`
        : `不可达：目标距离 r=${r.toFixed(3)} < |l1-l2| (${rMin.toFixed(3)})`;
    } else {
      note = `解析解成功（${state.elbow === 'down' ? 'Elbow Down' : 'Elbow Up'}）`;
    }
  } else {
    const res = ikNumericDls(tx, ty, l1, l2, state.elbow === 'up' ? [1.1, -0.9] : [-0.4, 0.9]);
    state.dlsHistory = res.hist;
    const idx = Math.min(state.dlsStepIdx, res.hist.length - 1);
    qActive = res.hist[idx].q;
    note = res.converged
      ? `数值 DLS 第 ${idx + 1}/${res.hist.length} 步已收敛`
      : `数值 DLS 第 ${idx + 1}/${res.hist.length} 步（未收敛，停在最近边界）`;
  }

  const { elbow, tip } = fk(qActive[0], qActive[1], l1, l2);
  const err = Math.hypot(tx - tip[0], ty - tip[1]);

  $('m-target').textContent = `(${tx.toFixed(3)}, ${ty.toFixed(3)})`;
  $('m-q').textContent = `(${((qActive[0] * 180) / Math.PI).toFixed(1)}°, ${((qActive[1] * 180) / Math.PI).toFixed(1)}°)`;
  $('m-err').textContent = `${err.toFixed(4)} m`;
  $('m-status').textContent = reachable ? '可达' : '超出工作空间';
  $('m-status').style.color = reachable ? '#5ed9b1' : '#f98085';

  $('formula-ik').textContent =
    `r = √(x*² + y*²) = ${r.toFixed(4)} m   (范围 [${rMin.toFixed(2)}, ${rMax.toFixed(2)}])\n` +
    `cos(q₂) = (r² - l₁² - l₂²) / (2·l₁·l₂) = ${cosQ2.toFixed(4)}\n` +
    `状态: ${note}\n` +
    `q₁ = ${((qActive[0] * 180) / Math.PI).toFixed(2)}°   q₂ = ${((qActive[1] * 180) / Math.PI).toFixed(2)}°\n` +
    `误差 |tip - target| = ${err.toFixed(5)} m`;

  const [bx, by] = toSvg(0, 0);
  const [ex, ey] = toSvg(elbow[0], elbow[1]);
  const [ptx, pty] = toSvg(tip[0], tip[1]);
  const [gx, gy] = toSvg(tx, ty);

  let svg = `
    <defs>
      <pattern id="grid" width="46" height="46" patternUnits="userSpaceOnUse" patternTransform="translate(${ORIGIN_X % 46} ${ORIGIN_Y % 46})">
        <path d="M 46 0 L 0 0 0 46" fill="none" stroke="#1b2d42" stroke-width="1"/>
      </pattern>
    </defs>
    <rect x="0" y="0" width="${SVG_W}" height="${SVG_H}" fill="url(#grid)"/>
    <line x1="20" y1="${ORIGIN_Y}" x2="${SVG_W - 20}" y2="${ORIGIN_Y}" stroke="#35506a" stroke-dasharray="5 5"/>
    <line x1="${ORIGIN_X}" y1="20" x2="${ORIGIN_X}" y2="${SVG_H - 20}" stroke="#35506a" stroke-dasharray="5 5"/>
    <circle cx="${bx}" cy="${by}" r="${(rMax * SCALE).toFixed(1)}" fill="#5ed9b1" fill-opacity="0.05" stroke="#5ed9b1" stroke-opacity="0.45" stroke-dasharray="5 5"/>
    <circle cx="${bx}" cy="${by}" r="${(rMin * SCALE).toFixed(1)}" fill="#0e1929" fill-opacity="0.72" stroke="#f98085" stroke-opacity="0.65" stroke-dasharray="4 4"/>
  `;

  if (state.mode === 'numeric' && state.dlsHistory.length > 1) {
    const pts = state.dlsHistory.slice(0, state.dlsStepIdx + 1)
      .map((h) => toSvg(h.tip[0], h.tip[1]).map((v) => v.toFixed(1)).join(',')).join(' ');
    svg += `<polyline points="${pts}" fill="none" stroke="#f1ce97" stroke-width="2" stroke-dasharray="3 3"/>`;
  }

  if (state.showGhost && qGhost && state.mode === 'analytic') {
    const gArm = fk(qGhost[0], qGhost[1], l1, l2);
    const [gex, gey] = toSvg(gArm.elbow[0], gArm.elbow[1]);
    const [gtx, gty] = toSvg(gArm.tip[0], gArm.tip[1]);
    svg += `
      <polyline points="${bx},${by} ${gex.toFixed(1)},${gey.toFixed(1)} ${gtx.toFixed(1)},${gty.toFixed(1)}"
        fill="none" stroke="#7f9ab4" stroke-width="4" stroke-opacity="0.38" stroke-dasharray="6 4"/>
      <circle cx="${gex.toFixed(1)}" cy="${gey.toFixed(1)}" r="5" fill="#7f9ab4" fill-opacity="0.5"/>
    `;
  }

  svg += `
    <line x1="${bx}" y1="${by}" x2="${ex.toFixed(1)}" y2="${ey.toFixed(1)}" stroke="#4e6b87" stroke-width="14" stroke-linecap="round"/>
    <line x1="${bx}" y1="${by}" x2="${ex.toFixed(1)}" y2="${ey.toFixed(1)}" stroke="#8fb0cb" stroke-width="4" stroke-linecap="round"/>
    <line x1="${ex.toFixed(1)}" y1="${ey.toFixed(1)}" x2="${ptx.toFixed(1)}" y2="${pty.toFixed(1)}" stroke="#3f5d7a" stroke-width="11" stroke-linecap="round"/>
    <line x1="${ex.toFixed(1)}" y1="${ey.toFixed(1)}" x2="${ptx.toFixed(1)}" y2="${pty.toFixed(1)}" stroke="#69a9ff" stroke-width="3.5" stroke-linecap="round"/>
    <circle cx="${bx}" cy="${by}" r="10" fill="#23374d" stroke="#9bb5ca" stroke-width="2.5"/>
    <circle cx="${ex.toFixed(1)}" cy="${ey.toFixed(1)}" r="8" fill="#23374d" stroke="#f1ce97" stroke-width="2.5"/>
    <circle cx="${ptx.toFixed(1)}" cy="${pty.toFixed(1)}" r="6" fill="#5ed9b1" stroke="#09251d" stroke-width="2"/>
  `;

  // Target crosshair
  svg += `
    <circle cx="${gx.toFixed(1)}" cy="${gy.toFixed(1)}" r="10" fill="#f98085" fill-opacity="0.18" stroke="#f98085" stroke-width="2"/>
    <line x1="${gx - 14}" y1="${gy}" x2="${gx + 14}" y2="${gy}" stroke="#f98085" stroke-width="1.5"/>
    <line x1="${gx}" y1="${gy - 14}" x2="${gx}" y2="${gy + 14}" stroke="#f98085" stroke-width="1.5"/>
    <text x="${gx + 14}" y="${gy - 10}" fill="#f98085" font-size="11" font-weight="700">目标 (${tx.toFixed(2)}, ${ty.toFixed(2)})</text>
    <text x="16" y="24" fill="#a2b3c9" font-size="11">在画布任意位置点击或拖动红色目标点</text>
  `;

  $('scene').innerHTML = svg;
}

function playDlsAnimation() {
  if (state.animId) cancelAnimationFrame(state.animId);
  state.dlsStepIdx = 0;
  function step() {
    render();
    if (state.mode === 'numeric' && state.dlsStepIdx < state.dlsHistory.length - 1) {
      state.dlsStepIdx++;
      state.animId = setTimeout(() => requestAnimationFrame(step), 70);
    }
  }
  step();
}

function updateTargetFromPointer(evt) {
  const rect = $('scene').getBoundingClientRect();
  const px = ((evt.clientX - rect.left) / rect.width) * SVG_W;
  const py = ((evt.clientY - rect.top) / rect.height) * SVG_H;
  const [x, y] = fromSvg(px, py);
  state.tx = Math.max(-0.95, Math.min(0.95, x));
  state.ty = Math.max(-0.95, Math.min(0.95, y));
  state.dlsStepIdx = 999;
  render();
}

$('scene').addEventListener('pointerdown', (e) => {
  state.dragging = true;
  $('scene').setPointerCapture(e.pointerId);
  updateTargetFromPointer(e);
});
$('scene').addEventListener('pointermove', (e) => { if (state.dragging) updateTargetFromPointer(e); });
$('scene').addEventListener('pointerup', () => { state.dragging = false; });

$('tx').addEventListener('input', (e) => { state.tx = Number(e.target.value); state.dlsStepIdx = 999; render(); });
$('ty').addEventListener('input', (e) => { state.ty = Number(e.target.value); state.dlsStepIdx = 999; render(); });
$('show-ghost').addEventListener('change', (e) => { state.showGhost = e.target.checked; render(); });

$('btn-down').addEventListener('click', () => {
  state.elbow = 'down';
  $('btn-down').classList.add('primary');
  $('btn-up').classList.remove('primary');
  if (state.mode === 'numeric') playDlsAnimation(); else render();
});
$('btn-up').addEventListener('click', () => {
  state.elbow = 'up';
  $('btn-up').classList.add('primary');
  $('btn-down').classList.remove('primary');
  if (state.mode === 'numeric') playDlsAnimation(); else render();
});

$('btn-analytic').addEventListener('click', () => {
  state.mode = 'analytic';
  $('btn-analytic').classList.add('primary');
  $('btn-numeric').classList.remove('primary');
  render();
});
$('btn-numeric').addEventListener('click', () => {
  state.mode = 'numeric';
  $('btn-numeric').classList.add('primary');
  $('btn-analytic').classList.remove('primary');
  playDlsAnimation();
});

document.querySelectorAll('[data-target]').forEach((btn) => {
  btn.addEventListener('click', () => {
    const [x, y] = btn.dataset.target.split(',').map(Number);
    state.tx = x;
    state.ty = y;
    if (state.mode === 'numeric') playDlsAnimation(); else render();
  });
});

render();
