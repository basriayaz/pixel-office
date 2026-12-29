// What a body does for every state of the simulation (web/office.js): the same poses as the pixel people (typing, sipping, stretching, laughing ...),
// written as targets for hands, feet, spine and face. people.js glides the body towards them.
// Space: the person's own, in tiles. x = their left, y = up from the floor, z = forward. Angles in radians: + pitch looks down, + lean bends forward.
import { express, dice, slot, rise, natureOf } from "./face.js";
const { sin, cos, abs, max, min, PI, floor } = Math;
const wave = (t, ms, ph = 0) => sin((t / ms + ph) * 2 * PI);
const pulse = (x, a, b, c, d) => (x < a || x > d ? 0 : x < b ? (x - a) / (b - a) : x > c ? (d - x) / (d - c) : 1);
export const SEAT = { desk: 0.52, stool: 0.6, sofa: 0.45, meet: 0.52 };
const SEATED = new Set(["sit", "type", "wave", "slump", "sip", "stretch", "yawn", "doze", "clapsit"]);

/** Sizes of a body: hip and shoulder height, shoulder half width, arm length, height of the head. */
export function bodyOf(p) {
  const J = p.N, s = p.sc, d = (a, b) => J[a].distanceTo(J[b]) * s;
  return { hip: J.hips.y * s, thigh: (J.hips.y - J.thighL.y) * s, shY: J.armL.y * s, shX: J.armL.x * s, arm: d("armL", "foreL") + d("foreL", "handL"), mouth: J.mouth.y * s, mz: J.mouth.z * s, eye: J.lidL.y * s };
}

/**
 * o: { anim, t (ms), seed, walk (tiles walked), seat (chair height), seatKind, tool, deep, micro, microT, sipT, talk, laugh, lk, lt, col (mug), still, at (life act start) }
 */
export function pose(M, o) { const P = body(M, o); express(P, o); return P; }
function body(M, o) {
  const id = o.seed | 0, K = natureOf(id), t = o.still ? 0 : o.t, seed = (o.seed || 0) % 1000 / 137, a = o.anim, seated = SEATED.has(a), free = a === "sitfree" || a === "dozefree", sitting = seated || free;
  const seat = o.seat ?? SEAT.desk, hip = sitting ? seat + .10 + M.thigh : M.hip, dy = hip - M.hip, sh = M.shY + dy;
  const P = {
    hx: 0, hipY: hip, hz: 0, hipPitch: 0, hipYaw: 0, hipRoll: 0, lean: .02 - .03 * K.upright, twist: 0, side: 0, breath: o.still ? 0 : -.012 + .014 * wave(t, 3600, seed), headPitch: .03 + .012 * wave(t, 5200, seed), headYaw: 0, headRoll: .035 * K.tilt,
    shrugL: 0, shrugR: 0, lid: 0, mouth: 0, smile: 0, brow: 0,
    footL: [.115, 0, 0], footR: [-.115, 0, 0], toeL: 0, toeR: 0, kneeL: .12, kneeR: .12, outL: .16, outR: .16,
    handL: [M.shX + .085, sh - M.arm * .965, .05], handR: [-M.shX - .085, sh - M.arm * .965, .05], poleL: [.45, -.1, -1], poleR: [-.45, -.1, -1], wristL: [0, 0, 0], wristR: [0, 0, 0], curlL: .6, curlR: .6,
    hold: null, holdAt: [0, 0, 0, 0, 0, 0], holdBy: null, fast: 14, legRate: 14,
  };
  const both = (l) => { P.handL = [l[0], l[1], l[2]]; P.handR = [-l[0], l[1], l[2]]; };
  const mouthY = M.mouth + dy, eyeY = M.eye + dy, face = M.mz + .04;
  if (!o.still) P.headYaw = .07 * wave(t, 9100, seed) + .05 * wave(t, 4300, seed * 2);
  // hands that belong to several poses
  const chin = (h, z = 0) => { const q = h === "L" ? 1 : -1; P["hand" + h] = [q * .05, mouthY - .17, P.hz + face + .035 + z]; P["pole" + h] = [q * .35, -1, .25]; P["curl" + h] = 1; P["thumb" + h] = [q * .9, .4, -.2]; };
  const headTop = (h, w) => { const q = h === "L" ? 1 : -1; P["hand" + h] = [q * (.10 + .014 * w), eyeY + .055 + .012 * w, P.hz + .03]; P["pole" + h] = [q, -.35, .35]; P["curl" + h] = .7 + .25 * w; P["thumb" + h] = [0, -.3, 1]; };
  const nape = (h, w) => { const q = h === "L" ? 1 : -1; P["hand" + h] = [q * .055, mouthY - .045 + .015 * w, P.hz - .085]; P["pole" + h] = [q, .15, .55]; P["curl" + h] = .8; P["thumb" + h] = [0, -1, 0]; };
  const crossed = (y, z) => { P.handL = [-.10, y, z]; P.handR = [.10, y - .045, z - .045]; P.poleL = [1, -.55, .15]; P.poleR = [-1, -.55, .15]; P.curlL = P.curlR = .55; P.thumbL = P.thumbR = [0, 1, .2]; };
  // standing: the weight rests on one leg and changes over now and then
  if (!sitting && a !== "walk") {
    const w = slot(t, 9000, id, 60), leg = dice(id, w.i, 61) > .5 ? 1 : -1, k = o.still ? .6 * K.side : leg; P.hx = .030 * k + .008 * wave(t, 6100, seed); P.hipRoll = -.045 * k; P.side = .035 * k; P.headRoll += -.02 * k; P.shrugL = -.02 * k; P.shrugR = .02 * k; P.hipY -= .012;
    const f = k > 0 ? "R" : "L", q = k > 0 ? -1 : 1; P["foot" + f] = [q * .145, 0, .055]; P["knee" + f] = .3; P["out" + f] = .32; P.legRate = 7;
  }

  if (sitting) {
    const fz = free && o.seatKind === "stool" ? .3 : .37;
    P.footL = [.12, 0, fz]; P.footR = [-.12, 0, fz - .03]; P.kneeL = P.kneeR = .16; P.hipPitch = -.04; P.hz = seated ? .16 : free && o.seatKind === "sofa" ? .06 : 0;
    P.footL[2] += P.hz; P.footR[2] += P.hz;
    both([.15, hip + .085, P.hz + .25]); P.poleL = [.8, -.1, -.8]; P.poleR = [-.8, -.1, -.8]; P.curlL = P.curlR = .2; P.thumbL = [-1, .15, .15]; P.thumbR = [1, .15, .15]; // palms down
  }
  const deskY = .9, deskZ = P.hz + M.arm * .8;

  const L0 = o.laugh || 0;
  switch (a) {
    case "walk": {
      const ph = o.walk / 1.62 * 2 * PI, st = .37, up = K.bounce, sw = sin(ph), am = .27 * K.swing; P.fast = 24; P.legRate = 40;
      const foot = (f) => { const c = cos(f), s = sin(f); return [s * st, max(0, c) * .13 + max(0, -s) * max(0, -c) * .03, c > 0 ? .35 * s - .25 : s < -.4 ? .5 * (-s - .4) : -.12 * s]; };
      const L = foot(ph), R = foot(ph + PI);
      P.footL = [.075, L[1], L[0]]; P.footR = [-.075, R[1], R[0]]; P.toeL = max(-.3, min(.6, L[2])); P.toeR = max(-.3, min(.6, R[2])); P.kneeL = P.kneeR = .04; P.outL = P.outR = .08;
      P.hipY = hip - .055 + .022 * up * cos(ph * 2 + .6); P.hx = -.022 * cos(ph); P.lean = .06 - .02 * K.upright; P.hipYaw = -.11 * sw; P.twist = .23 * sw; P.hipRoll = .04 * cos(ph); P.side = -.045 * cos(ph); // hips and shoulders turn against each other
      P.headYaw = -.10 * sw + .05 * wave(t, 5200, seed); P.headPitch = .02 - .012 * cos(ph * 2); P.headRoll = .02 * cos(ph) + .03 * K.tilt; P.shrugL = .03 * sw; P.shrugR = -.03 * sw;
      const arm = (q, v) => [q * (M.shX + .065 - .05 * max(0, v)), sh - M.arm * (.955 - .15 * max(0, v) - .02 * max(0, -v)), .05 + am * (v > 0 ? 1.25 : .85) * v]; // the elbow bends as the arm comes forward
      P.handL = arm(1, sin(ph + PI + .25)); P.handR = arm(-1, sin(ph + .25)); P.poleL = [.35, -.1, -1]; P.poleR = [-.35, -.1, -1]; P.curlL = P.curlR = .55 + .1 * abs(sw);
      break;
    }
    case "type": {
      const w = o.tool; P.lean = .1; P.headPitch = .1; P.headYaw *= .5;
      const tap = (n) => (o.still ? 0 : max(0, wave(t, 210 + n * 37, seed + n * .31)) * .022 * (wave(t, 2900, n) > -.6 ? 1 : 0));
      P.handL = [.115 + .02 * wave(t, 1700, seed), deskY + tap(0), deskZ]; P.handR = [-.115 + .02 * wave(t, 1300, seed + .4), deskY + tap(1), deskZ]; P.wristL = P.wristR = [.25, 0, .1]; P.curlL = .35 + tap(2) * 6; P.curlR = .35 + tap(3) * 6; P.fast = 30;
      if (w === "read") { // a printed page held up next to the screen
        P.handL = [.13, 1.06, deskZ - .1]; P.handR = [-.13, 1.06, deskZ - .1]; P.wristL = P.wristR = [0, 0, 0]; P.hold = "paper"; P.holdAt = [0, .1, .03, -.35, PI, 0]; P.headPitch = .24; P.headYaw = .12 * wave(t, 2600); P.fast = 12; P.curlL = P.curlR = .9;
      } else if (w === "write") { const n = t % 3200; if (n > 2300 && n < 3000) P.headPitch += .1 * (floor(t / 200) % 2); P.lean = .13; }
      else if (w === "bash") { P.lean = .17; P.headPitch = .02; P.handL[1] += .012 * abs(wave(t, 160)); }
      else if (w === "search") { P.handR = [-.1, 1.08, deskZ - .06]; P.hold = "lens"; P.holdBy = "R"; P.holdAt = [.02, .02, .05, 0, 0, 0]; P.lean = .2; P.headPitch = .12; P.headYaw = .16 * wave(t, 3000); P.handR[0] += .05 * wave(t, 3000); P.curlR = 1; }
      else if (w === "web") { P.handR = [-.3 + .03 * wave(t, 1900), deskY, deskZ + .02 + .02 * wave(t, 2700)]; P.headYaw = .12 * wave(t, 3400); P.handL = [.13, 1.13, P.hz + .3]; P.curlL = .9; P.headRoll = .06; }
      else if (w !== "search" && !o.still) { // nobody types without a pause
        const g = slot(t, o.deep ? 17000 : 11500, id, 70), q = dice(id, g.i, 71), on = (ms) => g.ms > 900 && g.ms < 900 + ms;
        if (q < .20 && on(3000)) { P.fast = 8; P.lean = -.02; chin("R"); P.handL = [.15, deskY - .005, deskZ - .08]; P.curlL = .4; P.headPitch = -.02; P.headRoll = .07 * K.side; P.pause = "think"; }
        else if (q < .42 && on(4600)) { P.handR = [-.33 + .025 * wave(t, 1700), deskY, deskZ + .01 + .02 * wave(t, 2300)]; P.curlR = .4 + (floor(t / 170) % 9 === 0 ? .3 : 0); P.fast = 10; } // the mouse
        else if (q < .54 && on(3600)) { P.lean = .26; P.headPitch = .0; } // closer to the screen
        else if (q < .66 && on(3300)) { P.fast = 8; P.lean = -.10; crossed(sh - .25, P.hz + .2); P.headPitch = .02; P.headRoll = .05 * K.side; P.pause = "look"; }
        else if (q < .74 && on(2200)) { P.fast = 9; headTop(K.side > 0 ? "L" : "R", wave(t, 260)); }
        else if (q < .84 && on(1500)) P.headPitch += .09 * abs(wave(t, 640)); // yes, that is it
      }
      P.headYaw += .03 * wave(t, 1900, seed); P.shrugL += .02 * wave(t, 2700, seed); P.shrugR -= .02 * wave(t, 2700, seed);
      break;
    }
    case "wave": { // waiting for an answer: an arm up, looking out of the screen
      const s = wave(t, 620); P.handR = [-.36 - .1 * s, sh + .43, P.hz + .12]; P.poleR = [-1, -.6, .1]; P.wristR = [0, 0, -.25 * s]; P.curlR = 0; P.headPitch = -.08; P.headRoll = .05 * s; P.brow = 1; P.smile = .8; P.side = .05; P.fast = 20;
      P.handL = [.16, deskY - .01, deskZ - .1]; break;
    }
    case "slump": { // something went wrong, or ill: head on a hand, bent over the desk
      P.lean = .34; P.headPitch = .42 + .02 * wave(t, 2800); P.headRoll = .12; P.lid = max(P.lid, .32); P.brow = -1; P.shrugL = P.shrugR = -.1;
      P.handL = [.13, 1.02, P.hz + .36]; P.handR = [-.2, deskY, deskZ - .04]; P.poleL = [.6, -1, .2]; P.curlL = 1.1; P.curlR = .7; if (free) { both([.12, 1.0 + (seat - .52), P.hz + .34]); } break;
    }
    case "sip": case "drink": {
      let k; const T = 2600;
      if (a === "sip") { const x = o.sipT / T; k = pulse(x, .05, .35, .7, .95); } else { const x = (t / 6400 + seed) % 1; k = pulse(x, .45, .56, .72, .84); }
      const rest = sitting ? [-.17, .98, P.hz + .32] : [-.17, sh - .3, .3], up = [-.075, mouthY - .125, P.hz + face + .1];
      P.handR = rest.map((v, i) => v + (up[i] - v) * k); P.poleR = [-1, -.7, -.2]; P.curlR = 1.1; P.wristR = [0, 0, 0]; P.headPitch = .05 - .2 * k; P.lid = max(P.lid, .4 * k);
      P.hold = "mug:" + (o.col || "#f5f5f5"); P.holdBy = "R"; P.holdAt = [.05, .055, .02, -.55 * k, 0, 0];
      if (!sitting) P.handL = [M.shX + .02, sh - M.arm * .9, .1]; break;
    }
    case "stretch": { const k = .9 + .1 * wave(t, 1500); P.lean = -.18; P.headPitch = -.3; P.lid = .9; both([.16, sh + M.arm * .93 * k, P.hz - .02]); P.poleL = [1, 0, -.3]; P.poleR = [-1, 0, -.3]; P.shrugL = P.shrugR = .28; P.mouth = .25; P.fast = 7; break; }
    case "yawn": { const x = o.at != null ? min(1, (o.t - o.at) / 1900) : .5, k = pulse(x, .05, .3, .7, 1); P.mouth = .95 * k; P.lid = max(P.lid, k); P.headPitch = -.18 * k; P.brow = k; P.handR = [-.07 * k - .15 * (1 - k), (mouthY - .15) * k + (hip + .09) * (1 - k), P.hz + (face + .05) * k + .25 * (1 - k)]; P.poleR = [-.4, -1, .3]; P.lean = -.05 * k; P.curlR = .1; break; }
    case "doze": case "dozefree": { P.lid = 1; P.headPitch = .46 + .05 * wave(t, 3800, seed); P.headRoll = .13; P.lean = a === "doze" ? .1 : -.1; P.mouth = .06; P.headYaw = 0; P.breath = .03 * wave(t, 3800, seed + .2); if (a === "dozefree") both([.07, hip + .15, P.hz + .2]); break; }
    case "clapsit": case "clap": { const c = abs(wave(t, 330)); both([.035 + .11 * c, sitting ? 1.1 : sh - .16, P.hz + .34]); P.poleL = [1, -.8, 0]; P.poleR = [-1, -.8, 0]; P.wristL = P.wristR = [0, .2, -.2]; P.smile = 1; P.mouth = .12; P.curlL = P.curlR = 0; P.fast = 32; P.headPitch = -.02; break; }
    case "sitfree": {
      if (o.seatKind === "sofa") { P.lean = -.14; P.headPitch = .02; P.handR = [-.15, hip + .08, P.hz + .24]; P.handL = [.3, hip + .1, P.hz + .12]; }
      else if (o.seatKind === "meet") { P.lean = .08; const n = wave(t, 5200, seed); if (o.near) { both([.09, .9, .42]); P.curlL = P.curlR = .7; } P.headYaw = .22 * n; }
      if (o.speaks) talkHands(P, t, id, sh, P.hz + .02, K);
      else if (!o.still) { const m = slot(t, 8200, id, 86), q = dice(id, m.i, 87); P.fast = 8; if (o.seatKind === "meet" && o.near) { const n = slot(t, 2700, id, 82); if (dice(id, n.i, 83) < .5 && n.ms < 600) P.headPitch += .12 * abs(sin(n.ms / 600 * PI * 2)); if (q < .25) { P.lean = .16; chin("R", .04); P.handL = [.06, .9, .40]; } else if (q < .45) { P.lean = -.08; crossed(sh - .25, P.hz + .2); } } else if (q < .22) crossed(sh - .25, P.hz + .2); else if (q < .36 && o.seatKind === "sofa") { P.handL = [.42, hip + .30, P.hz - .06]; P.poleL = [1, 0, -.6]; P.curlL = .3; } }
      break;
    }
    case "think": { P.handR = [-.06, mouthY - .19, face + .02]; P.poleR = [-.35, -1, .25]; P.curlR = 1; P.handL = [-.05, sh - .33, .19]; P.poleL = [1, -.5, .1]; P.headPitch = -.1; P.headRoll = .1; P.headYaw = .2 + .12 * wave(t, 6000, seed); P.brow = .6; P.hipRoll = .03; break; }
    case "read": { both([.11, sh - .22, .33]); P.hold = "book"; P.holdAt = [0, .03, .05, -.7, PI, 0]; P.poleL = [.8, -1, -.2]; P.poleR = [-.8, -1, -.2]; P.headPitch = .4; P.headYaw = .1 * wave(t, 3300, seed); P.curlL = P.curlR = .9; const f = (t / 5200 + seed) % 1; if (f > .93) P.handR = [-.02, sh - .17, .35]; break; }
    case "paper": { both([.125, sh - .16, .34]); P.hold = "paper"; P.holdAt = [0, .08, .03, -.3, PI, 0]; P.poleL = [.8, -1, -.2]; P.poleR = [-.8, -1, -.2]; P.headPitch = .24; P.headYaw = .12 * wave(t, 2700, seed); P.curlL = P.curlR = .9; break; }
    case "brew": { P.handR = [-.13, 1.07, .4]; P.handL = [.13, 1.02 + .02 * wave(t, 1100), .38]; P.poleR = [-1, -.6, -.2]; P.poleL = [1, -.6, -.2]; P.headPitch = .3; P.lean = .06; P.hold = "mug:" + (o.col || "#f5f5f5"); P.holdBy = "R"; P.holdAt = [.05, .05, .02, 0, 0, 0]; P.curlR = 1.1; break; }
    case "gaze": { both([.07, hip + .1, -.13]); P.poleL = [1, 0, -.6]; P.poleR = [-1, 0, -.6]; P.headPitch = -.14; P.headYaw = .16 * wave(t, 8000, seed); break; }
    case "water": { P.handR = [-.1, sh - .33 + .02 * wave(t, 2300), .36]; P.handL = [.05, sh - .42, .3]; P.poleR = [-1, -.6, -.2]; P.hold = "can"; P.holdBy = "R"; P.holdAt = [.03, -.02, .06, .55 + .12 * wave(t, 2300), 0, 0]; P.headPitch = .42; P.lean = .16; P.curlR = 1.2; break; }
    case "chat": {
      if (o.talk) talkHands(P, t, id, sh, 0, K);
      else { const m = slot(t, 6400, id, 80), q = dice(id, m.i, 81), n = slot(t, 2300, id, 82); if (dice(id, n.i, 83) < .6 && n.ms < 640) P.headPitch += .13 * abs(sin(n.ms / 640 * PI * 2)); P.headRoll += .07 * (dice(id, m.i, 84) - .3); P.lean += .03; P.fast = 9;
        if (q < .45) crossed(sh - .265, .205); else if (q < .7) { chin("R"); P.handL = [-.04, sh - .36, .19]; P.poleL = [1, -.5, .1]; P.curlL = .6; } else if (q < .88) { both([.03, hip + .08, .17]); P.poleL = [1, -.3, -.3]; P.poleR = [-1, -.3, -.3]; P.curlL = P.curlR = .7; } }
      break;
    }
    case "hop": case "cheer": { const s = wave(t, 420); both([.32 + .04 * s, sh + .42, .08]); P.poleL = [1, -.3, 0]; P.poleR = [-1, -.3, 0]; P.smile = 1; P.mouth = .5; P.brow = 1; P.headPitch = -.14; P.curlL = P.curlR = a === "cheer" ? 1.2 : 0; P.fast = 22; if (a === "hop") { P.handL = [M.shX + .16, sh - M.arm * .7, .12]; P.handR = [-.34 - .1 * s, sh + .38, .1]; } const up = o.lift > .02; P.toeL = P.toeR = up ? .45 : 0; if (!up) P.hipY -= .05; break; }
    case "pat": { P.handR = [-.05, sh - .03 + .035 * abs(wave(t, 700)), .5]; P.poleR = [-1, -.6, -.2]; P.curlR = .2; P.lean = .14; P.headPitch = .14; P.brow = .4; P.smile = .4; break; }
    case "sit": {
      const m = o.micro, x = o.microT || 0;
      both([.16, deskY - .005, deskZ - .1]); P.poleL = [1, -.4, -.7]; P.poleR = [-1, -.4, -.7]; P.curlL = P.curlR = .45; P.headYaw = .22 * wave(t, 9100, seed) + .1 * wave(t, 5300, seed);
      if (m === "stretch") { both([.17, sh + M.arm * .9, P.hz - .02]); P.lean = -.18; P.headPitch = -.24; P.lid = .8; P.shrugL = P.shrugR = .25; P.fast = 8; }
      else if (m === "clock") { P.handL = [-.02, 1.14, P.hz + .3]; P.poleL = [1, -.5, .2]; P.headPitch = .32; P.headYaw = .1; P.handR = [-.06, 1.1, P.hz + .28]; }
      else if (m === "phone" || m === "giggle") { P.handR = [-.05, 1.11, P.hz + .3]; P.poleR = [-1, -.8, 0]; P.hold = "phone"; P.holdBy = "R"; P.holdAt = [.03, .05, .03, -.45, 0, 0]; P.curlR = 1; P.headPitch = .3; P.headYaw = 0; if (m === "giggle") { P.smile = 1; P.mouth = .2 + .15 * wave(t, 240); P.shrugL = P.shrugR = .08 * abs(wave(t, 260)); P.handL = [.06, mouthY - .15, P.hz + face + .05]; P.poleL = [.4, -1, .3]; } }
      else if (!o.still && !m && !L0) { // at the desk with nothing to do
        const g = slot(t, 8600, id, 90), q = dice(id, g.i, 91), on = (ms) => g.ms > 500 && g.ms < 500 + ms, h = dice(id, g.i, 92) > .5 ? "L" : "R"; P.fast = 8;
        if (q < .11 && on(5200)) { both([.085, eyeY + .01, P.hz - .075]); P.poleL = [1, .1, .15]; P.poleR = [-1, .1, .15]; P.curlL = P.curlR = .5; P.thumbL = P.thumbR = [0, -1, 0]; P.lean = -.2; P.headPitch = -.04; P.smile = .35; } // hands behind the head
        else if (q < .25 && on(5600)) { P.lean = .2; P[h === "L" ? "handL" : "handR"] = 0; chin(h, .10); P["hand" + h][1] -= .02; P.headRoll = (h === "L" ? -1 : 1) * .10; P.headPitch = .06; } // the chin on a hand
        else if (q < .34 && on(3000)) { nape(h, wave(t, 700)); P.headRoll = .14 * wave(t, 2600); P.headPitch = .16; P.lid = .35; }
        else if (q < .41 && on(1900)) headTop(h, wave(t, 250));
        else if (q < .53 && on(3600)) { P.curlR = .35 + .35 * max(0, wave(t, 330)); P.handR[1] += .01 * max(0, wave(t, 330)); P.headRoll = .06; } // drumming
        else if (q < .68 && on(5400)) { P.handR = [-.13 + .035 * wave(t, 2900) + .008 * wave(t, 190), deskY - .015, deskZ - .10 + .006 * wave(t, 260)]; P.curlR = .95; P.hold = "pen"; P.holdBy = "R"; P.holdAt = [.012, .03, .012, -.5, 0, .35]; P.lean = .13; P.headPitch = .27; P.headYaw = -.08; P.handL = [.13, deskY - .01, deskZ - .08]; P.scribble = 1; } // a note
        else if (q < .82 && on(3400)) { const v = dice(id, g.i, 93) > .5 ? 1 : -1; P.twist = .28 * v; P.headYaw = .5 * v; P.headPitch = -.02; } // what are the others up to
        else if (q < .89 && on(3400)) { const w = (g.ms - 500) / 3400 * 2 * PI; P.headRoll = .22 * sin(w); P.headPitch = .16 * (1 - cos(w)) / 2 + .02; P.shrugL = P.shrugR = .08 * (1 - cos(w)); P.lid = .6; }
        else if (q < .95 && o.glasses && on(1500)) { P.handR = [-.055, eyeY - .075, P.hz + face + .02]; P.poleR = [-.6, -1, .2]; P.curlR = .7; P.thumbR = [-1, .3, -.2]; }
      }
      break;
    }
    case "stand": {
      if (o.still) break; const g = slot(t, 7400, id, 95), q = dice(id, g.i, 96), on = (ms) => g.ms > 400 && g.ms < 400 + ms; P.fast = 8;
      if (q < .2 && on(5600)) { both([M.shX - .005, hip + .075, .045]); P.poleL = [1, 0, -.55]; P.poleR = [-1, 0, -.55]; P.curlL = P.curlR = .5; P.thumbL = [.2, .1, -1]; P.thumbR = [-.2, .1, -1]; } // hands on the hips
      else if (q < .42 && on(5800)) crossed(sh - .265, .205);
      else if (q < .52 && on(1800)) headTop(K.side > 0 ? "L" : "R", wave(t, 250));
      else if (q < .62 && on(2600)) { P.handL = [.02, sh - .30, .24]; P.poleL = [1, -.4, .1]; P.curlL = .6; P.headPitch = .3; P.headYaw = .08; } // what time is it
      else if (q < .72 && on(4200)) { both([.03, hip + .09, .16]); P.poleL = [1, -.3, -.3]; P.poleR = [-1, -.3, -.3]; P.curlL = P.curlR = .7; }
      else if (q < .8 && on(2800)) nape("R", wave(t, 700));
      break;
    }
    case "carry": { P.handR = [-.2, sh - .2, .3]; break; }
    default: break;
  }
  if (o.speaks && !free) { talkHands(P, t, id, sh, 0, K); }
  if (o.hand) { P.handR = [-.24, sh + M.arm * .9, P.hz + .04]; P.poleR = [-1, 0, -.4]; P.curlR = 0; P.wristR = [0, 0, 0]; P.brow = .6; P.hold = null; } // asks to speak
  if (o.talk || o.speaks) { P.headPitch += .035 * wave(t, 1130, seed) + .02 * wave(t, 610, seed); P.headRoll += .04 * wave(t, 2300, seed); P.headYaw += .05 * wave(t, 1700, seed); P.brow = max(P.brow, .25); }
  // laughing goes over any pose: shoulders shake, eyes shut, and each variant does its own thing with the hands
  const L = o.laugh || 0;
  if (L > 0) {
    const sh1 = o.still ? 0 : wave(o.lt, 170), k = min(1, L); P.mouth = max(P.mouth, .85 * k); P.smile = 1; P.lid = max(P.lid, .85 * k); P.brow = 1; P.shrugL = P.shrugR = .1 * k + .07 * k * sh1; P.lean += .03 * sh1 * k; P.fast = 20;
    const can = ["stand", "chat", "sit", "sitfree", "think", "gaze", "brew"].includes(a), v = o.lk;
    if (k > .3) { if (v === "belly" || v === "knee") { P.lean += .3 * k; P.headPitch += .12 * k; } else { P.lean -= .12 * k; P.headPitch = -.26 * k + .05 * sh1; } }
    if (can && k > .2) {
      P.hold = null;
      if (v === "belly") { both([.05, hip + .17, P.hz + .24]); P.poleL = [1, -.3, 0]; P.poleR = [-1, -.3, 0]; }
      else if (v === "knee") { P.handR = [-.13, (sitting ? hip + .06 : M.hip * .62) + .08 * max(0, wave(o.lt, 340)), P.hz + .26]; P.handL = [.05, hip + .2, P.hz + .22]; }
      else if (v === "tear") { P.handR = [-.1, eyeY - .16, P.hz + face + .01]; P.poleR = [-.5, -1, .2]; P.curlR = 1; }
      else if (v === "mouth") { P.handR = [-.06, mouthY - .15, P.hz + face + .05]; P.poleR = [-.4, -1, .3]; P.mouth *= .5; }
      else if (v === "slap") { P.handR = [-.2, (sitting ? (seated ? deskY : hip + .1) : hip) + .14 * max(0, wave(o.lt, 380)), P.hz + .34]; }
      else { both([.33, sh - .06 + .03 * sh1, P.hz + .22]); P.poleL = [1, -.9, 0]; P.poleR = [-1, -.9, 0]; P.curlL = P.curlR = 0; }
    }
  }
  // hands that hold something grip it from the side; a hand at the face turns its palm to it
  if (P.hold) { if (P.holdBy !== "L") P.thumbR = null; if (P.holdBy !== "R") P.thumbL = null; }
  if (a === "wave" || o.hand || a === "stretch" || o.micro === "stretch" || o.speaks || a === "clapsit") P.thumbR = null; if (a === "stretch" || o.micro === "stretch" || o.speaks || a === "clapsit") P.thumbL = null;
  if (a === "yawn" || a === "think" || (L > .2 && (o.lk === "mouth" || o.lk === "tear"))) P.thumbR = [-1, .3, -.2]; if (a === "slump" && !free) P.thumbL = [1, .3, -.2]; if (o.micro === "giggle") P.thumbL = [1, .3, -.2];
  if (o.sick) { P.headPitch += .1; P.lid = max(P.lid, .4); P.shrugL -= .04; P.shrugR -= .04; }
  return P;
}

/** Hands that speak along: open palms, counting, a hand on the heart, pointing something out, weighing two things ... a new one with every phrase. */
function talkHands(P, t, id, sh, z, K) {
  const g = slot(t, 1750, id, 100), q = dice(id, g.i, 101), e = K.energy, b = wave(t, 560, id % 7), b2 = wave(t, 830, id % 5); P.fast = 10; P.poleL = [1, -.8, -.2]; P.poleR = [-1, -.8, -.2]; P.curlL = P.curlR = .15; P.lean += .03; P.twist += .05 * b2;
  const rest = [.10, sh - .40, z + .24], put = (h, x, y, w) => { const s = h === "L" ? 1 : -1; P["hand" + h] = [s * x, y, w]; };
  put("L", ...rest); put("R", ...rest);
  if (q < .24) { put("L", .25 * e, sh - .27 + .035 * b, z + .30); put("R", .25 * e, sh - .27 + .035 * b, z + .30); P.thumbL = [1, .25, 0]; P.thumbR = [-1, .25, 0]; } // open
  else if (q < .42) { put("R", .20, sh - .19 + .045 * b * e, z + .33); P.curlR = .9; P.thumbR = [-.2, 1, 0]; } // to the beat
  else if (q < .56) { put("R", .02, sh - .16, z + .155); P.poleR = [-1, -.5, .1]; P.thumbR = [.2, 1, 0]; P.curlR = .25; } // me
  else if (q < .72) { put("R", .33 * e, sh - .16 + .02 * b, z + .30); P.curlR = .35; P.headYaw -= .12; } // over there
  else if (q < .86) { put("L", .21, sh - .29 + .07 * b2, z + .30); put("R", .21, sh - .29 - .07 * b2, z + .30); P.thumbL = [1, .3, 0]; P.thumbR = [-1, .3, 0]; } // on the one hand
  else { put("L", .035, sh - .28, z + .28); put("R", .05 + .02 * b, sh - .25 + .03 * b, z + .30); P.curlL = .4; P.curlR = .5; } // step by step
}
