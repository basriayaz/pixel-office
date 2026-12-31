// The classic lounge: leather sofa, walnut coffee table, bookcase, floor lamp, plant.
// A builder gets a kit whose origin is the back left corner of the piece's first tile: x runs right, z towards the viewer, y up; 1 = one tile (about 90 cm).
import { tone } from "../surface.js";
import { books, book, plant, mug, shelfUnit, sofa, surf, cord, rim, bar, crisp, lit } from "./props.js";
const PI = Math.PI, C = Math.cos, S = Math.sin;

/** A scatter cushion standing on its edge: thin seams, pointed corners, a dent in the top. bands = [[from, to, colour], ...] from the bottom up. */
function scatter(k, w, h, t, x, y, z, o, bands) {
  const at = (s) => (u, v) => {
    const a = u * 2 - 1, b = v * 2 - 1, f = (1 - a ** 4) ** .5 * (1 - b ** 4) ** .5, dent = .022 * Math.exp(-(a * a * 5 + (b - 1) ** 2 * 4)) * h / .36;
    return [s * a * w / 2 * (1 - .07 * (1 - b * b)), h / 2 + b * h / 2 * (1 - .06 * (1 - a * a)) - dent, s * f * (t / 2 - dent * .7 + S(a * 6 + b * 3) * .004)];
  };
  k.tilt(x, y, z, o.rx || 0, o.ry || 0, o.rz || 0, (k) => {
    for (const s of [1, -1]) for (const [p, q, c] of bands) { const f = at(s); k.add(surf((u, v) => f((1 + C(u * PI)) / 2, p + v * (q - p)), 14, Math.max(1, Math.round((q - p) * 14))), c, "fabric", 0, 0, 0, { grain: 0 }); }
    const f = at(1), edge = []; for (const [a, b, c, d] of [[0, 0, 1, 0], [1, 0, 1, 1], [1, 1, 0, 1], [0, 1, 0, 0]]) for (let i = 0; i < 8; i++) edge.push(f(a + (c - a) * i / 8, b + (d - b) * i / 8)); cord(k, edge, .0055, tone(bands[0][2], -.08), "cloth", { closed: true });
  });
}
/** A rectangular basket woven from cane, with two handles and a folded blanket in it. */
function basket(k, w, h, d, x, y, z) {
  k.at(x, y, z, 0, (k) => {
    bar(k, w - .03, h * .7, d - .03, 0, .004, 0, "#5f452b", "straw"); const n = 9, r = h / n / 2;
    for (let i = 0; i < n; i++) { const g = 1 + i / n * .05; cord(k, rim(w / 2 * g - r, d / 2 * g - r, .035, 3).map(([a, b], j) => [a + (((i + j) % 2) - .5) * .003, r + i * 2 * r, b + (((i + j) % 2) - .5) * .003]), r * 1.06, tone("#b08a58", (i % 2 - .5) * .05), "straw", { closed: true, up: [0, 1, 0] }); }
    for (const s of [-1, 1]) k.tube([[-.04, h - .02, s * d * .53], [-.035, h + .022, s * d * .54], [.035, h + .022, s * d * .54], [.04, h - .02, s * d * .53]], .007, "#8d6a40", "straw", { n: 10, m: 6 });
    k.cushion(w - .05, .07, d - .05, 0, h * .7, 0, "#8a9a8e", "fabric", { r: .025, piping: false });
  });
}

export const lounge = {
  sofa(k) {
    sofa(k, { body: "#8f5b3a", dark: "#774a2f", cushion: "#9b6643", fin: "leather", leg: "#3a281b" });
    scatter(k, .4, .36, .17, .39, .465, .5, { rx: -.27, ry: .2, rz: .05 }, [[0, 1, "#cc9f45"]]);
    const b = "#54789a", w = "#e4dccb"; scatter(k, .4, .36, .17, 2.6, .465, .5, { rx: -.27, ry: -.24, rz: -.07 }, [[0, .2, b], [.2, .26, w], [.26, .34, b], [.34, .66, w], [.66, .74, b], [.74, .8, w], [.8, 1, b]]);
  },
  coffeeTable(k) {
    const wood = "#7d5535", y = .46, plate = (a, b, c) => rim(a, b, c, 5).map(([p, q]) => [p, q]);
    k.slab(plate(1.244, .364, .07), .034, 1.5, y - .017, .5, wood, "wood", { rx: PI / 2, b: .006 }); k.slab(plate(1.215, .335, .06), .016, 1.5, y - .041, .5, tone(wood, -.05), "wood", { rx: PI / 2, b: .003 });
    for (const s of [-1, 1]) { k.box(2.06, .05, .022, 1.5, y - .098, .5 + s * .255, tone(wood, -.03), "wood", { r: .004 }); k.box(.022, .05, .49, 1.5 + s * 1.03, y - .098, .5, tone(wood, -.03), "wood", { r: .004 }); }
    for (const a of [-1, 1]) for (const b of [-1, 1]) { // turned legs that spread, with brass shoes
      const h = .41, out = .05, l = Math.hypot(h, out * 1.414), o = { n: 16, ry: Math.atan2(-a, -b), rx: Math.atan2(out * 1.414, h) }, x = 1.5 + a * 1.1, z = .5 + b * .29;
      k.lathe([[.0135, .05], [.0155, .06], [.0285, l * .8], [.029, l * .93], [.026, l]], x, .003, z, tone(wood, -.02), "wood", o); k.lathe([[0, 0], [.012, 0], [.013, .004], [.0155, .052], [.0145, .055]], x, .003, z, "#b8935a", "brass", o);
    }
    for (const s of [-1, 1]) k.box(.03, .024, .56, 1.5 + s * 1.066, .148, .5, tone(wood, -.05), "wood", { r: .005 }); for (let i = 0; i < 6; i++) k.box(2.2, .014, .062, 1.5, .173, .5 + (i - 2.5) * .088, tone(wood, (i * 7 % 3 - 1) * .014), "wood", { r: .004 }); // slatted shelf
    k.tilt(.92, y + .002, .5, 0, .16, 0, (k) => { k.box(.34, .012, .26, 0, 0, 0, "#ece6d8", "paper", { r: .003 }); k.box(.342, .003, .262, 0, .0125, 0, "#3f6b73", "satin", { r: .001 }); });
    k.tilt(.94, y + .0185, .49, 0, -.07, 0, (k) => { k.box(.3, .011, .23, 0, 0, 0, "#ece6d8", "paper", { r: .003 }); lit(k, .302, .232, 0, -.1035, 0, (g, w, h) => { g.fillStyle = "#c65a3e"; g.fillRect(0, 0, w, h); g.fillStyle = "#e9c98f"; g.beginPath(); g.arc(w * .62, h * .58, h * .24, 0, 7); g.fill(); g.fillStyle = "#2f4a4f"; g.beginPath(); g.moveTo(0, h); g.lineTo(0, h * .8); g.lineTo(w * .3, h * .62); g.lineTo(w * .55, h * .84); g.lineTo(w * .78, h * .7); g.lineTo(w, h * .86); g.lineTo(w, h); g.fill(); g.fillStyle = "#f8f3e6"; g.font = `700 ${h * .2}px "IBM Plex Sans", system-ui, sans-serif`; g.textBaseline = "top"; g.fillText("ROOMS", w * .06, h * .07); g.fillRect(w * .06, h * .3, w * .3, h * .02); }, { rx: -PI / 2, px: 420, rough: .35 }); });
    k.lathe(crisp([[0, 0], [.066, 0], [.068, .003], [.066, .007], [0, .007]], .002), 1.82, y, .56, "#a67c52", "straw", { n: 24 }); mug(k, 1.82, y + .0075, .56, "#ddd8cc", { a: -.5 });
    plant(k, 2.3, .46, false, { y, s: .42, pot: "#d6d0c2" });
    let yy = .1875; for (const [w, d, c, a, n] of [[.045, .23, "#33618f", .05, .5], [.036, .21, "#d2a64e", -.08, .84], [.028, .19, "#e7dec9", .13, .2]]) { k.tilt(1.2, yy + w / 2, .66, 0, a, PI / 2, (k) => k.at(0, -.15, 0, 0, (k) => book(k, w - .001, .3, d, c, n))); yy += w; }
  },
  bookshelf(k) {
    shelfUnit(k, { wood: "#7a5233" });
    books(k, .115, .885, 1.42, .4, .32, 3); books(k, .115, .62, .98, .4, .32, 21); plant(k, .75, .4, false, { y: .98, s: .42, pot: "#dcd5c6" }); books(k, .115, .885, .54, .4, .33, 47); books(k, .115, .52, .1, .4, .33, 71);
    basket(k, .3, .2, .3, .715, .1, .42);
  },
  lamp(k) {
    k.at(.5, 0, .5, 0, (k) => {
      const brass = "#b3935c", linen = "#efdbb0", H = .36, r0 = .298, r1 = .212, y = 1.44, at = (t) => r0 + (r1 - r0) * t, warm = { n: 40, glow: .5 };
      k.lathe(crisp([[0, 0], [.196, 0], [.2, .005], [.2, .018], [.192, .026], [.06, .034], [.03, .04], [.022, .052], [0, .052]]), 0, 0, 0, "#35363b", "paint", { n: 40 });
      k.lathe([[.022, 0], [.022, .012], [.0135, .02], [.0125, .03]], 0, .05, 0, brass, "brass", { n: 18 }); k.cyl(.0115, .0115, 1.44, 0, .06, 0, brass, "brass", { n: 16, r: .002 }); for (const h of [.62, 1.1]) k.lathe([[.0115, 0], [.0155, .003], [.0155, .02], [.0115, .023]], 0, h, 0, tone(brass, -.05), "brass", { n: 16 });
      k.lathe([[r0, 0], [at(.25), H * .25], [at(.5), H * .5], [at(.75), H * .75], [r1, H], [r1 - .005, H], [at(.5) - .005, H * .5], [r0 - .005, 0], [r0, 0]], 0, y, 0, linen, "cloth", warm); // linen, both sides
      for (const t of [.012, .988]) k.lathe([[at(t) - .008, -.009], [at(t) + .0025, -.009], [at(t) + .002, .009], [at(t) - .008, .009], [at(t) - .008, -.009]], 0, y + H * t, 0, tone(linen, -.07), "cloth", { ...warm, glow: .2 }); // tape on the rims
      cord(k, [[r0 * S(.7) + .002, y + .012, r0 * C(.7) + .002], [r1 * S(.7) + .002, y + H - .012, r1 * C(.7) + .002]], .0028, tone(linen, -.13), "cloth"); // where the linen is sewn up
      for (let i = 0; i < 3; i++) { const a = i / 3 * PI * 2; k.rod([S(a) * .02, y + H - .05, C(a) * .02], [S(a) * (r1 - .008), y + H - .014, C(a) * (r1 - .008)], .0032, brass, "brass", { m: 5, open: true }); } k.torus(.02, .004, 0, y + H - .05, 0, brass, "brass", { n: 16, m: 6, rx: PI / 2 }); k.cyl(.005, .005, .3, 0, y + .02, 0, brass, "brass", { n: 8 }); k.lathe([[0, 0], [.009, .002], [.011, .012], [.006, .022], [0, .025]], 0, y + H - .044, 0, brass, "brass", { n: 12 });
      k.cyl(.02, .022, .07, 0, 1.49, 0, "#2c2c30", "plastic", { n: 14 }); k.ball(.046, 0, 1.6, 0, "#fff0cc", "glow", { n: 14 });
      for (let i = 0; i < 9; i++) k.ball(.0036, .05, 1.47 - i * .0125, .03, brass, "brass", { n: 5 }); k.lathe([[0, 0], [.007, .003], [.0085, .012], [.003, .024], [0, .026]], .05, 1.335, .03, brass, "brass", { n: 10 }); k.rod([0, 1.488, 0], [.05, 1.475, .03], .003, brass, "brass", { m: 5 });
      k.tube([[0, .012, -.195], [.03, .0055, -.25], [.12, .0055, -.31], [.24, .0055, -.33], [.34, .0055, -.4], [.36, .0055, -.47]], .0052, "#2b2a2b", "plastic", { n: 24, m: 6 }); k.box(.075, .02, .036, .13, .001, -.312, "#2b2a2b", "plastic", { r: .008, ry: .28 }); // cable with a foot switch
      k.lamp(0, 1.5, .1, "#ffdca0", 1.2);
    });
  },
  plant(k, o = {}) { const big = (o.v || 1) !== 1; plant(k, .5, .5, big, { ry: o.seed || 0, s: big ? 1.15 : 1.1 }); },
};
