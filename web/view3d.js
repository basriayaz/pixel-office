// Switches between the pixel office and its 3D version, and hands out 3D pictures of people, furniture and offices while it is on.
// The 3D code (web/office3d/, web/vendor/three.js) is only fetched when somebody asks for it; the choice is kept per browser (?view=3d / ?view=2d wins).
(() => {
  const KEY = "po.view", q = new URLSearchParams(location.search).get("view");
  let want = q === "3d" || q === "2d" ? q : null;
  try { if (want) localStorage.setItem(KEY, want); else want = localStorage.getItem(KEY); } catch {}
  let on = false, studio = null, view = null, busy = null;

  // ---------- pictures ----------
  // Every picture handed out is remembered with what it shows, so the ones on the page can be exchanged when the version changes.
  const flat = { portraitOf: window.portraitOf, renderThemePreview: window.renderThemePreview, renderItemThumb: window.renderItemThumb }, known = new Map();
  const note = (url, name, args) => { if (url && !known.has(url)) { known.set(url, { name, args }); if (known.size > 1500) known.delete(known.keys().next().value); } return url; };
  const put = (from, to) => { for (const img of document.querySelectorAll("img")) if (img.src === from) img.src = to; };
  const make = (name, args, swap) => {
    const plain = () => note(flat[name](...args), name, args);
    if (!on || !studio) return plain();
    const ready = name === "portraitOf" ? studio.portrait(...args) : studio.cached(name, args); if (ready) return note(ready, name, args);
    const old = plain(); // not ready yet: the pixel picture stands in for a moment
    studio.later(name, args, (url) => { note(url, name, args); if (!on) return; if (name === "renderThemePreview") forgetThemes(); put(old, url); if (swap) swap(url); });
    return old;
  };
  for (const name of Object.keys(flat)) if (flat[name]) window[name] = (...args) => make(name, args);
  const forgetThemes = () => { if (typeof themePreviews !== "undefined") for (const k of Object.keys(themePreviews)) delete themePreviews[k]; };
  function exchange() {
    forgetThemes();
    for (const img of document.querySelectorAll('img[src^="data:"]')) { const k = known.get(img.src); if (k) img.src = make(k.name, k.args, (url) => { img.src = url; }); }
  }

  // ---------- the live figure of the character editor ----------
  let cast = null;
  window.charPreview = (host, e) => { cast = { host, e }; if (on && studio) studio.live(host.querySelector(".ce-stage"), e); };

  // ---------- on / off ----------
  const btn = () => document.getElementById("btnView");
  const paint = () => {
    const b = btn(); if (!b) return;
    b.innerHTML = `<span>${on ? "▦" : "🧊"}</span> <span>${on ? "2D" : "3D"}</span>`; b.title = t(on ? "ui.view3d.to2d" : "ui.view3d.to3d"); b.setAttribute("aria-label", b.title); b.setAttribute("aria-pressed", on ? "true" : "false");
    if (busy) b.setAttribute("aria-busy", "true"); else b.removeAttribute("aria-busy");
  };
  async function turnOn(asked) {
    if (on || busy) return busy;
    busy = (async () => {
      if (asked && typeof toast === "function") toast(t("ui.view3d.loading"));
      const S = await import("./office3d/studio.js"); studio ||= await S.createStudio();
      if (typeof office !== "undefined") { const M = await import("./office3d/view.js"); view ||= await M.View3D.create(office); view.enable(); }
      on = true; document.body.classList.add("pics-3d"); exchange(); if (cast) window.charPreview(cast.host, cast.e); document.dispatchEvent(new Event("office3d"));
      if (asked && view && typeof toast === "function") toast(t("ui.view3d.hint"));
    })().catch((err) => { console.error("[3d]", err); if (view) view.disable(); on = false; try { localStorage.removeItem(KEY); } catch {} if (typeof toast === "function") toast(t("ui.view3d.failed", { message: err.message || err })); });
    paint(); await busy; busy = null; paint();
  }
  function turnOff() { if (!on) return; on = false; if (view) view.disable(); if (studio) studio.rest(); document.body.classList.remove("pics-3d"); exchange(); paint(); }
  const set = (mode) => { try { localStorage.setItem(KEY, mode); } catch {} return mode === "3d" ? turnOn(true) : turnOff(); };
  window.officeView = { set, toggle: () => set(on ? "2d" : "3d"), get on() { return on; }, get view() { return view; }, get busy() { return !!busy; } };

  document.addEventListener("DOMContentLoaded", () => {
    const b = btn(); if (b) b.onclick = () => { if (!busy) window.officeView.toggle(); };
    const pad = document.getElementById("camPad"); if (pad) pad.onclick = (ev) => { const k = ev.target.closest("[data-cam]")?.dataset.cam; if (!k || !view) return; if (k === "left") view.turn(Math.PI / 6); else if (k === "right") view.turn(-Math.PI / 6); else if (k === "in") view.zoom(1.35); else if (k === "out") view.zoom(1 / 1.35); else view.resetCam(); };
    paint(); if (want === "3d") turnOn(false);
  });
})();
