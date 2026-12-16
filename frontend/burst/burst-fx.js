/* 10 kịch bản burst (5s). Mỗi hiệu ứng: draw(g,t,E) vẽ khung ở giây t và trả về {x,y,r} = vị trí vòm BẤT TỬ.
 * Kịch bản bám đúng tuyệt chiêu trong backend/game/skills.py: 0 Cáo, 1 Gấu, 2 Thỏ, 3 Cú, 4 Voi, 5 Cánh Cụt, 6 Mèo, 7 Hổ, 8 Ếch, 9 Đại Bàng. */
(() => {
'use strict';
const CX = 240, CY = 236, FT = 30;          // tâm nhân vật, khoảng cách từ tâm xuống chân (3 * 10)
const FLAGC = ['#ff9f1c', '#9b5de5', '#06b6a4', '#e6c200'];
const PI = Math.PI;
const FX = {};

// ===== 0. CÁO - Bão Cáo Lửa: chạy nhanh +40%, lốc lửa quanh người =====
FX[0] = { draw(g, t, E) {
  const { cl, sm, eo, win, rn } = E, k = win(t, .5, 4.55, .45, .4), chg = cl(t / .6) * (1 - sm((t - .6) / .15));
  const bob = Math.sin(t * 30) * 2.2 * k, cx = CX + Math.sin(t * 1.7) * 12 * k, cy = CY - bob;
  for (let i = 0; i < 26; i++) {            // vệt gió chạy ngang
    const y = GY0() - 120 + rn(i) * 150, L = 60 + rn(i + 3) * 110, w = W0() * 1.6, x = (((rn(i + 8) * w - t * (900 + rn(i) * 500)) % w) + w) % w - 60;
    E.line(x, y, x + L, y, 1.4 + rn(i + 1) * 1.6, '#ffd9a0', .35 * k);
  }
  if (t < .75) for (let i = 0; i < 40; i++) {   // tia lửa hội tụ lúc nạp
    const an = rn(i) * 6.28, d = (1 - eo(t / .7)) * (90 + rn(i + 1) * 60) + 8;
    E.star(cx + Math.cos(an) * d, cy + Math.sin(an) * d * .8, 3 + 3 * rn(i + 5), an, '#ffb347', .9 * cl(t / .4));
  }
  E.shadow(cx, cy + FT, 38);
  for (let i = 4; i >= 1; i--) E.me({ x: cx - i * 32 * k, y: CY + bob, s: 3, mv: 1, ph: t * 28 - i * .7, al: .22 * k * (1 - i / 5) });
  const fl = front => { for (let i = 0; i < 64; i++) {
    const v = i / 63, an = v * 10 + t * 11 + (i % 2) * PI; if ((Math.sin(an) >= 0) !== front) continue;
    const rad = 26 + v * 46, x = cx + Math.cos(an) * rad, y = cy + 34 - v * 150 + Math.sin(t * 9 + i) * 3, sz = (11 - v * 5) * (1.1 + .25 * Math.sin(t * 14 + i)) * k;
    E.glow(x, y, sz * 2.3, '#ff6a00', .75); E.glow(x, y, sz, '#ffe08a', .9);
  } };
  fl(false);
  E.me({ x: cx, y: cy, s: 3, sx: 1 + .1 * chg, sy: 1 - .12 * chg, mv: k, ph: t * 28 });
  fl(true);
  for (let i = 0; i < 30; i++) {            // than hồng bay lại phía sau
    const u = ((t * 1.6 + rn(i)) % 1), x = cx - 30 - u * 170, y = cy + 26 - rn(i + 2) * 46 - u * 20;
    E.glow(x, y, 9 * (1 - u) + 2, '#ff8a1f', .8 * k * (1 - u));
  }
  E.text('CHẠY +40%', 408, 70, 15, '#ffb347', k, 800);
  return { x: cx, y: cy - 8, r: 74 };
} };

// ===== 1. GẤU - Gấu Nổi Giận: giáp giảm nửa sát thương, miễn đẩy lùi, chém vòng 360°, hồi 2 máu =====
FX[1] = { shake: t => (t > .55 && t < .95) ? 7 : 0, draw(g, t, E) {
  const { cl, sm, eo, win, rn, lerp } = E, k = win(t, .45, 4.5, .4, .45), pu = Math.sin(t * 9), cx = CX + 40, cy = CY;
  const chg = cl(t / .55) * (1 - sm((t - .55) / .1)), s = 3 * (1 + .1 * k + .03 * pu * k) * (1 - .06 * chg);
  E.glow(cx, cy - 10, 150, '#ff3b30', .38 * k * (.8 + .2 * pu));
  for (let i = 0; i < 3; i++) { const u = ((t - .6 + i * .55) % 1.65) / 1.65; if (t > .6 && t < 4.6) E.ring(cx, cy + FT, 20 + u * 170, (20 + u * 170) * .28, 3, '#ff5a4a', (1 - u) * .8) }
  const cr = eo((t - .55) / .5);            // vết nứt dưới chân
  for (let i = 0; i < 9; i++) {
    const an = i / 9 * 6.28 + .3, L = (70 + rn(i) * 80) * cr; g.save(); g.lineCap = 'round'; g.strokeStyle = 'rgba(20,10,10,.9)'; g.lineWidth = 3; g.beginPath(); g.moveTo(cx, cy + FT);
    for (let j = 1; j <= 5; j++) g.lineTo(cx + Math.cos(an + (rn(i * 9 + j) - .5) * .4) * L * j / 5, cy + FT + Math.sin(an + (rn(i * 9 + j) - .5) * .4) * L * j / 5 * .3);
    g.stroke(); g.strokeStyle = `rgba(255,120,60,${.7 * cr})`; g.lineWidth = 1.2; g.stroke(); g.restore();
  }
  E.shadow(cx, cy + FT, 44);
  // địch lao vào rồi bị vòng chém hất văng
  const fu = cl((t - 1.7) / .5), hit = t > 2.2, fx = hit ? lerp(cx - 70, 40, eo((t - 2.2) / .6)) : lerp(-30, cx - 70, eo(fu));
  if (t > 1.6 && t < 3.6) { const al = cl((3.6 - t) / .4); E.foe(0, { x: fx, y: CY - (hit ? Math.sin(cl((t - 2.2) / .6) * PI) * 40 : 0), s: 3, a: 0, mv: hit ? 0 : 1, ph: t * 14, rot: hit ? -(t - 2.2) * 2.5 : 0, al });
    if (t > 2.2 && t < 3) E.stars(fx, CY - 50, t, al); if (t > 2.15 && t < 2.6) E.text('MIỄN ĐẨY LÙI', cx, cy - 120, 14, '#ffd0c8', 1, 800) }
  E.me({ x: cx, y: cy - 4 * chg, s, w: 1, sw: (t * 5) % 1, sx: 1 + .08 * chg, sy: 1 - .06 * chg });
  for (let j = 0; j < 3; j++) {             // vòng chém 360°
    const an = t * 16 + j * 2.094; g.save(); g.lineCap = 'round'; g.strokeStyle = `rgba(255,235,225,${.75 * k})`; g.lineWidth = 7 - j;
    g.beginPath(); g.ellipse(cx, cy + 6, 86, 32, 0, an - 1.15, an); g.stroke(); g.restore();
  }
  for (let i = 0; i < 14; i++) { const u = (t * 1.1 + rn(i)) % 1, x = cx - 20 + (rn(i + 1) - .5) * 60, y = cy - 64 - u * 70;
    g.fillStyle = `rgba(255,255,255,${(1 - u) * .45 * k})`; g.beginPath(); g.arc(x, y, 5 + u * 9, 0, 7); g.fill() }
  if (t > .55 && t < 1.8) E.text('💢', cx + 46, cy - 84 + Math.sin(t * 20) * 2, 28, '#fff', cl((1.8 - t) / .4), 800);
  for (let i = 0; i < 2; i++) { const u = (t - .9 - i * .3) / 1.1; if (u > 0 && u < 1) { E.text('❤️', cx - 28 + i * 56, cy - 70 - u * 60, 22, '#fff', 1 - u); E.text('+1', cx - 28 + i * 56, cy - 94 - u * 60, 13, '#8dff9a', 1 - u) } }
  E.text('GIẢM ½ SÁT THƯƠNG', 392, 70, 13, '#ff9a8c', k, 800);
  return { x: cx, y: cy - 6, r: 78 };
} };

// ===== 2. THỎ - Ba Cú Nhảy: 3 cú lướt bất tử, hạ cánh gây choáng =====
const HOPS = [{ a: .8, b: 1.4, x0: 120, x1: 220 }, { a: 1.9, b: 2.5, x0: 220, x1: 330 }, { a: 3.0, b: 3.6, x0: 330, x1: 215 }];
FX[2] = { shake: t => (t > 2.5 && t < 2.68) ? 4 : 0, draw(g, t, E) {
  const { cl, sm, eo, rn, lerp } = E;
  let x = 120, h = 0, air = false, squash = 0, ux = 0;
  for (const p of HOPS) {
    if (t >= p.a && t < p.b) { const u = (t - p.a) / (p.b - p.a); x = lerp(p.x0, p.x1, u); h = Math.sin(u * PI) * 110; air = true; ux = u }
    else if (t >= p.b) x = p.x1;
    if (t >= p.a - .15 && t < p.a) squash = Math.max(squash, (t - p.a + .15) / .15);
    if (t >= p.b && t < p.b + .15) squash = Math.max(squash, 1 - (t - p.b) / .15);
  }
  if (t < .8) squash = Math.max(squash, sm(t / .7) * .8);
  for (let i = 0; i < 18; i++) { const sx = 80 + rn(i) * 330, u = ((t * .9 + rn(i + 3)) % 1); E.star(sx, GYY() - u * 150, 3 + 3 * rn(i + 5), t * 3 + i, '#b8ff8a', .5 * (1 - u)) }
  // địch bị choáng khi cú nhảy thứ 2 hạ cánh
  const stun = t > 2.5 && t < 3.3;
  E.foe(1, { x: 405 + (t > 2.5 && t < 2.8 ? Math.sin((t - 2.5) * 50) * 3 : 0), y: CY, s: 3, a: PI, rot: stun ? Math.sin(t * 8) * .06 : 0 });
  if (stun) E.stars(405, CY - 52, t, cl((3.3 - t) / .3));
  E.shadow(x, CY + FT, 36 - h * .1, .35 - h * .0015);
  if (air) for (let i = 3; i >= 1; i--) { const uu = Math.max(0, ux - i * .09), pp = HOPS.find(p => t >= p.a && t < p.b); if (pp) E.me({ x: lerp(pp.x0, pp.x1, uu), y: CY - Math.sin(uu * PI) * 110, s: 3, mv: 1, ph: t * 20, al: .22 - i * .05 }) }
  E.me({ x, y: CY - h + squash * 7, s: 3, sx: 1 + .12 * squash, sy: 1 - .2 * squash, mv: air ? .9 : 0, ph: t * 22, a: x > 330 && t > 3.2 ? PI : 0 });
  for (const p of HOPS) { const u = (t - p.b) / .8; if (u > 0 && u < 1) {            // sóng hạ cánh
    const r = 100 * eo(u); E.ring(p.x1, CY + FT + 2, r, r * .28, 5 * (1 - u) + 1, '#7ed957', 1 - u); E.ring(p.x1, CY + FT + 2, r * .6, r * .17, 3, '#eaffd0', (1 - u) * .8);
    for (let i = 0; i < 6; i++) E.star(p.x1 + Math.cos(i * 1.05) * r * .9, CY + FT - Math.sin(i * 1.05 + 1) * r * .5 - u * 14, 6, i + u * 6, '#d6ff9e', 1 - u);
    E.dust(p.x1, CY + FT, p.b, t, 8, 60, '#bfe8a0') } }
  if (t > 3.6 && t < 4.6) { const a = cl((4.6 - t) / .5); for (let i = 0; i < 12; i++) E.line(((rn(i) * 480 - t * 500) % 480 + 480) % 480, CY - 70 + rn(i + 2) * 100, ((rn(i) * 480 - t * 500) % 480 + 480) % 480 + 80, CY - 70 + rn(i + 2) * 100, 2, '#d6ff9e', .35 * a); E.text('CHẠY +15%', 408, 70, 15, '#b8ff8a', a, 800) }
  E.text(`CÚ NHẢY ${Math.min(3, HOPS.filter(p => t >= p.a).length)}/3`, 408, 46, 13, '#caffa0', cl(t / .3) * (t > .75 ? 1 : 0), 800);
  return { x, y: CY - h - 8, r: 62 };
} };
function GYY() { return 252 + 14 }
function GY0() { return 252 }
function W0() { return 480 }

// ===== 3. CÚ - Mắt Cú Soi Sáng: cả đội thấy mọi địch (kể cả trong bụi), đánh +1 =====
FX[3] = { draw(g, t, E) {
  const { cl, sm, eo, win, rn } = E, k = win(t, .3, 4.6, .5, .4), cx = CX, cy = CY + Math.sin(t * 2.2) * 3;
  for (const m of [-1, 1]) {                // chùm sáng từ hai mắt khổng lồ xuống sân
    const ex = cx + m * 44, ey = 58, gr = g.createLinearGradient(0, ey, 0, 290); gr.addColorStop(0, `rgba(255,224,102,${.32 * k})`); gr.addColorStop(1, 'rgba(255,224,102,0)');
    g.fillStyle = gr; g.beginPath(); g.moveTo(ex - 12, ey); g.lineTo(ex + 12, ey); g.lineTo(cx + m * 140, 288); g.lineTo(cx - m * 40 + m * 40 - m * 60, 288); g.closePath(); g.fill();
  }
  for (const m of [-1, 1]) {                // mắt cú
    const ex = cx + m * 44, ey = 58, o = sm((t - .3) / .5), lk = Math.sin(t * 2) * 9;
    E.glow(ex, ey, 70 * o, '#ffd23f', .5 * k);
    g.save(); g.fillStyle = `rgba(255,248,214,${o})`; g.strokeStyle = `rgba(255,210,63,${o})`; g.lineWidth = 3; g.beginPath(); g.ellipse(ex, ey, 30 * o, 22 * o * (1 - .85 * Math.max(0, Math.sin(t * 1.3 + 1) ** 40)), 0, 0, 7); g.fill(); g.stroke();
    g.fillStyle = `rgba(30,24,10,${o})`; g.beginPath(); g.ellipse(ex + lk, ey, 11 * o, 15 * o, 0, 0, 7); g.fill(); g.fillStyle = `rgba(255,255,255,${o})`; g.beginPath(); g.arc(ex + lk - 3, ey - 5, 3.4, 0, 7); g.fill(); g.restore();
  }
  for (const ts of [1.0, 2.0, 3.0]) { const u = (t - ts) / 1.15; if (u > 0 && u < 1) { const r = 260 * eo(u); E.ring(cx, CY + FT + 2, r, r * .27, 5 * (1 - u) + 1, '#ffd23f', .9 * (1 - u)); E.ring(cx, CY + FT + 2, r * .92, r * .25, 2, '#fff6c0', .5 * (1 - u)) } }
  const spots = [{ x: 72, y: CY + 6, i: 0 }, { x: 412, y: CY + 6, i: 1 }, { x: 392, y: CY - 60, i: 2 }];
  for (const s of spots) {
    const need = Math.hypot(s.x - cx, (s.y - CY) / .27) , rev = sm((t - (1.0 + .9 * Math.min(1, need / 260) * .85 - .05)) / .25) * sm((4.75 - t) / .3);
    if (rev > 0) { E.glow(s.x, s.y, 56, '#ff4d5a', .5 * rev); E.foe(s.i, { x: s.x, y: s.y, s: 3, a: s.x > cx ? PI : 0, al: rev });
      E.text('!', s.x, s.y - 64 - 4 * Math.sin(t * 12), 22, '#ff5a64', rev, 900); E.text('+1', s.x + 26, s.y - 78, 12, '#ffe066', rev * .9, 800) }
    g.save(); g.globalAlpha = 1 - .62 * rev; const bx = s.x, by = s.y + 20;   // bụi cỏ che
    for (const [dx, dy, r, c] of [[-26, 0, 24, '#2f8f4a'], [0, -8, 30, '#3aa55a'], [26, 2, 25, '#2f8f4a'], [-8, 10, 22, '#44b866'], [14, 10, 22, '#35a054']]) { g.fillStyle = c; g.beginPath(); g.arc(bx + dx, by + dy, r, 0, 7); g.fill() }
    g.restore();
  }
  for (let i = 0; i < 16; i++) { const u = (t * .45 + rn(i)) % 1, x = cx + (rn(i + 4) - .5) * 220 + Math.sin(t * 2 + i) * 20, y = 40 + u * 230; E.line(x, y, x + 8 * Math.sin(t * 3 + i), y + 12, 2.4, '#ffe9a8', .55 * k * (1 - u)) }
  E.shadow(cx, cy + FT, 36);
  E.me({ x: cx, y: cy, s: 3, ph: t * 4 });
  E.text('CẢ ĐỘI THẤY MỌI ĐỊCH', 240, 300, 13, '#fff0a8', k * .9, 800);
  return { x: cx, y: cy - 8, r: 62 };
} };

// ===== 4. VOI - Voi Giậm Đất: nhảy lên, giậm xuống, sóng xung kích 2 sát thương, đẩy lùi, làm chậm =====
FX[4] = { shake: t => t > 1.1 && t < 1.55 ? 11 * (1 - (t - 1.1) / .45) : (t > 2.2 && t < 2.35 || t > 3.2 && t < 3.3) ? 3 : 0, draw(g, t, E) {
  const { cl, sm, eo, ei, win, rn, lerp } = E, cx = CX, k = win(t, .4, 4.6, .4, .4);
  let y = CY, sy = 1, sx = 1;
  if (t < .5) { sy = 1 - .18 * sm(t / .5); sx = 1 + .1 * sm(t / .5) }
  else if (t < .85) { const u = (t - .5) / .35; y = CY - 125 * eo(u); sy = .82 + .3 * eo(u); sx = 1.1 - .12 * eo(u) }
  else if (t < 1.1) { const u = (t - .85) / .25; y = CY - 125 * (1 - ei(u)); sy = 1.12 - .08 * u }
  else if (t < 1.3) { const u = (t - 1.1) / .2; sy = .8 + .2 * u; sx = 1.14 - .14 * u }
  E.glow(cx, CY + FT, 120 * k, '#b8c4d4', .25 * k);
  const ix = cx, iy = CY + FT + 3, u0 = t - 1.1;
  if (u0 > 0) {                             // vết nứt + sóng
    const cr = eo(u0 / .3);
    for (let i = 0; i < 10; i++) { const an = i / 10 * 6.28, L = (90 + rn(i) * 120) * cr; g.save(); g.lineCap = 'round'; g.strokeStyle = 'rgba(15,18,28,.9)'; g.lineWidth = 3; g.beginPath(); g.moveTo(ix, iy);
      for (let j = 1; j <= 5; j++) { const a2 = an + (rn(i * 7 + j) - .5) * .35; g.lineTo(ix + Math.cos(a2) * L * j / 5, iy + Math.sin(a2) * L * j / 5 * .28) } g.stroke(); g.restore() }
    for (let j = 0; j < 3; j++) { const u = (u0 - j * .14) / .75; if (u > 0 && u < 1) { const r = 215 * eo(u); E.ring(ix, iy, r, r * .27, 7 * (1 - u) + 1, '#dfe7f2', .95 * (1 - u)); E.ring(ix, iy, r * .96, r * .26, 3, '#8fa0b8', .6 * (1 - u)) } }
    E.dust(ix - 30, iy, 1.1, t, 10, 110, '#c9d0da'); E.dust(ix + 30, iy, 1.1, t, 10, 110, '#c9d0da');
    for (let i = 0; i < 14; i++) { const vx = (rn(i) - .5) * 300, vy = -(170 + rn(i + 1) * 210), u = u0 * .9; if (u0 < 1.2) { const rx = ix + vx * u, ry = iy + vy * u + 520 * u * u; if (ry < iy + 6) { g.save(); g.translate(rx, ry); g.rotate(u * 9 * (rn(i + 4) - .5)); g.fillStyle = i % 2 ? '#7b8696' : '#9aa5b6'; g.strokeStyle = '#3a4252'; g.lineWidth = 2; g.beginPath(); const rs = 5 + rn(i + 2) * 7; g.moveTo(-rs, -rs * .4); g.lineTo(0, -rs); g.lineTo(rs, -rs * .3); g.lineTo(rs * .6, rs * .8); g.lineTo(-rs * .7, rs * .7); g.closePath(); g.fill(); g.stroke(); g.restore() } } }
  }
  for (const ts of [2.2, 3.2]) { const u = (t - ts) / .7; if (u > 0 && u < 1) { const r = 120 * eo(u); E.ring(ix, iy, r, r * .27, 4 * (1 - u) + 1, '#cfd8e6', .8 * (1 - u)) } }
  if (t > 1.8 && t < 3.1) for (let i = 0; i < 4; i++) { const u = ((t - 1.8) * 1.3 + i * .22) % 1; g.save(); g.strokeStyle = `rgba(230,236,246,${(1 - u) * .8})`; g.lineWidth = 4; g.lineCap = 'round'; g.beginPath(); g.arc(cx + 38, CY - 34, 14 + u * 90, -.55, .55); g.stroke(); g.restore() }
  // hai địch bị hất văng và bị làm chậm
  for (let i = 0; i < 2; i++) {
    const m = i ? 1 : -1, bx = cx + m * 175, kb = eo((t - 1.3) / .45), fx = bx + m * 46 * kb, fy = CY - Math.sin(cl((t - 1.3) / .6) * PI) * 46, slow = t > 1.8;
    E.shadow(fx, CY + FT, 30); E.foe(i, { x: fx, y: fy, s: 3, a: m < 0 ? 0 : PI, rot: t > 1.3 && t < 1.9 ? m * (t - 1.3) * 1.6 : 0, mv: slow ? .35 : 0, ph: t * 5 });
    if (t > 1.3 && t < 2.2) E.stars(fx, fy - 52, t, cl((2.2 - t) / .3));
    if (slow) { E.ring(fx, CY + FT, 36, 10, 3, '#6ec6ff', .75); E.text('🐌', fx, CY - 64, 20, '#fff', cl((t - 1.8) / .2) * .95); E.text('-30%', fx, CY - 86, 11, '#9fd8ff', .9, 800) }
    if (t > 1.15 && t < 1.55) E.text('-2', fx, CY - 78 - (t - 1.15) * 60, 19, '#ff6a6a', cl((1.55 - t) / .3), 900);
  }
  E.shadow(cx, CY + FT, 44 - (CY - y) * .12, .35);
  E.me({ x: cx, y, s: 3.1, sx, sy, mv: 0 });
  E.text('SÓNG XUNG KÍCH', 240, 300, 13, '#e3eaf5', k * .9, 800);
  return { x: cx, y: y - 6, r: 74 };
} };

// ===== 5. CÁNH CỤT - Bão Tuyết: vùng băng 5s, địch chậm 40% rồi đóng băng, đồng đội +15% tốc độ =====
FX[5] = { draw(g, t, E) {
  const { cl, sm, eo, ei, win, rn, lerp } = E, cx = CX, zy = CY + FT + 4, zk = eo((t - .35) / .75) * sm((4.85 - t) / .35), RX = 200, RY = 56;
  if (zk > 0) {
    const gr = g.createRadialGradient(cx, zy, 10, cx, zy, RX * zk); gr.addColorStop(0, `rgba(200,240,255,${.5 * zk})`); gr.addColorStop(.8, `rgba(110,190,255,${.3 * zk})`); gr.addColorStop(1, 'rgba(110,190,255,0)');
    g.save(); g.translate(cx, zy); g.scale(1, RY / RX); g.fillStyle = gr; g.beginPath(); g.arc(0, 0, RX * zk, 0, 7); g.fill(); g.restore();
    E.ring(cx, zy, RX * zk, RY * zk, 3, '#bfeaff', .9 * zk); E.ring(cx, zy, RX * zk * .62, RY * zk * .62, 1.5, '#e8f8ff', .55 * zk);
    for (let i = 0; i < 12; i++) { const an = i / 12 * 6.28; E.line(cx + Math.cos(an) * 14, zy + Math.sin(an) * 4, cx + Math.cos(an) * RX * zk, zy + Math.sin(an) * RY * zk, 1, '#e8f8ff', .25 * zk) }
    for (let i = 0; i < 26; i++) { const an = i / 26 * 6.28 + .1, ex = cx + Math.cos(an) * RX * zk, ey = zy + Math.sin(an) * RY * zk, hh = (16 + rn(i) * 22) * zk;
      g.fillStyle = `rgba(210,242,255,${.9 * zk})`; g.strokeStyle = 'rgba(80,150,220,.8)'; g.lineWidth = 1.2; g.beginPath(); g.moveTo(ex - 6, ey); g.lineTo(ex, ey - hh); g.lineTo(ex + 6, ey); g.closePath(); g.fill(); g.stroke() }
  }
  // hai địch lê bước chậm vào vùng băng, tích băng giá rồi đóng thành khối
  for (let i = 0; i < 2; i++) {
    const m = i ? 1 : -1, sx0 = cx + m * 215, fx = lerp(sx0, cx + m * 125, sm((t - .8) / 3.2)), slow = t > 1.1, fr = cl((t - 1.1) / 1.7), cube = t > 2.9 && t < 3.95;
    if (t < 4.0 || true) {
      E.shadow(fx, CY + FT, 32); E.foe(i, { x: fx, y: CY, s: 3, a: m < 0 ? 0 : PI, mv: cube ? 0 : (slow ? .3 : .9), ph: t * (slow ? 4 : 9) });
      if (fr > 0 && !(t > 4.3)) { g.save(); g.fillStyle = `rgba(150,225,255,${.5 * fr * (cube ? 0 : 1)})`; g.beginPath(); g.roundRect(fx - 28, CY - 50, 56, 90, 16); g.fill(); g.restore() }
      if (slow && t < 3) E.text('-40%', fx, CY - 76, 12, '#9fd8ff', 1, 800);
      if (cube) { const pop = eo((t - 2.9) / .15); g.save(); g.translate(fx, CY - 6); g.scale(pop, pop); g.fillStyle = 'rgba(160,226,255,.55)'; g.strokeStyle = 'rgba(240,252,255,.95)'; g.lineWidth = 3; g.beginPath(); g.roundRect(-44, -66, 88, 118, 12); g.fill(); g.stroke();
        g.fillStyle = 'rgba(255,255,255,.55)'; g.beginPath(); g.roundRect(-34, -56, 12, 70, 6); g.fill(); g.strokeStyle = 'rgba(255,255,255,.7)'; g.lineWidth = 1.5; g.beginPath(); g.moveTo(10, -50); g.lineTo(26, -10); g.lineTo(14, 20); g.stroke(); g.restore() }
      if (t >= 3.95 && t < 4.5) { const u = (t - 3.95) / .55; for (let j = 0; j < 12; j++) { const vx = (rn(j + i * 9) - .5) * 220, vy = -90 - rn(j + 2) * 140; E.star(fx + vx * u, CY - 6 + vy * u + 420 * u * u, 6 + 3 * rn(j), u * 8 + j, '#d6f3ff', 1 - u) } }
    }
  }
  E.petals(t, '#ffffff', 150, 300);
  for (let i = 0; i < 70; i++) { const an = rn(i) * 6.28 + t * (1.6 + rn(i + 1)), q = (rn(i + 2) + t * .35) % 1, rx = RX * (.35 + .65 * rn(i + 3)) * zk, x = cx + Math.cos(an) * rx, y = zy + Math.sin(an) * rx * RY / RX - q * 120;
    g.fillStyle = `rgba(255,255,255,${.7 * (1 - q) * zk})`; g.beginPath(); g.arc(x, y, 1.5 + 2 * rn(i + 4), 0, 7); g.fill() }
  E.shadow(cx, CY + FT, 34); E.me({ x: cx, y: CY + Math.sin(t * 6) * 1.6, s: 3, rot: Math.sin(t * 6) * .07, mv: .4, ph: t * 7 });
  for (let i = 0; i < 3; i++) { const u = (t * 1.2 + i / 3) % 1; E.text('»', cx - 62 + u * 124, CY - 74, 20, '#8dffb0', win(t, 1, 4.6, .3, .3) * Math.sin(u * PI) * .9, 900) }
  E.text('ĐỒNG ĐỘI +15% TỐC ĐỘ', 240, 300, 13, '#bfeaff', win(t, .8, 4.6, .4, .4) * .9, 800);
  return { x: cx, y: CY - 6, r: 62 };
} };

// ===== 6. MÈO - Ảnh Sát: dịch chuyển ra sau lưng địch, tàng hình 4s, đòn đầu +2 =====
FX[6] = { draw(g, t, E) {
  const { cl, sm, eo, rn, lerp } = E, bgk = sm((t - 1.7) / .5) * sm((4.85 - t) / .3);
  if (bgk > 0) { const mx = 392, my = 70; E.glow(mx, my, 90, '#a98bff', .5 * bgk);        // trăng khuyết
    g.save(); g.globalAlpha = bgk; g.beginPath(); g.arc(mx, my, 34, 0, 7); g.clip(); g.fillStyle = '#e9ddff'; g.beginPath(); g.rect(0, 0, 480, 360); g.arc(mx + 16, my - 8, 30, 0, 7, true); g.fill('evenodd'); g.restore() }
  const foeX = 300, tg = 372;
  let cx = 110, vis = 1, ph = t * 4, mv = 0, a = 0, sw = 0;
  if (t < .5) { vis = 1; cx = 110 } else if (t < 1.0) { vis = 0 }
  else if (t < 1.8) { cx = tg; a = PI; vis = 1 } else { const w = sm((t - 1.8) / .5); cx = lerp(tg, 322, sm((t - 1.8) / 2.5)); a = PI; mv = .55; vis = .4 + .1 * Math.sin(t * 22) }
  if (t > 4.4) vis = Math.min(1, .45 + (t - 4.4) / .5 * .6);
  if (t > 1.1 && t < 1.55) sw = (t - 1.1) / .45;
  // khói + vệt lướt
  const sk = (x, u) => { if (u < 0 || u > 1) return; for (let i = 0; i < 10; i++) { const an = i / 10 * 6.28, r = 12 + 50 * eo(u); g.fillStyle = `rgba(${i % 2 ? '150,110,220' : '60,40,100'},${(1 - u) * .6})`; g.beginPath(); g.arc(x + Math.cos(an) * r, CY + 8 + Math.sin(an) * r * .6, 20 * (1 - u * .4), 0, 7); g.fill() } };
  sk(110, (t - .5) / .7); sk(tg, (t - 1.0) / .7);
  if (t > .5 && t < 1.05) { const u = eo((t - .5) / .4), x1 = lerp(110, tg, u); for (let i = 0; i < 7; i++) E.me({ x: lerp(110, tg, Math.max(0, u - i * .06)), y: CY, s: 3, mv: 1, ph: i, al: .26 * (1 - i / 7) });
    E.line(110, CY - 4, x1, CY - 4, 5, '#b99bff', .8 * (1 - cl((t - .9) / .15))); E.line(110, CY + 8, x1, CY + 8, 2, '#fff', .7 * (1 - cl((t - .9) / .15))) }
  // địch: ngơ ngác, ăn chém, bị đẩy
  const hit = t > 1.25, kb = hit ? eo((t - 1.25) / .25) * 14 - eo((t - 1.8) / .5) * 14 : 0;
  E.shadow(foeX + kb * -1, CY + FT, 32); E.foe(0, { x: foeX - kb, y: CY, s: 3, a: PI, al: 1 });
  if (t > 1.0 && t < 1.7) E.text('❓', foeX, CY - 66, 24, '#fff', cl((1.7 - t) / .3));
  if (hit && t < 1.7) { for (let j = 0; j < 3; j++) { const u = cl((t - 1.25 - j * .05) / .12); E.line(foeX + 40 - u * 90, CY - 50 + u * 20 + j * 14, foeX + 40 - u * 90 + 38, CY - 50 + u * 20 + j * 14 + 28 - j * 10, 5 - j, j ? '#d8c4ff' : '#fff', 1 - cl((t - 1.45) / .25)) }
    E.star(foeX, CY - 14, 34 * (1 - cl((t - 1.25) / .35)), 0, '#fff', 1); E.text('-2', foeX - 6, CY - 70 - (t - 1.25) * 70, 20, '#ff6a6a', cl((1.75 - t) / .25), 900) }
  if (t > 1.3 && t < 2.2) E.stars(foeX, CY - 52, t, cl((2.2 - t) / .3));
  if (vis > 0) { E.shadow(cx, CY + FT, 34, .3 * vis); E.me({ x: cx, y: CY, s: 3, a, w: 1, sw, mv, ph: t * 8, al: vis }) }
  if (t > 1.8 && t < 4.5) { const o = cl((4.5 - t) / .3); for (let i = 0; i < 4; i++) E.star(cx + Math.cos(t * 6 + i * 1.57) * 60, CY - 10 + Math.sin(t * 6 + i * 1.57) * 22, 9, t * 12 + i, '#c9a7ff', .9 * o) }
  E.petals(t, '#c9a7ff', 40, 120);
  if (t > 1.9 && t < 4.5) E.text('TÀNG HÌNH', 240, 300, 13, '#d7c2ff', cl((t - 1.9) / .3) * cl((4.5 - t) / .3), 800);
  return { x: cx, y: CY - 8, r: 62 };
} };

// ===== 7. HỔ - Hổ Gầm: choáng địch quanh 180px, 5s kiếm dài +25%, hút máu, +8% tốc độ =====
FX[7] = { shake: t => t > .6 && t < 1.55 ? 8 * (1 - (t - .6) / .95) : 0, draw(g, t, E) {
  const { cl, sm, eo, win, rn, lerp } = E, cx = CX - 20, cy = CY, k = win(t, 1.4, 4.6, .4, .4), mx = cx + 14, my = cy - 28;
  const inh = t < .6 ? sm(t / .55) : 0;
  if (t < .65) for (let i = 0; i < 36; i++) { const an = rn(i) * 6.28, d = (1 - sm(t / .6)) * (130 + rn(i + 1) * 80) + 6; E.line(mx + Math.cos(an) * d, my + Math.sin(an) * d, mx + Math.cos(an) * (d + 14), my + Math.sin(an) * (d + 14), 2, '#ffd9a0', .7 * inh) }
  for (let j = 0; j < 3; j++) { const u = (t - .6 - j * .35) / .85; if (u > 0 && u < 1) { const r = 40 + 230 * eo(u); g.save(); g.strokeStyle = `rgba(255,${190 - j * 25},90,${(1 - u) * .9})`; g.lineWidth = 9 * (1 - u) + 1; g.lineCap = 'round';
    g.beginPath(); g.arc(mx, my, r, -.85, .85); g.stroke(); g.beginPath(); g.arc(mx, my, r, PI - .85, PI + .85); g.stroke(); g.restore() } }
  if (t > .62 && t < 1.2) { const a = 1 - cl((t - .62) / .55); for (let j = 0; j < 3; j++) E.line(120 + j * 90, 30 + j * 6, 220 + j * 90, 190 + j * 6, 10 - j * 2, j === 1 ? '#fff' : '#ffb347', a * .85) }
  for (let i = 0; i < 2; i++) {             // hai địch bị gầm choáng
    const m = i ? 1 : -1, fx = cx + m * 175 + (t > .7 && t < 1.5 ? (rn(t * 90 + i) - .5) * 6 : 0);
    E.shadow(fx, CY + FT, 30); E.foe(i, { x: fx, y: CY, s: 3, a: m < 0 ? 0 : PI, rot: t > .7 && t < 1.5 ? m * .1 : 0 });
    if (t > .75 && t < 1.55) E.stars(fx, CY - 52, t, cl((1.55 - t) / .25));
  }
  if (k > 0) for (let i = 0; i < 40; i++) { const u = (t * 1.5 + rn(i)) % 1, an = rn(i + 3) * 6.28, x = cx + Math.cos(an) * (30 + 30 * rn(i + 5)), y = cy + 34 - u * 120; E.glow(x, y, 12 * (1 - u) + 3, '#ff8a1f', .6 * k * (1 - u)) }
  E.shadow(cx, cy + FT, 38);
  const roar = t > .55 && t < 1.4 ? 1 : 0;
  E.me({ x: cx, y: cy, s: 3 * (1 - .05 * inh + .08 * roar), w: 1, sw: t > 1.5 ? (t * 3.2) % 1 : 0, mv: k * .5, ph: t * 14 });
  if (k > 0) { const sa = (t * 3.2) % 1; if (t > 1.5) { g.save(); g.strokeStyle = `rgba(255,205,90,${k * .9})`; g.lineWidth = 6; g.lineCap = 'round'; g.beginPath(); g.arc(cx + 28, cy, 82, -1.1, 1.1); g.stroke(); g.restore() } }
  // hút máu: 3 lần chém vào địch, mỗi lần bay ❤ về phía hổ
  for (let i = 0; i < 3; i++) { const ts = 2.3 + i * .8, u = (t - ts) / .5, fx = cx + 175;
    if (u > 0 && u < .2) E.star(fx - 20, CY - 20, 26 * (1 - u / .2), 0, '#fff', 1);
    if (u > .08 && u < 1) { const p = eo((u - .08) / .92); E.text('❤️', lerp(fx, cx + 20, p), CY - 30 - Math.sin(p * PI) * 50, 20, '#fff', 1 - p * .4) }
    if (u > .7 && u < 1.6) E.text('+1', cx, cy - 76 - (u - .7) * 40, 14, '#8dff9a', cl((1.6 - u) / .5), 900) }
  E.text('HÚT MÁU · KIẾM +25%', 240, 300, 13, '#ffd49a', k * .9, 800);
  return { x: cx, y: cy - 6, r: 68 };
} };

// ===== 8. ẾCH - Lưỡi Ếch Thần: lưỡi 320px kéo địch về, choáng, địch đang vác cờ thì rơi cờ =====
FX[8] = { draw(g, t, E) {
  const { cl, sm, eo, ei, win, rn, lerp } = E, cx = 110, cy = CY, mx = cx + 24, my = cy - 14;
  const chg = t < .7 ? sm(t / .65) : 0;
  const rk = win(t, .1, 4.6, .6, .4);          // vòng ma thuật dưới chân
  g.save(); g.translate(cx + 60, CY + FT + 3); g.scale(1, .28); g.rotate(t * .8); g.strokeStyle = `rgba(80,255,140,${.55 * rk})`; g.lineWidth = 3; g.beginPath(); g.arc(0, 0, 120, 0, 7); g.stroke(); g.beginPath(); g.arc(0, 0, 84, 0, 7); g.stroke();
  for (let i = 0; i < 6; i++) { g.rotate(1.047); g.beginPath(); g.moveTo(0, -84); g.lineTo(0, -120); g.stroke(); g.fillStyle = `rgba(160,255,190,${.7 * rk})`; g.fillRect(-6, -108, 12, 10) } g.restore();
  // diễn biến lưỡi: bắn (0.7-0.85), kéo về (0.85-1.55)
  const hitT = .85, pullEnd = 1.55; let fx = 392, tip = null, stun = false;
  if (t < hitT) { tip = lerp(mx, 392 - 24, ei(cl((t - .7) / .15))) }
  else if (t < pullEnd) { const p = eo((t - hitT) / (pullEnd - hitT)); fx = lerp(392, 200, p); tip = fx - 26 }
  else { fx = t < 3.2 ? 200 : lerp(200, 300, sm((t - 3.2) / .9)); stun = t < 3.2 && t > pullEnd }
  if (t > .7 && t < pullEnd + .1) { const tp = t < pullEnd ? tip : lerp(tip, mx, (t - pullEnd) / .1); E.line(mx, my, tp, my, 8, '#c93a5c', .95); E.line(mx, my - 1, tp, my - 1, 4.5, '#ff7a98', 1); g.fillStyle = '#ff9db4'; g.beginPath(); g.arc(tp, my, 9, 0, 7); g.fill() }
  if (t > .75 && t < 1.0) E.glow(mx, my, 40, '#ff7a98', .8);
  if (t < .7) E.glow(mx, my, 34 * chg, '#7dffa8', .8 * chg);
  // địch vác cờ
  const dropped = t >= .9, wob = t > hitT && t < pullEnd ? Math.sin(t * 40) * 3 : 0;
  E.shadow(fx, CY + FT, 32); E.foe(0, { x: fx + wob, y: CY, s: 3, a: PI, rot: t > hitT && t < pullEnd ? -.12 : (stun ? Math.sin(t * 6) * .08 : 0), mv: t > 3.2 ? .5 : 0, ph: t * 7 });
  const flag = (x, y, sway) => { g.save(); g.translate(x, y); g.strokeStyle = '#3a2a1a'; g.lineWidth = 3; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -52); g.stroke(); g.fillStyle = FLAGC[0]; g.beginPath(); g.moveTo(0, -52); g.quadraticCurveTo(14, -52 + sway, 28, -46); g.lineTo(28, -26); g.quadraticCurveTo(14, -30 + sway, 0, -28); g.closePath(); g.fill(); g.strokeStyle = '#14306b'; g.lineWidth = 2; g.stroke();
    g.fillStyle = '#fff'; g.font = '800 14px system-ui'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('A', 12, -38); g.restore() };
  if (!dropped) flag(fx - 26 + wob, CY + 6, Math.sin(t * 8) * 3);
  else { const u = (t - .9) / .6, fy = CY + FT + 2 - Math.abs(Math.sin(u * PI * 1.5)) * 40 * (1 - cl(u)) * (u < 1 ? 1 : 0); flag(370 - 20, fy, Math.sin(t * 5) * 3); if (u > 0 && u < .5) E.text('RƠI CỜ!', 360, CY - 76, 15, '#ffd23f', 1 - u * 1.6 + .2, 900) }
  if (stun) E.stars(fx, CY - 52, t, cl((3.2 - t) / .3));
  // ếch: bóng nước chúc mừng, nhảy tưng
  const jy = t > 1.6 && t < 4.4 ? Math.abs(Math.sin((t - 1.6) * 5)) * 26 : 0;
  E.shadow(cx, CY + FT, 36 - jy * .2); E.me({ x: cx, y: CY - jy, s: 3, sy: 1 - .1 * chg, sx: 1 + .08 * chg, mv: jy ? .6 : 0, ph: t * 10 });
  if (t > 1.5) for (let i = 0; i < 16; i++) { const u = ((t - 1.5) * .5 + rn(i)) % 1; g.strokeStyle = `rgba(190,255,215,${(1 - u) * .8 * win(t, 1.6, 4.6, .3, .3)})`; g.lineWidth = 1.5; g.beginPath(); g.arc(cx + 10 + (rn(i + 1) - .5) * 170, CY + 24 - u * 130, 4 + 5 * rn(i + 2), 0, 7); g.stroke() }
  if (t > 3.0 && t < 4.2) E.text('ẾCH! ẾCH!', cx + 10, cy - 100 - (t - 3) * 8, 17, '#a8ffc4', cl((4.2 - t) / .3) * cl((t - 3) / .15), 900);
  E.text('KÉO ĐỊCH VỀ · RƠI CỜ', 330, 300, 13, '#a8ffc4', win(t, .8, 4.6, .3, .4) * .9, 800);
  return { x: cx, y: cy - 8 - jy, r: 62 };
} };

// ===== 9. ĐẠI BÀNG - Xuyên Tâm: ngắm 0.6s (đường đỏ báo trước), tia xuyên người 700px, 3 sát thương =====
FX[9] = { shake: t => t > 1.1 && t < 1.4 ? 7 * (1 - (t - 1.1) / .3) : 0, draw(g, t, E) {
  const { cl, sm, eo, ei, win, rn, lerp } = E, cx = 80, cy = CY, by = CY - 14, ex = cx + 26, ey = cy - 26;
  const foes = [262, 346, 430];
  if (t > .5 && t < 1.1) { const u = (t - .5) / .6, bl = (Math.sin(t * 60) > 0 ? 1 : .55); g.save(); g.setLineDash([10, 8]); g.lineDashOffset = -t * 40; E.line(ex, by, 480, by, 1.5 + 2 * u, '#ff4d4d', .9 * bl); g.restore();
    foes.forEach(fx => { const r = 40 * (1 - u) + 14; E.ring(fx, by, r, r, 2, '#ff4d4d', .9); E.line(fx - r - 8, by, fx + r + 8, by, 1.2, '#ff4d4d', .8); E.line(fx, by - r - 8, fx, by + r + 8, 1.2, '#ff4d4d', .8) }); }
  if (t < .6) E.glow(ex, ey, 46 * sm(t / .5), '#ffd23f', .9 * sm(t / .5));
  foes.forEach((fx, i) => {
    const ht = 1.1 + (fx - 262) / 700 * .15 + .02, hu = (t - ht) / .8, hit = t > ht, kb = hit ? eo(hu / .6) * 30 : 0, fl = hit && t < ht + .12;
    const sc = hit && t < 3.4, down = hit && t < 2.9, hp = hit ? Math.max(0, 1 - ei(cl((t - ht) / .15))) : 1;
    E.shadow(fx + kb, CY + FT, 30); E.foe(i, { x: fx + kb, y: CY - (hit ? Math.sin(cl(hu / .8) * PI) * 22 : 0), s: 2.5, a: PI, rot: hit ? Math.min(.5, hu * .9) : 0, dn: down && t > ht + .12, al: 1 });
    if (fl) E.glow(fx, by, 60, '#fff', 1);
    if (hit && t < 2.6) { g.fillStyle = 'rgba(10,14,28,.75)'; g.fillRect(fx - 20, CY - 72, 40, 6); g.fillStyle = '#ff4d4d'; g.fillRect(fx - 20, CY - 72, 40 * hp, 6) }
    if (hit && t < 2.2) E.text('-3', fx + 6, CY - 92 - hu * 40, 19, '#ff6a6a', cl((2.2 - t) / .4), 900);
  });
  if (t > 1.1 && t < 1.6) {                 // tia xuyên
    const u = (t - 1.1) / .5, w = (26 * (1 - eo(u)) + 4), reach = 480 * eo(cl((t - 1.1) / .08));
    E.glow(ex + reach * .5, by, 260, '#ff3b30', .35 * (1 - u)); E.line(ex, by, ex + reach, by, w * 2.3, '#ff5a3c', .55 * (1 - u)); E.line(ex, by, ex + reach, by, w * 1.2, '#ffd0a8', .9 * (1 - u)); E.line(ex, by, ex + reach, by, w * .5, '#fff', 1 - u * .6);
    for (let i = 0; i < 5; i++) E.star(ex + 20 + rn(i) * 420, by + (rn(i + 4) - .5) * 40, 10 * (1 - u), i + u * 5, '#ffe9c0', 1 - u);
  }
  if (t > 1.15 && t < 2.3) for (let i = 0; i < 22; i++) { const u = (t - 1.15) / 1.15, sx = 180 + rn(i) * 280, vy = (rn(i + 2) - .5) * 200, x = sx + (rn(i + 3) - .3) * 140 * u, y = by + vy * u + 60 * u * u, an = rn(i + 5) * 6.28 + u * 6;
    g.save(); g.translate(x, y); g.rotate(an); g.fillStyle = `rgba(${i % 2 ? '255,235,190' : '255,255,255'},${1 - u})`; g.beginPath(); g.ellipse(0, 0, 11, 3, 0, 0, 7); g.fill(); g.restore() }
  if (t > 2.0 && t < 3.5) {                 // hồn đại bàng vút ngang
    const u = (t - 2) / 1.5, x = lerp(-60, 540, eo(u)), y = lerp(250, 70, u) + Math.sin(u * 9) * 8, wing = Math.sin(t * 14) * .5, a = Math.sin(u * PI);
    E.glow(x, y, 80, '#ffd23f', .5 * a); for (let i = 1; i < 7; i++) E.glow(x - i * 26, y + i * 7, 26 - i * 2.6, '#ffb52e', .45 * a * (1 - i / 7));
    g.save(); g.translate(x, y); g.fillStyle = `rgba(255,224,130,${.92 * a})`; g.strokeStyle = `rgba(255,255,255,${a})`; g.lineWidth = 2;
    g.beginPath(); g.ellipse(0, 0, 32, 10, .1, 0, 7); g.fill(); g.stroke();
    for (const m of [-1, 1]) { g.beginPath(); g.moveTo(-4, 0); g.quadraticCurveTo(-30, -60 * (1 + wing) * (m > 0 ? 1 : .8), -70 + m * 6, -24 + wing * 40); g.quadraticCurveTo(-34, -10, 8, 4); g.closePath(); if (m < 0) { g.save(); g.scale(1, -.45); g.fill(); g.stroke(); g.restore() } else { g.fill(); g.stroke() } }
    g.beginPath(); g.moveTo(32, -2); g.lineTo(52, 2); g.lineTo(32, 6); g.closePath(); g.fillStyle = `rgba(255,170,40,${a})`; g.fill(); g.restore();
  }
  E.shadow(cx, cy + FT, 36);
  const rc = t > 1.1 && t < 1.3 ? 1 : 0, aim = t > .5 && t < 1.1;
  E.me({ x: cx - 6 * rc, y: cy + Math.sin(t * 3) * 1.5, s: 3, mv: 0 });
  E.glow(cx, cy - 6, 70, '#ffd23f', .22 * win(t, 3.3, 4.6, .4, .4) + .2 * (aim ? 1 : 0));
  E.text('XUYÊN 3 ĐỊCH · TẦM 700', 300, 300, 13, '#ffb2a8', win(t, 1, 4.6, .3, .4) * .9, 800);
  return { x: cx - 6 * rc, y: cy - 8, r: 62 };
} };

window.BURST_FX = FX;
})();
