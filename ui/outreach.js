/* Mateo's outreach desk: every lead in one pipeline, the email he wrote for each, follow-ups and replies.
   The owner sends from his own mail app ("Open in Mail"); the office never sends anything. */
(function () {
  const STAGE = { new: ["New", "#788078"], draft: ["Ready to send", "#83A94B"], sent: ["Sent", "#5f7fa6"], replied: ["Replied", "#d9a441"],
    won: ["Won", "#4caf7a"], lost: ["Not interested", "#8a5a5a"], no_email: ["No email", "#555"] };
  const FILTERS = [["todo", "To do"], ["draft", "Ready to send"], ["sent", "Sent"], ["replied", "Replied"], ["won", "Won"], ["all", "All"]];
  let filter = "todo", timer = null;

  const wide = on => $("#sheet").classList.toggle("spy-wide", !!on);
  const badge = st => { const s = STAGE[st] || [st, "#666"]; return `<span class="ob-stage" style="--c:${s[1]}">${esc(s[0])}</span>`; };

  async function openDesk() {
    if (timer) clearTimeout(timer);
    let d;
    try { d = await api("/api/outreach/board", {}); } catch (e) { return toast(e.message); }
    const c = d.counts, rows = d.rows;
    const pick = { todo: r => r.due || r.stage === "replied" || r.stage === "draft", draft: r => r.stage === "draft", sent: r => r.stage === "sent",
      replied: r => r.stage === "replied", won: r => r.stage === "won", all: () => true }[filter];
    const list = rows.filter(pick);
    const noSetup = !d.settings.offer;
    openSheet(`<div class="spy ob">
      <div class="spy-head"><div><h2>✉️ Mateo · Outreach desk</h2>
        <div class="sub">Personal emails to your leads, follow-ups and replies. You send them from your own mail app; the office never sends anything.</div></div>
        <div class="spy-acts"><button class="pill-btn" id="obSet">⚙︎ Your pitch</button><button class="pill-btn" id="obAdd">＋ Add leads</button>
          <button class="pill-btn accent" id="obRun">✍️ Write new emails</button></div></div>
      ${d.running.on ? `<div class="spy-run"><span class="spy-dot"></span>${esc(d.running.step || "Working")}…</div>` : ""}
      ${journey(d)}
      <div class="spy-kpis">
        ${kpi(c.leads_total, "leads")}${kpi(c.drafts, "ready to send")}${kpi(c.sent, "sent")}${kpi(c.replied, "replies")}
        ${kpi(c.reply_rate == null ? "—" : c.reply_rate + "%", "reply rate")}${kpi(c.followups_due, "follow-ups due today")}
      </div>
      <div class="spy-tabs">${FILTERS.map(([k, l]) => `<button class="${k === filter ? "on" : ""}" data-f="${k}">${l}<small>${rows.filter({ todo: r => r.due || r.stage === "replied" || r.stage === "draft", draft: r => r.stage === "draft", sent: r => r.stage === "sent", replied: r => r.stage === "replied", won: r => r.stage === "won", all: () => true }[k]).length}</small></button>`).join("")}</div>
      ${list.length ? `<div class="spy-table"><table class="ob-table"><thead><tr><th>Business</th><th>Stage</th><th>Email</th><th>Subject</th><th>Next</th></tr></thead><tbody>
        ${list.map(r => `<tr data-lead="${esc(r.key)}"><td><b>${esc(r.business)}</b>${r.city ? `<small>${esc(r.city)}</small>` : ""}</td><td>${badge(r.stage)}</td>
          <td>${esc(r.email || "—")}</td><td>${esc(r.subject || "")}</td>
          <td>${r.due ? `<span class="ob-due">Follow-up ${r.due} due</span>` : r.stage === "draft" ? "Send it" : r.stage === "replied" ? "Answer them" : r.stage === "new" ? "Waiting for Mateo" : r.stage === "no_email" ? "Add an email" : r.sent ? "Sent " + esc(r.sent) : ""}</td></tr>`).join("")}
        </tbody></table></div>`
        : `<div class="spy-empty"><b>${rows.length ? "Nothing here" : "No leads yet"}</b><span>${rows.length ? "Try another tab." : d.leads_file ? "Press “Write new emails” and Mateo picks up Aiko's leads." : "Run Aiko (leads finder) or add leads yourself."}</span></div>`}
      <div class="spy-foot"><span class="hint">${d.inbox ? "Replies are spotted in your connected inbox (read-only)." : "Connect an inbox (Inbox › Accounts) and Mateo spots replies by himself."}</span>
        <button class="act" id="obXl">Save Outreach.xlsx</button></div>
    </div>`);
    wide(true);
    $$("[data-f]").forEach(x => x.onclick = () => { filter = x.dataset.f; openDesk(); });
    $$("[data-lead]").forEach(x => x.onclick = () => openLead(x.dataset.lead));
    $("#obRun").onclick = async () => {
      if (!(d.settings.offer || "").trim()) { toast("First tell Mateo what you offer"); return setSheet(d.settings); }
      try { const r = await api("/api/outreach/run", {}); if (r.error) return toast(r.error); toast(r.started ? "Mateo is on it" : "Mateo is already working"); } catch (e) { return toast(e.message); }
      setTimeout(openDesk, 1200); };
    $("#obAdd").onclick = addSheet;
    $("#obSet").onclick = () => setSheet(d.settings);
    $("#obXl").onclick = async () => { const r = await api("/api/outreach/export", {}); toast(r.error || "Saved: " + r.path); };
    if (d.running.on) timer = setTimeout(() => { if ($(".ob")) openDesk(); }, 3000);
  }

  /* the five steps, with where the owner is now */
  function journey(d) {
    const c = d.counts, pitch = !!(d.settings.offer || "").trim();
    const steps = [
      ["⚙︎", "Your pitch", pitch ? "Set" : "Tell Mateo what you offer", pitch, !pitch],
      ["👥", "Leads", c.leads_total ? c.leads_total + " lead" + (c.leads_total === 1 ? "" : "s") + (c.no_email ? " · " + c.no_email + " without email" : "") : "From Aiko, or add your own", c.leads_total > 0, pitch && !c.leads_total],
      ["✍️", "Emails written", c.emails ? c.emails + " written" + (c.new ? " · " + c.new + " waiting" : "") : "Press “Write new emails”", c.emails > 0, pitch && c.leads_total > 0 && (!c.emails || c.new > 0)],
      ["📤", "You send", c.drafts ? c.drafts + " ready to send" : c.sent ? c.sent + " sent" : "From your own email", c.sent > 0, c.drafts > 0],
      ["↩︎", "Follow-ups & replies", (c.followups_due ? c.followups_due + " follow-up" + (c.followups_due === 1 ? "" : "s") + " due · " : "") + c.replied + " repl" + (c.replied === 1 ? "y" : "ies"), c.replied > 0, c.followups_due > 0 || c.replied > c.won],
    ];
    return `<ol class="ob-journey">${steps.map(([i, t, sub, done, now], k) => `<li class="${now ? "now" : done ? "done" : ""}"><span>${done && !now ? "✓" : k + 1}</span><b>${i} ${esc(t)}</b><small>${esc(sub)}</small></li>`).join("")}</ol>`;
  }

  function kpi(n, label) { return `<div class="spy-kpi"><b>${esc(String(n))}</b><span>${esc(label)}</span></div>`; }

  async function openLead(key) {
    if (timer) clearTimeout(timer);
    const l = await api("/api/outreach/lead", { key });
    if (l.error) return toast(l.error);
    const m = l.mail || {}, mt = l.mailto || {};
    const subj = m.subject_pick === "b" && m.subject_b ? m.subject_b : m.subject;
    openSheet(`<div class="spy ob">
      <div class="spy-head"><div><button class="act" id="obBack">← All leads</button><h2>${esc(l.business)} ${badge(l.stage)}</h2>
        <div class="sub">${[l.contact, l.email, l.city].filter(Boolean).map(esc).join(" · ")}${l.website ? ` · <a href="${esc(/^https?:/.test(l.website) ? l.website : "https://" + l.website)}" target="_blank" rel="noopener">${esc(l.website)}</a>` : ""}</div></div>
        <div class="spy-acts">${l.stage === "sent" || l.stage === "replied" ? `<button class="pill-btn" data-m="won">🏆 Won</button><button class="pill-btn" data-m="lost">Not interested</button>` : ""}
          ${["won", "lost", "replied"].includes(l.stage) ? `<button class="pill-btn" data-m="reopen">Reopen</button>` : ""}<button class="pill-btn danger" data-m="delete">Remove</button></div></div>
      ${l.why ? `<div class="spy-note">Why they fit: ${esc(l.why)}</div>` : ""}
      ${l.reply ? `<section class="spy-box ob-reply"><h3>💬 They replied <small>${esc(l.reply.date || "")} · ${esc(l.reply.account || "")}</small></h3><b>${esc(l.reply.subject)}</b><p>${esc(l.reply.snippet)}</p>
        <p class="hint">Answer them from your mail app, then mark it Won or Not interested.</p></section>` : ""}
      ${l.stage === "no_email" ? `<section class="spy-box"><h3>No email address</h3><p class="hint">Mateo needs an email to write to them.</p>
        <div class="field"><label>Email</label><input id="obEmail" placeholder="name@business.com"></div><button class="pill-btn accent" id="obEmailGo">Save</button></section>` : ""}
      ${l.mail ? `<div class="spy-cols">
        <section class="spy-box"><h3>✉️ First email ${l.sent ? `<small>sent ${esc(l.sent)}</small>` : ""}</h3>
          ${l.sent ? `<div class="ob-subj"><b>${esc(subj)}</b><span class="hint">This is what you sent, kept as a record.</span></div>` : `<div class="ob-subj"><label><input type="radio" name="obS" value="a" ${m.subject_pick !== "b" ? "checked" : ""}> <input id="obSa" value="${esc(m.subject)}"></label>
            <label><input type="radio" name="obS" value="b" ${m.subject_pick === "b" ? "checked" : ""}> <input id="obSb" value="${esc(m.subject_b || "")}"></label>
            <span class="hint">Two subject lines: pick the one you like.</span></div>`}
          <textarea id="obBody" rows="11" ${l.sent ? "readonly" : ""}>${esc(m.body)}</textarea>
          ${m.hook ? `<span class="hint">Personal detail used: ${esc(m.hook)}${m.researched ? " (from their website)" : ""}</span>` : !m.researched ? `<span class="hint">Their website couldn't be read, so this one is more general. Check it before sending.</span>` : ""}
          ${l.sent ? `<div class="sheet-actions"><button class="pill-btn" data-copy="first">Copy</button></div>` : `<div class="sheet-actions">
            <button class="pill-btn" id="obSave">Save edits</button><button class="pill-btn" id="obRe">↻ Rewrite</button><button class="pill-btn" data-copy="first">Copy</button></div>
          <div class="ob-send"><b>Send it from your own email</b><span class="hint">Opens a ready email in your account. You press Send there; the office never sends anything.</span>
            <div class="sheet-actions">${sendBtns("first")}<button class="pill-btn" data-m="sent">✓ I sent it</button></div></div>`}</section>
        <section class="spy-box"><h3>↩︎ Follow-ups</h3>
          ${[1, 2].map(n => `<div class="ob-fu ${l.due === n ? "due" : ""}"><b>Follow-up ${n}</b> ${l["follow" + n + "_sent"] ? `<small>sent ${esc(l["follow" + n + "_sent"])}</small>` : l.due === n ? `<span class="ob-due">due now</span>` : ""}
            <textarea id="obF${n}" rows="5">${esc(m["follow" + n] || "")}</textarea>
            ${l.sent && !l["follow" + n + "_sent"] && l.stage === "sent" && (n === 1 || l.follow1_sent) ? `<div class="sheet-actions">${sendBtns("follow" + n)}<button class="pill-btn" data-m="follow${n}">✓ I sent it</button><button class="pill-btn" data-copy="follow${n}">Copy</button></div>` : ""}</div>`).join("")}
          ${!l.sent ? `<p class="hint">Follow-ups unlock once you send the first email: number 1 is due ${esc(String(l.follow_days[0]))} days later if they haven't replied, number 2 by day ${esc(String(l.follow_days[1]))}. You can change the days in Your pitch.</p>` : l.stage !== "sent" ? `<p class="hint">Follow-ups stop once they reply or you mark the lead won or not interested.</p>` : ""}
          <h3>🕓 History</h3><ul class="spy-list small">${(l.history || []).slice().reverse().map(h => `<li>${esc(h.date)} · ${esc(h.what)}</li>`).join("")}</ul>
          <h3>Notes</h3><textarea id="obNotes" rows="3" placeholder="Anything to remember about them">${esc(l.notes || "")}</textarea></section>
      </div>` : l.stage === "new" ? `<div class="spy-empty"><b>Not written yet</b><span>Press “Write this email now”.</span><button class="pill-btn accent" id="obRe">✍️ Write this email now</button></div>` : ""}
    </div>`);
    wide(true);
    $("#obBack").onclick = openDesk;
    const edits = () => ({ subject: $("#obSa") ? $("#obSa").value : undefined, subject_b: $("#obSb") ? $("#obSb").value : undefined,
      subject_pick: ($("[name=obS]:checked") || {}).value || "a", body: $("#obBody") ? $("#obBody").value : undefined,
      follow1: $("#obF1") ? $("#obF1").value : undefined, follow2: $("#obF2") ? $("#obF2").value : undefined, notes: $("#obNotes") ? $("#obNotes").value : undefined });
    const clean = o => Object.fromEntries(Object.entries(o).filter(([, v]) => v !== undefined));
    const save = () => api("/api/outreach/mark", { key, what: "edit", data: clean(edits()) });
    if ($("#obSave")) $("#obSave").onclick = async () => { await save(); toast("Saved"); openLead(key); };
    $$("[data-send]").forEach(b => b.onclick = async () => {
      const [which, how] = b.dataset.send.split(":");
      if (!l.sent) await save();
      const f = await api("/api/outreach/lead", { key });
      const url = ((f.mailto || {})[which] || {})[how];
      if (!url) return toast("Couldn't make the email");
      if (how === "mail") location.href = url; else window.open(url, "_blank", "noopener");
      setTimeout(async () => { if (await ask({ text: "Did you send it?", ok: "Yes, I sent it" })) { await api("/api/outreach/mark", { key, what: which === "first" ? "sent" : which }); openLead(key); } }, 1800);
    });
    if ($("#obRe")) $("#obRe").onclick = async () => {
      if (!(await ask({ text: "Write this email again? Your edits to it will be replaced.", ok: "Rewrite" }))) return;
      const r = await api("/api/outreach/rewrite", { key }); toast(r.started ? "Mateo is rewriting it" : "Mateo is busy, try again in a moment"); setTimeout(() => openLead(key), 7000); };
    $$("[data-copy]").forEach(b => b.onclick = async () => { const k = b.dataset.copy; const subj = $("#obSa") ? (($("[name=obS]:checked") || {}).value === "b" ? $("#obSb").value : $("#obSa").value) : (m.subject_pick === "b" && m.subject_b ? m.subject_b : m.subject);
      const text = k === "first" ? "Subject: " + subj + "\n\n" + $("#obBody").value : $("#obF" + k.slice(-1)).value;
      try { await navigator.clipboard.writeText(text); toast("Copied"); } catch (e) { toast("Couldn't copy"); } });
    $$("[data-m]").forEach(b => b.onclick = async () => {
      const what = b.dataset.m;
      if (what === "delete" && !(await ask({ text: `Remove ${l.business} from the pipeline?`, ok: "Remove", danger: true }))) return;
      if (what !== "delete") await save();
      await api("/api/outreach/mark", { key, what }); what === "delete" ? openDesk() : openLead(key);
    });
    if ($("#obEmailGo")) $("#obEmailGo").onclick = async () => { await api("/api/outreach/mark", { key, what: "edit", data: { email: $("#obEmail").value.trim() } }); openLead(key); };
    const ta = $("#obNotes"); if (ta) ta.onchange = save;
  }

  function sendBtns(which) {
    return [["mail", "Open in Mail app"], ["gmail", "Open in Gmail"], ["outlook", "Open in Outlook"]]
      .map(([how, label], i) => `<button class="pill-btn ${i === 0 && which === "first" ? "accent" : ""}" data-send="${which}:${how}">${label}</button>`).join("");
  }

  function addSheet() {
    openSheet(`<h2>Add leads</h2><div class="sub">Aiko's leads come in by themselves. Add others here: one per line, as "Business, email, website" (a pasted table works too).</div>
      <div class="field"><textarea id="obPaste" rows="8" placeholder="Sunny Café, hello@sunnycafe.ae, sunnycafe.ae&#10;Bloom Florists, info@bloom.ae"></textarea></div>
      <div class="sheet-actions"><button class="pill-btn" id="obNo">Cancel</button><button class="pill-btn accent" id="obGo">Add</button></div>`);
    wide(false);
    $("#obNo").onclick = openDesk;
    $("#obGo").onclick = async () => { const r = await api("/api/outreach/add", { text: $("#obPaste").value }); toast(r.added + " lead" + (r.added === 1 ? "" : "s") + " added"); openDesk(); };
  }

  function setSheet(s) {
    openSheet(`<h2>Your pitch</h2><div class="sub">Mateo builds every email on this. Be specific: what you offer, for whom, and why it's worth a reply.</div>
      <div class="field"><label>What you offer them</label><textarea id="osOffer" rows="4" placeholder="e.g. A 5-page website with online ordering in 10 days, from AED 2,500. Free first consultation.">${esc(s.offer)}</textarea></div>
      <div class="two"><div class="field"><label>Your name (sign-off)</label><input id="osSender" value="${esc(s.sender)}" placeholder="${esc(S.settings.owner_name || "Your name")}"></div>
        <div class="field"><label>Tone</label><select id="osTone">${["friendly", "professional", "short and direct", "warm and casual"].map(t => `<option ${t === s.tone ? "selected" : ""}>${t}</option>`).join("")}</select></div></div>
      <div class="field"><label>Signature</label><textarea id="osSig" rows="3" placeholder="Name&#10;Company · phone · website">${esc(s.signature)}</textarea></div>
      <div class="two"><div class="field"><label>Follow-up 1 after (days)</label><input id="osF1" type="number" min="1" max="30" value="${esc(s.follow1)}"></div>
        <div class="field"><label>Follow-up 2 after (days)</label><input id="osF2" type="number" min="2" max="60" value="${esc(s.follow2)}"></div></div>
      <div class="two"><div class="field"><label>Write as which brand?</label><select id="osBrand"><option value="">— my first brand —</option>${S.brands.map(b => `<option value="${esc(b.id)}" ${b.id === s.brand ? "selected" : ""}>${esc(b.name)}</option>`).join("")}</select></div>
        <div class="field"><label>Language</label><input id="osLang" value="${esc(s.language)}" placeholder="English"></div></div>
      <div class="sheet-actions"><button class="pill-btn" id="osNo">Cancel</button><button class="pill-btn accent" id="osGo">Save</button></div>`);
    wide(false);
    $("#osNo").onclick = openDesk;
    $("#osGo").onclick = async () => {
      await api("/api/outreach/settings", { offer: $("#osOffer").value, sender: $("#osSender").value, tone: $("#osTone").value, signature: $("#osSig").value,
        follow1: $("#osF1").value, follow2: $("#osF2").value, brand: $("#osBrand").value, language: $("#osLang").value });
      toast("Saved"); openDesk();
    };
  }

  window.Outreach = { open: openDesk };
})();
