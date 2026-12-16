/* Engine animation BURST (tuyệt chiêu) 5 giây - chạy trong iframe.
 * Mỗi frame là hàm thuần của thời gian t (giây) nên tua/seek được và kết quả luôn giống nhau.
 *
 * Tham số URL:  ?team=0|1  (xanh/đỏ)   ?loop=0|1 (mặc định 1)   ?t=2.5 (đứng yên ở giây 2.5)
 *               ?auto=0 (không tự chạy, chờ postMessage)           ?bg=transparent
 * iframe -> cha:  {src:'flag-burst', type:'start'|'tick'|'end', char, t, invincible, left}
 * cha -> iframe:  {src:'flag-burst', cmd:'play'|'stop'|'seek', t}
 *
 * BẤT TỬ: trong suốt thời gian burst (BURST_T = 5s) iframe báo invincible=true mỗi tick;
 * máy chủ/game nên dùng đúng mốc start..end này làm cửa sổ miễn sát thương.
 */
(() => {
'use strict';
const W = 480, H = 360, BURST_T = 5, GAP = 1.4, GY = 252;
const Q = new URLSearchParams(location.search);
const CH = Math.max(0, Math.min(9, (+Q.get('c') || window.BURST_ID || 0) | 0));
const TEAM = Q.get('team') === '1' ? 1 : 0;
const ULTN = ['Bão Cáo Lửa','Gấu Nổi Giận','Ba Cú Nhảy','Mắt Cú Soi Sáng','Voi Giậm Đất','Bão Tuyết','Ảnh Sát','Hổ Gầm','Lưỡi Ếch Thần','Xuyên Tâm'];
const COL = ['#ff8a1f','#e0453a','#7ed957','#ffd23f','#9aa5b1','#6ec6ff','#8e5bd6','#ff9f1c','#2ecc71','#e74c3c'];

// ---------- tiện ích ----------
const cl = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a, b, t) => a + (b - a) * t;
const sm = t => { t = cl(t); return t * t * (3 - 2 * t) };
const eo = t => 1 - Math.pow(1 - cl(t), 3);
const ei = t => Math.pow(cl(t), 3);
const rn = n => { const s = Math.sin(n * 127.1 + n * n * 0.013 + 311.7) * 43758.5453; return s - Math.floor(s) };
const win = (t, a, b, fa, fb) => sm((t - a) / fa) * sm((b - t) / fb);          // cửa sổ vào/ra mượt
const rgba = (hex, a) => { const n = parseInt(hex.slice(1), 16); return `rgba(${n >> 16},${n >> 8 & 255},${n & 255},${a})` };

const cv = document.getElementById('c'), g = cv.getContext('2d');
let K = 1;
function fit() {
  const r = window.devicePixelRatio || 1, s = Math.min(innerWidth / W, innerHeight / H);
  cv.style.width = W * s + 'px'; cv.style.height = H * s + 'px';
  cv.width = Math.round(W * s * r); cv.height = Math.round(H * s * r); K = s * r;
}
addEventListener('resize', fit); fit();
if (Q.get('bg') === 'transparent') document.body.style.background = 'transparent';

// ---------- bộ vẽ dùng chung cho các hiệu ứng ----------
const E = {
  W, H, GY, T: BURST_T, team: TEAM, ch: CH, col: COL[CH], cl, lerp, sm, eo, ei, rn, win, rgba,
  // vẽ nhân vật chính (hoặc địch) bằng đúng drawChar của game; s = tỉ lệ, al = độ mờ
  draw(idx, team, o) {
    o = o || {};
    g.save(); g.translate(o.x, o.y); g.rotate(o.rot || 0); g.scale((o.s || 3) * (o.sx || 1), (o.s || 3) * (o.sy || 1));
    g.globalAlpha = o.al == null ? 1 : o.al;
    drawChar(g, 0, 0, o.a || 0, team, idx, o.w || 0, o.sw || 0, !!o.dn, !!o.sh, 0, o.mv || 0, o.ph || 0);
    g.restore();
  },
  me(o) { E.draw(CH, TEAM, o) },
  foe(i, o) { E.draw((CH + 3 + i * 2) % 10, 1 - TEAM, o) },
  shadow(x, y, r, a) { g.save(); g.fillStyle = `rgba(0,0,0,${a == null ? .35 : a})`; g.beginPath(); g.ellipse(x, y, r, r * .28, 0, 0, 7); g.fill(); g.restore() },
  glow(x, y, r, c, a) {
    const gr = g.createRadialGradient(x, y, 0, x, y, r);
    gr.addColorStop(0, rgba(c, a)); gr.addColorStop(1, rgba(c, 0));
    g.save(); g.globalCompositeOperation = 'lighter'; g.fillStyle = gr; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.restore();
  },
  ring(x, y, rx, ry, lw, c, a) { g.save(); g.strokeStyle = rgba(c, a); g.lineWidth = lw; g.beginPath(); g.ellipse(x, y, Math.max(.1, rx), Math.max(.1, ry), 0, 0, 7); g.stroke(); g.restore() },
  star(x, y, r, rot, c, a) {
    g.save(); g.translate(x, y); g.rotate(rot); g.fillStyle = rgba(c, a); g.beginPath();
    for (let i = 0; i < 8; i++) { const rr = i % 2 ? r * .22 : r, an = i * Math.PI / 4; g.lineTo(Math.cos(an) * rr, Math.sin(an) * rr) }
    g.closePath(); g.fill(); g.restore();
  },
  line(x1, y1, x2, y2, lw, c, a) { g.save(); g.lineCap = 'round'; g.strokeStyle = rgba(c, a); g.lineWidth = lw; g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.stroke(); g.restore() },
  text(s, x, y, size, c, a, w) {
    g.save(); g.globalAlpha = a == null ? 1 : a; g.font = `${w || 800} ${size}px system-ui,"Segoe UI",Roboto,sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.lineWidth = Math.max(2, size / 6); g.strokeStyle = 'rgba(10,14,28,.85)'; g.lineJoin = 'round'; g.strokeText(s, x, y); g.fillStyle = c; g.fillText(s, x, y); g.restore();
  },
  stars(x, y, t, a) { // sao choáng quay quanh đầu
    for (let i = 0; i < 3; i++) { const an = t * 7 + i * 2.094; E.star(x + Math.cos(an) * 26, y + Math.sin(an) * 7, 7, t * 5 + i, '#ffe066', a) }
  },
  dust(x, y, t0, t, n, spread, c) { // bụi bắn ra từ điểm chạm đất
    const u = t - t0; if (u < 0 || u > 1.2) return;
    for (let i = 0; i < n; i++) {
      const dir = (rn(i + 7) - .5) * 2, r = (14 + rn(i + 1) * 10) * (1 + u * 1.6), a = (1 - u / 1.2) * .5;
      g.fillStyle = rgba(c || '#cfd6df', a); g.beginPath(); g.arc(x + dir * spread * eo(u * 1.4), y - 6 - u * 24 * rn(i + 3), r * .5, 0, 7); g.fill();
    }
  },
  petals(t, c, n, speed) { // hạt nhỏ trôi (tuyết, lá, lông vũ...)
    for (let i = 0; i < n; i++) {
      const x = ((rn(i) * W - t * speed * (.6 + rn(i + 2))) % W + W) % W, y = (rn(i + 9) * H + t * 38 * (.5 + rn(i + 4))) % H;
      g.fillStyle = rgba(c, .35 + .4 * rn(i + 5)); g.beginPath(); g.arc(x + Math.sin(t * 2 + i) * 6, y, 1.2 + 2 * rn(i + 6), 0, 7); g.fill();
    }
  },
};

// ---------- nền sân khấu ----------
function stage(t, k) {
  const c = COL[CH], bg = g.createLinearGradient(0, 0, 0, H);
  bg.addColorStop(0, '#0d1222'); bg.addColorStop(1, '#1b2540'); g.fillStyle = bg; g.fillRect(0, 0, W, H);
  const gl = g.createRadialGradient(W / 2, GY - 40, 10, W / 2, GY - 40, 300);
  gl.addColorStop(0, rgba(c, .10 + .22 * k)); gl.addColorStop(1, rgba(c, 0)); g.fillStyle = gl; g.fillRect(0, 0, W, H);
  g.save(); g.strokeStyle = 'rgba(255,255,255,.045)'; g.lineWidth = 1;          // sàn lưới phối cảnh
  for (let i = -8; i <= 8; i++) { g.beginPath(); g.moveTo(W / 2 + i * 26, GY + 4); g.lineTo(W / 2 + i * 70, H); g.stroke() }
  for (let j = 0; j < 5; j++) { const y = GY + 4 + j * j * 5 + j * 6; g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke() }
  g.restore();
  g.fillStyle = 'rgba(255,255,255,.06)'; g.beginPath(); g.ellipse(W / 2, GY + 6, 215, 30, 0, 0, 7); g.fill();
  g.strokeStyle = rgba(c, .25 + .3 * k); g.lineWidth = 2; g.beginPath(); g.ellipse(W / 2, GY + 6, 215, 30, 0, 0, 7); g.stroke();
}

// ---------- lớp BẤT TỬ: mái vòm sáu cạnh quanh nhân vật + thanh thời gian ----------
function shell(t, pos) {
  if (!pos) return;
  const blink = t > BURST_T - .9 ? (Math.sin(t * 44) > 0 ? 1 : .3) : 1;       // 0.9s cuối nhấp nháy báo sắp hết
  const open = sm(t / .35), R = (pos.r || 60) * (.55 + .45 * open), a = blink * open;
  g.save(); g.translate(pos.x, pos.y);
  const gr = g.createRadialGradient(0, 0, R * .55, 0, 0, R);
  gr.addColorStop(0, 'rgba(255,213,74,0)'); gr.addColorStop(.8, `rgba(255,213,74,${.13 * a})`); gr.addColorStop(1, `rgba(255,236,150,${.42 * a})`);
  g.fillStyle = gr; g.beginPath(); g.arc(0, 0, R, 0, 7); g.fill();
  g.save(); g.beginPath(); g.arc(0, 0, R - 1, 0, 7); g.clip();                  // lưới lục giác quay chậm
  g.strokeStyle = `rgba(255,226,120,${.28 * a})`; g.lineWidth = 1.2; g.rotate(t * .35);
  const hs = 17;
  for (let q = -5; q <= 5; q++) for (let r = -5; r <= 5; r++) {
    const cx = hs * 1.5 * q, cy = hs * Math.sqrt(3) * (r + q / 2); g.beginPath();
    for (let i = 0; i < 6; i++) { const an = i * Math.PI / 3; g.lineTo(cx + Math.cos(an) * hs, cy + Math.sin(an) * hs) } g.closePath(); g.stroke();
  }
  g.restore();
  g.strokeStyle = `rgba(255,236,150,${.9 * a})`; g.lineWidth = 2.4; g.beginPath(); g.arc(0, 0, R, 0, 7); g.stroke();
  for (let i = 0; i < 6; i++) { const an = t * 1.6 + i * Math.PI / 3; g.fillStyle = `rgba(255,250,210,${a})`; g.beginPath(); g.arc(Math.cos(an) * R, Math.sin(an) * R, 3.2, 0, 7); g.fill() }
  g.restore();
}
function hud(t) {
  const left = Math.max(0, BURST_T - t), w = 112, a = cl(t / .25) * cl((BURST_T + .25 - t) / .25);
  g.save(); g.globalAlpha = a;
  g.fillStyle = 'rgba(8,12,24,.62)'; g.beginPath(); g.roundRect(10, 10, 168, 34, 17); g.fill();
  g.strokeStyle = 'rgba(255,226,120,.7)'; g.lineWidth = 1.5; g.stroke();
  g.fillStyle = '#ffd54a'; g.beginPath(); g.moveTo(28, 17); g.lineTo(37, 21); g.lineTo(37, 29); g.quadraticCurveTo(37, 35, 28, 38); g.quadraticCurveTo(19, 35, 19, 29); g.lineTo(19, 21); g.closePath(); g.fill();
  g.fillStyle = '#7a5600'; g.font = '800 13px system-ui'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('★', 28, 28);
  g.fillStyle = '#fff4c2'; g.font = '800 11px system-ui,"Segoe UI",sans-serif'; g.textAlign = 'left'; g.fillText('BẤT TỬ', 46, 21);
  g.fillStyle = 'rgba(255,255,255,.18)'; g.beginPath(); g.roundRect(46, 28, w, 6, 3); g.fill();
  g.fillStyle = t > BURST_T - .9 ? '#ff7a59' : '#ffd54a'; g.beginPath(); g.roundRect(46, 28, Math.max(2, w * left / BURST_T), 6, 3); g.fill();
  g.fillStyle = '#fff'; g.font = '700 11px system-ui'; g.textAlign = 'right'; g.fillText(left.toFixed(1) + 's', 172, 21);
  g.restore();
}
function banner(t) {   // dải tên chiêu trượt qua màn hình ở 1 giây đầu
  const u = t / 1.05; if (u < 0 || u > 1) return;
  const x = u < .22 ? lerp(-W, 0, eo(u / .22)) : u > .78 ? lerp(0, W, ei((u - .78) / .22)) : 0, c = COL[CH];
  g.save(); g.translate(x, 0); g.fillStyle = rgba(c, .92);
  g.beginPath(); g.moveTo(-20, 92); g.lineTo(W + 20, 70); g.lineTo(W + 20, 128); g.lineTo(-20, 150); g.closePath(); g.fill();
  g.fillStyle = 'rgba(255,255,255,.35)'; g.beginPath(); g.moveTo(-20, 92); g.lineTo(W + 20, 70); g.lineTo(W + 20, 76); g.lineTo(-20, 98); g.closePath(); g.fill();
  g.rotate(-.045); E.text('TUYỆT CHIÊU', 120, 104, 12, '#fff', .9, 700); E.text(ULTN[CH].toUpperCase(), 252, 128, 34, '#fff', 1, 900); g.restore();
}
function title(t) {
  const a = sm((t - 1) / .4) * sm((BURST_T + .1 - t) / .3); if (a <= 0) return;
  E.text(ULTN[CH], W / 2, H - 24, 16, '#fff', .85 * a, 800);
}

// ---------- vòng đời ----------
const FX = window.BURST_FX && window.BURST_FX[CH];
function frame(t) {                       // t < 0 hoặc >= BURST_T: đứng nghỉ giữa các lượt
  const on = t >= 0 && t < BURST_T, k = on ? win(t, .3, BURST_T - .1, .5, .4) : 0;
  g.setTransform(K, 0, 0, K, 0, 0); g.clearRect(0, 0, W, H);
  if (Q.get('bg') !== 'transparent') stage(t, k);
  let pos = null;
  g.save();
  if (on && FX && FX.shake) { const a = FX.shake(t, E) || 0; if (a > 0) g.translate((rn(t * 91) - .5) * a, (rn(t * 57 + 3) - .5) * a) }
  if (on && FX) pos = FX.draw(g, t, E);
  else { E.shadow(W / 2, GY + 10, 36); E.me({ x: W / 2, y: GY - 16, s: 3, ph: t * 3 }) }
  g.restore();
  if (on) { shell(t, pos); banner(t); title(t); hud(t) }
  else E.text(ULTN[CH], W / 2, H - 24, 14, '#fff', .35, 700);
}
const post = m => { try { parent.postMessage(Object.assign({ src: 'flag-burst', char: CH }, m), '*') } catch (_) {} };
let t0 = performance.now(), playing = Q.get('auto') !== '0', loop = Q.get('loop') !== '0', lastOn = false, fixed = Q.get('t') != null ? +Q.get('t') : null;
function playNow() { t0 = performance.now(); playing = true; lastOn = false }
function tick(now) {
  let t;
  if (fixed != null) t = fixed;
  else if (!playing) t = -1;
  else {
    const el = (now - t0) / 1000, cyc = BURST_T + GAP;
    if (!loop && el >= BURST_T) { t = -1; if (lastOn) { lastOn = false; post({ type: 'end', t: BURST_T, invincible: false }) } playing = false }
    else t = el % cyc >= BURST_T ? -1 : el % cyc;
  }
  frame(t);
  const on = t >= 0 && t < BURST_T;
  if (on && !lastOn) post({ type: 'start', t: 0, invincible: true, dur: BURST_T });
  if (on) post({ type: 'tick', t, invincible: true, left: BURST_T - t });
  if (!on && lastOn) post({ type: 'end', t: BURST_T, invincible: false });
  lastOn = on; requestAnimationFrame(tick);
}
addEventListener('message', e => {
  const d = e.data; if (!d || d.src !== 'flag-burst') return;
  if (d.cmd === 'play') { fixed = null; loop = d.loop != null ? !!d.loop : loop; playNow() }
  else if (d.cmd === 'stop') { playing = false; fixed = null }
  else if (d.cmd === 'seek') fixed = +d.t || 0;
});
window.Burst = { duration: BURST_T, play: playNow, seek: t => { fixed = t }, E };
requestAnimationFrame(tick);
})();
