// The face: what the 22 muscles of people.js do while somebody works, listens, talks, laughs or just sits there. A pose (poses.js) says roughly how
// the person feels (lid, mouth, smile, brow); this adds the life: glances, blinks, words on the lips, and small expressions that come and go.
const { sin, abs, max, min, PI, floor } = Math;
const clamp = (v, a, b) => max(a, min(b, v));
/** A number 0..1 that belongs to (seed, i): the same every time, so nothing has to be remembered. */
export const dice = (seed, i, k = 0) => { let h = Math.imul((seed | 0) ^ 0x9e3779b9, 0x85ebca6b) ^ Math.imul(i + 1, 0xc2b2ae35) ^ Math.imul(k + 7, 0x27d4eb2f); h ^= h >>> 15; h = Math.imul(h, 0x2c1b3c6d); h ^= h >>> 12; h = Math.imul(h, 0x297a2d39); return ((h ^ h >>> 15) >>> 0) / 4294967296; };
/** Slots of time, each a little early or late: { i, x (0..1 through the slot), ms (into the slot) }. */
export const slot = (t, len, seed, k = 0) => { const T = t + dice(seed, 0, k) * len * 9, i = floor(T / len); return { i, x: T / len - i, ms: T - i * len }; };
export const rise = (x, a, b, c, d) => { const s = (v) => v * v * (3 - 2 * v); return x <= a || x >= d ? 0 : x < b ? s((x - a) / (b - a)) : x > c ? s((d - x) / (d - c)) : 1; };

/** A slow wandering value -1..1 without a beat to it (a sine would repeat, and the eye sees that at once). */
export const drift = (t, ms, seed, k = 0) => { const g = slot(t, ms, seed, k), a = dice(seed, g.i, k + 1), b = dice(seed, g.i + 1, k + 1); return (a + (b - a) * g.x * g.x * (3 - 2 * g.x)) * 2 - 1; };
/** Where an unoccupied person looks: [to their left, down], in radians. Mostly ahead, now and then further off; the eyes go first, the head (poses.js) does part of the way. */
export function glance(t, seed, len = 2700) { const g = slot(t, len, seed, 110), r = dice(seed, g.i, 111), w = r < .38 ? .10 : r < .82 ? .42 : .85; return [w * (dice(seed, g.i, 112) * 2 - 1), .16 * (dice(seed, g.i, 113) - .35)]; }
/** The stressed words of somebody who talks: { i, on, ms, hit (0..1, the stress itself), arm (-1..1: lifts before the word, falls on it, settles) }. */
export function stress(t, seed) {
  const g = slot(t, 640, seed, 102), r = dice(seed, g.i, 103), on = talking(t, seed) && r > .3 ? .55 + .45 * r : 0, m = g.ms;
  return { i: g.i, on, ms: m, hit: on * rise(m, 270, 340, 380, 600), arm: on * (rise(m, 0, 230, 250, 345) - .8 * rise(m, 250, 350, 370, 640)) };
}
/** Phrases, with a breath in between. */
export const talking = (t, seed) => { const p = slot(t, 2300, seed, 11); return p.x < .80 + .1 * dice(seed, p.i, 12); };

/** Everybody is a little different: how much they move, how they hold themselves, how easily they smile. */
const kinds = new Map();
export function natureOf(seed) {
  seed |= 0; let n = kinds.get(seed); if (n) return n; const d = (k) => dice(seed, 3, k) * 2 - 1;
  n = { energy: 1 + .25 * d(1), upright: d(2), warm: .5 + .5 * d(3), tilt: d(4), swing: 1 + .28 * d(5), bounce: 1 + .3 * d(6), pace: 1 + .12 * d(7), side: d(8) > 0 ? 1 : -1, brow: d(9) }; if (kinds.size > 500) kinds.clear(); kinds.set(seed, n); return n;
}

// what the mouth does for a sound: jaw, pucker, spread, funnel, lips together, lower lip
const SOUNDS = [[.55, 0, .1, .1, 0, .25], [.30, .55, 0, .15, 0, 0], [.22, 0, .55, 0, 0, .35], [.40, .15, 0, .55, 0, .1], [0, .05, .1, 0, .9, 0], [.18, 0, .35, 0, 0, .5], [.12, .25, 0, .3, .1, 0], [.62, 0, .25, 0, 0, .3]];
/** Words on the lips: a sound about every 130 ms, phrases with a breath in between, some syllables louder than others. */
export function speak(f, t, seed, loud = 1) {
  const on = talking(t, seed) ? 1 : 0, s = slot(t, 128 + 24 * dice(seed, 5), seed, 13), a = SOUNDS[floor(dice(seed, s.i, 14) * 8)], b = SOUNDS[floor(dice(seed, s.i + 1, 14) * 8)], k = s.x * s.x * (3 - 2 * s.x), v = (.5 + .3 * dice(seed, floor(s.i / 2), 15) + .45 * stress(t, seed).hit) * loud * on;
  const m = (i) => (a[i] + (b[i] - a[i]) * k) * v; f.jaw += m(0) * .62; f.oo += m(1) * .8; f.ee += m(2) * .6; f.fun += m(3) * .7; f.press += m(4) * .7; f.low += m(5) * .5; return on;
}
const ZERO = { blink: 0, jaw: 0, smile: 0, sad: 0, up: 0, down: 0, squint: 0, oo: 0, wide: 0, press: 0, ee: 0, fun: 0, smirk: 0, inner: 0, browL: 0, browR: 0, lidd: 0, sneer: 0, puff: 0, low: 0, gx: 0, gy: 0 };

/** The small expressions of an unwatched face; `ease` 0..1 = how relaxed the person is. */
const FLICKERS = [
  (f, k) => { f.smile += .42 * k; f.squint += .15 * k; }, (f, k) => { f.up += .55 * k; f.wide += .2 * k; }, (f, k) => { f.press += .6 * k; f.sad += .08 * k; }, (f, k) => { f.smirk += .6 * k; f.browL += .3 * k; },
  (f, k) => { f.puff += .35 * k; f.oo += .3 * k; f.up += .15 * k; }, (f, k) => { f.browR += .6 * k; f.squint += .2 * k; }, (f, k) => { f.squint += .45 * k; f.down += .2 * k; }, (f, k) => { f.inner += .4 * k; f.smile += .25 * k; },
];

/**
 * o: as for pose(); P: the pose, with the rough mood. Fills P.face (0..1 for each muscle; gx, gy = where the eyes look, radians, + = to their left, down).
 */
export function express(P, o) {
  const f = P.face = { ...ZERO }, a = o.anim, seed = o.seed | 0, N = natureOf(seed), t = o.t, still = !!o.still, L = o.laugh || 0;
  const sad = max(0, -P.brow), glad = P.smile, shut = P.lid;
  f.smile = glad * .75 + (.22 + .20 * N.warm) * (1 - sad); f.sad = sad * .55; f.inner = sad * .75; f.down = sad * .18; f.up = max(0, P.brow) * .6; f.squint = glad * .5; f.blink = shut; f.jaw = P.mouth * .8; f.smirk = .06 * max(0, N.tilt);
  if (N.brow > 0) f.browL += .1 * N.brow; else f.browR -= .1 * N.brow;
  if (still) { if (!sad && !P.mouth) { f.smile += .12; f.squint += .05; } return; }

  // blinks: every few seconds, now and then two at once; fewer while staring at a screen
  const every = o.deep ? 6200 : a === "type" ? 4600 : o.talk ? 2600 : 3500, b = slot(t, every, seed, 1), at = 100 + dice(seed, b.i, 2) * (every - 700), full = dice(seed, b.i, 4) < .22 ? .62 : 1, bl = (ms) => { const x = b.ms - at - ms; return x < 0 || x > 270 ? 0 : (x < 60 ? x / 60 : x < 90 ? 1 : (1 - (x - 90) / 180) ** 1.4) * full; }; // shut in a moment, open again more slowly; some only half
  f.blink = max(f.blink, bl(0), dice(seed, b.i, 3) > .8 ? bl(300) : 0);

  // the eyes jump from one thing to the next and rest there
  const asleep = a === "doze" || a === "dozefree", busy = a === "type" && o.tool !== "read" && o.tool !== "web";
  if (!asleep) {
    const hop = (len, k) => { const g = slot(t, len, seed, k), r = dice(seed, g.i, k + 1); return [dice(seed, g.i, k + 2) * 2 - 1, dice(seed, g.i, k + 3) * 2 - 1, r]; };
    if (a === "type" || a === "read" || a === "paper" || (a === "sit" && (o.micro === "phone" || o.micro === "giggle"))) { // reading: along the line, then back
      const line = slot(t, a === "type" ? 1500 : 2100, seed, 21), w = a === "type" ? .17 : .12, st = floor(line.x * 6) / 5; f.gx = w * (1 - 2 * min(1, st)); f.gy = (a === "type" ? .05 : .30) + .02 * (line.i % 5);
      if (busy) { const [, , r] = hop(2400, 24); if (P.keys || r > .86) { f.gy = .34; f.gx *= .4; } } // a glance at the keyboard
    } else if (a === "think") { const [x, , r] = hop(1900, 27); f.gx = (r > .3 ? .24 : -.2) * N.side + .06 * x; f.gy = r > .8 ? .05 : -.2; }
    else { const [x, y, r] = hop(a === "sit" || a === "stand" ? 1350 : 1000, 30), G = P.glance, w = G ? .35 : 1; f.gx = (r > .45 ? .2 * x : .05 * x) * w; f.gy = (r > .45 ? .1 * y : .02) * w; if (G) { f.gx += G[0] * .45; f.gy += G[1] * .5; } }
    const j = slot(t, 340, seed, 34); f.gx += .016 * (dice(seed, j.i, 35) - .5); f.gy += .012 * (dice(seed, j.i, 36) - .5); // tiny jumps: eyes are never quite at rest
  }

  // the mood of the moment
  if (a === "type") {
    f.down += o.deep ? .32 : .2; f.squint += .16; f.smile *= .5; if (o.tool === "search") { f.squint += .2; f.inner += .1; } if (o.tool === "bash") f.press += .25;
    const m = slot(t, 7300, seed, 40), k = rise(m.ms, 0, 350, 1500, 2100), r = dice(seed, m.i, 41); if (r < .22) f.press += .6 * k; else if (r < .38) { f.up += .45 * k; f.down *= 1 - k; } else if (r < .5) { f.smile += .4 * k; f.squint += .1 * k; } else if (r < .62) { f.oo += .5 * k; f.puff += .15 * k; } else if (r < .7) { f.low += .3 * k; f.press += .2 * k; f.sneer += .15 * k; }
  } else if (a === "think") { const m = slot(t, 3900, seed, 43), k = rise(m.x, .1, .3, .6, .85); f.oo += .28 * k; f.smirk += .3 * (1 - k); f.browL += .4; f.down += .15; f.squint += .12; }
  else if (a === "wave") { f.up += .2; f.wide += .15; f.smile += .1; }
  else if (a === "slump") { f.press += .25 * (.5 + .5 * sin(t / 1900 + seed)); f.gy += .15; f.lidd += .3; const m = slot(t, 5200, seed, 45), k = rise(m.ms, 0, 500, 900, 1900); f.puff += .5 * k; f.oo += .35 * k; } // a long sigh
  else if (a === "stretch" || o.micro === "stretch") { f.sneer += .25; f.ee += .2; f.squint += .3; }
  else if (a === "yawn") { f.sneer += .2 * P.mouth; f.inner += .5 * P.mouth; f.fun += .25 * P.mouth; }
  else if (a === "gaze") { f.smile += .12; f.inner += .1; }
  else if (a === "cheer" || a === "clap" || a === "clapsit" || a === "hop") { f.wide += .25; f.up += .15; f.low += .2; }
  else if (a === "pat") { f.inner += .5; f.smile += .1; }
  else if (a === "sip" || a === "drink") f.oo += .4 * clamp((P.lid || 0) * 2.5, 0, 1);
  if (o.micro === "giggle") { f.press += .3; f.sneer += .15; }
  if (o.sick) { f.inner += .35; f.sad += .25; f.puff += .08; f.smile *= .3; }

  if ((o.talk || o.speaks) && !L) { const on = speak(f, t, seed), z = stress(t, seed).hit, m = slot(t, 1400, seed, 50), r = dice(seed, m.i, 51), k = rise(m.x, 0, .2, .6, 1); f.jaw = min(f.jaw, .7); f.up += .28 * z; f.wide += .12 * z; if (r < .3) f.up += .5 * k; else if (r < .45) { f.down += .3 * k; f.squint += .15 * k; } else if (r < .6) f.browL += .5 * k; else if (r < .8) f.smile += .3 * k; if (!on) f.smile += .12; }
  else if (a === "chat" || (a === "sitfree" && o.near)) { const m = slot(t, 2600, seed, 53), r = dice(seed, m.i, 54), k = rise(m.x, .1, .25, .6, .85); f.smile += .12; if (r < .35) f.smile += .35 * k; else if (r < .55) { f.up += .55 * k; f.wide += .15 * k; } else if (r < .7) { f.down += .25 * k; f.squint += .2 * k; } else if (r < .8) { f.jaw += .12 * k; f.oo += .25 * k; f.up += .3 * k; } } // the listener: amused, surprised, following
  else if (!L && !asleep && ["sit", "stand", "sitfree", "gaze", "water", "brew"].includes(a) && !o.micro) { const m = slot(t, 5200, seed, 56), r = dice(seed, m.i, 57); if (r < .72) FLICKERS[floor(dice(seed, m.i, 58) * FLICKERS.length)](f, rise(m.ms, 300, 750, 1500 + 900 * r, 2400 + 900 * r) * (.7 + .3 * N.energy)); }

  if (L > 0) { const s = abs(sin((o.lt || 0) / 170 * PI)); f.smile = max(f.smile, 1 * L); f.squint = max(f.squint, .75 * L); f.jaw = min(.8, (P.mouth || 0) * (.55 + .3 * s)); f.low += .3 * L; f.ee += .15 * L; f.sneer += .2 * L; f.up *= .6; f.inner += .25 * L; f.sad = 0; f.blink = max(f.blink, .72 * L); f.press = 0; }
}
