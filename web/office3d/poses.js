// What a body does for every state of the simulation (web/office.js): the same poses as the pixel people (typing, sipping, stretching, laughing ...),
// written as targets for hands, feet, spine and face. people.js glides the body towards them.
// Space: the person's own, in tiles. x = their left, y = up from the floor, z = forward. Angles in radians: + pitch looks down, + lean bends forward.
import { express, dice, slot, rise, natureOf, drift, glance, stress, talking } from "./face.js";
const { sin, cos, abs, max, min, PI, floor, sqrt } = Math;
const wave = (t, ms, ph = 0) => sin((t / ms + ph) * 2 * PI);
const pulse = (x, a, b, c, d) => (x < a || x > d ? 0 : x < b ? (x - a) / (b - a) : x > c ? (d - x) / (d - c) : 1);
export const SEAT = { desk: 0.52, stool: 0.6, sofa: 0.45, meet: 0.52 };
/** Is this something one does sitting down? */
export const isSeated = (a) => SEATED.has(a) || a === "sitfree" || a === "dozefree";
const SEATED = new Set(["sit", "type", "wave", "slump", "sip", "stretch", "yawn", "doze", "clapsit"]);

/** Sizes of a body: hip and shoulder height, shoulder half width, arm length, height of the head. */
/** A long skirt only lets one take short steps. */
export const stepOf = (p) => { const l = p.look?.look; return l && l.bottomStyle === "longskirt" && l.topStyle !== "dress" && p.sex === "f" ? .56 : 1; };
export function bodyOf(p) {
  const J = p.N, s = p.sc, d = (a, b) => J[a].distanceTo(J[b]) * s;
  return { step: stepOf(p), hip: J.hips.y * s, thigh: (J.hips.y - J.thighL.y) * s, shY: J.armL.y * s, shX: J.armL.x * s, cl: (J.armL.x - J.clavL.x) * s, arm: d("armL", "foreL") + d("foreL", "handL"), mouth: J.mouth.y * s, mz: J.mouth.z * s, eye: J.lidL.y * s, fem: p.sex === "f", wide: p.sex === "f" && p.look?.look?.body === "heavy" ? .058 : 0, coat: { suit: .024, blazer: .024, hoodie: .020, sweater: .010 }[p.look?.look?.topStyle] || 0, kf: p.hands.L.kn.dot(p.hands.L.fwd) * s, ks: p.hands.L.kn.dot(p.hands.L.side) * s };
}

// ---------- hands ----------
// bends for people.js: knuckle and middle joint of the index, middle, ring and little finger, the spread, the thumb (-1 out .. 1 opposite) and its bend
const MUG = [.62, .86, .66, .92, .70, .96, .74, .98, 0, 1, .55], FIST = [1.1, 1.3, 1.12, 1.35, 1.14, 1.35, 1.16, 1.35, 0, 1, .7], PEN = [.74, .46, .92, .72, 1.08, 1.0, 1.14, 1.1, 0, .80, .42], FLAT = [.10, .22, .12, .24, .16, .28, .20, .32, .03, -.15, .12],
  ONARM = [.16, .30, .30, .46, .44, .62, .54, .74, .05, .10, .28], REST = [.24, .42, .26, .48, .32, .54, .38, .58, .02, .05, .25], KEYS = [.22, .62, .18, .68, .20, .66, .26, .56, .045, .12, .20], MOUSE = [.12, .34, .12, .36, .30, .50, .40, .56, .05, -.25, .22], SPREAD = [.02, .06, .03, .07, .05, .09, .08, .12, .06, .62, .10], SHEET = [.10, .16, .12, .18, .16, .22, .20, .26, .05, .62, .10],
  PHONE = [.42, .50, .46, .55, .50, .58, .62, .66, .03, .62, .15], POINT = [.04, .08, .95, 1.15, 1.02, 1.2, 1.05, 1.2, 0, .85, .55], PINCH = [.62, .72, .52, .66, .46, .62, .42, .60, .05, .92, .25], OPEN = [.06, .20, .10, .24, .16, .30, .20, .34, .09, -.55, .10], CLASP = [.34, .50, .38, .56, .42, .60, .46, .62, .01, .15, .30];
/** Puts a hand somewhere: the wrist, the hand's own direction [fingers, palm] (as for a left hand; mirrored for the right one) and the bends of its fingers. */
const lay = (P, h, w, a, d) => { const q = h === "L" ? 1 : -1; P["hand" + h] = P["laid" + h] = w; P["aim" + h] = [q * a[0], a[1], a[2], q * a[3], a[4], a[5]]; P["digits" + h] = d; };
/** The right hand round an upright thing with its middle at c: yaw = where the hand comes from, tilt = its top towards the face; r = its radius. */
const grasp = (P, M, c, yaw, tilt, r, d) => { const s = sin(tilt), k = cos(tilt), sy = sin(yaw), cy = cos(yaw), F = [sy, cy * s, cy * k], N = [cy, -sy * s, -sy * k], U = [0, k, -s], out = r + .018, on = .012; lay(P, "R", c.map((v, i) => v - F[i] * (M.kf + on) - N[i] * out - U[i] * M.ks), [-F[0], F[1], F[2], -N[0], N[1], N[2]], d); P.holdBy = "R"; P.holdIn = [on, 0, out]; P.holdUp = false; P.holdAt = [0, 0, 0, 0, 0, 0]; };
const clasp = (P, y, z, x = 0) => { lay(P, "L", [x + .098, y, z], [-.93, -.32, .12, -.10, 0, -1], CLASP); lay(P, "R", [x - .092, y + .012, z + .040], [-.93, -.34, .06, -.10, 0, -1], CLASP); P.poleL = [1, -.4, -.3]; P.poleR = [-1, -.4, -.3]; };

// ---------- walking ----------
export const PACE = 2.75; // tiles per second of somebody who walks through the office (web/office.js)
/** How far one goes with two steps, at a speed (tiles/s): slow walkers take shorter steps as well as fewer. */
export const strideOf = (hip, v, id = 0) => hip * 1.18 * (max(.10, v) / .93) ** .34 * (.5 + .5 * natureOf(id).pace);
const standOf = (v) => .625 - .034 * v; // the part of a stride a foot spends on the floor: less when in a hurry
const curve = (keys) => { const n = 48, out = new Float32Array(n + 2); for (let i = 0; i <= n + 1; i++) { const x = min(1, i / n); let k = 0; while (k < keys.length - 2 && keys[k + 1][0] < x) k++; const [a, p] = keys[k], [b, q] = keys[k + 1], [, o] = keys[max(0, k - 1)], [, r] = keys[min(keys.length - 1, k + 2)], A = keys[max(0, k - 1)][0], B = keys[min(keys.length - 1, k + 2)][0], h = b - a, u = (x - a) / h, m0 = (q - o) * (p - o) * (q - p) <= 0 ? 0 : (q - o) / (b - A) * h, m1 = (r - p) * (q - p) * (r - q) <= 0 ? 0 : (r - p) / (B - a) * h, u2 = u * u, u3 = u2 * u; out[i] = (2 * u3 - 3 * u2 + 1) * p + (u3 - 2 * u2 + u) * m0 + (3 * u2 - 2 * u3) * q + (u3 - u2) * m1; } return (x) => { const y = max(0, min(1, x)) * n, i = floor(y); return out[i] + (out[i + 1] - out[i]) * (y - i); }; };
// the angle of the foot (+ = heel up): on the floor from heel strike over the flat foot to the push off the ball; in the air the toes come up again
const ROLL = curve([[0, -.36], [.17, 0], [.5, .02], [.76, .38], [1, 1.08]]), FLIGHT = curve([[0, 1.08], [.22, .86], [.55, .08], [.8, -.24], [1, -.36]]);
// A real person's walk: the mean of 25 strides of "Neutral" from the 100STYLE recordings (Ian Mason et al., CC BY 4.0, https://ianxmason.github.io/100style/), as waves over one stride
// (u = 0: the left heel strikes). Lengths in metres of a person with a hip height of .955, angles in radians, hands as parts of the arm, seen from the shoulder.
const GAIT = { hx: [.0014, -.0134, .013, -.0001, 0], hy: [.0066, 0, .0006, -.0052, -.0101, 0, .0001, -.0001, -.0003], hz: [.0002, -.0002, -.0018, -.0197, .0108, 0, -.0008],
  yaw: [-.0035, -.0592, -.1008, -.0012, .0013, .001, -.0021], pitch: [0, .0012, .0071, .0253, -.0054, 0, .0025, .0018, .0001], roll: [0, .0083, .0007, .0004, .0021, -.0075, -.0051, .0005, .0011],
  tyaw: [-.0119, -.0001, -.0792, -.0033, -.0001, -.0054, .0018], tpitch: [0, .0007, .0067, .0283, -.0148, .0006, .0021, .0077, .0059], troll: [0, -.0104, -.0233, .001, .0023, .0029, -.0014],
  ax: [.1041, -.0436, -.0114, .0048, .0011, .0038, -.0007], ay: [-.9821, -.0181, .0017, .0089, -.0031, -.0017, .0016], az: [.0645, -.1325, .0246, .0239, -.0219, -.0004, -.0021] };
const gait = (n, u) => { const c = GAIT[n]; let y = c[0]; for (let i = 1; i * 2 < c.length; i++) y += c[2 * i - 1] * cos(2 * PI * i * u) + c[2 * i] * sin(2 * PI * i * u); return y; };
const STEP = curve([[0, -.42], [.05, -.34], [.10, -.22], [.15, -.12], [.20, -.07], [.30, -.03], [.50, 0], [.70, .04], [.80, .12], [.90, .33], [.95, .52], [1, .74]]), // the foot on the floor, in the air (+ = heel up), its way forward and its height
  SWING = curve([[0, .74], [.083, .85], [.167, .87], [.25, .90], [.333, .89], [.417, .79], [.5, .61], [.583, .39], [.667, .15], [.75, -.08], [.833, -.28], [.917, -.40], [1, -.42]]),
  AHEAD = curve([[0, 0], [.083, -.013], [.167, .005], [.25, .047], [.333, .105], [.417, .20], [.5, .328], [.583, .473], [.667, .622], [.75, .759], [.833, .872], [.917, .955], [1, 1]]),
  CLEAR = curve([[0, 0], [.083, .030], [.167, .057], [.25, .072], [.333, .074], [.417, .061], [.5, .043], [.583, .030], [.667, .026], [.75, .027], [.833, .021], [.917, .012], [1, 0]]);
const ease = (x) => { x = max(0, min(1, x)); return x * x * (3 - 2 * x); };
const KNEE = curve([[0, .06], [.08, .19], [.16, .26], [.24, .26], [.32, .21], [.48, .14], [.64, .12], [.80, .17], [1, .30]]); // of the leg that carries
function stepAt(u, S, s, g) {
  u -= floor(u); const front = S * .292; if (u < s) return { z: front - S * u, y: 0, roll: STEP(u / s) * g, on: true, b: 0 };
  const b = (u - s) / (1 - s); return { z: front - S * s + AHEAD(b) * S * s, y: CLEAR(b) * (.35 + .65 * g), roll: SWING(b) * g, on: false, b };
}
/** One foot at phase u (0 = its heel strikes) of a stride S: { z, y, roll, on (on the floor), b (0..1 through the air) }. */
function footAt(u, S, s, g) {
  u -= floor(u); const front = S * s * .40; if (u < s) return { z: front - S * u, y: 0, roll: ROLL(u / s) * g, on: true, b: 0 };
  const w = 1 - s, b = (u - s) / w, b2 = b * b, b3 = b2 * b, m = -S * w; // leaves and meets the floor at the speed of the floor
  return { z: front - S * s + (3 * b2 - 2 * b3) * S * s + (b3 - 2 * b2 + b) * m + (b3 - b2) * m * .45, y: (.012 + .05 * g) * sin(PI * b) ** 2 * (1.25 - .5 * b), roll: FLIGHT(b) * g, on: false, b };
}

/**
 * o: { anim, t (ms), seed, walk (tiles walked), seat (chair height), seatKind, tool, deep, micro, microT, sipT, talk, laugh, lk, lt, col (mug), still, at (life act start); from Person.move(): ph (strides walked), v (tiles/s), turn (radians/s), acc }
 */
export function pose(M, o) { const P = body(M, o); express(P, o); return P; }
/** Ducking (k 0..1): knees and hips bend, the back comes forward, the eyes stay ahead. */
function duck(P, M, k, going) { const d = .36 * k, z = .34 * k * (M.shY - M.hip); P.hipY -= d; P.hz -= .10 * k; P.lean += .52 * k; P.headPitch -= .40 * k; for (const h of ["L", "R"]) { P["knee" + h] += .04 * k; if (going) { P["hand" + h][1] -= d * .92 - .10 * k; P["hand" + h][2] += z + .06 * k; } else P["foot" + h][2] += (h === "L" ? .10 : -.14) * k; } P.brisk = 14; }
/** In the air: a.k = 1 on the way up .. -1 on the way down. The feet belong to the body now, not to the floor. */
function leap(P, a) {
  const up = max(0, a.k), dn = max(0, -a.k), go = a.go || 0, foot = (x, y, z, r) => ({ x, y, z, roll: r, on: false, b: .5 }), L = foot(.085, .05 + .13 * up, .07 + .20 * go * (.4 + up), .55 * up - .1 * dn), R = foot(-.085, .03 + .06 * up, -.05 - .24 * go * (.4 + up), .75 * up + .1);
  P.gait = { L, R, live: false }; for (const [h, f] of [["L", L], ["R", R]]) { P["foot" + h] = [f.x, f.y, f.z]; P["toe" + h] = f.roll; P["knee" + h] = .1; } P.hipY -= .03; P.lean += .10 + .06 * go; P.fast = 16;
  for (const h of ["L", "R"]) { const q = h === "L" ? 1 : -1, o = P["hand" + h]; P["hand" + h] = [o[0] + q * .08, o[1] + .20 + .10 * up, o[2] + .12]; P["pole" + h] = [q * .6, -.1, -1]; }
}
function body(M, o) {
  const id = o.seed | 0, K = natureOf(id), t = o.still ? 0 : o.t, seed = (o.seed || 0) % 1000 / 137, a = o.anim, seated = SEATED.has(a), free = a === "sitfree" || a === "dozefree", sitting = seated || free;
  const seat = o.seat ?? SEAT.desk, hip = sitting ? seat + .10 + M.thigh : M.hip, dy = hip - M.hip, sh = M.shY + dy;
  const br = o.still ? 0 : breathe(t, id), P = {
    sit: sitting ? (free ? o.seatKind || "sofa" : "desk") : null, still: !!o.still, eyeY: M.eye + dy, mid: hip,
    hx: 0, hipY: hip, hz: 0, hipPitch: 0, hipYaw: 0, hipRoll: 0, lean: .02 - .03 * K.upright, twist: 0, side: 0, breath: o.still ? 0 : .006 - .026 * br, headPitch: .03, headYaw: 0, headRoll: .035 * K.tilt,
    shrugL: .022 * br - (M.fem ? .07 : .09), shrugR: .022 * br - (M.fem ? .07 : .09), lid: 0, mouth: 0, smile: 0, brow: 0,
    footL: [M.fem ? .070 : .122, 0, 0], footR: [M.fem ? -.070 : -.122, 0, 0], toeL: 0, toeR: 0, kneeL: .12, kneeR: .12, outL: .16, outR: .16,
    handL: [M.shX + .040, sh - M.arm * .988, .025], handR: [-M.shX - .040, sh - M.arm * .988, .025], poleL: [.3, -.1, -1], poleR: [-.3, -.1, -1], wristL: [0, 0, 0], wristR: [0, 0, 0], curlL: .62 + .14 * K.tilt, curlR: .62 - .14 * K.tilt,
    hold: null, holdAt: [0, 0, 0, 0, 0, 0], holdBy: null, fast: 14, legRate: 14,
  };
  const both = (l) => { P.handL = [l[0], l[1], l[2]]; P.handR = [-l[0], l[1], l[2]]; };
  const mouthY = M.mouth + dy, eyeY = M.eye + dy, face = M.mz + .04;
  const loose = [P.handL, P.handR]; // arms that just hang follow the shoulders (at the end)
  if (!o.still) { // the head goes most of the way to what the eyes look at, and is never quite still
    const G = P.glance = glance(t, id, sitting ? 3100 : 2700), near = a === "stand" || a === "sit" || a === "gaze" ? .62 : a === "sitfree" || a === "chat" ? .3 : 0; P.headYaw = G[0] * near + .03 * drift(t, 1500, id, 120); P.headPitch += G[1] * near + .018 * drift(t, 1900, id, 122) + .35 * .026 * br; P.headRoll += .05 * drift(t, 3700, id, 124); if (!near) P.glance = null;
  }
  // hands that belong to several poses
  const chin = (h, z = 0) => { const q = h === "L" ? 1 : -1; P["at" + h] = 1; P["hand" + h] = [q * .05, mouthY - .17, P.hz + face + .035 + z]; P["pole" + h] = [q * .35, -1, .25]; P["curl" + h] = 1.05; P["thumb" + h] = [q * .9, .4, -.2]; };
  const headTop = (h, w) => { const q = h === "L" ? 1 : -1; P["at" + h] = 1; P["hand" + h] = [q * (.10 + .014 * w), eyeY + .055 + .012 * w, P.hz + .03]; P["pole" + h] = [q, -.35, .35]; P["curl" + h] = .7 + .25 * w; P["thumb" + h] = [0, -.3, 1]; };
  const nape = (h, w) => { const q = h === "L" ? 1 : -1; P["at" + h] = 1; P["hand" + h] = [q * .055, mouthY - .045 + .015 * w, P.hz - .085]; P["pole" + h] = [q, .15, .55]; P["curl" + h] = .8; P["thumb" + h] = [0, -1, 0]; };
  const crossed = (y, z) => { P.handL = [-.10, y, z]; P.handR = [.10, y - .045, z - .045]; P.poleL = [1, -.55, .15]; P.poleR = [-1, -.55, .15]; P.thumbL = P.thumbR = [0, 1, .2]; lay(P, "L", P.handL, [-.93, .16, -.30, -.30, 0, -.95], REST); P.handR[0] -= .035; lay(P, "R", P.handR, [-.80, .30, -.50, -.50, 0, -.80], REST); };
  // standing: the weight rests on one leg and changes over now and then
  if (!sitting && a !== "walk") {
    // (the hip of that leg is high, the shoulder above it low; the hips lead, the chest and the head answer)
    const w = slot(t, 8600, id, 60), leg = o.still ? .6 * K.side : dice(id, w.i, 61) > .5 ? 1 : -1, k = leg * (o.still ? 1 : .75 + .35 * dice(id, w.i, 62)), D = (ms, n) => (o.still ? 0 : drift(t, ms, id, n));
    P.hx = .031 * k + .010 * D(2300, 126); P.hz = (M.fem ? .022 : .042) + .012 * D(2900, 128); P.hipRoll = .052 * k; P.side = -.078 * k + .012 * D(3300, 130); P.hipYaw = .06 * k; P.twist = -.075 * k + .035 * D(4100, 132); P.lean += .014 * D(2600, 134); P.headRoll += .035 * k; P.hipY += .032; P.lean -= .022; // (the leg that carries is straight)
    const f = k > 0 ? "R" : "L", q = k > 0 ? -1 : 1, z = o.still ? .5 : dice(id, w.i, 63); P["foot" + f] = [q * ((M.fem ? .076 : .126) + .020 * z), 0, .035 + .05 * z]; P["knee" + f] = .3; { const h = P["hand" + f]; h[1] += .016; h[2] += .022; } // the arm on that side hangs loosely
    P["out" + f] = (M.fem ? .16 : .22) + .18 * z;
  }

  if (sitting) {
    const fz = free && o.seatKind === "stool" ? .3 : .37;
    const fx = M.fem ? .072 : .12; P.footL = [fx, 0, fz]; P.footR = [-fx, 0, fz - .03]; P.kneeL = P.kneeR = M.fem ? .02 : .16; if (M.fem) P.outL = P.outR = .06; P.hipPitch = -.04; P.hz = seated ? .16 : free && o.seatKind === "sofa" ? -.005 : 0;
    P.footL[2] += P.hz; P.footR[2] += P.hz;
    if (!o.still) { // nobody sits like a statue: the weight wanders, a foot is drawn in, the other put forward
      const g = slot(t, 15000, id, 140), q = dice(id, g.i, 141), h = dice(id, g.i, 142) > .5 ? "L" : "R", k = h === "L" ? 1 : -1; if (q < .62) { P["foot" + h][2] -= .11 + .06 * q; P["toe" + h] = .42; P["foot" + (h === "L" ? "R" : "L")][2] += .035; } P["knee" + h] += .10 * dice(id, g.i, 143);
      P.hx = .012 * drift(t, 5200, id, 144) + .008 * k; P.side = .035 * drift(t, 6100, id, 146) - .012 * k; P.twist = .045 * drift(t, 5700, id, 148); P.lean += .03 * drift(t, 7300, id, 150); P.hipPitch += .015 * drift(t, 7300, id, 150);
    }
    both([.15, hip + .085, P.hz + .25]); P.poleL = [.8, -.1, -.8]; P.poleR = [-.8, -.1, -.8]; P.thumbL = [-1, .15, .15]; P.thumbR = [1, .15, .15]; for (const h of ["L", "R"]) lay(P, h, P["hand" + h], [-.22, -.16, .96, -.12, -1, -.18], REST); // palms on the thighs
  }
  const deskY = .888, deskZ = P.hz + M.arm * .8;

  // both hands at the lower corners of a sheet that leans back: fingers behind it, thumbs in front
  const sheet = (y, z, book) => { const e = book ? .66 : .35, c = cos(e), n = sin(e), x = book ? .165 : .118, w = M.kf * .84; for (const h of ["L", "R"]) { const q = h === "L" ? 1 : -1; lay(P, h, [q * (x + .055), y - w * c - .02 * n, z - w * n + .02 * c], [-.48, .87 * c, .87 * n, 0, n, -c], book ? SPREAD : SHEET); } P.hold = book ? "book" : "paper"; P.holdIn = null; P.holdBy = null; P.holdAt = book ? [0, .098, -.051, -e, PI, 0] : [0, .094, -.012, -e, PI, 0]; P.poleL = [.8, -1, -.2]; P.poleR = [-.8, -1, -.2]; };
  const phone = (y) => { const d = PHONE.slice(); d[9] += .12 * drift(t, 420, id, 201); d[10] += .15 * drift(t, 300, id, 203); lay(P, "R", [-.105, y - .02, P.hz + .285], [-.66, .66, .32, 0, .44, -.90], d); P.poleR = [-1, -.9, 0]; P.hold = "phone"; P.holdBy = "R"; P.holdIn = [.030, 0, .028]; P.holdUp = true; P.holdAt = [0, .030, .014, .44, 0, 0]; };
  const L0 = o.laugh || 0;
  switch (a) {
    case "walk": {
      const v = o.v ?? 1.56, h = min(1.15, v / PACE), rn = o.run || 0, g = min(1, v / 1.25), S = strideOf(M.hip, v, id) * M.step, s = .625 + (standOf(v) - .625) * rn, u = o.ph ?? (o.still ? .12 : 0) + o.walk / S, ph = u * 2 * PI, w = M.fem ? 1 : 0;
      const k = M.hip / .955, far = S / (M.hip * 1.18), a1 = g * far ** .7, G = (n, d = 0) => gait(n, u + d), foot = (d) => { const f = stepAt(u + d, S, s, g); if (!rn) return f; const q = footAt(u + d, S, s, g); if (!q.on) q.y += .20 * rn * sin(PI * q.b) * (1.3 - .7 * q.b); q.z += (f.z - q.z) * (1 - rn); q.y += (f.y - q.y) * (1 - rn); q.roll += (f.roll - q.roll) * (1 - rn); return q; }; // running: the heel comes up behind
      const L = foot(0), R = foot(.5), x = .072 - .016 * w + .02 * (1 - g); P.gait = { L, R, live: o.ph != null, knee: rn < .05 }; for (const [f, d] of [[L, 0], [R, .5]]) { const q = u + d - floor(u + d); f.load = q < .125 ? ease(q / .125) : q < .5 ? 1 : q < .625 ? 1 - ease((q - .5) / .125) : 0; f.bend = KNEE(min(1, q / .625)) * (.6 + .4 * a1) + .02; } P.torso = 30; P.fast = 34; P.brisk = 18;
      P.footL = [x, L.y, L.z]; P.footR = [-x, R.y, R.z]; P.toeL = L.roll; P.toeR = R.roll; P.kneeL = P.kneeR = .05; P.outL = P.outR = .10 - .04 * w;
      const c = cos(ph), loose = (1 + .35 * w + .15 * K.tilt) * a1; // women's hips move more
      P.hipY = hip + k * ((G("hy") - .0066) * far * far * K.bounce - .012) - .020 * (far - 1) - rn * (.050 + .028 * cos(2 * ph - .9)); P.hx = k * G("hx") * loose; P.hz = k * G("hz") * a1; P.hipYaw = G("yaw") * loose; P.hipPitch = G("pitch") * a1; P.hipRoll = G("roll") * a1 + .030 * w * a1 * sin(ph - .15);
      P.twist = G("tyaw") * a1 * K.swing - P.hipYaw + .10 * h * K.swing * cos(ph - .35); P.side = G("troll") * a1 - P.hipRoll;
      const turn = max(-1, min(1, (o.turn || 0) * v * .06)), acc = max(-1, min(1, (o.acc || 0) * .1)); P.side -= .16 * turn; P.hx += .05 * turn; // into the bend
      P.lean = .030 + .030 * h - .025 * K.upright + .10 * acc + (G("tpitch") - G("pitch")) * a1 * .7 + .13 * rn; P.breath *= .7;
      P.headYaw = -(P.hipYaw + P.twist) * .9 + .30 * max(-1, min(1, (o.turn || 0) * .35)) + (o.still ? 0 : .28 * glance(t, id, 3400)[0]); P.headRoll = -(P.hipRoll + P.side) * .7 + .03 * K.tilt; P.headPitch = .035 - .8 * (P.lean - .04) - .5 * P.hipPitch; P.glance = null; // the head stays where it looks
      const psi = P.hipYaw + P.twist, sy = sh + (P.hipY - hip) + M.cl * P.shrugL, sz = P.hz + P.lean * (sh - hip);
      const arm = (q, d) => { const am = far * 1.4 * K.swing * (1 - .12 * w), z = G("az", d), y = G("ay", d), X = G("ax", d), side = q * (M.shX + M.wide + .052 + M.arm * (X - .104) * .55) + P.hx, A = [side, sy + M.arm * (y * .992 + .012 * (am - 1)), sz - q * M.shX * sin(psi) + M.arm * (.045 + (z - .0645) * am * (z < .0645 ? 1.55 : 1)) + .01]; if (!rn) return A;
        const p1 = ph + d * 2 * PI, f = -cos(p1 - .22), e = .24 + 1.15 * rn + .20 * h + .30 * h * max(0, -cos(p1 - .55)), r = M.arm * .985 * cos(e / 2), an = (.10 + .37 * h) * K.swing * (f > 0 ? f : .8 * f) + e / 2, l = q > 0 ? 1 : .88, B = [q * (M.shX + M.wide + .050 - .055 * max(0, f) * h) + P.hx, sy - r * cos(an * l), sz - q * M.shX * sin(psi) + r * sin(an * l)]; return A.map((n, i) => n + (B[i] - n) * rn); };
      P.handL = arm(1, 0); P.handR = arm(-1, .5); P.poleL = [.16, -.1, -1]; P.poleR = [-.16, -.1, -1]; P.thumbL = [-.45, .5, 1]; P.thumbR = [.45, .5, 1]; P.curlL = .72 + .12 * c; P.curlR = .72 - .12 * c;
      break;
    }
    case "type": {
      const w = o.tool, b = slot(t, 3300, id, 72), run = .42 + .5 * dice(id, b.i, 73), on = !o.still && b.x < run ? 1 : 0; P.lean = .1 + .035 * drift(t, 5900, id, 152); P.headPitch = .1 + .5 * (P.headPitch - .03); P.desk = 1;
      // bursts and pauses; every key another finger, another place, another strength; the hands take turns more or less
      P.keys = on && b.ms < 700 && dice(id, b.i, 74) < .4; if (P.keys) P.headPitch += .13; if (on) P.lean += .015;
      const type = (h, n) => {
        const g = slot(t, 158 + 34 * dice(id, n, 75), id, 76 + n), q = dice(id, g.i, 78 + n), hit = on && q > .2 ? rise(g.ms, 0, 45, 65, 135) * (.6 + .4 * q) : 0, f = [1, 0, 1, 2, 0, 3, 2][floor(dice(id, g.i, 90 + n) * 7)], far = slot(t, 700, id, 84 + n), m = dice(id, far.i, 86 + n), q0 = n ? -1 : 1, d = KEYS.slice();
        if (on) { for (let i = 0; i < 4; i++) d[i * 2] -= .035 + .03 * dice(id, g.i + i, 94 + n); if (q > .88 && dice(id, g.i, 98) > .5 === !n) { d[9] += .25 * hit; d[10] += .30 * hit; } else { d[f * 2] += .27 * hit; d[f * 2 + 1] -= .10 * hit; } } // the thumb takes the space bar
        lay(P, h, [.02 + q0 * .118 + ((m - .5) * .036 - (n && m > .94 ? .05 : 0)) * on, deskY + .036 - .005 * hit, P.hz + .372 + (dice(id, far.i, 88 + n) - .5) * .034 * on + .118 - M.kf], [-.05, -.10, 1, 0, -1, -.10], d);
      };
      type("L", 0); type("R", 1); P.poleL = [.32, -1, -.5]; P.poleR = [-.32, -1, -.5]; P.fast = 22; P.finger = 42; P.shrugL -= .02; P.shrugR -= .02;
      const park = (h, x, z, d = REST) => lay(P, h, [(h === "L" ? 1 : -1) * x, deskY, z], [-.22, -.09, .97, 0, -1, -.10], d); // a hand that lies on the desk
      const mouse = () => { const d = MOUSE.slice(), c = dice(id, floor(t / 170), 89) > .88 && !o.still; if (c) d[1] += .22; lay(P, "R", [-.352 + .022 * wave(t, 1900), deskY + .002, P.hz + .555 - M.kf + .018 * wave(t, 2700)], [-.02, -.06, 1, 0, -1, -.06], d); };
      if (w === "read") { // a printed page held up next to the screen
        sheet(1.0, deskZ - .13); P.headPitch = .24; P.headYaw = .12 * wave(t, 2600); P.fast = 12; P.finger = 12;
      } else if (w === "write") { const n = t % 3200; if (n > 2300 && n < 3000) P.headPitch += .06; P.lean = .13; }
      else if (w === "bash") { P.lean = .17; P.headPitch = .02; }
      else if (w === "search") { grasp(P, M, [-.03 + .05 * wave(t, 3000), 1.08, deskZ + .06], .5, 0, .013, FIST); P.hold = "lens"; P.finger = 12; park("L", .15, deskZ - .09); P.lean = .2; P.headPitch = .12; P.headYaw = .16 * wave(t, 3000); }
      else if (w === "web") { mouse(); park("L", .15, deskZ - .07); P.headYaw = .12 * wave(t, 3400); P.finger = 24; P.fast = 9; P.headRoll += .04; }
      else if (w !== "search" && !o.still) { // nobody types without a pause
        const g = slot(t, o.deep ? 17000 : 11500, id, 70), q = dice(id, g.i, 71), on = (ms) => g.ms > 900 && g.ms < 900 + ms;
        if (q < .20 && on(3000)) { P.fast = 8; P.lean = -.02; chin("R"); P.finger = 14; park("L", .15, deskZ - .08); P.headPitch = -.02; P.headRoll = .07 * K.side; P.pause = "think"; }
        else if (q < .42 && on(4600)) { mouse(); park("L", .14, deskZ - .03, KEYS); P.fast = 9; P.finger = 24; } // the mouse
        else if (q < .54 && on(3600)) { P.lean = .26; P.headPitch = .0; } // closer to the screen
        else if (q < .66 && on(3300)) { P.fast = 8; P.hz -= .10; P.lean = -.15; crossed(sh - .25, P.hz + .17); P.headPitch = .06; P.headRoll = .05 * K.side; P.pause = "look"; }
        else if (q < .74 && on(2200)) { P.fast = 9; headTop(K.side > 0 ? "L" : "R", wave(t, 260)); }
        else if (q < .84 && on(1500)) P.headPitch += .09 * abs(wave(t, 640)); // yes, that is it
      }
      P.headYaw += .03 * drift(t, 1700, id, 154); P.shrugL += .02 * drift(t, 4700, id, 156); P.shrugR += .02 * drift(t, 5300, id, 158);
      break;
    }
    case "wave": { // waiting for an answer: an arm up, looking out of the screen
      const s = wave(t, 620); P.handR = [-.36 - .1 * s, sh + .43, P.hz + .12]; P.poleR = [-1, -.6, .1]; P.wristR = [0, 0, -.25 * s]; P.curlR = 0; P.headPitch = -.08; P.headRoll = .05 * s; P.brow = 1; P.smile = .8; P.side = .05; P.fast = 20;
      lay(P, "L", [.16, deskY, deskZ - .1], [-.3, -.09, .95, 0, -1, -.1], REST); P.digitsR = OPEN; P.laidR = P.handR; P.aimR = [0, 1, .05, 0, -.05, 1]; break;
    }
    case "slump": { // something went wrong, or ill: head on a hand, bent over the desk
      P.lean = .34; P.headPitch = .42 + .02 * wave(t, 2800); P.headRoll = .12; P.lid = max(P.lid, .32); P.brow = -1; P.shrugL = P.shrugR = -.1;
      P.handL = [.13, 1.02, P.hz + .36]; lay(P, "R", [-.2, deskY, deskZ - .06], [-.4, -.09, .9, 0, -1, -.1], CLASP); P.poleL = [.6, -1, .2]; P.curlL = 1.1; P.curlR = .7; if (free) { both([.12, 1.0 + (seat - .52), P.hz + .34]); } break;
    }
    case "sip": case "drink": {
      let k; const T = 2600;
      if (a === "sip") { const x = o.sipT / T; k = pulse(x, .05, .35, .7, .95); } else { const x = (t / 6400 + seed) % 1; k = pulse(x, .45, .56, .72, .84); }
      const e = .62 * k, c = cos(e), n = sin(e), rest = sitting ? [-.10, .985, P.hz + .40] : [-.11, sh - .30, .31], up = [0, mouthY + .004 - .05 * c + .05 * n, P.hz + M.mz + .022 + .05 * n + .05 * c]; // the rim at the lips
      grasp(P, M, rest.map((v, i) => v + (up[i] - v) * k), .55 - .15 * k, e, .05, MUG); P.atR = k; P.poleR = [-1, -.9, -.2]; P.headPitch = .05 - .16 * k; P.lid = max(P.lid, .4 * k); P.hold = "mug:" + (o.col || "#f5f5f5"); P.fast = 12;
      break;
    }
    case "stretch": { const k = .9 + .1 * wave(t, 1500); P.lean = -.18; P.headPitch = -.3; P.lid = .9; both([.16, sh + M.arm * .93 * k, P.hz - .02]); P.poleL = [1, 0, -.3]; P.poleR = [-1, 0, -.3]; P.shrugL = P.shrugR = .28; P.mouth = .25; P.fast = 7; break; }
    case "yawn": { const x = o.at != null ? min(1, (o.t - o.at) / 1900) : .5, k = pulse(x, .05, .3, .7, 1); P.mouth = .95 * k; P.atR = k; P.lid = max(P.lid, k); P.headPitch = -.18 * k; P.brow = k; P.handR = [-.07 * k - .15 * (1 - k), (mouthY - .15) * k + (hip + .09) * (1 - k), P.hz + (face + .05) * k + .25 * (1 - k)]; P.poleR = [-.4, -1, .3]; P.lean = -.05 * k; P.curlR = .1; break; }
    case "doze": case "dozefree": { P.lid = 1; P.headPitch = .46 + .05 * wave(t, 3800, seed); P.headRoll = .13; P.lean = a === "doze" ? .1 : -.1; P.mouth = .06; P.headYaw = 0; P.breath = .03 * wave(t, 3800, seed + .2); if (a === "dozefree") clasp(P, hip + .13, P.hz + .17); break; }
    case "clapsit": case "clap": { const c = abs(wave(t, 330)); both([.035 + .11 * c, sitting ? 1.1 : sh - .16, P.hz + .34]); P.poleL = [1, -.8, 0]; P.poleR = [-1, -.8, 0]; for (const h of ["L", "R"]) lay(P, h, P["hand" + h], h === "L" ? [-.12, .62, .78, -1, 0, -.1] : [-.12, .80, .58, -1, 0, -.1], FLAT); P.smile = 1; P.mouth = .12; P.fast = 32; P.headPitch = -.02; break; }
    case "sitfree": {
      if (o.seatKind === "sofa") { P.lean = -.26; P.headPitch = .13; P.footL[2] += .07; P.footR[2] += .03; P.handR = [-.15, hip + .08, P.hz + .24]; P.handL = [.3, hip + .1, P.hz + .12]; }
      else if (o.seatKind === "meet") { P.lean = .08; const n = drift(t, 2700, id, 162); if (o.near) { lay(P, "L", [.125, .872, .37], [-.80, -.07, .55, 0, -1, -.08], REST); lay(P, "R", [-.115, .908, .36], [-.86, -.08, .5, 0, -1, -.1], CLASP); } P.headYaw = .22 * n; }
      if (o.speaks) talkHands(P, t, id, sh, P.hz + .02, K);
      else if (!o.still) { const m = slot(t, 8200, id, 86), q = dice(id, m.i, 87); P.fast = 8; if (o.seatKind === "meet" && o.near) { const n = slot(t, 2700, id, 82); if (dice(id, n.i, 83) < .5 && n.ms < 600) P.headPitch += .12 * sin(n.ms / 600 * PI * 2) ** 2; if (q < .25) { P.lean = .16; chin("R"); lay(P, "L", [.10, .872, .38], [-.9, -.07, .35, 0, -1, -.08], REST); } else if (q < .72) { P.hz -= .065; P.lean = -.13; P.headPitch += .06; if (q < .46) crossed(sh - .25, P.hz + .17); else if (q < .60) clasp(P, hip + .115, P.hz + .20); else { both([.15, hip + .085, P.hz + .27]); for (const h of ["L", "R"]) lay(P, h, P["hand" + h], [-.22, -.16, .96, -.12, -1, -.18], REST); } } /* back against the chair */ } else if (q < .22) crossed(sh - .25, P.hz + .2); else if (q < .36 && o.seatKind === "sofa") { P.handL = [.42, hip + .30, P.hz - .06]; P.poleL = [1, 0, -.6]; P.curlL = .3; } }
      break;
    }
    case "think": { P.atR = 1; P.handR = [-.06, mouthY - .19, face + .02]; P.poleR = [-.35, -1, .25]; P.curlR = 1; lay(P, "L", [-.05, sh - .33, M.fem ? .19 : .235], [-.95, .16, -.2, -.2, 0, -1], ONARM); P.poleL = [1, -.5, M.fem ? .1 : .4]; P.headPitch = -.1; P.headRoll = .1; P.headYaw = .2 + .14 * drift(t, 3100, id, 160); P.brow = .6; break; }
    case "read": { sheet(sh - .20, .33, true); P.headPitch = .4; P.headYaw = .1 * wave(t, 3300, seed); const f = (t / 5200 + seed) % 1; if (f > .9) lay(P, "R", [-.06, sh - .20, .30], [-.6, .6, .5, -.2, -.6, .75], PINCH); break; }
    case "paper": { sheet(sh - .16, .34); P.headPitch = .24; P.headYaw = .12 * wave(t, 2700, seed); break; }
    case "brew": { lay(P, "L", [.13, 1.02 + .02 * wave(t, 1100), .38], [-.45, .05, .9, -.6, -.7, -.2], PINCH); grasp(P, M, [-.05, 1.07, .46], .55, 0, .05, MUG); P.poleR = [-1, -.6, -.2]; P.poleL = [1, -.6, -.2]; P.headPitch = .3; P.lean = .06; P.hold = "mug:" + (o.col || "#f5f5f5"); break; }
    case "gaze": { lay(P, "L", [.085, hip + .06, -.165], [-.90, -.42, 0, 0, 0, -1], CLASP); lay(P, "R", [-.09, hip + .075, -.20], [-.90, -.42, 0, 0, 0, 1], CLASP); P.aimL = [-.9, -.42, 0, 0, 0, -1]; P.poleL = [1, 0, -.6]; P.poleR = [-1, 0, -.6]; P.headPitch = -.14; break; }
    case "water": { const e = -.42 - .12 * wave(t, 2300); grasp(P, M, [-.06, sh - .30 + .02 * wave(t, 2300), .40], .25, e, .012, FIST); P.holdIn = [.09, -.02, .03]; P.hold = "can"; P.poleR = [-1, -.6, -.2]; lay(P, "L", [.10, sh - .40, .24], [-.8, .1, .6, -.3, .6, -.6], REST); P.headPitch = .42; P.lean = .16; break; }
    case "chat": {
      if (o.talk) talkHands(P, t, id, sh, 0, K);
      else { const m = slot(t, 6400, id, 80), q = dice(id, m.i, 81), n = slot(t, 2300, id, 82); if (dice(id, n.i, 83) < .6 && n.ms < 640) P.headPitch += .13 * sin(n.ms / 640 * PI * 2) ** 2 * (1 - .45 * n.ms / 640); P.headRoll += .07 * (dice(id, m.i, 84) - .3); P.lean += .03; P.fast = 9;
        if (q < .45) crossed(sh - .265, .205); else if (q < .7) { chin("R"); lay(P, "L", [-.04, sh - .36, M.fem ? .19 : .235], [-.95, .16, -.2, -.2, 0, -1], ONARM); P.poleL = [1, -.5, M.fem ? .1 : .4]; } else if (q < .88) clasp(P, hip + .09, .185); }
      break;
    }
    case "hop": case "cheer": { const s = wave(t, 420); both([.32 + .04 * s, sh + .42, .08]); P.poleL = [1, -.3, 0]; P.poleR = [-1, -.3, 0]; P.smile = 1; P.mouth = .5; P.brow = 1; P.headPitch = -.14; P.curlL = P.curlR = a === "cheer" ? 1.2 : 0; P.fast = 22; if (a === "hop") { P.handL = [M.shX + .16, sh - M.arm * .7, .12]; P.handR = [-.34 - .1 * s, sh + .38, .1]; } const up = o.lift > .02; P.toeL = P.toeR = up ? .45 : 0; if (!up) P.hipY -= .05; break; }
    case "pat": { P.handR = [-.05, sh - .03 + .035 * abs(wave(t, 700)), .5]; P.poleR = [-1, -.6, -.2]; lay(P, "R", P.handR, [-.1, -.12, 1, 0, -1, -.12], REST); P.lean = .14; P.headPitch = .14; P.brow = .4; P.smile = .4; break; }
    case "sit": {
      const m = o.micro, x = o.microT || 0;
      const dig = [REST.slice(), REST.slice()]; for (const h of ["L", "R"]) lay(P, h, [h === "L" ? .17 : -.17, deskY, deskZ - .1], [-.35, -.09, .93, 0, -1, -.1], dig[h === "L" ? 0 : 1]); P.poleL = [1, -.6, -.7]; P.poleR = [-1, -.6, -.7]; P.desk = 1; P.finger = 14;
      if (!o.still) { const g = slot(t, 10500, id, 164), d = (k) => dice(id, g.i, k) - .5; P.handL[0] += .07 * d(165); P.handL[2] += .07 * d(166); P.handR[0] += .07 * d(167); P.handR[2] += .07 * d(168); for (let i = 0; i < 8; i++) { dig[0][i] += .16 * d(169) + .05 * d(185 + i); dig[1][i] += .16 * d(170) + .05 * d(193 + i); } if (d(171) > .20) { lay(P, "L", [.10, deskY, deskZ - .12], [-.92, -.07, .36, 0, -1, -.07], REST); lay(P, "R", [-.095, deskY + .040, deskZ - .135], [-.94, -.12, .32, 0, -1, -.12], CLASP); } } // hands lie where they lie; sometimes one on the other
      if (m === "stretch") { both([.17, sh + M.arm * .9, P.hz - .02]); P.lean = -.18; P.headPitch = -.24; P.lid = .8; P.shrugL = P.shrugR = .25; P.fast = 8; }
      else if (m === "clock") { lay(P, "L", [-.03, 1.13, P.hz + .30], [-.97, .10, .1, .05, -.82, .55], CLASP); P.poleL = [1, -.5, .2]; P.headPitch = .32; P.headYaw = .1; }
      else if (m === "phone" || m === "giggle") { phone(1.10); P.headPitch = .3; P.headYaw = 0; if (m === "giggle") { P.smile = 1; P.mouth = .2 + .15 * wave(t, 240); P.shrugL = P.shrugR = .08 * abs(wave(t, 260)); P.atL = 1; P.handL = [.06, mouthY - .15, P.hz + face + .05]; P.poleL = [.4, -1, .3]; } }
      else if (o.attend) { P.lean = -.06; P.fast = 7; } // listening, leaning back a little
      else if (!o.still && !m && !L0) { // at the desk with nothing to do
        const g = slot(t, 8600, id, 90), q = dice(id, g.i, 91), on = (ms) => g.ms > 500 && g.ms < 500 + ms, h = dice(id, g.i, 92) > .5 ? "L" : "R"; P.fast = 8;
        if (q < .04 && on(5200)) { P.atL = P.atR = 1; both([.085, eyeY + .01, P.hz - .075]); P.poleL = [1, .1, .15]; P.poleR = [-1, .1, .15]; for (const h of ["L", "R"]) lay(P, h, P["hand" + h], [-.92, .30, -.25, 0, .15, 1], CLASP); P.hz -= .09; P.lean = -.2; P.headPitch = -.02; P.smile = .35; } // hands behind the head
        else if (q > .15 && q < .25 && on(5600)) { P.lean = .2; chin(h); P["hand" + h][1] -= .02; P.headRoll = (h === "L" ? -1 : 1) * .10; P.headPitch = .06; } // the chin on a hand
        else if (q > .25 && q < .29 && on(3000)) { nape(h, wave(t, 700)); P.headRoll = .14 * wave(t, 2600); P.headPitch = .16; P.lid = .35; }
        else if (q > .38 && q < .41 && on(1900)) headTop(h, wave(t, 250));
        else if (q < .53 && on(3600)) { lay(P, "R", [-.17, deskY, deskZ - .1], [-.2, -.07, .97, 0, -1, -.08], dig[1]); for (let i = 0; i < 4; i++) { const u = (t / 520 + i * .13) % 1; dig[1][i * 2] = .30 - .34 * rise(u, 0, .16, .20, .34); } P.finger = 36; P.headRoll = .06; } // drumming, from the little finger to the index
        else if (q < .68 && on(5400)) { P.handR = [-.13 + .035 * wave(t, 2900) + .008 * wave(t, 190), deskY - .015, deskZ - .10 + .006 * wave(t, 260)]; P.handR[1] = deskY + .018; lay(P, "R", P.handR, [-.22, -.18, .95, -.80, -.58, -.05], PEN); P.hold = "pen"; P.holdBy = "R"; P.holdIn = [.39 * M.kf, .30 * M.kf, .55 * M.kf]; P.holdUp = true; P.holdAt = [0, .030, -.012, -.55, 0, .40]; P.lean = .13; P.headPitch = .27; P.headYaw = -.08; lay(P, "L", [.14, deskY, deskZ - .06], [-.5, -.08, .86, 0, -1, -.08], FLAT); P.scribble = 1; } // a note
        else if (q < .82 && on(3400)) { const v = dice(id, g.i, 93) > .5 ? 1 : -1; P.twist = .28 * v; P.headYaw = .5 * v; P.headPitch = -.02; } // what are the others up to
        else if (q < .89 && on(3400)) { const w = (g.ms - 500) / 3400 * 2 * PI; P.headRoll = .22 * sin(w); P.headPitch = .16 * (1 - cos(w)) / 2 + .02; P.shrugL = P.shrugR = .08 * (1 - cos(w)); P.lid = .6; }
        else if (q < .95 && o.glasses && on(1500)) { P.atR = 1; P.handR = [-.055, eyeY - .075, P.hz + face + .02]; P.poleR = [-.6, -1, .2]; P.curlR = .7; P.thumbR = [-1, .3, -.2]; }
      }
      break;
    }
    case "stand": {
      if (o.still || o.calm) break; const g = slot(t, 7400, id, 95), q = dice(id, g.i, 96), on = (ms) => g.ms > 400 && g.ms < 400 + ms; P.fast = 8;
      if (q < .2 && on(5600)) { both([M.shX + (M.fem ? .066 : .046) + M.coat, hip + .095, .0]); P.poleL = [1, 0, -.55]; P.poleR = [-1, 0, -.55]; for (const h of ["L", "R"]) lay(P, h, P["hand" + h], [-.16, -.36, .92, -.97, -.06, -.19], REST); for (const h of ["L", "R"]) P["hand" + h][0] += (P.hx || 0); } // hands on the hips
      else if (q < .42 && on(5800)) crossed(sh - .265, .205);
      else if (q < .52 && on(1800)) headTop(K.side > 0 ? "L" : "R", wave(t, 250));
      else if (q < .62 && on(2600)) { lay(P, "L", [.01, sh - .29, .26], [-.97, .10, .1, .05, -.80, .58], CLASP); P.poleL = [1, -.4, .1]; P.headPitch = .3; P.headYaw = .08; } // what time is it
      else if (q < .72 && on(4200)) { clasp(P, hip + .09, .175); }
      else if (q < .8 && on(2800)) nape("R", wave(t, 700));
      break;
    }
    case "carry": { P.handR = [-.2, sh - .2, .3]; break; }
    default: break;
  }
  if (o.speaks && !free) { talkHands(P, t, id, sh, sitting ? P.hz + .02 : 0, K); }
  if (o.mug && ["walk", "sitfree", "chat", "stand", "gaze"].includes(a)) { // a coffee in the right hand, and now and then a sip
    const x = (t / 14000 + seed) % 1, k = a === "walk" || o.talk || o.still ? 0 : pulse(x, .40, .46, .55, .62), e = .62 * k, c = cos(e), n = sin(e), rest = sitting ? [-.13, hip + .20, P.hz + .25] : [-.14, sh - .33 + (a === "walk" ? .012 * wave(t, 640) : 0), .30], up = [0, mouthY + .004 - .05 * c + .05 * n, P.hz + M.mz + .022 + .05 * n + .05 * c];
    P.thumbR = null; grasp(P, M, rest.map((v, i) => v + (up[i] - v) * k), .55 - .15 * k, e, .05, MUG); P.atR = k; P.poleR = [-1, -.9, -.2]; P.headPitch -= .16 * k; P.lid = max(P.lid, .4 * k); P.hold = "mug:" + (o.col || "#f5f5f5");
  }
  if (o.ease && !o.mug) { // on their feet or on the sofa: arms up and back, or a yawn behind the hand
    const st = o.ease[0] === "stretch", k = pulse(o.ease[1], .06, .34, .66, .96), to = (H, w) => H.map((v, i) => v + (w[i] - v) * k);
    if (k > .02 && st) { P.handL = to(P.handL, [.13, sh + M.arm * .90, P.hz - .03]); P.handR = to(P.handR, [-.13, sh + M.arm * .90, P.hz - .03]); P.poleL = [1, 0, -.3]; P.poleR = [-1, 0, -.3]; P.atL = P.atR = 0; P.lean -= .10 * k; P.headPitch -= .22 * k; P.shrugL = P.shrugR = .26 * k; P.mouth = max(P.mouth || 0, .2 * k); if (k > .2) P.thumbL = P.thumbR = null; }
    if (k > .02 && !st) { P.handR = to(P.handR, [-.07, mouthY - .15, P.hz + face + .05]); P.poleR = [-.4, -1, .3]; P.thumbR = k > .3 ? [-1, .3, -.2] : P.thumbR; P.atR = k; P.mouth = .9 * k; P.brow = k; P.headPitch -= .14 * k; }
    P.lid = max(P.lid, .85 * k); P.fast = 7;
  }
  if (o.says != null && o.says < 1) { const k = pulse(o.says, .0, .22, .45, 1); P.brow = max(P.brow || 0, .75 * k); P.headPitch -= .075 * k; P.lean += .02 * k; } // a new sentence: chin and eyebrows come up with it
  if (o.greet != null && o.greet < 1) { // a hand up and a nod
    const k = pulse(o.greet, .06, .28, .70, .96), H = P.handR, w = [-M.shX - .10 - .045 * wave(t, 430), sh + .04, P.hz + .27]; P.handR = H.map((v, i) => v + (w[i] - v) * k); if (k > .3) { lay(P, "R", P.handR, [.02, 1, .10, 0, -.10, 1], OPEN); P.poleR = [-1, -.9, 0]; P.atR = 0; P.hold = null; }
    P.headPitch += .10 * pulse(o.greet, .10, .22, .26, .42); P.smile = max(P.smile, .8 * k); P.brow = max(P.brow, .5 * k); P.fast = 15;
  }
  if (o.hand) { P.handR = [-.24, sh + M.arm * .9, P.hz + .04]; P.poleR = [-1, 0, -.4]; lay(P, "R", P.handR, [.05, 1, .05, 0, -.05, 1], OPEN); P.wristR = [0, 0, 0]; P.brow = .6; P.hold = null; } // asks to speak
  if (o.talk || o.speaks) { const z = o.still ? null : stress(t, id); P.headPitch += .03 * drift(t, 1130, id, 172); P.headRoll += .06 * drift(t, 1500, id, 174); P.headYaw += .09 * drift(t, 1300, id, 176); if (z) { P.headPitch += .085 * z.hit - .03 * max(0, z.arm); P.headRoll += .05 * z.hit * (dice(id, z.i, 178) - .5); } P.brow = max(P.brow, .25); }
  // laughing goes over any pose: shoulders shake, eyes shut, and each variant does its own thing with the hands
  const L = o.laugh || 0;
  if (L > 0) {
    const sh1 = o.still ? 0 : wave(o.lt, 170), k = min(1, L); P.mouth = max(P.mouth, .85 * k); P.smile = 1; P.lid = max(P.lid, .85 * k); P.brow = 1; P.shrugL = P.shrugR = .1 * k + .07 * k * sh1; P.lean += .03 * sh1 * k; P.fast = 20;
    const can = ["stand", "chat", "sit", "sitfree", "think", "gaze", "brew"].includes(a), v = o.lk;
    if (k > .3) { if (v === "belly" || v === "knee") { P.lean += .3 * k; P.headPitch += .12 * k; } else { P.lean -= .12 * k; P.headPitch = -.26 * k + .05 * sh1; } }
    if (can && k > .2) {
      P.hold = null;
      if (v === "belly") clasp(P, hip + .19, P.hz + .20);
      else if (v === "knee") { P.handR = [-.13, (sitting ? hip + .06 : M.hip * .62) + .08 * max(0, wave(o.lt, 340)), P.hz + .26]; P.handL = [.05, hip + .2, P.hz + .22]; }
      else if (v === "tear") { P.atR = 1; P.handR = [-.1, eyeY - .16, P.hz + face + .01]; P.poleR = [-.5, -1, .2]; P.curlR = 1; }
      else if (v === "mouth") { P.atR = 1; P.handR = [-.06, mouthY - .15, P.hz + face + .05]; P.poleR = [-.4, -1, .3]; P.mouth *= .5; }
      else if (v === "slap") { P.handR = [-.2, (sitting ? (seated ? deskY : hip + .1) : hip) + .14 * max(0, wave(o.lt, 380)), P.hz + .34]; }
      else { both([.33, sh - .06 + .03 * sh1, P.hz + .22]); P.poleL = [1, -.9, 0]; P.poleR = [-1, -.9, 0]; P.curlL = P.curlR = 0; }
    }
  }
  if (o.duck > .01 && !sitting) duck(P, M, o.duck, a === "walk");
  if (o.air) leap(P, o.air);
  // arms that hang: from wherever the shoulders are now
  if (!sitting && a !== "walk") { const r = P.hipRoll + P.side, up = sh - hip, yw = P.hipYaw + P.twist; for (const h of ["L", "R"]) { const q = h === "L" ? 1 : -1, l = q > 0 ? loose[0] : loose[1]; if (P["hand" + h] !== l) continue; lay(P, h, l, [-.05, -1, .20, -.96, -.02, -.28], null); l[0] = q * (M.shX + M.wide + (M.fem ? .044 : .046)) + P.hx - up * r + .004 * q * br; l[1] = P.hipY + up + M.cl * P["shrug" + h] - M.arm * (q === K.side ? .990 : .994) + q * M.shX * r; l[2] = .062 + P.hz + up * P.lean - q * M.shX * yw; } }
  // hands that hold something grip it from the side; a hand at the face turns its palm to it
  if (P.hold) { if (P.holdBy !== "L") P.thumbR = null; if (P.holdBy !== "R") P.thumbL = null; }
  if (a === "wave" || o.hand || a === "stretch" || o.micro === "stretch" || o.speaks || a === "clapsit") P.thumbR = null; if (a === "stretch" || o.micro === "stretch" || o.speaks || a === "clapsit") P.thumbL = null;
  if (a === "yawn" || a === "think" || (L > .2 && (o.lk === "mouth" || o.lk === "tear"))) P.thumbR = [-1, .3, -.2]; if (a === "slump" && !free) P.thumbL = [1, .3, -.2]; if (o.micro === "giggle") P.thumbL = [1, .3, -.2];
  for (const h of ["L", "R"]) if (P["laid" + h] !== P["hand" + h]) P["aim" + h] = P["digits" + h] = null; // (a hand that was sent somewhere else since)
  if (o.sick) { P.headPitch += .1; P.lid = max(P.lid, .4); P.shrugL -= .04; P.shrugR -= .04; }
  return P;
}
/** In for a good third of the time, out more slowly, a short rest. */
function breathe(t, id) { const g = slot(t, 3500 + 900 * dice(id, 9, 180), id, 181), x = g.x; return x < .38 ? .5 - .5 * cos(x / .38 * PI) : x < .88 ? .5 + .5 * cos((x - .38) / .5 * PI) : 0; }

/** Hands that speak along: open palms, counting, a hand on the heart, pointing something out, weighing two things ... a new one with every phrase. */
function talkHands(P, t, id, sh, z, K) {
  // a gesture gets ready before the word, falls on the stress (face.js), settles, and sinks back when the phrase is over
  const g = slot(t, 2500, id, 100), q = dice(id, g.i, 101), e = K.energy, z0 = stress(t, id), b = P.still ? 0 : z0.arm * e, k = P.still ? 1 : rise(g.ms, 0, 420, 1950, 2500) * (talking(t, id) || talking(t - 260, id) ? 1 : .45), main = K.side > 0 ? "R" : "L", sg = main === "R" ? -1 : 1, low = drift(t, 1900, id, 182); P.fast = 13; P.finger = 16;
  P.lean += .03 + .03 * z0.hit; P.twist += .07 * low + sg * .03 * b;
  const lo = sh - .40, put = (h, x, y, w, d, a) => { const s = h === "L" ? 1 : -1, r = h === "L" ? [.098, lo, z + .235] : [.092, lo + .012, z + .275]; lay(P, h, [s * (r[0] + (x - r[0]) * k), r[1] + (y - r[1]) * k, r[2] + (w - r[2]) * k], a || [0, 0, 1, 0, 1, 0], d); if (!a) P["aim" + h] = null; P["shrug" + h] += .05 * k * max(0, b); P["wrist" + h] = [-.28 * b * k, 0, 0]; };
  clasp(P, lo, z + .235); P.poleL = [1 - .78 * k, -.4 - .6 * k, -.3 - .1 * k]; P.poleR = [-P.poleL[0], P.poleL[1], P.poleL[2]]; if (k < .12) return; // the hands rest in each other between two phrases
  const other = main === "L" ? "R" : "L", up = (h) => [-.12, .22, .97, -.45, .86, -.2], loose = OPEN.map((v, i) => v + (i < 8 ? .10 + .10 * low : 0));
  if (q < .24) { put("L", .25 * e, sh - .30 + .055 * b, z + .27, loose, up("L")); put("R", .235 * e, sh - .28 + .065 * b, z + .28, loose, up("R")); } // open
  else if (q < .44) { put(main, .19, sh - .23 + .085 * b, z + .29, PINCH, [-.30, .42, .86, -.80, -.35, -.10]); put(other, .12, lo, z + .22, REST, [-.86, .05, .5, -.2, .8, -.4]); } // to the beat
  else if (q < .56) { put(main, .10, sh - .20 + .012 * b, z + .195, FLAT, [-.90, .40, -.1, -.08, 0, -1]); P["pole" + main] = [sg, -.5, .1]; put(other, .12, lo, z + .22, REST, [-.86, .05, .5, -.2, .8, -.4]); } // me
  else if (q < .72) { put(main, .33 * e, sh - .20 + .05 * b, z + .27, POINT, [.45, .25, .86, -.6, -.6, .2]); P.headYaw += sg * .13 * k; put(other, .12, lo, z + .22, REST, [-.86, .05, .5, -.2, .8, -.4]); } // over there
  else if (q < .86) { const o = dice(id, z0.i, 184) > .5 ? 1 : -1; put("L", .21, sh - .30 + .06 * b * (1 + o) - .02 * o, z + .27, loose, up("L")); put("R", .21, sh - .30 + .06 * b * (1 - o) + .02 * o, z + .27, loose, up("R")); P.side += .03 * o * k; } // on the one hand
  else { const n = floor((g.ms - 200) / 640), d = FIST.slice(); for (let i = 0; i <= min(2, n); i++) { d[i * 2] = .06; d[i * 2 + 1] = .10; } d[8] = .06; put(main, .16, sh - .17 + .04 * b, z + .25, d, [-.10, .96, .22, -.30, -.2, .93]); put(other, .12, lo, z + .22, REST, [-.86, .05, .5, -.2, .8, -.4]); } // first, second, third
}
