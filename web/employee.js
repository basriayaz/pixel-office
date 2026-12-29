const qs = new URLSearchParams(location.search);
const id = qs.get("id");
const officeId = qs.get("office") || PO.defaultOffice;
const API = `/api/offices/${encodeURIComponent(officeId)}`;
if (!id) location.href = "/";
let detail = null;
let editor = null;
let look = null;
let editingSkill = null;
const settings = { model: "", effort: "", perm: "default" };

for (const b of document.querySelectorAll("#tabs button")) {
  b.onclick = () => {
    document.querySelectorAll("#tabs button").forEach((x) => x.classList.toggle("on", x === b));
    document.querySelectorAll(".tab").forEach((tab) => (tab.hidden = tab.dataset.tab !== b.dataset.tab));
    history.replaceState(null, "", `#${b.dataset.tab}`);
  };
}
$("goLook").onclick = () => { document.querySelector('#tabs button[data-tab="profile"]').click(); $("editor").scrollIntoView({ block: "center", behavior: "smooth" }); };
if (location.hash) document.querySelector(`#tabs button[data-tab="${location.hash.slice(1)}"]`)?.click();
$("fireHint").innerHTML = t("ui.profile.fireHint", { archive: "_archive" });
resetSkillForm();

async function load() {
  detail = await api("GET", `${API}/employees/${encodeURIComponent(id)}/detail`);
  renderHead();
  if (!editor) {
    editor = new CharEditor($("editor"), detail.look, (l) => { look = l; });
    $("fName").value = detail.name;
    $("fRole").value = detail.role;
    $("fPrompt").value = detail.prompt;
    settings.model = detail.configuredModel ?? "";
    settings.effort = detail.effort ?? "";
    settings.perm = detail.permissionMode;
    buildChoiceCards($("fModel"), [{ value: "", name: t("ui.profile.modelDefault"), desc: t("ui.profile.modelDefaultDesc"), tag: "" }, ...modelItems(), ...(settings.model && !modelItems().some((m) => m.value === settings.model) ? [{ value: settings.model, name: modelName(settings.model), desc: "", tag: "" }] : [])], settings.model, (v) => { settings.model = v; codexHint(); });
    codexHint();
    buildSegment($("fEffort"), [{ value: "", name: t("ui.profile.effortDefault") }, ...effortItems()], settings.effort, (v) => { settings.effort = v; $("effortHint").textContent = EFFORT_INFO[v]?.desc || ""; });
    $("effortHint").textContent = EFFORT_INFO[settings.effort]?.desc || "";
    buildChoiceCards($("fPerm"), permItems(), settings.perm, (v) => { settings.perm = v; });
    $("fRefresh").value = detail.refreshHours;
    $("fAutoRefresh").checked = !!detail.autoRefresh;
    $("fRefreshField").classList.toggle("dim", !detail.autoRefresh);
    $("fAutoRefresh").onchange = () => $("fRefreshField").classList.toggle("dim", !$("fAutoRefresh").checked);
    $("fManager").checked = !!detail.manager;
    $("fManagerInfo").textContent = detail.currentManager ? t("ui.profile.managerTakeover", { name: detail.currentManager }) : "";
    $("fWorktree").checked = !!detail.worktree;
    $("fWorktreeInfo").textContent = detail.worktree ? `${detail.branch} · ${detail.workdir}` : "";
    $("fDiffBox").hidden = !detail.worktree;
    $("fDiffBtn").onclick = async () => {
      const out = $("fDiffOut");
      try {
        const d = await api("GET", `${API}/employees/${encodeURIComponent(id)}/diff`);
        const parts = [d.stat || t("ui.profile.diffEmpty")];
        if (d.untracked?.length) parts.push(t("ui.profile.diffUntracked") + "\n" + d.untracked.join("\n"));
        if (d.patch) parts.push(d.patch);
        if (d.truncated) parts.push(t("ui.profile.diffTruncated"));
        out.textContent = parts.join("\n\n");
      } catch (err) { out.textContent = err.message; }
      out.hidden = false;
    };
    $("fCwd").value = detail.cwd === detail.officeCwd ? "" : detail.cwd;
    attachFolderPicker($("fCwd"));
  }
  $("memory").value = detail.memory;
  $("memPath").textContent = detail.memoryFile || "";
  $("skillsPath").textContent = detail.skillsDir || "";
  $("refreshInfo").textContent = detail.lastRefresh ? t("ui.profile.lastRefresh", { date: fmtDate(detail.lastRefresh) }) : t("ui.profile.neverRefreshed");
  renderSkills();
  $("chromeOn").checked = !!detail.chrome;
  $("chromeOn").onchange = async (ev) => {
    const r = await api("PUT", `${API}/employees/${encodeURIComponent(id)}/chrome`, { on: ev.target.checked });
    detail.chrome = r.on;
    toast(t(r.applies === "next" ? "ui.profile.connectorsNext" : "ui.profile.connectorsSaved"));
  };
  renderConnectors();
  renderIntegrations();
  renderRecent();
}

function renderHead() {
  setTabTitle({ prefix: detail.name, office: detail.officeName });
  $("crumb").textContent = PO.multiOffice ? `${detail.officeName} · ${detail.name}` : detail.name;
  $("chatLink").href = `/?office=${encodeURIComponent(officeId)}&open=${encodeURIComponent(id)}`;
  $("bigPortrait").src = portraitOf(detail, 5, true);
  $("pName").textContent = detail.name;
  $("pRole").textContent = detail.role;
  const st = $("pStatus");
  st.className = "chip " + detail.status;
  st.textContent = STATUS_T[detail.status] || detail.status;
  const days = daysSince(detail.hired);
  $("pMeta").innerHTML = [
    detail.hired ? `${t("ui.profile.hiredOn", { date: new Date(detail.hired).toLocaleDateString(LOCALE_TAG) })} (${days === 0 ? t("ui.profile.startedToday") : t("ui.profile.withUs", { n: days })})` : "",
    `${t("ui.profile.workdir")} <code>${escapeHtml(detail.workdir || detail.cwd)}</code>`,
  ].filter(Boolean).join("<br>");
  const model = detail.model || detail.configuredModel;
  $("pBadges").innerHTML = [
    `<span class="badge"${model ? ` title="${escapeHtml(model)}"` : ""}>${escapeHtml(model ? modelName(model) : t("ui.profile.defaultModel"))}</span>`,
    detail.effort ? `<span class="badge">${escapeHtml(t("ui.profile.effortBadge", { v: effortName(detail.effort) }))}</span>` : "",
    `<span class="badge">${escapeHtml(PERM_INFO[detail.permissionMode]?.name || detail.permissionMode)}</span>`,
    detail.skills.length ? `<span class="badge">${escapeHtml(t("ui.profile.skillsBadge", { n: detail.skills.length }))}</span>` : "",
  ].join("");
  $("pStats").innerHTML = `
    <div><b>${detail.stats.tasks}</b><span>${t("ui.profile.stats.tasks")}</span></div>
    <div><b>${detail.stats.messages}</b><span>${t("ui.profile.stats.messages")}</span></div>
    <div><b>$${(detail.cost || 0).toFixed(2)}</b><span>${t("ui.profile.stats.cost")}</span></div>
    <div><b>${detail.stats.lastActivity ? new Date(detail.stats.lastActivity).toLocaleDateString(LOCALE_TAG) : "—"}</b><span>${t("ui.profile.stats.last")}</span></div>`;
}

// A Codex model cannot stop and ask: the permission choice becomes the fence it works inside.
function codexHint() { $("codexPermHint").hidden = !(PO.extraModels || []).some((m) => m.id === settings.model); }

// claude.ai connectors: all come along by default; each switch keeps one out of this employee's sessions.
let connectors = null;
async function saveConnectors(off) {
  const r = await api("PUT", `${API}/employees/${encodeURIComponent(id)}/connectors`, { off });
  detail.connectorsOff = r.off;
  renderConnectors();
  toast(t(r.applies === "next" ? "ui.profile.connectorsNext" : "ui.profile.connectorsSaved"));
}
async function renderConnectors() {
  const host = $("connectorList");
  if (!connectors) {
    host.innerHTML = `<div role="status" aria-busy="true" aria-label="${escapeHtml(t("ui.profile.connectorsLoading"))}"><div class="skeleton"></div><div class="skeleton"></div><div class="skeleton"></div></div>`;
    try { connectors = await api("GET", `${API}/connectors`); } catch { connectors = []; }
  }
  const off = new Set(detail.connectorsOff || []);
  // a connector that was switched off stays listed even when the account no longer reports it
  const rows = [...connectors, ...[...off].filter((n) => !connectors.some((c) => c.name === n)).map((name) => ({ name, status: "unknown", tools: null }))];
  host.innerHTML = rows.length ? "" : `<div class="muted">${t("ui.profile.connectorsNone")}</div>`;
  $("connectorsAllOff").hidden = $("connectorsAllOn").hidden = !rows.length;
  for (const c of rows) {
    const row = document.createElement("label");
    row.className = "skill";
    row.style.cursor = "pointer";
    const state = c.status === "connected" ? t("ui.profile.connectorTools", { n: c.tools ?? 0 }) : t(c.status === "needs-auth" ? "ui.profile.connectorNeedsAuth" : "ui.profile.connectorOffline");
    row.innerHTML = `<div><b>${escapeHtml(c.name.replace(/^claude\.ai /, ""))}</b><div class="muted">${escapeHtml(state)}</div></div><input type="checkbox" style="width:auto;accent-color:var(--accent)"${off.has(c.name) ? "" : " checked"} />`;
    row.querySelector("input").onchange = (ev) => { const next = new Set(off); if (ev.target.checked) next.delete(c.name); else next.add(c.name); saveConnectors([...next]); };
    host.appendChild(row);
  }
  $("connectorsAllOff").onclick = () => saveConnectors(rows.map((c) => c.name));
  $("connectorsAllOn").onclick = () => saveConnectors([]);
}

// Integrations (Settings → Integrations): the catalogue servers the boss added; each switch gives this employee one. None by default.
let integrations = null;
async function saveIntegrations(ids) {
  const r = await api("PUT", `${API}/employees/${encodeURIComponent(id)}/integrations`, { ids });
  detail.integrations = r.ids;
  renderIntegrations();
  toast(t(r.applies === "next" ? "ui.profile.connectorsNext" : "ui.profile.connectorsSaved"));
}
async function renderIntegrations() {
  const host = $("integrationList");
  if (!integrations) { try { integrations = (await api("GET", "/api/integrations")).integrations; } catch { integrations = []; } }
  const on = new Set(detail.integrations || []);
  const rows = integrations.filter((x) => x.added || on.has(x.id));
  host.innerHTML = "";
  $("integrationNone").hidden = rows.length > 0;
  for (const x of rows) {
    const row = document.createElement("label");
    row.className = "skill";
    row.style.cursor = "pointer";
    const tools = x.tools ? t("ui.integrations.toolsLine", { total: x.tools.total, read: x.tools.read, write: x.tools.write }) : "";
    const state = x.ok === false ? t("ui.integrations.err." + (["auth", "timeout", "offline", "reauth"].includes(String(x.error).split(":")[0]) ? String(x.error).split(":")[0] : "error"), { detail: "" }) : x.readOnly ? t("ui.integrations.readOnlyOn") : tools;
    row.innerHTML = `<div><b>${escapeHtml(x.name)}</b><div class="muted">${escapeHtml(state)}</div></div><input type="checkbox" style="width:auto;accent-color:var(--accent)" ${on.has(x.id) ? "checked" : ""} ${x.ok === false ? "" : ""}/>`;
    row.querySelector("input").onchange = (ev) => { const next = new Set(on); if (ev.target.checked) next.add(x.id); else next.delete(x.id); saveIntegrations([...next]); };
    host.appendChild(row);
  }
}

function renderSkills() {
  const host = $("skillList");
  host.innerHTML = detail.skills.length || detail.projectSkills?.length ? "" : `<div class="muted">${t("ui.profile.noSkills")}</div>`;
  // skills of the project the employee works in: loaded by Claude Code itself, shown read-only
  for (const s of detail.projectSkills || []) {
    const row = document.createElement("div");
    row.className = "skill";
    row.innerHTML = `<div><b>${escapeHtml(s.name)}</b> <span class="tag" title="${escapeHtml(s.dir)}">${escapeHtml(t("ui.profile.projectSkillTag"))}</span><div class="muted">${escapeHtml(s.description)}</div></div>`;
    host.appendChild(row);
  }
  if (detail.projectSkills?.length) { const note = document.createElement("div"); note.className = "muted"; note.textContent = t("ui.profile.projectSkillsHint"); host.appendChild(note); }
  for (const s of detail.skills) {
    const row = document.createElement("div");
    row.className = "skill";
    // a skill from the market keeps the files it came with: it is removed, not edited (edit a copy under another name instead)
    row.innerHTML = `<div><b>${escapeHtml(s.name)}</b>${s.source ? ` <a class="tag" href="/?skills=${encodeURIComponent(s.source.id)}" title="${escapeHtml(s.source.repo)}@${escapeHtml(s.source.sha.slice(0, 7))}">${escapeHtml(t("ui.skills.source"))} · ${escapeHtml(s.source.vendor)}</a>` : ""}<div class="muted">${escapeHtml(s.description)}</div></div>
      <div class="skill-actions">${s.source ? "" : `<button class="btn small" data-act="edit">${t("ui.profile.edit")}</button>`}<button class="btn small danger" data-act="del">${t("ui.profile.delete")}</button></div>`;
    if (!s.source) row.querySelector('[data-act="edit"]').onclick = async () => {
      const full = await api("GET", `${API}/employees/${encodeURIComponent(id)}/skills/${encodeURIComponent(s.name)}`);
      editingSkill = s.name;
      $("skillFormTitle").textContent = t("ui.profile.editSkill", { name: s.name });
      $("sName").value = full.name; $("sName").disabled = true;
      $("sDesc").value = full.description; $("sBody").value = full.body;
      $("skillSave").textContent = t("ui.profile.save"); $("skillCancel").hidden = false;
      $("sDesc").focus();
    };
    row.querySelector('[data-act="del"]').onclick = async () => {
      const btn = row.querySelector('[data-act="del"]');
      if (row.dataset.armed !== "1") { row.dataset.armed = "1"; btn.textContent = t("ui.profile.sure"); setTimeout(() => { row.dataset.armed = ""; btn.textContent = t("ui.profile.delete"); }, 3000); return; }
      await api("DELETE", `${API}/employees/${encodeURIComponent(id)}/skills/${encodeURIComponent(s.name)}`);
      toast(t("ui.profile.skillDeleted"));
      load();
    };
    host.appendChild(row);
  }
}

function resetSkillForm() {
  editingSkill = null;
  $("skillFormTitle").textContent = t("ui.profile.newSkill");
  $("sName").value = ""; $("sName").disabled = false; $("sDesc").value = ""; $("sBody").value = "";
  $("skillSave").textContent = t("ui.profile.add"); $("skillCancel").hidden = true;
}
$("skillCancel").onclick = resetSkillForm;
$("skillForm").onsubmit = async (ev) => {
  ev.preventDefault();
  try {
    await api("POST", `${API}/employees/${encodeURIComponent(id)}/skills`, { name: editingSkill || $("sName").value, description: $("sDesc").value, body: $("sBody").value });
    toast(editingSkill ? t("ui.profile.skillSaved") : t("ui.profile.skillAdded"));
    resetSkillForm();
    load();
  } catch (err) { toast(t("ui.profile.error", { message: err.message })); }
};

function renderRecent() {
  const host = $("recent");
  host.innerHTML = detail.recent.length ? "" : `<div class="muted">${t("ui.profile.noHistory")}</div>`;
  const who = { user: t("ui.profile.you"), assistant: detail.name, activity: t("ui.profile.action"), system: t("ui.profile.system"), auto: t("ui.profile.auto"), colleague: t("ui.profile.colleague") };
  for (const m of [...detail.recent].reverse()) {
    const row = document.createElement("div");
    row.className = "recent-row " + m.role;
    row.innerHTML = `<div class="recent-meta">${escapeHtml(who[m.role] || m.role)} · ${fmtDate(m.ts)}</div><div class="recent-text">${escapeHtml(String(m.text ?? "").slice(0, 600))}</div>`;
    host.appendChild(row);
  }
}

$("saveProfile").onclick = async () => {
  try {
    await api("PUT", `${API}/employees/${encodeURIComponent(id)}`, { name: $("fName").value, role: $("fRole").value, prompt: $("fPrompt").value, look, color: look?.top });
    toast(t("ui.profile.profileSaved"));
    load();
  } catch (err) { toast(t("ui.profile.error", { message: err.message })); }
};

$("saveSettings").onclick = async () => {
  try {
    await api("PUT", `${API}/employees/${encodeURIComponent(id)}`, { model: settings.model, effort: settings.effort, permissionMode: settings.perm, refreshHours: Number($("fRefresh").value), autoRefresh: $("fAutoRefresh").checked, cwd: $("fCwd").value.trim(), manager: $("fManager").checked, worktree: $("fWorktree").checked });
    toast(t("ui.profile.settingsSaved"));
    load();
  } catch (err) { toast(t("ui.profile.error", { message: err.message })); }
};

$("saveMemory").onclick = async () => {
  try {
    await api("PUT", `${API}/employees/${encodeURIComponent(id)}/memory`, { text: $("memory").value });
    toast(t("ui.profile.memorySaved"));
  } catch (err) { toast(t("ui.profile.error", { message: err.message })); }
};

$("refreshBtn").onclick = async () => {
  try {
    await api("POST", `${API}/employees/${encodeURIComponent(id)}/refresh`);
    toast(t("ui.profile.refreshing", { name: detail.name }));
    setTimeout(load, 1500);
  } catch (err) { toast(t("ui.profile.error", { message: err.message })); }
};

$("fireConfirm").oninput = () => { $("fireBtn").disabled = !sameName($("fireConfirm").value, detail?.name); }; // İsmail = ismail, Işık = ışık
$("fireBtn").onclick = async () => {
  try {
    await api("DELETE", `${API}/employees/${encodeURIComponent(id)}`);
    location.href = `/?office=${encodeURIComponent(officeId)}`;
  } catch (err) { toast(t("ui.profile.error", { message: err.message })); }
};

load().catch((err) => { toast(t("ui.profile.loadError", { message: err.message })); });
setInterval(() => { if (document.visibilityState === "visible") api("GET", `${API}/employees/${encodeURIComponent(id)}/detail`).then((d) => { detail = d; renderHead(); }).catch(() => {}); }, 8000);
