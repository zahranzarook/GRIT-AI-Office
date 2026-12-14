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

  async function openComp(id, tab) {
    stopPoll();
    tab = tab || "overview";
    let v;
    try { v = await api("/api/spy/view", { id }); } catch (e) { return toast(e.message); }
    if (v.error) return toast(v.error);
    const c = v.competitor, y = v.yt || {};
    const links = [["website", "🌐 Website"], ["youtube", "▶️ YouTube"], ["instagram", "📸 Instagram"], ["tiktok", "🎵 TikTok"], ["facebook", "📘 Facebook"], ["linkedin", "💼 LinkedIn"], ["x", "𝕏"]]
      .filter(([k]) => c[k]).map(([k, l]) => `<a class="chip" href="${esc(/^https?:/.test(c[k]) ? c[k] : "https://" + c[k].replace(/^@/, k === "youtube" ? "youtube.com/@" : ""))}" target="_blank" rel="noopener">${l}</a>`).join("")
      + `<a class="chip" href="https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=ALL&q=${encodeURIComponent(c.name)}" target="_blank" rel="noopener">📣 See their live ads</a>`;
    const TABS = [["overview", "Overview"], ["youtube", "YouTube"], ["website", "Website"], ["posts", "Their posts"]];
    const body = { overview: tabOverview, youtube: tabYouTube, website: tabWebsite, posts: tabPosts }[tab](v, c, y);
    openSheet(`<div class="spy">
      <div class="spy-head"><div><button class="act" id="spyBack">← All competitors</button><h2>${esc(c.name)}</h2>
        <div class="sub">${esc(v.title || host(c.website))}${v.checked ? " · checked " + ago(v.checked) : ""}</div></div>
        <div class="spy-acts"><button class="pill-btn" id="spyNow">↻ Check now</button><button class="pill-btn" id="spyEdit">Edit</button><button class="pill-btn" id="spyExp1">⬇ Export</button></div></div>
      <div class="spy-links">${links}</div>
      ${v.web_error ? `<div class="spy-warn">⚠️ ${esc(v.web_error)}</div>` : ""}${v.yt_error ? `<div class="spy-warn">⚠️ ${esc(v.yt_error)}</div>` : ""}
      <div class="spy-tabs">${TABS.map(([k, l]) => `<button class="${k === tab ? "on" : ""}" data-tab="${k}">${l}</button>`).join("")}</div>
      ${body}
    </div>`);
    wide(true);
    $$(".spy-tabs [data-tab]").forEach(x => x.onclick = () => openComp(id, x.dataset.tab));
    $("#spyBack").onclick = openSpy;
    $("#spyNow").onclick = async () => { await api("/api/spy/check", { id }); toast("Zane is checking " + c.name); setTimeout(() => openComp(id, tab), 2500); };
    $("#spyEdit").onclick = () => editComp(c);
    $("#spyExp1").onclick = () => exportSheet([id]);
    if ($("#spyPasteGo")) $("#spyPasteGo").onclick = async () => { const t = $("#spyPaste").value.trim(); if (!t) return $("#spyPaste").focus(); await api("/api/spy/posts", { id, text: t }); toast("Added"); openComp(id, "posts"); };
    if ($("#spyKey2")) $("#spyKey2").onclick = keySheet;
  }

  function tabOverview(v, c, y) {
    const ev = (v.events || []).filter(e => e.kind !== "start");
    return `<div class="spy-kpis">
        ${kpi(v.new_this_week, "changes this week")}${kpi(v.offers.length, "offers on their site")}${kpi(v.pages || "—", "pages watched")}
        ${kpi(v.subscribers != null ? fmt(v.subscribers) : "—", "YouTube subscribers")}${kpi(y.avg_views ? fmt(y.avg_views) : "—", "avg views per video")}${kpi(v.videos_per_week || "—", "videos per week")}
      </div>
      <div class="spy-cols">
        <section class="spy-box"><h3>What changed</h3>${ev.length ? `<ol class="spy-tl">${ev.slice(0, 40).map(e => `<li><span class="spy-k">${(KIND[e.kind] || ["•"])[0]}</span>
          <span><b>${esc(e.text)}</b>${e.detail ? `<small>${/^https?:/.test(e.detail) ? `<a href="${esc(e.detail)}" target="_blank" rel="noopener">${esc(e.detail)}</a>` : esc(e.detail)}</small>` : ""}</span><em>${esc(e.date)}</em></li>`).join("")}</ol>`
          : `<p class="hint">Nothing changed yet. Zane compares each day with the last, so changes show up from his second check.</p>`}</section>
        <section class="spy-box"><h3>💡 Ideas for you <small>suggestions</small></h3>${v.ideas.length ? `<ul class="spy-ideas">${v.ideas.map(i => `<li>${esc(i)}</li>`).join("")}</ul>` : `<p class="hint">Ideas appear after a check when your AI model is running.</p>`}
          <h3>🏷️ Offers on their site</h3>${v.offers.length ? `<ul class="spy-list">${v.offers.map(o => `<li>${esc(o)}</li>`).join("")}</ul>` : `<p class="hint">No offers spotted right now.</p>`}
          ${v.prices.length ? `<h3>💲 Prices seen</h3><div class="spy-tags">${v.prices.slice(0, 20).map(p => `<span>${esc(p)}</span>`).join("")}</div>` : ""}
          ${y.rising && y.rising.length ? `<h3>🔥 Rising on YouTube</h3><ul class="spy-list">${y.rising.slice(0, 3).map(x => `<li>${esc(x.title)} <small>+${fmt(x.gained)} views since yesterday</small></li>`).join("")}</ul>` : ""}</section>
      </div>`;
  }

  function tabYouTube(v, c, y) {
    if (!c.youtube) return `<div class="spy-empty"><b>No YouTube channel added</b><span>Edit this competitor and paste their channel link (youtube.com/@name).</span></div>`;
    if (!v.videos.length) return `<div class="spy-empty"><b>Waiting for the first check</b><span>Press "Check now" or wait for Zane's daily round.</span></div>`;
    const keyNote = y.full ? "" : `<div class="spy-note">Without a YouTube key Zane sees their latest 15 videos and their views. <b>Add a free key</b> to unlock subscribers, likes, comments, lengths, tags, Shorts and up to 200 videos. <button class="act" id="spyKey2">Add a YouTube key</button></div>`;
    const t = y.titles || {};
    const maxW = Math.max(1, ...(y.weeks || []).map(w => w.n));
    const maxH = Math.max(1, ...(y.heat || []).flat());
    const DAYN = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
    const len = s => !s ? "—" : s < 60 ? s + "s" : s < 3600 ? Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0") : Math.floor(s / 3600) + "h" + String(Math.floor(s % 3600 / 60)).padStart(2, "0");
    return `${keyNote}
      <div class="spy-kpis">
        ${kpi(v.subscribers != null ? fmt(v.subscribers) : "—", "subscribers" + (v.subscribers != null ? " (rounded by YouTube)" : ""))}${kpi(v.total_views != null ? fmt(v.total_views) : "—", "total views")}
        ${kpi(y.video_count != null ? fmt(y.video_count) : fmt(y.count), "videos on the channel")}${kpi(fmt(y.avg_views || 0), "avg views (last 90 days)")}
        ${kpi(y.engagement != null ? y.engagement + "%" : "—", "engagement (likes + comments ÷ views)")}${kpi(v.videos_per_week || "—", "uploads per week")}
      </div>
      ${lineChart(y.growth, "subs", "Subscribers")}${lineChart(y.growth, "views", "Total channel views")}
      <div class="spy-cols">
        <section class="spy-box"><h3>📅 Uploads per week <small>last 12 weeks</small></h3>
          <div class="spy-bars">${(y.weeks || []).map(w => `<div title="${esc(w.week)}: ${w.n}"><i style="height:${Math.round(w.n / maxW * 100)}%"></i><span>${w.n}</span></div>`).join("")}</div>
          <h3>🕒 When they post <small>your time</small></h3>
          <div class="spy-heat"><span></span>${[0, 3, 6, 9, 12, 15, 18, 21].map(hh => `<b style="grid-column:span 3">${hh}</b>`).join("")}
            ${(y.heat || []).map((row, d) => `<span>${DAYN[d]}</span>${row.map((n, hh) => `<i title="${DAYN[d]} ${hh}:00 · ${n} video${n === 1 ? "" : "s"}" style="opacity:${n ? .25 + .75 * n / maxH : .07}"></i>`).join("")}`).join("")}</div>
          <h3>🎬 Content mix</h3>
          <div class="spy-mix"><div class="spy-mixbar"><i style="width:${y.shorts_share || 0}%"></i></div>
            <span>${y.full ? `Shorts ${y.shorts_share}% · long videos ${100 - (y.shorts_share || 0)}%` : "Add a YouTube key to split Shorts from long videos"}</span>
            ${y.full ? `<span>Shorts average ${fmt(y.shorts_avg)} views · long videos average ${fmt(y.long_avg)} views · typical length ${len(y.median_len)}</span>` : ""}</div></section>
        <section class="spy-box"><h3>✍️ How they write titles</h3>
          <div class="spy-kpis mini">${kpi(t.avg_len || 0, "characters on average")}${kpi((t.numbers || 0) + "%", "use a number")}${kpi((t.questions || 0) + "%", "ask a question")}${kpi((t.emoji || 0) + "%", "use an emoji")}${kpi((t.caps || 0) + "%", "use CAPITALS")}</div>
          <h3>Words in their most-viewed titles</h3><div class="spy-tags big">${(y.title_words || []).map(w => `<span>${esc(w)}</span>`).join("") || `<span class="hint">—</span>`}</div>
          <h3>#️⃣ Tags and hashtags they use most</h3><div class="spy-tags">${(y.tags || []).map(([k, n]) => `<span>${esc(k)} <small>${n}</small></span>`).join("") || `<span class="hint">${y.full ? "None on their recent videos." : "Add a YouTube key to see each video's tags."}</span>`}</div>
          ${(y.channel_keywords || []).length ? `<h3>Their channel keywords</h3><div class="spy-tags">${y.channel_keywords.map(k => `<span>${esc(k.replace(/"/g, ""))}</span>`).join("")}</div>` : ""}
          ${y.about ? `<h3>Channel description${y.country ? " · " + esc(y.country) : ""}${y.since ? " · since " + esc(y.since.slice(0, 4)) : ""}</h3><p class="spy-q">${esc(y.about.slice(0, 400))}${y.about.length > 400 ? "…" : ""}</p>` : ""}</section>
      </div>
      ${y.rising && y.rising.length ? `<section class="spy-box"><h3>🔥 Rising now <small>most views gained since yesterday</small></h3>${vidTable(y.rising, true)}</section>` : ""}
      <section class="spy-box"><h3>🏆 Most viewed <small>of their latest ${y.count} videos</small></h3>${vidTable(y.top || [], false)}</section>
      <section class="spy-box"><h3>🆕 Latest uploads</h3>${vidTable(v.videos.slice(0, 10), false)}</section>`;
  }

  function vidTable(list, gained) {
    const len = s => !s ? "" : s < 60 ? s + "s" : Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0");
    return `<div class="spy-table"><table><thead><tr><th></th><th>Video</th>${gained ? "<th>Gained</th>" : ""}<th>Views</th><th>Likes</th><th>Comments</th><th>Eng.</th><th>Length</th><th>Posted</th></tr></thead><tbody>
      ${list.map(x => { const eng = x.views && x.likes != null ? ((100 * ((x.likes || 0) + (x.comments || 0))) / x.views).toFixed(1) + "%" : "—";
        return `<tr><td><a href="https://www.youtube.com/watch?v=${esc(x.id)}" target="_blank" rel="noopener"><img src="https://i.ytimg.com/vi/${esc(x.id)}/mqdefault.jpg" alt=""></a></td>
        <td><a href="https://www.youtube.com/watch?v=${esc(x.id)}" target="_blank" rel="noopener"><b>${esc(x.title)}</b></a>${x.short ? ` <span class="spy-badge">Short</span>` : ""}
          ${(x.tags || []).length || (x.hashtags || []).length ? `<small>${esc([...(x.hashtags || []), ...(x.tags || [])].slice(0, 6).join(" · "))}</small>` : ""}</td>
        ${gained ? `<td class="up">+${fmt(x.gained)}</td>` : ""}<td>${fmt(x.views || 0)}</td><td>${x.likes != null ? fmt(x.likes) : "—"}</td><td>${x.comments != null ? fmt(x.comments) : "—"}</td>
        <td>${eng}</td><td>${len(x.seconds)}</td><td>${esc(x.published)}</td></tr>`; }).join("")}</tbody></table></div>`;
  }

  function tabWebsite(v, c) {
    if (!c.website) return `<div class="spy-empty"><b>No website added</b><span>Edit this competitor and add their website.</span></div>`;
    return `<div class="spy-cols">
        <section class="spy-box"><h3>🔤 Words they use most</h3>${v.keywords.length ? `<div class="spy-tags big">${v.keywords.slice(0, 30).map((k, i) => `<span style="opacity:${Math.max(.45, 1 - i * .02)}">${esc(k)}</span>`).join("")}</div>` : `<p class="hint">Appears after the first website check.</p>`}
          ${v.phrases.length ? `<h3>Phrases</h3><div class="spy-tags">${v.phrases.map(k => `<span>${esc(k)}</span>`).join("")}</div>` : ""}
          ${v.desc ? `<h3>How they describe themselves on Google</h3><p class="spy-q">“${esc(v.desc)}”</p>` : ""}
          ${v.buttons.length ? `<h3>Their buttons (calls to action)</h3><div class="spy-tags">${v.buttons.map(k => `<span>${esc(k)}</span>`).join("")}</div>` : ""}
          ${v.headings.length ? `<h3>Headlines on their site</h3><ul class="spy-list small">${v.headings.map(h => `<li>${esc(h)}</li>`).join("")}</ul>` : ""}</section>
        <section class="spy-box"><h3>🏷️ Offers</h3>${v.offers.length ? `<ul class="spy-list">${v.offers.map(o => `<li>${esc(o)}</li>`).join("")}</ul>` : `<p class="hint">No offers spotted right now.</p>`}
          ${v.prices.length ? `<h3>💲 Prices seen</h3><div class="spy-tags">${v.prices.map(p => `<span>${esc(p)}</span>`).join("")}</div>` : ""}
          <h3>📄 Pages Zane watches <small>${v.page_list.length}</small></h3><ul class="spy-list small">${v.page_list.map(p => `<li><a href="${esc(p.url)}" target="_blank" rel="noopener">${esc(p.title || p.url)}</a></li>`).join("")}</ul></section>
      </div>`;
  }

  function tabPosts(v) {
    return `<section class="spy-box"><h3>📋 Their social posts <small>pasted by you</small></h3>
      <p class="hint">Copy captions from their Instagram, TikTok, Facebook or ads (the "See their live ads" button) and paste them here, with a blank line between posts. Zane pulls out hashtags and offers and adds them to the dashboard and exports.</p>
      <textarea id="spyPaste" rows="5" placeholder="Paste captions here…"></textarea>
      <div class="sheet-actions" style="margin-top:6px"><button class="pill-btn accent" id="spyPasteGo">Add posts</button></div>
      ${v.posts.length ? `<ul class="spy-posts">${v.posts.map(p => `<li><em>${esc(p.date)}${p.offer ? " · 🏷️ offer" : ""}</em>${esc(p.text)}${p.hashtags.length ? `<small>${esc(p.hashtags.join(" "))}</small>` : ""}</li>`).join("")}</ul>` : ""}</section>`;
  }

  function lineChart(g, key, label) {
    const pts = (g || []).filter(x => x[key] != null);
    if (pts.length < 2) return "";
    const W = 640, H = 70, vals = pts.map(p => p[key]), min = Math.min(...vals), max = Math.max(...vals), span = Math.max(1, max - min);
    const xy = pts.map((p, i) => [i * W / (pts.length - 1), H - 6 - (p[key] - min) / span * (H - 14)]);
    const d = vals[vals.length - 1] - vals[0];
    return `<div class="spy-spark"><span>${esc(label)} · ${esc(pts[0].date)} → ${esc(pts[pts.length - 1].date)}</span>
      <svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none"><polyline fill="none" stroke="var(--accent,#83A94B)" stroke-width="2.5" points="${xy.map(p => p.join(",")).join(" ")}"/></svg>
      <em>${fmt(vals[0])} → ${fmt(vals[vals.length - 1])} (${d >= 0 ? "+" : ""}${fmt(d)})</em></div>`;
  }

  function kpi(n, label) { return `<div class="spy-kpi"><b>${esc(String(n))}</b><span>${esc(label)}</span></div>`; }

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
