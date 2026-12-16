'use strict';

const SVG_W = 680;
const SVG_H = 500;
const ORIGIN_X = 340;
const ORIGIN_Y = 250;
const SCALE = 230;

const $ = (id) => document.getElementById(id);

const state = {
  q1Deg: 20,
  q2Deg: 90,
  l1: 0.42,
  l2: 0.38,
  fx: 0,
  fy: 10,
};

function fk(q1, q2, l1, l2) {
  const elbow = [l1 * Math.cos(q1), l1 * Math.sin(q1)];
  const tip = [elbow[0] + l2 * Math.cos(q1 + q2), elbow[1] + l2 * Math.sin(q1 + q2)];
  return { elbow, tip };
}

function jacobian(q1, q2, l1, l2) {
  const s1 = Math.sin(q1), c1 = Math.cos(q1);
  const s12 = Math.sin(q1 + q2), c12 = Math.cos(q1 + q2);
  return [
    [-l1 * s1 - l2 * s12, -l2 * s12],
    [ l1 * c1 + l2 * c12,  l2 * c12],
  ];
}

function ellipseFromJacobian(j) {
  // A = J * J^T = [[a, b], [b, c]]
  const a = j[0][0] * j[0][0] + j[0][1] * j[0][1];
  const b = j[0][0] * j[1][0] + j[0][1] * j[1][1];
  const c = j[1][0] * j[1][0] + j[1][1] * j[1][1];
  const tr = (a + c) / 2;
  const diff = (a - c) / 2;
  const rad = Math.sqrt(diff * diff + b * b);
  const lam1 = Math.max(0, tr + rad);
  const lam2 = Math.max(0, tr - rad);
  const sigma1 = Math.sqrt(lam1);
  const sigma2 = Math.sqrt(lam2);
  const angleRad = 0.5 * Math.atan2(2 * b, a - c);
  return { sigma1, sigma2, angleRad };
}

function toSvg(x, y) {
  return [ORIGIN_X + x * SCALE, ORIGIN_Y - y * SCALE];
}

function render() {
  $('q1').value = state.q1Deg;
  $('q2').value = state.q2Deg;
  $('fx').value = state.fx;
  $('fy').value = state.fy;

  const q1 = (state.q1Deg * Math.PI) / 180;
  const q2 = (state.q2Deg * Math.PI) / 180;
  const { l1, l2, fx, fy } = state;

  const { elbow, tip } = fk(q1, q2, l1, l2);
  const j = jacobian(q1, q2, l1, l2);
  const det = j[0][0] * j[1][1] - j[0][1] * j[1][0];
  const w = Math.abs(det);
  const tau1 = j[0][0] * fx + j[1][0] * fy;
  const tau2 = j[0][1] * fx + j[1][1] * fy;
  const ell = ellipseFromJacobian(j);

  $('q1-val').textContent = `${state.q1Deg.toFixed(0)}°`;
  $('q2-val').textContent = `${state.q2Deg.toFixed(0)}°`;
  $('fx-val').textContent = `${fx.toFixed(1)} N`;
  $('fy-val').textContent = `${fy.toFixed(1)} N`;

  $('m-det').textContent = w.toFixed(4);
  const isSingular = w < 0.015;
  $('m-sing').textContent = isSingular ? (w < 1e-4 ? '奇异点！' : '接近奇异') : '灵巧可操作';
  $('m-sing').style.color = isSingular ? '#f98085' : '#5ed9b1';
  $('m-t1').textContent = `${tau1.toFixed(2)} N·m`;
  $('m-t2').textContent = `${tau2.toFixed(2)} N·m`;

  $('formula-jac').textContent =
    `J(q) = [ ${j[0][0].toFixed(3)}   ${j[0][1].toFixed(3)} ]\n` +
    `       [ ${j[1][0].toFixed(3)}   ${j[1][1].toFixed(3)} ]\n\n` +
    `det(J) = l₁·l₂·sin(q₂) = ${det.toFixed(4)}\n` +
    `半轴长: σ₁ = ${ell.sigma1.toFixed(3)}  σ₂ = ${ell.sigma2.toFixed(3)}\n\n` +
    `τ = Jᵀ · F = [ ${tau1.toFixed(3)}, ${tau2.toFixed(3)} ]ᵀ N·m`;

  const [bx, by] = toSvg(0, 0);
  const [ex, ey] = toSvg(elbow[0], elbow[1]);
  const [tx, ty] = toSvg(tip[0], tip[1]);

  // 椭圆缩放系数（让椭圆在图上清晰可见）
  const ellScale = 95;
  const rx = Math.max(1.5, ell.sigma1 * ellScale);
  const ry = Math.max(1.5, ell.sigma2 * ellScale);
  const rotDeg = (-ell.angleRad * 180) / Math.PI;

  // 外力箭头
  const fMag = Math.hypot(fx, fy);
  const fScale = 4.2;
  const fxEnd = tx + fx * fScale;
  const fyEnd = ty - fy * fScale;

  let svg = `
    <defs>
      <pattern id="grid" width="46" height="46" patternUnits="userSpaceOnUse" patternTransform="translate(${ORIGIN_X % 46} ${ORIGIN_Y % 46})">
        <path d="M 46 0 L 0 0 0 46" fill="none" stroke="#1b2d42" stroke-width="1"/>
      </pattern>
      <marker id="arr-f" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
        <path d="M 0 1 L 10 5 L 0 9 z" fill="#f1ce97"/>
      </marker>
    </defs>
    <rect x="0" y="0" width="${SVG_W}" height="${SVG_H}" fill="url(#grid)"/>
    <line x1="20" y1="${ORIGIN_Y}" x2="${SVG_W - 20}" y2="${ORIGIN_Y}" stroke="#35506a" stroke-dasharray="5 5"/>
    <line x1="${ORIGIN_X}" y1="20" x2="${ORIGIN_X}" y2="${SVG_H - 20}" stroke="#35506a" stroke-dasharray="5 5"/>
    <circle cx="${bx}" cy="${by}" r="${((l1 + l2) * SCALE).toFixed(1)}" fill="none" stroke="#35506a" stroke-dasharray="5 5"/>
  `;

  // Manipulability ellipse at tip
  svg += `
    <ellipse cx="${tx.toFixed(1)}" cy="${ty.toFixed(1)}" rx="${rx.toFixed(1)}" ry="${ry.toFixed(1)}"
      transform="rotate(${rotDeg.toFixed(2)} ${tx.toFixed(1)} ${ty.toFixed(1)})"
      fill="#5ed9b1" fill-opacity="0.16" stroke="${isSingular ? '#f98085' : '#5ed9b1'}" stroke-width="2"/>
  `;

  // Links
  svg += `
    <line x1="${bx}" y1="${by}" x2="${ex.toFixed(1)}" y2="${ey.toFixed(1)}" stroke="#4e6b87" stroke-width="14" stroke-linecap="round"/>
    <line x1="${bx}" y1="${by}" x2="${ex.toFixed(1)}" y2="${ey.toFixed(1)}" stroke="#8fb0cb" stroke-width="4" stroke-linecap="round"/>
    <line x1="${ex.toFixed(1)}" y1="${ey.toFixed(1)}" x2="${tx.toFixed(1)}" y2="${ty.toFixed(1)}" stroke="#3f5d7a" stroke-width="11" stroke-linecap="round"/>
    <line x1="${ex.toFixed(1)}" y1="${ey.toFixed(1)}" x2="${tx.toFixed(1)}" y2="${ty.toFixed(1)}" stroke="#69a9ff" stroke-width="3.5" stroke-linecap="round"/>
    <circle cx="${bx}" cy="${by}" r="10" fill="#23374d" stroke="#9bb5ca" stroke-width="2.5"/>
    <circle cx="${ex.toFixed(1)}" cy="${ey.toFixed(1)}" r="8" fill="#23374d" stroke="#f1ce97" stroke-width="2.5"/>
    <circle cx="${tx.toFixed(1)}" cy="${ty.toFixed(1)}" r="6" fill="#5ed9b1" stroke="#09251d" stroke-width="2"/>
  `;

  if (fMag > 0.2) {
    svg += `
      <line x1="${tx.toFixed(1)}" y1="${ty.toFixed(1)}" x2="${fxEnd.toFixed(1)}" y2="${fyEnd.toFixed(1)}"
        stroke="#f1ce97" stroke-width="3" marker-end="url(#arr-f)"/>
      <text x="${fxEnd + 8}" y="${fyEnd}" fill="#f1ce97" font-size="11" font-weight="700">F=(${fx.toFixed(0)}, ${fy.toFixed(0)}) N</text>
    `;
  }

  svg += `<text x="16" y="24" fill="#a2b3c9" font-size="11">可操作性椭圆越圆越灵活；压扁成线即奇异点 (det J = 0)</text>`;
  $('scene').innerHTML = svg;
}

$('q1').addEventListener('input', (e) => { state.q1Deg = Number(e.target.value); render(); });
$('q2').addEventListener('input', (e) => { state.q2Deg = Number(e.target.value); render(); });
$('fx').addEventListener('input', (e) => { state.fx = Number(e.target.value); render(); });
$('fy').addEventListener('input', (e) => { state.fy = Number(e.target.value); render(); });

document.querySelectorAll('[data-q]').forEach((btn) => {
  btn.addEventListener('click', () => {
    const [q1, q2] = btn.dataset.q.split(',').map(Number);
    state.q1Deg = q1;
    state.q2Deg = q2;
    render();
  });
});

render();
