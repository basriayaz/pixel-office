// What floats above the heads: status bubbles, unread letters, speech balloons, Zzz. The conditions are those of drawOverhead / drawLifeOverhead in
// web/office.js; here they are drawn smooth, on a flat canvas over the 3D picture, at the place where the head is on screen.
const INK = "#2b2b2b", F = Math.floor;
const box = (g, x, y, w, h, r, fill, tail) => { g.beginPath(); g.roundRect(x - w / 2, y - h, w, h, r); g.fillStyle = fill; g.shadowColor = "rgba(10,8,20,.35)"; g.shadowBlur = 8; g.shadowOffsetY = 2; g.fill(); if (tail !== undefined) { g.beginPath(); g.moveTo(tail - 5, y - 1); g.lineTo(tail + 5, y - 1); g.lineTo(tail, y + 6); g.fill(); } g.shadowColor = "transparent"; g.shadowBlur = g.shadowOffsetY = 0; };
const line = (g, pts, c, w) => { g.strokeStyle = c; g.lineWidth = w; g.lineCap = g.lineJoin = "round"; g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.stroke(); };
const dots = (g, x, y, t) => { const n = (t / 350) % 4; for (let i = 0; i < 3; i++) { const up = Math.max(0, 1 - Math.abs(n - i - .5) * 1.6) * 4; g.fillStyle = INK; g.beginPath(); g.arc(x - 8 + i * 8, y - up, 2.6, 0, 7); g.fill(); } };
const ICON = {
  read(g, a) { g.fillStyle = a; g.beginPath(); g.moveTo(0, -5); g.quadraticCurveTo(-5, -8, -9, -5); g.lineTo(-9, 5); g.quadraticCurveTo(-5, 3, 0, 6); g.quadraticCurveTo(5, 3, 9, 5); g.lineTo(9, -5); g.quadraticCurveTo(5, -8, 0, -5); g.fill(); line(g, [[0, -5], [0, 6]], "#fff", 1.4); },
  write(g, a) { g.save(); g.rotate(.78); g.fillStyle = a; g.fillRect(-2.6, -9, 5.2, 13); g.fillStyle = "#f59ac0"; g.fillRect(-2.6, -10.5, 5.2, 2.5); g.fillStyle = INK; g.beginPath(); g.moveTo(-2.6, 4); g.lineTo(2.6, 4); g.lineTo(0, 9); g.fill(); g.restore(); },
  bash(g, a) { g.fillStyle = INK; g.beginPath(); g.roundRect(-10, -8, 20, 16, 3); g.fill(); line(g, [[-6, -3], [-2.5, 0], [-6, 3]], a, 2); line(g, [[1, 3.5], [5.5, 3.5]], a, 2); },
  search(g, a) { g.strokeStyle = a; g.lineWidth = 3; g.beginPath(); g.arc(-2, -2, 5.6, 0, 7); g.stroke(); line(g, [[2.6, 2.6], [8, 8]], INK, 3); },
  web(g, a) { g.strokeStyle = a; g.lineWidth = 1.8; g.beginPath(); g.arc(0, 0, 8, 0, 7); g.stroke(); g.beginPath(); g.ellipse(0, 0, 3.4, 8, 0, 0, 7); g.stroke(); line(g, [[-8, 0], [8, 0]], a, 1.8); },
  other(g, a) { g.fillStyle = a; g.beginPath(); for (let i = 0; i < 8; i++) { const q = i / 8 * Math.PI * 2, r = i % 2 ? 3.4 : 9; g.lineTo(Math.sin(q) * r, Math.cos(q) * r); } g.fill(); },
};
const at = (g, x, y, fn, a) => { g.save(); g.translate(x, y); fn(g, a); g.restore(); };
const FONT = (px) => `600 ${px}px "IBM Plex Mono", ui-monospace, monospace`;
function balloon(g, x, y, text, W) {
  const L = wrapBalloon(text, 28); if (!L.length) return; g.font = FONT(12.5); const w = Math.max(...L.map((l) => g.measureText(l).width)) + 20, h = 12 + L.length * 16, cx = Math.max(w / 2 + 6, Math.min(W - w / 2 - 6, x)); y = Math.max(h + 6, y);
  box(g, cx, y, w, h, 9, "#fff", Math.max(cx - w / 2 + 12, Math.min(cx + w / 2 - 12, x))); g.fillStyle = INK; g.textAlign = "center"; g.textBaseline = "middle"; L.forEach((l, i) => g.fillText(l, cx, y - h + 14 + i * 16));
}
const zed = (g, x, y, s, a) => { g.save(); g.globalAlpha = a; g.font = `800 ${s}px "IBM Plex Mono", ui-monospace, monospace`; g.textAlign = "center"; g.lineWidth = 3; g.strokeStyle = "rgba(30,30,70,.75)"; g.strokeText("z", x, y); g.fillStyle = "#e8f1ff"; g.fillText("z", x, y); g.restore(); };

/** p = [x, y] of the crown of the head on screen, s = size factor. */
export function overhead(g, o, e, p, s, t, occupied, W, still) {
  const [x, y0] = p, bob = still ? 0 : Math.sin(t / 380 + (e.seed || 0)) * 1.3; let y = y0 / s; const X = x / s, WW = W / s;
  g.save(); g.scale(s, s);
  if (e.unread > 0) { const w = 28, h = 20; box(g, X, y + bob, w, h, 4, "#e06c75"); line(g, [[X - 11, y - h + 4 + bob], [X, y - h + 11 + bob], [X + 11, y - h + 4 + bob]], "#fff", 2); if (e.unread > 1) { g.fillStyle = "#fff"; g.beginPath(); g.arc(X + 14, y - h + bob, 7.5, 0, 7); g.fill(); g.fillStyle = "#c0392b"; g.font = FONT(10); g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(e.unread > 9 ? "9+" : e.unread, X + 14, y - h + .5 + bob); } y -= 27; }
  const yb = y + bob, idle = e.status === "idle"; let used = true; const tool = e.tool && TOOL_ICONS[e.tool.kind];
  if (e.meet && e.hand) { box(g, X, yb, 32, 30, 9, "#fff", X); at(g, X, yb - 13, (g) => { g.fillStyle = "#ffcf5c"; g.beginPath(); g.roundRect(-6, -2, 12, 11, 4); g.fill(); [-5, -1.7, 1.7, 5].forEach((a, i) => line(g, [[a, 0], [a, i === 0 || i === 3 ? -6 : -9]], "#ffcf5c", 3)); line(g, [[6, 5], [9.5, 0]], "#ffcf5c", 3); }); }
  else if (e.meet && e.status === "working" && !e.path.length) { box(g, X, yb, 38, 22, 10, "#fff", X); dots(g, X, yb - 10, t); }
  else if (e.meet) used = false;
  else if (e.status === "working" && (e.anim === "type" || e.anim === "walk")) { if (tool && t - e.tool.t0 < 8000) { box(g, X, yb, 32, 28, 9, "#fff", X); at(g, X, yb - 14, ICON[e.tool.kind], TOOL_ACCENT[e.tool.kind]); } else { box(g, X, yb, 38, 22, 10, "#fff", X); dots(g, X, yb - 10, t); } }
  else if (e.status === "waiting") { const k = still ? 1 : 1 + .06 * Math.sin(t / 200); g.save(); g.translate(X, yb); g.scale(k, k); box(g, 0, 0, 28, 28, 9, "#ffd166", 0); g.fillStyle = "#3a2a00"; g.beginPath(); g.roundRect(-2, -22, 4, 11, 2); g.fill(); g.beginPath(); g.arc(0, -7, 2.4, 0, 7); g.fill(); g.restore(); }
  else if (e.status === "error") { box(g, X, yb, 28, 28, 9, "#f87171", X); line(g, [[X - 5, yb - 19], [X + 5, yb - 9]], "#3a0000", 3.4); line(g, [[X + 5, yb - 19], [X - 5, yb - 9]], "#3a0000", 3.4); }
  else if (e.status === "sick") { box(g, X, yb, 28, 28, 9, "#fff", X); g.fillStyle = "#e11d48"; g.beginPath(); g.roundRect(X - 2.8, yb - 22, 5.6, 16, 1.5); g.roundRect(X - 8, yb - 16.8, 16, 5.6, 1.5); g.fill(); }
  else if (e.bubble?.kind === "party") { box(g, X, yb, 34, 28, 9, "#fff", X); at(g, X, yb - 13, (g) => { g.fillStyle = "#ffb02e"; g.beginPath(); g.moveTo(-10, 8); g.lineTo(-5, -4); g.lineTo(3, 4); g.closePath(); g.fill(); [["#ff3b3b", 2, -8], ["#4ade80", 9, -5], ["#61afef", 6, 1], ["#c678dd", -2, -9], ["#ffd166", 11, 3]].forEach(([c, a, b]) => { g.fillStyle = c; g.beginPath(); g.arc(a, b, 1.9, 0, 7); g.fill(); }); }); }
  else if (e.bubble?.kind === "done") { box(g, X, yb, 28, 26, 9, "#4ade80", X); line(g, [[X - 6, yb - 13], [X - 1.5, yb - 8], [X + 7, yb - 18]], "#0b3a1e", 3.6); }
  else if ((e.anim === "chat" && e.spot && !e.act) || (e.anim === "sitfree" && e.spot && ["meet", "sofa", "stool"].includes(e.spot.group) && e.napSpot !== e.spot)) {
    const gr = e.spot.group || e.spot.key; used = [...occupied].some(([k, q]) => k !== e.spot.key && q === gr) && F(t / 1500 + e.seed) % 3 === 0; if (used) { box(g, X, yb, 32, 18, 9, "#fff", X); dots(g, X, yb - 8, t); }
  } else if (e.anim === "think" && F(t / 900) % 3 === 0) { g.fillStyle = "#fff"; for (const [a, b, r] of [[12, 2, 3], [20, -8, 5.5], [31, -20, 9]]) { g.beginPath(); g.arc(X + a, yb + b, r, 0, 7); g.fill(); } g.font = FONT(12); g.fillStyle = INK; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("?", X + 31, yb - 19.5); }
  else used = false;
  const a = e.act, busy = !idle || e.bubble || e.unread > 0 || e.meet;
  if ((a && t >= a.t0 && a.kind === "doze") || o.isNapping(e)) for (let i = 0; i < 3; i++) { const q = still ? i / 3 : (t / 1700 + i / 3) % 1; zed(g, X + 12 + q * 18 + Math.sin(q * 6 + i) * 3, y + 4 - q * 36, 11 + q * 9, 1 - q * .75); }
  else if (!e.act && !busy && !used && e.spot && !e.path.length) {
    if (e.anim === "brew") { box(g, X, yb, 32, 26, 9, "#fff", X); at(g, X, yb - 11, (g) => { g.fillStyle = "#7b4a2a"; g.beginPath(); g.roundRect(-7, -4, 11, 10, 2); g.fill(); g.strokeStyle = "#7b4a2a"; g.lineWidth = 2; g.beginPath(); g.arc(5, 1, 3, -1.5, 1.5); g.stroke(); for (const d of [-4, 0]) line(g, [[d, -6], [d + 1.5 * Math.sin(t / 300 + d), -9], [d, -11]], "#b9a08a", 1.4); }); used = true; }
    else if (e.anim === "gaze" && F(t / 1200) % 3) { box(g, X, yb, 32, 24, 9, "#cfe8fa", X); g.fillStyle = "#fff"; for (const [q, w, r] of [[-5, -9, 5], [1, -12, 6], [7, -9, 4.5]]) { g.beginPath(); g.arc(X + q, yb + w, r, 0, 7); g.fill(); } used = true; }
  }
  if (e.say && t <= e.say.until) balloon(g, X, y - (used ? 32 : 0), e.say.text, WW); else if (e.say) e.say = null;
  g.restore();
}
