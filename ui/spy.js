/* Zane, the competitor spy: his dashboard. One card per competitor; click one for its timeline, offers, keywords,
   YouTube videos, hashtags and ideas. Website and YouTube only, read once a day; nothing logs in anywhere. */
(function () {
  const KIND = { offer: ["🏷️", "Offer"], offer_end: ["⌛", "Offer ended"], price: ["💲", "Prices"], page: ["📄", "Page"], seo: ["🔎", "SEO"],
    keyword: ["🔤", "Keywords"], cta: ["👆", "Button"], video: ["▶️", "Video"], growth: ["📈", "Growth"], start: ["🔍", "Watching"], problem: ["⚠️", "Problem"] };
  const fmt = n => n == null ? "—" : n >= 1e6 ? (n / 1e6).toFixed(1).replace(/\.0$/, "") + "M" : n >= 1e3 ? (n / 1e3).toFixed(1).replace(/\.0$/, "") + "K" : String(n);
  const ago = s => { if (!s) return "not checked yet"; const d = Math.round((Date.now() - new Date(s.replace(" ", "T"))) / 6e4);
    return d < 2 ? "just now" : d < 60 ? d + " min ago" : d < 1440 ? Math.round(d / 60) + " h ago" : Math.round(d / 1440) + " d ago"; };
  const host = u => { try { return new URL(u).hostname.replace(/^www\./, ""); } catch (e) { return u || ""; } };
  let timer = null;

  function wide(on) { $("#sheet").classList.toggle("spy-wide", !!on); }
  function stopPoll() { if (timer) clearTimeout(timer); timer = null; }

  async function openSpy() {
    stopPoll();
    let st;
    try { st = await api("/api/spy/state", {}); } catch (e) { return toast(e.message); }
    const cs = st.competitors || [];
    openSheet(`<div class="spy">
      <div class="spy-head"><div><h2>🔍 Zane · Competitor spy</h2>
        <div class="sub">Every day he reads each competitor's website and YouTube channel and shows you what changed. Public pages only; he never logs in anywhere.</div></div>
        <div class="spy-acts">${cs.length ? `<button class="pill-btn" id="spyAll">↻ Check all now</button><button class="pill-btn" id="spyExp">⬇ Export</button>` : ""}<button class="pill-btn accent" id="spyAdd">＋ Add competitor</button></div></div>
      ${running(st)}
      ${cs.length ? `<div class="spy-grid">${cs.map(card).join("")}</div>` : `<div class="spy-empty"><b>No competitors yet</b><span>Add a competitor's website and YouTube channel. Zane takes his first look straight away, then checks every day.</span></div>`}
      <div class="spy-foot"><span class="hint">${st.has_key ? "YouTube numbers are on (your key is saved)." : "Tip: a free YouTube key adds subscriber counts, views and video tags."}</span> <button class="act" id="spyKey">${st.has_key ? "Change YouTube key" : "Add a YouTube key"}</button></div>
    </div>`);
    wide(true);
    $("#spyAdd").onclick = () => editComp(null);
    if ($("#spyAll")) $("#spyAll").onclick = async () => { await api("/api/spy/check", {}); toast("Zane is checking everyone"); openSpy(); };
    if ($("#spyExp")) $("#spyExp").onclick = () => exportSheet(null);
    $("#spyKey").onclick = keySheet;
    $$("[data-comp]").forEach(x => x.onclick = () => openComp(x.dataset.comp));
    if (st.running && st.running.on) timer = setTimeout(() => { if ($(".spy")) openSpy(); }, 4000);
  }

  function running(st) {
    const r = st.running || {};
    return r.on ? `<div class="spy-run"><span class="spy-dot"></span>Checking ${esc(r.who || "")}${r.step ? " · " + esc(r.step) : ""}…</div>` : "";
  }

  function card(c) {
    return `<button class="spy-card" data-comp="${esc(c.id)}">
      <span class="spy-fav">${esc((c.name || "?")[0].toUpperCase())}</span>
      <b>${esc(c.name)}</b><small>${esc(host(c.website) || "YouTube only")}</small>
      <span class="spy-stats"><span><i>${c.new_this_week}</i>new this week</span><span><i>${c.offers}</i>offers</span>
        <span><i>${c.subscribers != null ? fmt(c.subscribers) : c.videos_per_week || "—"}</i>${c.subscribers != null ? "subscribers" : "videos/wk"}</span></span>
      <span class="spy-latest">${c.problem ? "⚠️ " + esc(c.problem) : esc(c.latest || "Waiting for the first check")}</span>
      <span class="spy-when">${ago(c.checked)}</span></button>`;
  }

  async function openComp(id) {
    stopPoll();
    let v;
    try { v = await api("/api/spy/view", { id }); } catch (e) { return toast(e.message); }
    if (v.error) return toast(v.error);
    const c = v.competitor;
    const links = [["website", "🌐 Website"], ["youtube", "▶️ YouTube"], ["instagram", "📸 Instagram"], ["tiktok", "🎵 TikTok"], ["facebook", "📘 Facebook"], ["linkedin", "💼 LinkedIn"], ["x", "𝕏"]]
      .filter(([k]) => c[k]).map(([k, l]) => `<a class="chip" href="${esc(/^https?:/.test(c[k]) ? c[k] : "https://" + c[k].replace(/^@/, k === "youtube" ? "youtube.com/@" : ""))}" target="_blank" rel="noopener">${l}</a>`).join("")
      + `<a class="chip" href="https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=ALL&q=${encodeURIComponent(c.name)}" target="_blank" rel="noopener">📣 See their live ads</a>`;
    const ev = (v.events || []).filter(e => e.kind !== "start");
    openSheet(`<div class="spy">
      <div class="spy-head"><div><button class="act" id="spyBack">← All competitors</button><h2>${esc(c.name)}</h2>
        <div class="sub">${esc(v.title || host(c.website))}${v.checked ? " · checked " + ago(v.checked) : ""}</div></div>
        <div class="spy-acts"><button class="pill-btn" id="spyNow">↻ Check now</button><button class="pill-btn" id="spyEdit">Edit</button><button class="pill-btn" id="spyExp1">⬇ Export</button></div></div>
      <div class="spy-links">${links}</div>
      ${v.web_error ? `<div class="spy-warn">⚠️ ${esc(v.web_error)}</div>` : ""}${v.yt_error ? `<div class="spy-warn">⚠️ ${esc(v.yt_error)}</div>` : ""}
      <div class="spy-kpis">
        ${kpi(v.new_this_week, "changes this week")}${kpi(v.offers.length, "offers on their site")}${kpi(v.pages || "—", "pages watched")}
        ${kpi(v.subscribers != null ? fmt(v.subscribers) : "—", "YouTube subscribers")}${kpi(v.videos_per_week || "—", "videos per week")}${kpi(v.total_views != null ? fmt(v.total_views) : "—", "total YouTube views")}
      </div>
      ${spark(v.growth)}
      <div class="spy-cols">
        <section class="spy-box"><h3>What changed</h3>${ev.length ? `<ol class="spy-tl">${ev.slice(0, 40).map(e => `<li><span class="spy-k">${(KIND[e.kind] || ["•"])[0]}</span>
          <span><b>${esc(e.text)}</b>${e.detail ? `<small>${/^https?:/.test(e.detail) ? `<a href="${esc(e.detail)}" target="_blank" rel="noopener">${esc(e.detail)}</a>` : esc(e.detail)}</small>` : ""}</span><em>${esc(e.date)}</em></li>`).join("")}</ol>`
          : `<p class="hint">Nothing changed yet. Zane compares each day with the last, so changes show up from his second check.</p>`}</section>
        <section class="spy-box"><h3>💡 Ideas for you <small>suggestions</small></h3>${v.ideas.length ? `<ul class="spy-ideas">${v.ideas.map(i => `<li>${esc(i)}</li>`).join("")}</ul>` : `<p class="hint">Ideas appear after a check when your AI model is running.</p>`}
          <h3>🏷️ Offers on their site</h3>${v.offers.length ? `<ul class="spy-list">${v.offers.map(o => `<li>${esc(o)}</li>`).join("")}</ul>` : `<p class="hint">No offers spotted right now.</p>`}
          ${v.prices.length ? `<h3>💲 Prices seen</h3><div class="spy-tags">${v.prices.slice(0, 20).map(p => `<span>${esc(p)}</span>`).join("")}</div>` : ""}</section>
      </div>
      <div class="spy-cols">
        <section class="spy-box"><h3>🔤 Words they use most</h3>${v.keywords.length ? `<div class="spy-tags big">${v.keywords.slice(0, 24).map((k, i) => `<span style="opacity:${Math.max(.45, 1 - i * .025)}">${esc(k)}</span>`).join("")}</div>` : `<p class="hint">Appears after the first website check.</p>`}
          ${v.phrases.length ? `<h3>Phrases</h3><div class="spy-tags">${v.phrases.map(k => `<span>${esc(k)}</span>`).join("")}</div>` : ""}
          ${v.desc ? `<h3>How they describe themselves (Google)</h3><p class="spy-q">“${esc(v.desc)}”</p>` : ""}
          ${v.buttons.length ? `<h3>Their buttons</h3><div class="spy-tags">${v.buttons.map(k => `<span>${esc(k)}</span>`).join("")}</div>` : ""}
          ${v.headings.length ? `<h3>Headlines on their site</h3><ul class="spy-list small">${v.headings.slice(0, 10).map(h => `<li>${esc(h)}</li>`).join("")}</ul>` : ""}</section>
        <section class="spy-box"><h3>#️⃣ Hashtags and tags</h3>${v.hashtags.length ? `<div class="spy-tags">${v.hashtags.map(k => `<span>${esc(k)}</span>`).join("")}</div>` : `<p class="hint">${c.youtube ? "From their videos' descriptions" + (v.has_key ? " and tags." : ". Add a YouTube key to see their video tags too.") : "Add their YouTube channel or paste some of their posts."}</p>`}
          <h3>▶️ Latest videos</h3>${v.videos.length ? `<ul class="spy-vids">${v.videos.slice(0, 8).map(x => `<li><a href="https://www.youtube.com/watch?v=${esc(x.id)}" target="_blank" rel="noopener">
            <img src="https://i.ytimg.com/vi/${esc(x.id)}/mqdefault.jpg" alt=""><span><b>${esc(x.title)}</b><small>${esc(x.published)} · ${fmt(x.views || 0)} views${x.likes ? " · " + fmt(x.likes) + " likes" : ""}</small></span></a></li>`).join("")}</ul>`
          : `<p class="hint">${c.youtube ? "Appears after the first check." : "Add their YouTube channel to see their videos."}</p>`}
          <h3>📋 Their social posts <small>pasted by you</small></h3>
          <textarea id="spyPaste" rows="3" placeholder="Copy a few captions from their Instagram, TikTok or ads and paste them here (leave a blank line between posts)."></textarea>
          <div class="sheet-actions" style="margin-top:6px"><button class="pill-btn" id="spyPasteGo">Add posts</button></div>
          ${v.posts.length ? `<ul class="spy-list small">${v.posts.slice(0, 6).map(p => `<li>${p.offer ? "🏷️ " : ""}${esc(p.text.slice(0, 160))}${p.text.length > 160 ? "…" : ""}</li>`).join("")}</ul>` : ""}</section>
      </div>
    </div>`);
    wide(true);
    $("#spyBack").onclick = openSpy;
    $("#spyNow").onclick = async () => { await api("/api/spy/check", { id }); toast("Zane is checking " + c.name); setTimeout(() => openComp(id), 2500); };
    $("#spyEdit").onclick = () => editComp(c);
    $("#spyExp1").onclick = () => exportSheet([id]);
    $("#spyPasteGo").onclick = async () => { const t = $("#spyPaste").value.trim(); if (!t) return $("#spyPaste").focus(); await api("/api/spy/posts", { id, text: t }); toast("Added"); openComp(id); };
  }

  function kpi(n, label) { return `<div class="spy-kpi"><b>${esc(String(n))}</b><span>${esc(label)}</span></div>`; }

  function spark(g) {
    const pts = (g || []).filter(x => x.subs != null);
    if (pts.length < 2) return "";
    const W = 640, H = 70, min = Math.min(...pts.map(p => p.subs)), max = Math.max(...pts.map(p => p.subs)), span = Math.max(1, max - min);
    const xy = pts.map((p, i) => [i * W / (pts.length - 1), H - 6 - (p.subs - min) / span * (H - 14)]);
    return `<div class="spy-spark"><span>YouTube subscribers · ${esc(pts[0].date)} → ${esc(pts[pts.length - 1].date)}</span>
      <svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none"><polyline fill="none" stroke="var(--accent,#83A94B)" stroke-width="2.5" points="${xy.map(p => p.join(",")).join(" ")}"/></svg>
      <em>${fmt(pts[0].subs)} → ${fmt(pts[pts.length - 1].subs)}</em></div>`;
  }

  function editComp(c) {
    const x = c || { name: "", website: "", youtube: "", instagram: "", tiktok: "", facebook: "", linkedin: "", x: "", brand: "", notes: "" };
    const field = (k, label, ph) => `<div class="field"><label>${label}</label><input id="sp_${k}" value="${esc(x[k] || "")}" placeholder="${esc(ph)}"></div>`;
    openSheet(`<h2>${c ? "Edit " + esc(c.name) : "Add a competitor"}</h2>
      <div class="sub">Zane watches their website and YouTube channel every day. The other links are shortcuts on the dashboard; he never logs in anywhere.</div>
      ${field("name", "Name", "e.g. Sweet Crumbs Bakery")}
      ${field("website", "Website", "sweetcrumbs.ae")}
      ${field("youtube", "YouTube channel", "youtube.com/@sweetcrumbs")}
      <div class="two">${field("instagram", "Instagram (link only)", "instagram.com/sweetcrumbs")}${field("tiktok", "TikTok (link only)", "tiktok.com/@sweetcrumbs")}</div>
      <div class="two">${field("facebook", "Facebook (link only)", "facebook.com/sweetcrumbs")}${field("linkedin", "LinkedIn (link only)", "")}</div>
      <div class="field"><label>Compare against my brand</label><select id="sp_brand"><option value="">— my first brand —</option>${S.brands.map(b => `<option value="${esc(b.id)}" ${b.id === x.brand ? "selected" : ""}>${esc(b.name)}</option>`).join("")}</select>
        <span class="hint">Zane's ideas are written for this brand.</span></div>
      <div class="sheet-actions">${c ? `<button class="pill-btn danger" id="spDel">Remove</button>` : ""}<button class="pill-btn" id="spCancel">Cancel</button><button class="pill-btn accent" id="spSave">${c ? "Save" : "Start watching"}</button></div>`);
    wide(false);
    $("#spCancel").onclick = () => c ? openComp(c.id) : openSpy();
    $("#spSave").onclick = async () => {
      const body = { id: c ? c.id : "" };
      ["name", "website", "youtube", "instagram", "tiktok", "facebook", "linkedin"].forEach(k => body[k] = $("#sp_" + k).value.trim());
      body.x = x.x || ""; body.brand = $("#sp_brand").value; body.notes = x.notes || "";
      try { const r = await api("/api/spy/save", { competitor: body }); if (r.error) return toast(r.error); toast(c ? "Saved" : "Zane is taking a first look"); openSpy(); }
      catch (e) { toast(e.message); }
    };
    if (c) $("#spDel").onclick = async () => {
      if (!(await ask({ text: `Stop watching ${c.name}? Their history in the dashboard is deleted too (exports in your folders stay).`, ok: "Remove", danger: true }))) return;
      await api("/api/spy/delete", { id: c.id }); openSpy();
    };
  }

  function exportSheet(ids) {
    openSheet(`<h2>Export</h2><div class="sub">A Word report and an Excel sheet (summary, timeline, keywords, videos, offers) saved in a "Competitors" folder.</div>
      <div class="field"><label>Save in which brand's folder?</label><select id="spxBrand"><option value="">Files folder › Competitors</option>${S.brands.map(b => `<option value="${esc(b.id)}">${esc(b.name)}</option>`).join("")}</select></div>
      <div class="sheet-actions"><button class="pill-btn" id="spxNo">Cancel</button><button class="pill-btn accent" id="spxGo">⬇ Export ${ids ? "this competitor" : "all competitors"}</button></div>`);
    wide(false);
    $("#spxNo").onclick = () => ids ? openComp(ids[0]) : openSpy();
    $("#spxGo").onclick = async () => {
      $("#spxGo").disabled = true;
      try { const r = await api("/api/spy/export", { ids, brand: $("#spxBrand").value }); if (r.error) throw new Error(r.error);
        toast("Saved in " + r.folder); ids ? openComp(ids[0]) : openSpy(); }
      catch (e) { toast(e.message); $("#spxGo").disabled = false; }
    };
  }

  function keySheet() {
    openSheet(`<h2>YouTube key</h2><div class="sub">Optional. With a free YouTube Data API key Zane also tracks subscribers, total views and each video's tags. Without it he still sees every new video and its views.</div>
      <ol class="hint" style="line-height:1.6"><li>Open console.cloud.google.com and create a project (free).</li><li>Turn on "YouTube Data API v3".</li><li>Credentials › Create credentials › API key, then paste it here.</li></ol>
      <div class="field"><label>API key</label><input id="spyKeyIn" type="password" autocomplete="off" placeholder="AIza…"></div>
      <span class="hint">Kept in ${navigator.platform.startsWith("Mac") ? "Keychain" : "Credential Manager"}, never in a file. Leave empty and save to remove it.</span>
      <div class="sheet-actions"><button class="pill-btn" id="spkNo">Cancel</button><button class="pill-btn accent" id="spkGo">Save</button></div>`);
    wide(false);
    $("#spkNo").onclick = openSpy;
    $("#spkGo").onclick = async () => { await api("/api/spy/key", { key: $("#spyKeyIn").value }); toast("Saved"); openSpy(); };
  }

  window.Spy = { open: openSpy };
  const _close = window.closeSheet;
  window.closeSheet = function () { stopPoll(); wide(false); return _close.apply(this, arguments); };
})();
