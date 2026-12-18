/* Updates, Developer (Standard / Custom mode + the owner's own AI agent) and Report a problem. */
(function () {
  let M = null;
  const get = async (check) => (M = await api("/api/maintain" + (check ? "?check=1" : "")));

  function restartNow(note) {
    openSheet(`<h2>Restarting…</h2><div class="sub">${esc(note || "The office is starting again. This takes a few seconds.")}</div>`);
    api("/api/maintain/restart", {}).catch(() => {});
    waitBack(60);
  }
  /* the office closes and starts again: reload this window once it answers */
  function waitBack(limit, mustClose) {
    let tries = 0, gone = false;
    const wait = () => setTimeout(async () => {
      tries++;
      try { const r = await fetch("/", { cache: "no-store" }); if (r.ok && tries > 2 && (gone || !mustClose)) return location.reload(); } catch (e) { gone = true; }
      if (tries < limit) wait(); else openSheet(`<h2>Still starting</h2><div class="sub">Open GRIT AI Office again from your Applications or Start menu.</div>`);
    }, 1000);
    wait();
  }

  /* ── Updates ── */
  async function openUpdates(check) {
    openSheet(`<h2>Updates</h2><div class="sub">Checking…</div>`);
    try { await get(check !== false); } catch (e) { return openSheet(`<h2>Updates</h2><div class="sub">${esc(e.message)}</div>`); }
    const u = M.update, custom = M.mode === "custom";
    let body;
    if (M.ms_store) body = `<div class="mt-card"><b>Updates come from the Microsoft Store</b><span class="hint">The Store installs new versions of GRIT AI Office for you. Your agents, departments, brands, videos and settings stay as they are.</span></div>`;
    else if (u.available && !custom) body = `<div class="mt-card"><b>Version ${esc(u.version)} is available</b><span class="hint">You have ${esc(M.version)}.</span>
        ${u.notes ? `<div class="mt-notes">${esc(u.notes)}</div>` : ""}
        <span class="hint">${u.can_install ? "The office downloads it, installs it and restarts by itself in a minute or two." : "Download the new installer and open it."} Your agents, departments, brands, videos and settings stay as they are.</span>
        <div class="sheet-actions">${u.can_install ? `<button class="pill-btn accent" id="muInstall">Update now</button>` : `<button class="pill-btn accent" id="muGet">⬇ Download version ${esc(u.version)}</button>`}</div></div>`;
    else if (u.available && custom) body = `<div class="mt-card"><b>Version ${esc(u.version)} is out</b>
        <span class="hint">You're in Custom mode, so official updates are paused. Return to Standard (Settings › Developer) to get it. Your custom copy is kept as a backup.</span>
        <div class="sheet-actions"><button class="pill-btn" id="muDev">Open Developer</button></div></div>`;
    else body = `<div class="mt-card"><b>${u.error ? "Couldn't check right now" : "You're up to date"}</b><span class="hint">${esc(u.error || "Version " + M.version + " is the latest.")}</span></div>`;
    openSheet(`<h2>Updates</h2><div class="sub">Version ${esc(M.version)} · ${custom ? "Custom mode" : "Standard mode"}</div>${body}
      ${M.ms_store ? "" : `<span class="hint" style="display:block;margin-top:10px">The office checks for a new version when it starts, by reading one small file online. Nothing about you or your work is sent.</span>
      <div class="sheet-actions"><button class="pill-btn" id="muCheck">Check again</button></div>`}`);
    if ($("#muCheck")) $("#muCheck").onclick = () => openUpdates(true);
    if ($("#muGet")) $("#muGet").onclick = async () => { await api("/api/maintain/update", {}); toast("Download started in your browser"); };
    if ($("#muInstall")) $("#muInstall").onclick = installNow;
    if ($("#muDev")) $("#muDev").onclick = () => openDeveloper();
  }

  /* Update now: the office downloads the new version, swaps it in and restarts; this window follows along */
  async function installNow() {
    const ver = (M && M.update && M.update.version) || "";
    const show = (line, bar) => openSheet(`<h2>Updating to ${esc(ver)}</h2><div class="sub">${esc(line)}</div>
      ${bar == null ? "" : `<div class="mt-prog"><i style="width:${Math.round(bar * 100)}%"></i></div>`}
      <span class="hint" style="display:block;margin-top:10px">Keep the office open. Your work and settings stay as they are.</span>`);
    show("Starting the download…", 0);
    try { await api("/api/maintain/install", {}); } catch (e) { return failed(e.message); }
    const mb = n => (n / 1048576).toFixed(0) + " MB";
    const poll = async () => {
      let i;
      try { i = (await get(false)).update.install; } catch (e) { return show("Restarting with the new version…"), waitBack(180, true); }
      if (i.state === "error") return failed(i.error);
      if (i.state === "ready" || i.state === "restarting") { show("Installed. Restarting with the new version…"); return waitBack(180, true); }
      show(i.total ? `Downloading… ${mb(i.done)} of ${mb(i.total)}` : `Downloading… ${mb(i.done)}`, i.total ? i.done / i.total : null);
      setTimeout(poll, 800);
    };
    poll();
    function failed(msg) {
      openSheet(`<h2>Update didn't finish</h2><div class="sub">${esc(msg || "Something went wrong.")}</div>
        <span class="hint">Nothing was changed. You can download the installer instead and open it yourself.</span>
        <div class="sheet-actions"><button class="pill-btn accent" id="muGet2">⬇ Download the installer</button><button class="pill-btn" id="muRetry">Try again</button></div>`);
      $("#muGet2").onclick = async () => { await api("/api/maintain/update", {}).catch(() => {}); toast("Download started in your browser"); };
      $("#muRetry").onclick = installNow;
    }
  }

  /* a new version: tell the owner with a popup as soon as the check finds it (and again later if they said Later) */
  const SNOOZE = "grit-update-later";
  async function updatePopup(tries) {
    try { await get(false); } catch (e) { return setTimeout(() => updatePopup(tries + 1), 15000); }
    const u = M.update;
    if (!u.checked && tries < 20) return setTimeout(() => updatePopup(tries + 1), 6000);  // the check is still running
    if (!u.available || M.mode === "custom" || (u.install || {}).state) return;
    let later = {};
    try { later = JSON.parse(localStorage.getItem(SNOOZE) || "{}"); } catch (e) {}
    if (later.v === u.version && Date.now() - (later.at || 0) < 20 * 3600 * 1000) return;
    if ($("#sheet").classList.contains("on")) return setTimeout(() => updatePopup(tries), 60000);  // don't cover what they're doing
    openSheet(`<h2>A new version is ready</h2><div class="sub">GRIT AI Office ${esc(u.version)} · you have ${esc(M.version)}</div>
      ${u.notes ? `<div class="mt-card"><div class="mt-notes">${esc(u.notes)}</div></div>` : ""}
      <span class="hint" style="display:block;margin-top:10px">${u.can_install ? "It installs in a minute or two and the office restarts by itself." : "Download the new installer and open it."} Your agents, brands, videos and settings stay as they are.</span>
      <div class="sheet-actions"><button class="pill-btn accent" id="upNow">${u.can_install ? "Update now" : "⬇ Download"}</button><button class="pill-btn" id="upLater">Later</button></div>`);
    $("#upNow").onclick = () => u.can_install ? installNow() : api("/api/maintain/update", {}).then(() => toast("Download started in your browser"));
    $("#upLater").onclick = () => { try { localStorage.setItem(SNOOZE, JSON.stringify({ v: u.version, at: Date.now() })); } catch (e) {} closeSheet(); };
  }

  /* ── Developer ── */
  async function openDeveloper() {
    try { await get(false); } catch (e) { return toast(e.message); }
    const custom = M.mode === "custom";
    const modeCard = (id, title, lines, on) => `<div class="mt-mode ${on ? "on" : ""}"><b>${title}${on ? ' <small>· on</small>' : ""}</b><span>${lines}</span></div>`;
    let html = `<h2>Developer</h2><div class="sub">Let your own AI agent change this office, the way a developer would.</div>
      <div class="mt-modes">${modeCard("standard", "Standard", "The official version. Code is locked. New versions install with one click.", !custom)}
        ${modeCard("custom", "Custom", "Your AI agent can change anything. Official updates pause. You can come back any time.", custom)}</div>`;
    if (!custom && M.ms_store) {
      html += `<div class="mt-card"><b>Developer mode is in the download from grittech.io</b>
        <span class="hint">In the Microsoft Store version, Windows keeps the office's code locked, so your own AI agent can't change it. With a Developer licence, install GRIT AI Office from your grittech.io account to use Developer mode. Your Developer key works there.</span></div>`;
    } else if (!custom && !M.developer_allowed) {
      html += `<div class="mt-card dv-unlock"><span class="dv-tag">Developer mode</span>
        <b class="dv-title">Take full control of your office.</b>
        <span class="dv-copy">Hand the keys to your own AI agent. Connect Claude Code, Codex, Gemini or Cursor, say what you want in plain English, and watch it rebuild your office around the way you work: new departments, new tools, your own look. No limits, and no waiting for our next update.</span>
        <ul class="dv-list"><li>Your own private copy of the code</li><li>Restore points, so any change can be undone</li><li>One click back to the official version</li></ul>
        <span class="hint">Developer mode comes with the GRIT AI Office Developer licence. It isn't part of the Standard licence, the free trial or beta keys.</span>
        <div class="sheet-actions"><a class="pill-btn accent js-buy" data-plan="developer" href="${esc(BUY("developer"))}" target="_blank" rel="noopener">Get Developer</a><button class="pill-btn" id="mdHaveKey">I have a Developer key</button></div></div>`;
    } else if (!custom) {
      html += `<div class="mt-card"><b>Connect your AI agent</b>
        <span class="hint">Custom mode makes your own copy of the office's code. Claude Code, Codex, Gemini CLI, Antigravity, Cursor or VS Code can then read it and change it while you chat with them.</span>
        <label class="switch"><span>I understand official updates pause while Custom mode is on, and fixing my changes is up to me and my agent</span><input type="checkbox" id="mdOk"><span class="k"></span></label>
        <div class="sheet-actions"><button class="pill-btn accent" id="mdCustom">Turn on Custom mode</button></div></div>`;
    } else {
      const warn = M.failed && !M.running_custom ? `<div class="mt-card warn"><b>Your custom copy didn't start</b><span class="hint">${esc(M.failed)}. The official version is open so you're not locked out. Go back to an earlier point below, or ask your agent to fix it, then restart.</span></div>`
        : !M.running_custom ? `<div class="mt-card warn"><b>Restart to start using your copy</b><span class="hint">Custom mode is on, but the office is still running the official code.</span><div class="sheet-actions"><button class="pill-btn accent" data-restart>Restart the office</button></div></div>` : "";
      html += warn + `<div class="mt-card"><b>Connect your AI agent</b><span class="hint">Pick one. It opens on your copy of the code. Tell it what to change in plain English, then press Restart to see it.</span>
        <div class="mt-agents">${M.agents.map(a => `<button class="mt-agent ${a.found ? "" : "off"}" data-agent="${a.id}" ${a.found ? "" : "disabled"}><b>${esc(a.name)}</b><small>${a.found ? (a.kind === "cli" ? "Opens in a terminal" : "Opens the app") : "Not installed"}</small></button>`).join("")}</div>
        <span class="hint">Using another agent? Open the code folder and point your agent at it.</span>
        <div class="sheet-actions"><button class="pill-btn" id="mdFolder">📁 Open the code folder</button><button class="pill-btn" id="mdSnap">Save a restore point</button><button class="pill-btn accent" data-restart>Restart the office</button></div></div>
        <div class="mt-card"><b>Undo changes</b><span class="hint">A restore point is saved every time you open your agent. Going back saves the current state first, so it can be undone too.</span>
        ${M.snapshots.length ? `<div class="mt-snaps">${M.snapshots.map(s => `<div class="mt-snap"><span><b>${esc(s.when)}</b> ${esc(s.label)}</span><button class="pill-btn" data-snap="${s.id}">Go back</button></div>`).join("")}</div>` : `<span class="hint">No restore points yet.</span>`}</div>
        <div class="mt-card"><b>Return to Standard</b><span class="hint">Goes back to the official version and turns updates on again. Your custom copy is kept as a backup in the office's data folder. Your agents, departments, brands and videos don't change.</span>
        <div class="sheet-actions"><button class="pill-btn" id="mdStandard">Return to Standard</button></div></div>`;
    }
    openSheet(html);
    showPrice();
    if ($("#mdHaveKey")) $("#mdHaveKey").onclick = () => openLicense();
    if ($("#mdCustom")) $("#mdCustom").onclick = async () => {
      if (!$("#mdOk").checked) return toast("Tick the box first");
      $("#mdCustom").disabled = true; $("#mdCustom").textContent = "Making your copy…";
      try { await api("/api/maintain/custom", {}); restartNow("Custom mode is on. The office is starting from your own copy."); }
      catch (e) { toast(e.message.slice(0, 90)); $("#mdCustom").disabled = false; $("#mdCustom").textContent = "Turn on Custom mode"; }
    };
    $$("[data-restart]").forEach(b => b.onclick = () => restartNow());
    $$("[data-agent]").forEach(b => b.onclick = async () => {
      try { const r = await api("/api/maintain/agent", { id: b.dataset.agent }); toast(r.how === "terminal" ? "Opening it in a terminal. Chat with it there." : "Opening it on your code"); openDeveloper(); }
      catch (e) { toast(e.message.slice(0, 90)); }
    });
    if ($("#mdFolder")) $("#mdFolder").onclick = () => api("/api/maintain/folder", {}).catch(e => toast(e.message));
    if ($("#mdSnap")) $("#mdSnap").onclick = async () => { await api("/api/maintain/snapshot", {}); toast("Restore point saved"); openDeveloper(); };
    $$("[data-snap]").forEach(b => b.onclick = async () => {
      if (b.dataset.sure !== "1") { b.dataset.sure = "1"; b.textContent = "Sure? Go back"; return; }
      try { await api("/api/maintain/restore", { id: b.dataset.snap }); restartNow("Your code is back to that point. Restarting to use it."); }
      catch (e) { toast(e.message.slice(0, 90)); }
    });
    if ($("#mdStandard")) $("#mdStandard").onclick = async () => {
      const b = $("#mdStandard");
      if (b.dataset.sure !== "1") { b.dataset.sure = "1"; b.textContent = "Sure? Return to Standard"; return; }
      try { await api("/api/maintain/standard", {}); restartNow("Back to the official version. Your custom copy is saved as a backup."); }
      catch (e) { toast(e.message.slice(0, 90)); }
    };
  }

  /* ── Report a problem ── */
  async function openReport(prefill) {
    let details = "";
    try { details = (await api("/api/report/preview")).details; } catch (e) {}
    openSheet(`<h2>Report a problem</h2><div class="sub">Tell us what went wrong, or report something an AI teammate wrote that's harmful or inappropriate, and we'll look into it.</div>
      <div class="field"><label>What happened?</label><textarea id="rpWhat" style="min-height:110px" placeholder="What you did, what you expected, and what happened instead.">${esc(prefill || "")}</textarea></div>
      <div class="field"><label>Your email (for a reply)</label><input id="rpMail" type="email" placeholder="you@example.com"></div>
      <label class="switch"><span>Include technical details (version, system, recent errors)</span><input type="checkbox" id="rpInc" checked><span class="k"></span></label>
      <details class="mt-details"><summary>See exactly what's included</summary><pre>${esc(details || "(nothing yet)")}</pre></details>
      <span class="hint">API keys, passwords and email addresses are removed. The report is saved as a file on your Desktop and your email app opens with a message to us. Attach the file and press Send. Nothing is sent without you.</span>
      <div class="sheet-actions"><button class="pill-btn" id="rpCancel">Cancel</button><button class="pill-btn accent" id="rpSend">Prepare the report</button></div>`);
    $("#rpCancel").onclick = closeSheet;
    $("#rpSend").onclick = async () => {
      try {
        const r = await api("/api/maintain/report", { what: $("#rpWhat").value, contact: $("#rpMail").value, include: $("#rpInc").checked });
        openSheet(`<h2>Report ready</h2><div class="sub">Saved on your Desktop as <b>${esc(r.path.split(/[\\/]/).pop())}</b>.</div>
          <span class="hint">${r.mailto ? "Your email app should be open with a message to " + esc(r.to) + ". Attach the file and send it." : "Email the file to the people who gave you the office."}
          If your email app didn't open, send the file to ${esc(r.to || "support")} from any email.</span>
          <div class="sheet-actions"><button class="pill-btn accent" id="rpDone">Done</button></div>`);
        $("#rpDone").onclick = closeSheet;
      } catch (e) { toast(e.message.slice(0, 90)); }
    };
  }

  /* ── Product key ── */
  const licLine = (L) => !L ? "" : L.state === "active" ? `Licensed${L.name ? " to " + esc(L.name) : ""} · ${esc(L.edition)}${L.expires ? " until " + esc(L.expires) : ""}`
    : L.state === "trial" ? `Free trial · ${L.days_left} day${L.days_left === 1 ? "" : "s"} left` : L.state === "no_key" ? "Add your free trial key" : L.state === "needs_check" || L.state === "not_active" ? "Product key needs a check" : "Trial ended · add your product key";
  const FIND = "https://grittech.io/account/?tab=downloads";
  // The two licences, Standard and Developer: prices come from GRIT's site when they're on sale (asked only when a key
  // screen opens). Each button opens that licence on GRIT's pricing page.
  const BUY = (plan) => ((M && M.buy_url) || "https://grittech.io/pricing/#office").replace(/#.*$/, "") + "#office-" + (plan || "standard");
  const PLANS = { standard: "Standard", developer: "Developer" };
  const buyBtns = (cls) => `<span class="lk-plans">${Object.keys(PLANS).map(p => `<a class="pill-btn ${cls || ""} js-buy" data-plan="${p}" href="${esc(BUY(p))}" target="_blank" rel="noopener">Get ${PLANS[p]}</a>`).join("")}</span>`;
  const money = (n) => "$" + (Math.round(n * 100) / 100).toFixed(2).replace(/\.00$/, "");
  const showPrice = (root) => api("/api/license/offer").then(o => {
    if (!o || !o.selling) return;
    const opts = o.options || [{ plan: "standard", price: o.price }];
    (root || document).querySelectorAll(".js-buy").forEach(a => {
      const x = opts.find(y => y.plan === a.dataset.plan);
      if (!x) { a.hidden = true; return; }
      a.textContent = `Get ${PLANS[x.plan]} · ${money(x.price)}`;
      a.title = money(x.price) + " one payment, no subscription" + (x.plan === "developer" ? ". Includes developer mode." : "");
    });
  }).catch(() => {});
  const plansNote = `<p class="lk-small" style="margin-top:6px">Both are one payment, no subscription. Standard is the whole office. Developer adds developer mode, so your own AI agent can change the office's code.</p>`;
  async function openLicense() {
    let L = null;
    if (!M) await get(false).catch(() => {});
    try { L = await api("/api/license"); } catch (e) { return toast(e.message); }
    const active = L.state === "active", haveKey = !!L.key_hint;
    const recheck = haveKey && (L.state === "not_active" || L.state === "needs_check" || (L.state === "trial" && L.message));
    openSheet(`<h2>Product key</h2><div class="sub">${licLine(L)}</div>
      ${L.message ? `<div class="mt-card warn"><b>${esc(L.message)}</b>${recheck ? `<div class="sheet-actions"><button class="pill-btn accent" id="lcCheck">Check my key</button></div>` : ""}</div>` : ""}
      ${active ? `<div class="mt-card"><b>GRIT AI Office is activated on ${esc(L.device || "this computer")}</b>
          <span class="hint">${esc(L.edition)} key ${esc(L.key_hint || "")} · works with versions up to ${L.max_major}.x${L.expires ? " · until " + esc(L.expires) : " · no end date"}</span>
          ${L.email ? `<span class="hint">${esc(L.email)}</span>` : ""}
          <span class="hint">One key works on one computer. Moving to a new computer? Release this one first, then activate the key there.</span>
          <div class="sheet-actions"><button class="pill-btn" id="lcRemove">Release this computer</button></div></div>`
        : `<div class="mt-card"><b>${L.state === "trial" ? "Enjoy the free trial" : L.state === "no_key" ? "Start your free trial" : "Your free trial has ended"}</b>
          <span class="hint">${L.state === "trial" ? `Everything works until ${esc(L.trial_ends || "the trial ends")}. Add your product key any time to keep going after that.` : L.state === "no_key" ? "Paste the free trial key from your GRIT account to use everything for 7 days." : "Add your product key to keep your team working. Your agents, files and settings are all still here."}</span></div>
        <div class="field"><label>Product key</label><textarea id="lcKey" rows="3" placeholder="GRIT-XXXXX-XXXXX-…" spellcheck="false" style="font-family:ui-monospace,Menlo,monospace;font-size:12px"></textarea></div>
        <div class="two"><div class="field"><label>Your name (optional)</label><input id="lcName" value="${esc(L.name || "")}"></div>
          <div class="field"><label>Email (optional)</label><input id="lcMail" type="email" value="${esc(L.email || "")}"></div></div>
        <span class="hint">Your keys are in your GRIT account at grittech.io (My Downloads for the free trial key, My Tools for a product key) and in your email. Paste the whole key, from GRIT- to the end. Activating needs the internet for a moment: GRIT checks the key is used on one computer only.</span>
        <div class="sheet-actions"><a class="pill-btn" href="${esc(L.find_url || FIND)}" target="_blank" rel="noopener">Find my key</a>${buyBtns()}<button class="pill-btn accent" id="lcGo">Activate</button></div>`}`);
    showPrice();
    if ($("#lcGo")) $("#lcGo").onclick = async () => {
      const b = $("#lcGo"); b.disabled = true; b.textContent = "Activating…";
      try { await api("/api/license/activate", { key: $("#lcKey").value, name: $("#lcName").value, email: $("#lcMail").value }); toast("Activated. Thank you!"); document.querySelector(".mt-bar.lic")?.remove(); openLicense(); }
      catch (e) { toast(e.message.slice(0, 160)); b.disabled = false; b.textContent = "Activate"; }
    };
    if ($("#lcCheck")) $("#lcCheck").onclick = async () => {
      const b = $("#lcCheck"); b.disabled = true; b.textContent = "Checking…";
      try { const r = await api("/api/license/check", {}); toast(r.state === "active" ? "Your key is active on this computer." : (r.message || "Not active yet.").slice(0, 160)); openLicense(); lockCheck(); }
      catch (e) { toast(e.message.slice(0, 160)); b.disabled = false; b.textContent = "Check my key"; }
    };
    if ($("#lcRemove")) $("#lcRemove").onclick = async (ev) => {
      const b = ev.currentTarget;
      if (b.dataset.sure !== "1") { b.dataset.sure = "1"; b.textContent = "Sure? Release this computer"; return; }
      try { await api("/api/license/release", {}); toast("Released. You can activate the key on your other computer now."); openLicense(); }
      catch (e) { toast(e.message.slice(0, 160)); }
    };
  }

  /* ── Locked: the free trial has ended and there's no product key ── */
  async function lockCheck() {
    const L = await api("/api/license").catch(() => null);
    if (!L) return;
    if (L.state === "active" || L.state === "trial") { document.getElementById("lock")?.remove(); return; }
    if (document.getElementById("lock")) return;
    if (!M) await get(false).catch(() => {});
    const d = document.createElement("div");
    d.id = "lock";
    if (L.state === "no_key" || (L.state === "not_active" && L.edition === "Trial")) {  // first launch: the free trial key
      d.innerHTML = `<div class="lk-card"><img src="/ui/logo-g.png" alt="" class="lk-logo">
        <h2>Start your 7-day free trial</h2>
        <p class="lk-lead">Paste the free trial key from your GRIT account. Activating needs the internet once; after that everything runs on this computer.</p>
        <div class="field"><textarea id="lkKey" rows="3" placeholder="GRIT-XXXXX-XXXXX-…" spellcheck="false"></textarea></div>
        <button class="pill-btn accent lk-buy" id="lkGo">Start my free trial</button>
        <div class="lk-row"><a class="pill-btn" href="${esc(L.find_url || FIND)}" target="_blank" rel="noopener">Find my key</a>
          <a class="pill-btn" href="${esc(L.trial_url || "https://grittech.io/products/grit-ai-office/#trial")}" target="_blank" rel="noopener">Get a free trial key</a></div>
        <div class="lk-or"><span>Want it for good?</span></div>
        ${buyBtns("lk-full")}
        ${plansNote.replace("</p>", " Already bought it? Paste your product key above instead.</p>")}
        <p class="lk-small">One free trial per computer. GRIT sees an anonymous code and the name of this computer, so you can see your keys in your account, never your files. Need help? <a href="mailto:${esc((M && M.support_email) || "hello@grittech.io")}">${esc((M && M.support_email) || "hello@grittech.io")}</a> · <a href="#" id="lkQuit">Quit</a></p></div>`;
      document.body.appendChild(d);
      showPrice(d);
      d.querySelector("#lkGo").onclick = async (ev) => {
        const b = ev.currentTarget; b.disabled = true; b.textContent = "Activating…";
        try {
          const r = await api("/api/license/activate", { key: d.querySelector("#lkKey").value, name: "", email: "" });
          d.remove(); document.querySelector(".mt-bar.lic")?.remove();
          toast(r.state === "trial" ? `Your free trial has started: ${r.days_left} days.` : "Activated. Thank you!");
          if (r.state !== "trial" && r.state !== "active") lockCheck();
        } catch (e) { toast(e.message.slice(0, 160)); b.disabled = false; b.textContent = "Start my free trial"; }
      };
      d.querySelector("#lkQuit").onclick = (e) => { e.preventDefault(); api("/api/quit", {}).catch(() => {}); };
      return;
    }
    d.innerHTML = `<div class="lk-card"><img src="/ui/logo-g.png" alt="" class="lk-logo">
      <h2>${L.state === "expired" ? "Your 7-day free trial has ended" : L.state === "needs_check" || L.state === "not_active" ? "Let's check your product key" : esc(L.message || "Your product key no longer covers this version")}</h2>
      ${(L.state === "needs_check" || L.state === "not_active") ? `<p class="lk-lead">${esc(L.message || "")}</p><button class="pill-btn accent lk-buy" id="lkCheck">Check my key</button><div class="lk-or"><span>or</span></div>` : ""}
      <p class="lk-lead">Pick a licence to keep your AI team working. Your agents, departments, brands, files and videos are all still here, exactly as you left them.</p>
      ${buyBtns("accent lk-buy")}
      ${plansNote}
      <div class="lk-or"><span>Already have a key?</span></div>
      <div class="field"><textarea id="lkKey" rows="3" placeholder="GRIT-XXXXX-XXXXX-…" spellcheck="false"></textarea></div>
      <div class="two"><div class="field"><input id="lkName" placeholder="Your name (optional)" value="${esc(L.name || "")}"></div>
        <div class="field"><input id="lkMail" type="email" placeholder="Email (optional)" value="${esc(L.email || "")}"></div></div>
      <button class="pill-btn accent" id="lkGo">Activate</button>
      <p class="lk-small">Your key is in your purchase email and your GRIT account. <a href="${esc(L.find_url || FIND)}" target="_blank" rel="noopener">Find my key</a> · Need help? <a href="mailto:${esc((M && M.support_email) || "hello@grittech.io")}">${esc((M && M.support_email) || "hello@grittech.io")}</a> · <a href="#" id="lkQuit">Quit</a></p></div>`;
    document.body.appendChild(d);
    showPrice(d);
    d.querySelector("#lkGo").onclick = async () => {
      try {
        await api("/api/license/activate", { key: d.querySelector("#lkKey").value, name: d.querySelector("#lkName").value, email: d.querySelector("#lkMail").value });
        d.remove(); document.querySelector(".mt-bar.lic")?.remove(); toast("Activated. Thank you!");
      } catch (e) { toast(e.message.slice(0, 120)); }
    };
    if (d.querySelector("#lkCheck")) d.querySelector("#lkCheck").onclick = async (ev) => {
      const b = ev.currentTarget; b.disabled = true; b.textContent = "Checking…";
      try { const r = await api("/api/license/check", {}); if (r.state === "active" || r.state === "trial") { d.remove(); toast("You're all set."); } else { toast((r.message || "Still not active.").slice(0, 160)); b.disabled = false; b.textContent = "Check my key"; } }
      catch (e) { toast(e.message.slice(0, 160)); b.disabled = false; b.textContent = "Check my key"; }
    };
    d.querySelector("#lkQuit").onclick = (e) => { e.preventDefault(); api("/api/quit", {}).catch(() => {}); };
  }
  // any request turned away because the trial ended shows the lock straight away
  const plainApi = window.api;
  window.api = async (...args) => {
    try { return await plainApi(...args); }
    catch (e) { if (/trial has ended|key ended|key covers versions|isn't active on this computer|checked your key|switched off|free trial key/.test(e.message || "")) lockCheck(); throw e; }
  };

  /* ── About ── */
  async function openAbout() {
    try { await get(false); } catch (e) {}
    const v = M ? M.version : "", mode = M && M.mode === "custom" ? "Custom mode" : "Standard mode";
    const mail = (M && M.support_email) || "hello@grittech.io";
    const L = await api("/api/license").catch(() => null);
    openSheet(`<div class="ab-head"><img src="/ui/grit-logo.png" alt="GRIT · Building what's next"></div>
      <div class="ab-app"><img src="/ui/logo-g.png" alt=""><div><b>GRIT AI Office</b><span>Version ${esc(v)} · ${mode}</span>${L ? `<span><a href="#" id="abLic">${licLine(L)}</a></span>` : ""}</div></div>
      <p class="ab-line">Your own AI agents, local. A team of AI people that research, write, make spreadsheets and turn ideas into videos, using an AI model that runs on this computer.</p>
      <div class="ab-links">
        <a href="https://grittech.io" target="_blank" rel="noopener"><span>Website</span><b>grittech.io</b></a>
        <a href="mailto:${esc(mail)}"><span>Support</span><b>${esc(mail)}</b></a>
        ${M && M.ms_store ? "" : `<a href="https://github.com/zahranzarook/grit-ai-office-releases/releases" target="_blank" rel="noopener"><span>Downloads and what's new</span><b>All versions</b></a>`}
      </div>
      <div class="sheet-actions">${M && M.ms_store ? "" : `<button class="pill-btn" id="abUpd">Check for updates</button>`}<button class="pill-btn" id="abBug">Report a problem</button></div>
      <p class="ab-small">Made by GRIT Technologies FZE LLC, UAE. © ${new Date().getFullYear()} GRIT Technologies FZE LLC. All rights reserved.</p>`);
    if ($("#abUpd")) $("#abUpd").onclick = () => openUpdates(true);
    if ($("#abLic")) $("#abLic").onclick = (e) => { e.preventDefault(); openLicense(); };
    $("#abBug").onclick = () => openReport();
  }

  /* ── a slim bar when something needs the owner's attention ── */
  async function notify() {
    try { await get(false); } catch (e) { return; }
    let text = "", go = null, cls = "";
    const L = await api("/api/license").catch(() => null);
    if (L && L.state === "no_key") { text = "Add your free trial key to start your 7-day trial."; go = openLicense; cls = "lic"; }
    else if (L && L.state !== "active" && L.state !== "trial") { text = "Your free trial has ended. Add your product key to keep working."; go = openLicense; cls = "lic"; }
    else if (L && L.state === "trial" && L.days_left <= 3) { text = "Free trial: " + L.days_left + " day" + (L.days_left === 1 ? "" : "s") + " left."; go = openLicense; cls = "lic"; }
    else if (M.mode === "custom" && M.failed && !M.running_custom) { text = "Your custom copy didn't start, so the official version is open."; go = openDeveloper; }
    if (!text) return;
    const bar = document.createElement("div");
    bar.className = "mt-bar " + cls;
    bar.innerHTML = `<span>${esc(text)}</span><button class="pill-btn accent">See</button><button class="mt-x" aria-label="Close">✕</button>`;
    bar.querySelector(".accent").onclick = () => { bar.remove(); go(); };
    bar.querySelector(".mt-x").onclick = () => bar.remove();
    document.body.appendChild(bar);
  }

  /* Factory reset: erase everything and start as new, like resetting a phone */
  async function openFactory() {
    openSheet(`<h2>Factory reset</h2><div class="sub">Checking what's on this computer…</div>`);
    let P;
    try { P = await api("/api/factory/plan", {}); } catch (e) { return openSheet(`<h2>Factory reset</h2><div class="sub">${esc(e.message)}</div>`); }
    const files = P.files || [], fileWords = files.map(f => `${esc(f.path)} (${f.files} file${f.files === 1 ? "" : "s"}, ${f.mb} MB)`).join("<br>");
    openSheet(`<h2>⚠️ Factory reset</h2>
      <div class="sub">This erases everything the office keeps on this computer and starts it as new, like resetting a phone. It can't be undone.</div>
      <div class="mt-card fr-list"><b>Erased</b>
        <span>• ${P.brands} brand${P.brands === 1 ? "" : "s"} with their logos, guides and video looks</span>
        <span>• Every bot, team, department, chat, run, automation and setting, and the setup</span>
        <span>• ${P.accounts ? P.accounts + " email account" + (P.accounts === 1 ? "" : "s") + ", their" : "Saved"} passwords, and every API key saved in ${navigator.platform.startsWith("Mac") ? "Keychain" : "Credential Manager"}</span>
        <span>• What past videos left in the video maker, logs, restore points and Developer-mode code</span></div>
      <div class="fr-opts">
        ${files.length ? `<label class="fr-opt"><input type="checkbox" id="frFiles" checked><span><b>Also delete my files folder</b><small>${fileWords}<br>Reports, documents, videos and pictures the office made.</small></span></label>` : ""}
        ${P.model ? `<label class="fr-opt"><input type="checkbox" id="frModel"><span><b>Also delete the AI model</b><small>${esc(P.model.name)} (${P.model.gb} GB). Setup downloads it again.</small></span></label>` : ""}
      </div>
      <span class="hint" style="display:block;margin:10px 0">GRIT AI Office stays installed and your licence stays as it is: ${P.has_key ? "the product key stays activated on this computer" : "the trial keeps its original dates"}. A reset never restarts the trial or frees a key.</span>
      <label class="fr-type"><span>Type <b>ERASE</b> to confirm</span><input id="frWord" autocomplete="off" spellcheck="false" placeholder="ERASE"></label>
      <div class="sheet-actions"><button class="pill-btn danger" id="frGo" disabled>Erase everything</button><button class="pill-btn" id="frNo">Cancel</button></div>`);
    $("#frWord").oninput = () => { $("#frGo").disabled = $("#frWord").value.trim().toUpperCase() !== "ERASE"; };
    $("#frNo").onclick = closeSheet;
    $("#frGo").onclick = async () => {
      const body = { confirm: $("#frWord").value, files: !!($("#frFiles") && $("#frFiles").checked),
                     model: !!($("#frModel") && $("#frModel").checked) };
      $("#frGo").disabled = true;
      try { await api("/api/factory/reset", body); } catch (e) { $("#frGo").disabled = false; return toast(e.message); }
      try { localStorage.clear(); sessionStorage.clear(); } catch (e) {}
      try { if (window.caches) (await caches.keys()).forEach(k => caches.delete(k)); } catch (e) {}
      openSheet(`<h2>Erasing…</h2><div class="sub">The office closes, erases everything and starts again as new. This takes a few seconds.</div>`);
      waitBack(120, true);
    };
  }

  window.Maintain = { openUpdates, openDeveloper, openReport, openAbout, openLicense, lockCheck, notify, openFactory };
  setTimeout(notify, 4000);  // after the update check had a moment to run
  setTimeout(() => updatePopup(0), 5000);
  setInterval(() => updatePopup(0), 30 * 60 * 1000);  // the office stays open for days: new versions come in while it runs
  lockCheck();
  setInterval(lockCheck, 10 * 60 * 1000);  // the trial can end while the office is open
})();
