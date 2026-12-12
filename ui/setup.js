/* GRIT AI Office — first-run setup screens. Shown on the first open (until finished or skipped), and any time from
   Settings › Run setup again. Every download starts only when the owner presses its button. */
(function () {
  "use strict";
  let step = 0, st = null, adv = null, poll = null;
  const v = {};  // what the screens collect
  const STEPS = ["Welcome", "AI engine", "Your office", "Look", "Folders", "Your brand", "Video maker", "Your team"];
  const el = () => document.getElementById("setup");
  const $s = (q) => el().querySelector(q);
  const $$s = (q) => [...el().querySelectorAll(q)];
  const bar = (p) => `<div class="su-bar"><i style="width:${Math.max(2, Math.min(100, p || 0))}%"></i></div>`;

  async function refresh() {
    st = await api("/api/setup/status").catch(() => st);
    return st;
  }
  function stopPoll() { if (poll) clearInterval(poll); poll = null; }
  function watch(fn, ms = 1500) { stopPoll(); poll = setInterval(fn, ms); }

  function open(at) {
    if (el()) return;
    step = Math.max(0, Math.min(STEPS.length - 1, +at || 0));
    const d = document.createElement("div");
    d.id = "setup";
    document.body.appendChild(d);
    v.office_name = (S.settings.office_name || "").replace(/^My AI Office$/, "");
    v.user_name = S.settings.user_name || "";
    v.business = S.settings.business || "";
    draw();
  }
  function close() { stopPoll(); el() && el().remove(); }

  async function finish() {
    stopPoll();
    S.settings.setup_done = true;  // close first: the office never reopens setup by itself once it's finished or skipped
    close();
    await api("/api/setup/finish", { settings: {} }).catch(() => toast("Couldn't save that setup is done. It may show again next time."));
    await load();
  }

  function frame(body, opts = {}) {
    el().innerHTML = `<div class="su-card">
      <div class="su-head"><div class="su-brand"><span class="logo"><img src="/ui/logo-g.png" alt=""></span><b>GRIT AI Office</b></div>
        ${step ? `<button class="su-skip" id="suSkip">Skip setup</button>` : ""}</div>
      <div class="su-steps">${STEPS.map((n, i) => `<span class="${i === step ? "on" : i < step ? "done" : ""}"></span>`).join("")}</div>
      <div class="su-body">${body}</div>
      <div class="su-foot">${step ? `<button class="pill-btn" id="suBack">Back</button>` : "<span></span>"}
        <button class="pill-btn accent" id="suNext" ${opts.block ? "disabled" : ""}>${opts.next || "Continue"}</button></div></div>`;
    if ($s("#suBack")) $s("#suBack").onclick = () => { stopPoll(); step--; draw(); };
    if ($s("#suSkip")) $s("#suSkip").onclick = async () => {
      if (await ask({ text: "Skip setup? You can run it again any time from Settings.", ok: "Skip setup" })) finish();
    };
    const next = $s("#suNext");
    next.onclick = async () => {  // one press moves one step: the button locks while the screen saves and the next one loads
      if (next.dataset.busy) return;
      next.dataset.busy = "1"; next.disabled = true;
      const label = next.textContent; next.textContent = opts.onNext ? "Saving…" : "One moment…";
      let ok = true;
      try { ok = !opts.onNext || (await opts.onNext()) !== false; } catch (e) { toast(e.message || "Something went wrong. Try again."); ok = false; }
      if (!ok) { delete next.dataset.busy; next.disabled = false; next.textContent = label; return; }
      stopPoll(); step++; draw();
    };
  }

  async function draw() {
    if (step >= STEPS.length) return done();
    return [welcome, engine, office, look, folders, brand, videoMaker, team][step]();
  }

  // 0 ─ welcome
  function welcome() {
    frame(`<h1>Your own AI office, on this computer.</h1>
      <p class="su-lead">A team of AI people that research, write, make spreadsheets and turn an idea into a finished video, using an AI model that runs privately on your computer.</p>
      <ul class="su-list"><li>✓ Set up the free AI engine and the best model for this computer</li><li>✓ Name your office and pick its look</li>
        <li>✓ Tell the team about your business</li><li>✓ Get the video maker ready</li></ul>
      <p class="su-hint">About 10 minutes, most of it downloading. Nothing downloads until you press a button.</p>`, { next: "Start setup" });
  }

  // 1 ─ the AI engine and model
  async function engine() {
    frame(`<h2>The AI engine</h2><p class="su-lead">Checking this computer…</p><div class="su-bar busy"><i></i></div>`, { block: true });
    const limit = (p, ms) => Promise.race([p, new Promise((r) => setTimeout(() => r(null), ms))]);
    const [, scan] = await Promise.all([refresh(), limit(api("/api/system?fresh=1").catch(() => null), 15000)]);
    adv = scan || adv;
    if (step !== 1) return;
    if (!st) {
      frame(`<h2>The AI engine</h2><div class="su-box"><b>Couldn't check this computer</b><p class="su-err">The office didn't answer. Press Try again.</p>
        <div class="su-row"><button class="pill-btn accent" id="suCheck">Try again</button></div></div>`, { block: true });
      $s("#suCheck").onclick = () => engine();
      return;
    }
    const o = st.ollama || {}, job = st.jobs.engine;
    const a = adv && adv.advice, rec = a && a.recommended, pulls = (adv && adv.pulls) || {};
    const have = st.models || [];
    const hw = adv && adv.scan ? `${esc(adv.scan.cpu?.model || adv.scan.cpu?.name || adv.scan.os?.name || "This computer")} · ${adv.scan.memory?.total_gb ?? "?"} GB memory` : "";
    let body = `<h2>The AI engine</h2><p class="su-lead">Your team thinks with a free AI model that runs on this computer. ${hw ? `<br><span class="su-hint">${hw}</span>` : ""}</p>`;
    if (!o.running) {
      body += `<div class="su-box"><b>1 · Install the AI engine</b><p>Ollama is the free app that runs AI models on your computer (from ollama.com).</p>
        ${job.status === "running" ? `${bar(job.percent)}<p class="su-hint">${esc(job.step)}</p>` : job.status === "error" ? `<p class="su-err">${esc(job.error)}</p>` : ""}
        <div class="su-row"><button class="pill-btn accent" id="suEngine" ${job.status === "running" ? "disabled" : ""}>${job.status === "error" ? "Try again" : o.installed ? "Start the AI engine" : "Install the AI engine"}</button>
        <button class="pill-btn" id="suCheck">Check again</button></div></div>`;
    } else {
      body += `<div class="su-box ok"><b>✓ The AI engine is running</b>${o.version ? ` <span class="su-hint">Ollama ${esc(o.version)}</span>` : ""}</div>`;
      const cards = [["Best for this computer", rec], ["Faster", a && a.lighter], ["Smarter", a && a.stronger]].filter(([, m]) => m);
      body += `<div class="su-box"><b>2 · Choose your AI model</b><div class="su-models">${cards.map(([lbl, m]) => {
        const p = pulls[m.tag] || {}, got = have.includes(m.tag);
        return `<div class="su-model ${S.settings.model === m.tag && got ? "on" : ""}"><small>${lbl}</small><b>${esc((m.family || m.tag) + (m.params_b ? " · " + m.params_b + "B" : ""))}</b>
          <span class="su-hint">${esc(m.tag)} · ${m.download_gb ?? "?"} GB download${m.fit ? " · runs " + esc(m.fit === "comfortable" ? "well" : m.fit) : ""}</span>
          ${p.status && !["success", "done"].includes(p.status) && !got ? `${bar(p.percent)}<span class="su-hint">${esc(p.error || p.status)}</span>` : ""}
          ${got ? `<button class="pill-btn ${S.settings.model === m.tag ? "" : "accent"}" data-use="${esc(m.tag)}">${S.settings.model === m.tag ? "✓ In use" : "Use this"}</button>`
            : `<button class="pill-btn accent" data-pull="${esc(m.tag)}" ${p.status && p.status !== "error" ? "disabled" : ""}>Download</button>`}</div>`;
      }).join("")}</div>
        ${have.length ? `<p class="su-hint">Already on this computer: ${have.map(esc).join(", ")}</p>` : ""}</div>`;
    }
    const ready = o.running && have.includes(S.settings.model);
    frame(body, { block: !ready, next: ready ? "Continue" : "Waiting for the AI model" });
    if ($s("#suEngine")) $s("#suEngine").onclick = async () => { await api("/api/setup/engine", {}); watch(engineTick); engineTick(); };
    if ($s("#suCheck")) $s("#suCheck").onclick = () => engine();
    $$s("[data-pull]").forEach((b) => b.onclick = async () => {
      b.disabled = true;
      try { await api("/api/models/pull", { name: b.dataset.pull }); watch(engineTick, 2000); } catch (e) { toast(e.message); b.disabled = false; }
    });
    $$s("[data-use]").forEach((b) => b.onclick = async () => { await api("/api/models/use", { name: b.dataset.use }); S.settings.model = b.dataset.use; engine(); });
    if (job.status === "running" || Object.values(pulls).some((p) => p.status && !["success", "done", "error"].includes(p.status))) watch(engineTick, 2000);
  }
  async function engineTick() {
    if (step !== 1) return stopPoll();
    const before = JSON.stringify([st && st.jobs.engine, st && st.models]);
    await refresh();
    const pulls = (await api("/api/models/pulls").catch(() => ({ pulls: {} }))).pulls || {};
    const finished = Object.entries(pulls).find(([t, p]) => ["success", "done"].includes(p.status) && !(st.models || []).includes(t));
    if (finished || JSON.stringify([st.jobs.engine, st.models]) !== before || Object.keys(pulls).length) {
      const fresh = Object.entries(pulls).find(([t, p]) => ["success", "done"].includes(p.status));
      if (fresh && !(st.models || []).includes(S.settings.model)) {  // the first model downloaded becomes the office's model
        await api("/api/models/use", { name: fresh[0] }).catch(() => {});
        S.settings.model = fresh[0];
      }
      stopPoll(); engine();
    }
  }

  // 2 ─ your office
  function office() {
    frame(`<h2>Your office</h2><p class="su-lead">This is what your team calls you and what's on your office wall.</p>
      <div class="field"><label>Office name</label><input id="suOffice" value="${esc(v.office_name)}" placeholder="e.g. Sunny Bakes Studio"></div>
      <div class="field"><label>Your name</label><input id="suName" value="${esc(v.user_name)}" placeholder="What the team calls you"></div>
      <div class="field"><label>About your work</label><textarea id="suAbout" rows="3" placeholder="e.g. I run a small bakery in Dubai and post daily on Instagram and YouTube.">${esc(v.business)}</textarea></div>`,
    { onNext: async () => {
      v.office_name = $s("#suOffice").value.trim(); v.user_name = $s("#suName").value.trim(); v.business = $s("#suAbout").value.trim();
      await api("/api/settings", { office_name: v.office_name || "My AI Office", user_name: v.user_name, business: v.business }).catch(() => {});
      Object.assign(S.settings, { office_name: v.office_name || "My AI Office", user_name: v.user_name, business: v.business });
    } });
  }

  // 3 ─ look
  function look() {
    frame(`<h2>Pick a look</h2><p class="su-lead">Dark, Light or Midnight, then any accent colour. Change it any time in Settings.</p>
      <div id="suLook">${appearancePicker()}</div>
      ${window.Avatar ? `<div class="field" style="margin-top:14px"><label>Your assistant</label><div class="avp">${Object.entries(Avatar.STYLES).map(([k, n]) =>
        `<button class="avp-o ${k === (S.settings.avatar_style || "orb") ? "on" : ""}" data-avp="${k}"><canvas></canvas><b>${n}</b></button>`).join("")}</div></div>` : ""}`);
    wireAppearance($s("#suLook"));
    $$s("[data-avp]").forEach((b) => {
      Avatar.preview(b.querySelector("canvas"), b.dataset.avp);
      b.onclick = () => { $$s("[data-avp]").forEach((x) => x.classList.toggle("on", x === b)); S.settings.avatar_style = b.dataset.avp;
        api("/api/settings", { avatar_style: b.dataset.avp }).catch(() => {}); };
    });
  }

  // 4 ─ folders
  async function folders() {
    const f = await api("/api/folders").catch(() => ({ mode: "chosen", folders: [] }));
    if (step !== 4) return;
    const mine = (f.folders || []).filter((x) => !x.builtin), save = f.files_dir || ((f.folders || [])[0] || {}).path || "";
    frame(`<h2>Your folders</h2><p class="su-lead">Choose where the team saves what it makes, and which of your folders it can use and edit.</p>
      <div class="su-box"><b>Your team saves its work in</b><p class="su-path">📁 ${esc(save)}</p>
        <div class="su-row"><button class="pill-btn" id="suSave">Change…</button></div></div>
      <div class="su-opts"><button class="su-opt ${f.mode !== "all" ? "on" : ""}" data-fmode="chosen"><b>Only folders I choose</b><span>Pick them now or any time later.</span></button>
        <button class="su-opt ${f.mode === "all" ? "on" : ""}" data-fmode="all"><b>All my folders</b><span>The team can open and edit files anywhere in your home folder.</span></button></div>
      ${f.mode !== "all" ? `<ul class="su-list su-folders">${mine.map((x) => `<li><span>📁 ${esc(x.path)}</span><button class="pill-btn" data-frm="${x.id}">Remove</button></li>`).join("")}</ul>
        <div class="su-row"><button class="pill-btn" id="suChoose">📁 ${mine.length ? "Add another folder…" : "Choose a folder…"}</button></div>` : ""}`);
    const busy = (b, t) => { b.disabled = true; b.textContent = t; };
    $$s("[data-fmode]").forEach((b) => b.onclick = async () => { await api("/api/folders/mode", { mode: b.dataset.fmode }).catch(() => {}); folders(); });
    $$s("[data-frm]").forEach((b) => b.onclick = async () => { busy(b, "Removing…"); await api("/api/folders/remove", { id: +b.dataset.frm }).catch(() => {}); folders(); });
    if ($s("#suChoose")) $s("#suChoose").onclick = async () => {
      busy($s("#suChoose"), "Choosing… (check for the folder window)");
      const r = await api("/api/folders/choose", { access: "readwrite" }).catch((e) => ({ error: e.message }));
      if (r.error) toast(r.error); folders();
    };
    $s("#suSave").onclick = async () => {
      busy($s("#suSave"), "Choosing… (check for the folder window)");
      const r = await api("/api/files-dir", { choose: true }).catch((e) => ({ error: e.message }));
      if (r.error) toast(r.error); folders();
    };
  }

  // 5 ─ brand
  function brand() {
    const b = S.brands[0] || { id: "", name: "", about: "" };
    const blank = /^Describe your business here/.test(b.about || "");
    frame(`<h2>Your brand</h2><p class="su-lead">The team writes and makes videos for this brand. Add more pages or brands later in the Brands tab.</p>
      <div class="field"><label>Brand or page name</label><input id="suBName" value="${esc(blank && b.name === "My Business" ? v.office_name : b.name)}" placeholder="e.g. Sunny Bakes"></div>
      <div class="field"><label>What it does</label><textarea id="suBAbout" rows="2" placeholder="e.g. A small bakery in Dubai making sourdough and cakes to order.">${esc(blank ? v.business : b.about)}</textarea></div>
      <div class="field"><label>Who it's for</label><input id="suBAud" value="${esc(blank ? "" : b.audience || "")}" placeholder="e.g. Busy parents and office workers nearby"></div>
      <div class="field"><label>Video look</label><select id="suBLook">${(S.video_styles || []).map((x) => `<option value="${esc(x.id)}" ${x.id === (b.video_style || "free") ? "selected" : ""}>${esc(x.name)} — ${esc(x.best)}</option>`).join("")}</select>
        <span class="su-hint">The full brand guide (logo, narrator, your own look) is in Brands › ✨ Guide.</span></div>`,
    { onNext: async () => {
      const name = $s("#suBName").value.trim();
      if (!name) { toast("Give your brand a name"); return false; }
      const nb = Object.assign({}, b, { name, about: $s("#suBAbout").value.trim(), audience: $s("#suBAud").value.trim(), video_style: $s("#suBLook").value });
      await api("/api/brands/save", { brand: nb });
      load();  // refreshes the office behind the setup screens; the next screen doesn't wait for it
    } });
  }

  // 6 ─ video maker
  async function videoMaker() {
    frame(`<h2>The video maker</h2><p class="su-lead">Checking…</p><div class="su-bar busy"><i></i></div>`, { block: true });
    await refresh();
    if (step !== 6) return;
    const j = st.jobs.video;
    frame(`<h2>The video maker</h2><p class="su-lead">Your team turns ideas into finished videos on this computer. Its parts are a one-time download of about 900 MB.</p>
      ${st.video_ready ? `<div class="su-box ok"><b>✓ The video maker is ready</b></div>` :
        `<div class="su-box"><b>Get the video maker</b>
          ${j.status === "running" ? `${bar(j.percent)}<p class="su-hint">${esc(j.step)}</p>` : j.status === "error" ? `<p class="su-err">${esc(j.error)}</p>` : ""}
          <div class="su-row"><button class="pill-btn accent" id="suVideo" ${j.status === "running" ? "disabled" : ""}>${j.status === "error" ? "Try again" : "Download (≈900 MB)"}</button></div>
          <p class="su-hint">You can also do this later: the first video downloads it by itself.</p></div>`}`,
    { next: st.video_ready ? "Continue" : j.status === "running" ? "Continue (it keeps downloading)" : "Later" });
    if ($s("#suVideo")) $s("#suVideo").onclick = async () => { await api("/api/setup/video", {}); watch(videoTick); videoTick(); };
    if (j.status === "running") watch(videoTick);
  }
  async function videoTick() {
    if (step !== 6) return;
    await refresh();
    const j = st.jobs.video;
    const bx = $s(".su-bar i"); if (bx) bx.style.width = Math.max(2, j.percent) + "%";
    const hint = $s(".su-box .su-hint"); if (hint && j.status === "running") hint.textContent = j.step;
    if (j.status !== "running") { stopPoll(); videoMaker(); }
  }

  // 7 ─ team
  function team() {
    const deps = (S.departments || []);
    frame(`<h2>Meet your team</h2><p class="su-lead">${S.bots.length} people in ${deps.length} departments. Rename anyone, hire more and write your own teams in the Office tab.</p>
      <div class="su-team">${deps.map((d) => `<div class="su-dept"><b>${esc(d.emoji || "🏢")} ${esc(d.name)}</b>
        <span>${(d.members || []).map(botById).filter(Boolean).map((x) => esc(x.name) + " · " + esc((x.title || "").toLowerCase())).join("<br>")}</span></div>`).join("")}</div>`,
    { next: "Finish setup" });
  }

  // done
  function done() {
    const hasVideo = (S.departments || []).some((d) => (d.teams || []).some((t) => t.output === "video"));
    el().innerHTML = `<div class="su-card"><div class="su-body su-done"><h1>Your office is ready.</h1>
      <p class="su-lead">Make your first video now: the team researches an idea, writes the script, plans it and makes the video while you watch them work.</p>
      <div class="su-row center">${hasVideo ? `<button class="pill-btn accent" id="suFirst">🎬 Make my first video</button>` : ""}<button class="pill-btn" id="suOffice">Go to my office</button></div></div></div>`;
    $s("#suOffice").onclick = () => finish();
    if ($s("#suFirst")) $s("#suFirst").onclick = async () => {
      await finish();
      const d = (S.departments || []).find((x) => (x.teams || []).some((t) => t.output === "video"));
      const t = d.teams.find((x) => x.output === "video");
      document.querySelector('.tabs button[data-view="bots"]')?.click();
      if (typeof pickDept === "function") pickDept(d.id);
      runTeamSheet(d.id, t.id);
    };
  }

  window.Setup = { open, close };
})();
