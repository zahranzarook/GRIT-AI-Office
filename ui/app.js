/* AI Office — UI logic */
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const isSi = () => false;  // (English only)

let S = { settings: {}, bots: [], brands: [], health: {}, runs: [] };
let voiceLang = "en-US";
let busy = false;
let mode = localStorage.getItem("grit.mode") || "solo";

const JOBS = {
  agent: { label: "Custom job", hint: "Describe anything in plain English; it works it out with tools", icon: "✨" },
  manage: { label: "Boss / review", hint: "Checks everyone & approves drafts", icon: "👔" },
  research_write: { label: "Search + write", hint: "Researches, then writes the piece", icon: "✍️" },
  research: { label: "Research", hint: "Searches the web & summarises", icon: "🔎" },
  write: { label: "Write content", hint: "Posts, scripts, captions in a brand voice", icon: "✍️" },
  polish: { label: "Polish & save Word", hint: "Gemini expands it, saves a Word file", icon: "✨" },
  email: { label: "Email summary", hint: "Reads your inbox (read-only)", icon: "📬" },
  video: { label: "Make video", hint: "Episode folder → finished MP4 (Matte, Bold captions, Playful shapes or Free)", icon: "🎬" },
  chat: { label: "Think", hint: "Any custom job using your local AI model", icon: "🧠" },
  outreach: { label: "Outreach desk", hint: "Personal emails to leads, follow-ups and replies; you send them yourself", icon: "✉️" },
  spy: { label: "Competitor spy", hint: "Watches competitors' websites and YouTube every day; opens a dashboard", icon: "🔍" },
};
const DAYS = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"];

/* ───────── api ───────── */
async function api(path, body) {
  const opts = { headers: { "X-Grit-Token": window.GRIT_TOKEN } };
  if (body !== undefined) { opts.method = "POST"; opts.body = JSON.stringify(body); opts.headers["Content-Type"] = "application/json"; }
  let r;
  try { r = await fetch(path, opts); }
  catch (e) {  // no answer at all: the office behind this window has stopped (quit, crashed, or a new version installed)
    throw new Error("The office isn't running right now. Close this window and open GRIT AI Office again.");
  }
  if (r.status === 403) { location.reload(); throw new Error("The office restarted, reloading…"); } // new session code after a restart
  const data = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(data.error || ("Request failed (" + r.status + ")"));
  return data;
}
let stopReq = false, currentJob = null, stopGen = 0;
async function waitJob(id, onStep) {
  let seen = 0, wait = 150; currentJob = id; const gen = stopGen;   // only a Stop pressed during THIS wait ends it
  for (;;) {
    await new Promise(r => setTimeout(r, wait)); wait = Math.min(700, wait + 60);   // quick checks first: chat replies land fast
    const j = await api("/api/job/" + id);
    if (j.steps && j.steps.length > seen) { onStep && onStep(j.steps); seen = j.steps.length; }
    if (stopGen !== gen) throw new Error("Stopped");
    if (j.status === "done") return j.result;
    if (j.status === "stopped") throw new Error("Stopped");
    if (j.status === "error") throw new Error(j.error);
    if (j.status === "missing") throw new Error("The job was lost. Is the app still running?");
  }
}
/* In-app yes/no and text questions. Native confirm()/prompt() don't reliably answer inside the app's own window,
   so every question is asked here. ask({text, ok, cancel, input, value, danger}) → true/false, or the typed text / null. */
function ask(o) {
  if (typeof o === "string") o = { text: o };
  return new Promise(done => {
    const d = document.createElement("div");
    d.className = "askd";
    d.innerHTML = `<div class="askd-card" role="dialog" aria-modal="true"><p>${esc(o.text || "")}</p>
      ${o.input ? `<input class="askd-in" value="${esc(o.value || "")}" placeholder="${esc(o.placeholder || "")}">` : ""}
      <div class="askd-row"><button class="pill-btn" data-no>${esc(o.cancel || "Cancel")}</button>
        <button class="pill-btn accent${o.danger ? " danger" : ""}" data-yes>${esc(o.ok || "OK")}</button></div></div>`;
    document.body.appendChild(d);
    const inp = d.querySelector(".askd-in");
    const end = v => { d.remove(); document.removeEventListener("keydown", key, true); done(v); };
    const yes = () => end(o.input ? (inp.value.trim() || null) : true), no = () => end(o.input ? null : false);
    const key = e => { if (e.key === "Escape") { e.preventDefault(); no(); } else if (e.key === "Enter") { e.preventDefault(); yes(); } };
    d.querySelector("[data-yes]").onclick = yes; d.querySelector("[data-no]").onclick = no;
    d.onclick = e => { if (e.target === d) no(); };
    document.addEventListener("keydown", key, true);
    (inp || d.querySelector("[data-yes]")).focus();
  });
}
function toast(t) { const el = $("#toast"); el.textContent = t; el.classList.add("on"); clearTimeout(el._t); el._t = setTimeout(() => el.classList.remove("on"), 2200); }

/* ───────── markdown-lite ───────── */
function md(src) {
  const lines = esc(src).split("\n"); let html = "", list = null;
  const inline = s => s.replace(/\*\*(.+?)\*\*/g, "<b>$1</b>").replace(/(^|[^*])\*(?!\s)(.+?)\*/g, "$1<i>$2</i>")
    .replace(/`([^`]+)`/g, "<code>$1</code>").replace(/(https?:\/\/[^\s)<]+)/g, '<a href="$1" target="_blank">$1</a>');
  const close = () => { if (list) { html += `</${list}>`; list = null; } };
  for (const raw of lines) {
    const l = raw.trimEnd();
    let m;
    if ((m = l.match(/^#{1,4}\s+(.*)/))) { close(); html += `<h4>${inline(m[1])}</h4>`; }
    else if ((m = l.match(/^\s*[-*•]\s+(.*)/))) { if (list !== "ul") { close(); html += "<ul>"; list = "ul"; } html += `<li>${inline(m[1])}</li>`; }
    else if ((m = l.match(/^\s*\d+[.)]\s+(.*)/))) { if (list !== "ol") { close(); html += "<ol>"; list = "ol"; } html += `<li>${inline(m[1])}</li>`; }
    else if (!l.trim()) { close(); }
    else { close(); html += `<p>${inline(l)}</p>`; }
  }
  close(); return html;
}
const plain = t => (t || "").replace(/[#*`>_\[\]]/g, "").replace(/https?:\/\/\S+/g, "").replace(/\n{2,}/g, "\n").trim();

/* ───────── state & header ───────── */
async function load() {
  try {
    S = await api("/api/state");
  } catch (e) { setStatus("bad", "Can't reach the office"); return; }
  $("#appName").textContent = "GRIT AI OFFICE";
  if ($("#soloTab")) $("#soloTab").textContent = S.settings.assistant_name || "Assistant";
  document.title = (S.settings.office_name || "GRIT AI Office").split("|")[0].trim();
  if ($("#greeting")) $("#greeting").textContent = greet();
  if (S.settings.theme && S.settings.theme !== currentTheme() && !load._themed) applyTheme(S.settings.theme);   // the app remembers it too
  if (window.Avatar && $("#heroOrb") && $("#heroOrb").dataset.avatar !== (S.settings.avatar_style || "orb")) Avatar.mount($("#heroOrb"), S.settings.avatar_style || "orb");
  load._themed = true;
  const h = S.health;
  if (!h.ollama) setStatus("bad", "Ollama is off — open the Ollama app");
  else if (!h.model_ok) setStatus("bad", S.settings.model + " not found");
  else setStatus("ok", S.settings.model.replace(":", " · ") + " · local");
  renderBots(); renderBrands(); renderAccounts(); renderOffices();
  if (window.Setup && !S.settings.setup_done && !load._setup) { load._setup = true; Setup.open(); }  // first run
  if (!$("#feed .msg")) restoreHistory();
  if (!$("#meetFeed .msg")) restoreMeeting();
}
function setStatus(kind, text) { $("#status .dot").className = "dot " + kind; $("#status span").textContent = text; }

function setLang() {
  $("#input").placeholder = mode === "meeting" ? "Talk to the team… (@Name for one person)" : "Ask anything…";
  $("#greeting").textContent = greet();
  renderChips();
}
function greet() { const h = new Date().getHours(); const who = (S.settings.user_name || "").trim(); return (h < 12 ? "Good morning" : h < 18 ? "Good afternoon" : "Good evening") + (who ? ", " + who : "") + "."; }
function renderChips() {
  const chips = ["Roohi, research the latest trends in my industry", "Xi Chen, write a short post about our new offer", "Aiko, make a sheet to track my monthly expenses", "Summarise my email", "James, check on the team"];
  $("#chips").innerHTML = chips.map(c => `<button class="chip">${esc(c)}</button>`).join("");
  $$("#chips .chip").forEach(b => b.onclick = () => send(b.textContent));
}

/* ───────── tabs & sheet ───────── */
$$(".tabs button").forEach(b => b.onclick = () => {
  $$(".tabs button").forEach(x => x.classList.toggle("on", x === b));
  $$(".view").forEach(v => v.classList.toggle("on", v.id === "view-" + b.dataset.view));
  if (b.dataset.view !== "talk") load();
  if (b.dataset.view === "rules") loadRules();
});
function openSheet(html) { $("#sheet").classList.remove("spy-wide"); $("#sheetBody").innerHTML = html; $("#sheet").classList.add("on"); $("#scrim").classList.add("on"); $("#sheet").scrollTop = 0; }
function closeSheet() { $("#sheet").classList.remove("on"); $("#scrim").classList.remove("on"); }
$("#scrim").onclick = closeSheet;
document.addEventListener("keydown", e => {
  if (e.key !== "Escape") return;
  if ($("#sheet").classList.contains("on")) closeSheet(); else if (busy || jarvisTalking || speechSynthesis.speaking) stopAll();
});

/* ───────── talk ───────── */
const feed = $("#feed");
function addMsg(role, html, cls = "") {
  $("#view-talk").classList.add("chatting");
  const d = document.createElement("div");
  d.className = `msg ${role} ${cls}`; d.innerHTML = html;
  feed.appendChild(d); feed.scrollTop = feed.scrollHeight; return d;
}
function restoreHistory() {
  (S.history || []).slice(-12).forEach(h => {
    if (h.role === "user") addMsg("user", esc(h.content), isSi(h.content) ? "si" : "");
    else addMsg("bot", md(h.content), isSi(h.content) ? "si" : "");
  });
}

async function send(text) {
  convo = fromVoice; fromVoice = false;   // typed messages end conversation mode
  text = (text ?? $("#input").value).trim();
  if (!text || busy) return;
  if (mode === "meeting") return sendMeeting(text);
  busy = true; stopReq = false; stopSpeaking(); updateStop();
  $("#input").value = ""; autoGrow();
  addMsg("user", esc(text), isSi(text) ? "si" : "");
  const pending = addMsg("bot", `<div class="thinking"><div class="step">Thinking</div></div>`);
  setStatus("busy", "Working…"); setThinking(true, "Thinking…");
  try {
    const { job } = await api("/api/chat", { text });
    const res = await waitJob(job, steps => {
      $(".thinking", pending).innerHTML = steps.slice(-4).map(s => `<div class="step">${esc(s)}</div>`).join("");
      feed.scrollTop = feed.scrollHeight;
      setThinking(true, steps[steps.length - 1]);
    });
    setThinking(false);
    renderReply(pending, res);
    if (S.settings.speak_replies) speak(res.text); else { sayLine(firstLine(res.text)); afterReply(); }
  } catch (e) {
    setThinking(false);
    if (e.message === "Stopped") { pending.classList.add("stopped"); pending.innerHTML = "⏹ Stopped."; sayLine(""); }
    else { pending.classList.add("err"); pending.innerHTML = "⚠️ " + esc(e.message); }
  } finally {
    busy = false; currentJob = null; updateStop(); load();
  }
}

function renderReply(el, res) {
  const si = isSi(res.text);
  el.classList.toggle("si", si);
  const labels = { research: "Research", write: "Draft", email: "Inbox", run_bot: "Bots", polish: "ChatGPT", open_app: "Mac", open_url: "Web" };
  let html = labels[res.action] ? `<div class="meta">${labels[res.action]}</div>` : "";
  html += md(res.text);
  const c = res.card || {};
  if (c.type === "email" && c.emails) html += mailList(c.emails.slice(0, 8));
  if (c.type === "team") html += c.results.map(r => `<div class="note">${esc(r.emoji)} ${esc(r.name)} — ${r.status === "done" ? "done in " + r.seconds + "s" : "failed"}</div>`).join("");
  if (c.polish_note) html += `<div class="note">✨ ${esc(c.polish_note)}</div>`;
  html += `<div class="actions"></div>`;
  el.innerHTML = html;
  const acts = $(".actions", el);
  addAct(acts, "Copy", ICON.copy, () => api("/api/copy", { text: res.text }).then(r => toast(r.ok ? "Copied" : "Copy failed")).catch(() => navigator.clipboard.writeText(res.text).then(() => toast("Copied"))));
  addAct(acts, "Speak", ICON.speak, () => speak(res.text, true));
  if (["write", "research", "run_bot", "chat"].includes(res.action) && res.text.length > 120)
    addAct(acts, "Polish in ChatGPT", ICON.spark, () => polish(res.text, c.brand), "primary");
  if (c.path) addAct(acts, "Show file", ICON.file, () => api("/api/open", { path: c.path, reveal: true }));
}
const ICON = {
  copy: '<svg viewBox="0 0 24 24"><rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h8"/></svg>',
  speak: '<svg viewBox="0 0 24 24"><path d="M11 5 6 9H3v6h3l5 4zM16 9a4 4 0 0 1 0 6M19 6a8 8 0 0 1 0 12"/></svg>',
  spark: '<svg viewBox="0 0 24 24"><path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5 18 18M6 18l2.5-2.5M15.5 8.5 18 6"/></svg>',
  file: '<svg viewBox="0 0 24 24"><path d="M14 3H6a1 1 0 0 0-1 1v16a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V8z"/><path d="M14 3v5h5"/></svg>',
  play: '<svg viewBox="0 0 24 24"><path d="M7 5v14l11-7z"/></svg>',
  edit: '<svg viewBox="0 0 24 24"><path d="M4 20h4L19 9l-4-4L4 16z"/></svg>',
};
function addAct(parent, label, icon, fn, cls = "") {
  const b = document.createElement("button"); b.className = "act " + cls; b.innerHTML = icon + esc(label);
  b.onclick = fn; parent.appendChild(b); return b;
}
async function polish(text, brand) {
  try { const r = await api("/api/polish", { text, brand: brand || "" }); toast("Opening ChatGPT…"); if (!S.health.mac) openSheet(`<h2>Polish prompt</h2><div class="out">${esc(r.prompt)}</div>`); }
  catch (e) { toast(e.message); }
}

/* composer */
const input = $("#input");
function autoGrow() { input.style.height = "auto"; input.style.height = Math.min(input.scrollHeight, 130) + "px"; }
input.addEventListener("input", autoGrow);
input.addEventListener("keydown", e => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); send(); } });
$("#send").onclick = () => send();

/* ───────── voice in (Web Speech API, free) ───────── */
const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
let rec = null, listening = false, finalText = "";
// Conversation mode: after a spoken message, the mic opens again by itself for a few seconds once Jarvis has answered.
let convo = false, fromVoice = false, autoT = null;
const FOLLOW_UP_MS = 7000;
function afterReply() {
  if (!convo || S.settings.auto_listen === false || mode === "meeting" || document.hidden || busy || listening) return;
  setTimeout(() => { if (convo && !busy && !listening && !jarvisTalking) startListening(true); }, 350);   // a breath, so the mic doesn't catch his last word
}
function startListening(auto) {
  warmUp();
  if (!SR) { toast("Voice needs Google Chrome"); return; }
  if (listening) return stopListening();
  stopSpeaking();
  rec = new SR(); rec.lang = voiceLang; rec.interimResults = true; rec.continuous = false;
  finalText = "";
  clearTimeout(autoT);
  if (auto === true) {   // opened by itself: close again if the owner doesn't speak
    autoT = setTimeout(() => { if (listening && !input.value.trim()) { convo = false; rec && rec.abort(); } }, FOLLOW_UP_MS);
    sayLine("Listening… keep talking, or tap the mic to stop", true);
  }
  rec.onresult = e => {
    clearTimeout(autoT);
    let interim = "";
    for (let i = e.resultIndex; i < e.results.length; i++) {
      const t = e.results[i][0].transcript;
      if (e.results[i].isFinal) finalText += t; else interim += t;
    }
    input.value = finalText + interim; autoGrow();
  };
  rec.onerror = e => { if (e.error === "not-allowed") toast("Allow microphone access for this app"); else if (e.error !== "no-speech" && e.error !== "aborted") toast("Voice: " + e.error); };
  rec.onend = () => {
    clearTimeout(autoT); setListening(false);
    if (finalText.trim()) { fromVoice = true; send(finalText); }
    else if (auto === true) { convo = false; sayLine(""); }
  };
  rec.start(); setListening(true);
}
function stopListening() { convo = false; clearTimeout(autoT); rec && rec.stop(); }
function setListening(on) { listening = on; $("#mic").classList.toggle("live", on); $("#heroOrb")?.classList.toggle("listening", on); if (on) setStatus("busy", "Listening…"); else load(); }
$("#mic").onclick = () => startListening();
$("#heroOrb").onclick = () => startListening();
// "Hey GRIT" wake word: offline Vosk (WebAssembly) listening right here, using the mic permission Chrome already has.
// The server only prepares the model (core/wake.py) and chimes + focuses the window when we hear it.
const WAKE_RE = /\b(?:(?:hey|hi|hay) (?:grit|grits|great|greet|grid|gret|brit|grip)|okay grit)\b/;
let wake = null;
function wakeStatus(t) { window.wakeText = t; const el = document.getElementById("wakeStatus"); if (el) el.textContent = t ? "· " + t : ""; }
function loadScript(src) { return new Promise((ok, no) => { const s = document.createElement("script"); s.src = src; s.onload = ok; s.onerror = no; document.head.append(s); }); }
async function wakeStart() {
  if (wake || (S.settings && S.settings.wake_word === false)) return;
  wake = {};
  try {
    for (;;) {
      const w = await api("/api/wake");
      if (w.status === "ready") break;
      if (w.status === "error") throw new Error(w.error);
      wakeStatus(w.status === "downloading" ? "downloading voice model…" : "preparing…");
      await new Promise(r => setTimeout(r, 2000));
    }
    wakeStatus("loading…");
    if (!window.Vosk) await loadScript("/ui/vendor/vosk.js");
    const model = await Vosk.createModel("/ui/vendor/wake-model.tar.gz");
    const stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, channelCount: 1 } });
    const ctx = new AudioContext();
    const rec = new model.KaldiRecognizer(ctx.sampleRate);
    let armed = true, seen = 0, last = 0;
    const fire = () => {
      if (!armed || Date.now() - last < 2500) return;
      armed = false; last = Date.now(); seen = 0;
      api("/api/wake/heard", {}).catch(() => {});
      if (!listening && !busy) { convo = true; startListening(); }
    };
    rec.on("partialresult", m => { seen = WAKE_RE.test(m.result.partial || "") ? seen + 1 : 0; if (seen >= 2) fire(); });
    rec.on("result", m => { if (WAKE_RE.test(m.result.text || "")) fire(); armed = true; seen = 0; });
    const node = ctx.createScriptProcessor(4096, 1, 1);
    node.onaudioprocess = e => { try { rec.acceptWaveform(e.inputBuffer); } catch (err) { /* skip a block */ } };
    ctx.createMediaStreamSource(stream).connect(node); node.connect(ctx.destination);   // silent output; Chrome needs it connected
    if (ctx.state === "suspended") ctx.resume();
    Object.assign(wake, { model, stream, ctx, node });
    wakeStatus(ctx.state === "running" ? "listening" : "click anywhere once to start");
    const kick = () => wake && wake.ctx && wake.ctx.resume().then(() => wakeStatus("listening"));
    document.addEventListener("pointerdown", kick, { once: true });
  } catch (e) {
    wakeStatus("off — " + (e && e.name === "NotAllowedError" ? "allow the microphone for this app" : (e.message || e)));
    wake = null;
  }
}
function wakeStop() {
  if (!wake) return;
  try { wake.node.disconnect(); wake.stream.getTracks().forEach(t => t.stop()); wake.ctx.close(); wake.model.terminate(); } catch (e) { /* already closed */ }
  wake = null; wakeStatus("off");
}
setTimeout(wakeStart, 2500);
setInterval(() => { const on = !(S.settings && S.settings.wake_word === false); if (on && !wake) wakeStart(); else if (!on && wake) wakeStop(); }, 5000);
// hold Space anywhere (outside text fields) to talk
let spaceDown = false;
document.addEventListener("keydown", e => {
  if (e.code === "Space" && !spaceDown && !/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName) && !$("#sheet").classList.contains("on")) {
    e.preventDefault(); spaceDown = true; if (!listening) startListening();
  }
});
document.addEventListener("keyup", e => { if (e.code === "Space" && spaceDown) { spaceDown = false; stopListening(); } });

/* ───────── voice out ───────── */
// Natural male neural voice from GRIT (/api/tts → edge-tts). Falls back to the Mac's own male voice if offline.
let audio = null, ttsGen = 0, jarvisTalking = false;
function stopSpeaking() {
  ttsGen++; speechSynthesis.cancel();
  if (audio) { audio.onended = audio.onerror = null; audio.pause(); audio = null; }
  setSpeaking(false);
}
function speechChunks(t) {
  const parts = t.replace(/\s+/g, " ").match(/[^.!?।]+[.!?।]*\s*/g) || [t];
  const out = []; let cur = "";
  for (const p of parts) {
    const max = out.length ? 190 : 120;   // short first piece so he starts talking quickly
    if (cur && (cur + p).length > max) { out.push(cur.trim()); cur = ""; }
    cur += p;
  }
  if (cur.trim()) out.push(cur.trim());
  return out;
}
function ttsUrl(text, lang, voice) {
  return `/api/tts?lang=${lang}&t=${window.GRIT_TOKEN}&voice=${encodeURIComponent(voice || S.settings.voice || "")}&text=${encodeURIComponent(text)}`;
}
function speak(text, force, voice) {
  if (!force && !S.settings.speak_replies) return;
  stopSpeaking();
  const t = plain(text).slice(0, 1500);
  if (!t) return;
  const gen = ttsGen, lang = "en", chunks = speechChunks(t);
  let next = null;
  const play = i => {
    if (gen !== ttsGen) return;
    if (i >= chunks.length) { audio = null; setSpeaking(false); setTimeout(() => gen === ttsGen && !listening && sayLine(""), 1500); afterReply(); return; }
    const a = i === 0 ? new Audio(ttsUrl(chunks[0], lang, voice)) : next;
    next = chunks[i + 1] ? new Audio(ttsUrl(chunks[i + 1], lang, voice)) : null;   // fetch the next piece while this one plays
    if (next) next.preload = "auto";
    audio = a; sayLine(chunks[i]);
    a.onended = () => play(i + 1);
    let failed = false;   // the error event and play()'s rejection can both fire: fall back only once
    a.onerror = () => { if (failed || gen !== ttsGen) return; failed = true; audio = null; browserSpeak(chunks.slice(i).join(" "), lang, gen); };
    a.play().catch(() => a.onerror && a.onerror());
  };
  setSpeaking(true); play(0);
}
const MALE = /Daniel|Evan|Nathan|Aaron|Reed|Rishi|Arthur|Oliver|Tom|Alex|Fred|Gordon|Lee|Rocko|Eddy/;
function browserSpeak(t, lang, gen) {   // offline backup: the Mac's built-in male voice
  const voices = speechSynthesis.getVoices().filter(v => v.lang.startsWith("en"));
  const u = new SpeechSynthesisUtterance(t);
  u.voice = voices.find(v => /Enhanced|Premium/.test(v.name) && MALE.test(v.name)) || voices.find(v => MALE.test(v.name)) || voices[0] || null;
  u.rate = 1.02;
  u.onend = () => { if (gen === ttsGen) { setSpeaking(false); afterReply(); } };
  sayLine(firstLine(t));
  speechSynthesis.speak(u);
}
function setSpeaking(on) { jarvisTalking = on; $("#heroOrb")?.classList.toggle("speaking", on); updateStop(); }
function setThinking(on, text) { $("#heroOrb")?.classList.toggle("thinking", on); if (on) sayLine(text || "Thinking…", true); }
function sayLine(text, dim) { const el = $("#sayLine"); if (!el) return; el.textContent = text || ""; el.classList.toggle("dim", !!dim); el.classList.toggle("on", !!text); }
function firstLine(t) { const s = speechChunks(plain(t))[0] || ""; return s.length > 160 ? s.slice(0, 160) + "…" : s; }

/* ───────── stop ───────── */
function updateStop() {
  const on = busy || jarvisTalking || speechSynthesis.speaking;
  $("#stop").hidden = !on; $("#send").hidden = on;
}
function stopAll() {
  convo = false; clearTimeout(autoT); if (listening && rec) rec.abort();
  stopReq = true; stopGen++; stopSpeaking(); setThinking(false); sayLine("");
  if (currentJob) api("/api/job/stop", { id: currentJob }).catch(() => {});
  toast("Stopped");
}
$("#stop").onclick = stopAll;
setInterval(updateStop, 400);   // team voices in meetings queue up in the browser, so keep the button honest

/* ───────── bots ───────── */
function botById(id) { return S.bots.find(b => b.id === id); }
function chains() {
  const pointed = new Set(S.bots.map(b => b.next).filter(Boolean));
  return S.bots.filter(b => b.next && !pointed.has(b.id)).map(head => {
    const seq = [], seen = new Set(); let cur = head;
    while (cur && !seen.has(cur.id)) { seq.push(cur); seen.add(cur.id); cur = botById(cur.next); }
    return seq;
  });
}
function renderBots() {
  renderDepartments();
  $("#botGrid").innerHTML = deptBots().map(b => {
    const brand = S.brands.find(x => x.id === b.brand);
    const sch = b.schedule || {};
    return `<div class="botcard" style="--c:${esc(b.color || "#e5484d")}">
      <div class="face">${esc(b.emoji || "🤖")}</div>
      <h4>${esc(b.name)}</h4>
      <div class="tags"><span class="tag">${JOBS[b.tool]?.label || b.tool}</span>${brand ? `<span class="tag">${esc(brand.name)}</span>` : ""}
        ${sch.enabled ? `<span class="tag sch">⏰ ${esc(sch.time)}</span>` : ""}${b.next && botById(b.next) ? `<span class="tag">→ ${esc(botById(b.next).name)}</span>` : ""}</div>
      <p>${esc(b.task || b.role || "")}</p>
      <div class="row"><button class="act" data-edit="${b.id}">${ICON.edit}Edit</button><button class="act" data-stop="${b.id}" title="Stop whatever ${esc(b.name)} is doing">■ Stop</button><button class="act primary" data-run="${b.id}">${ICON.play}Run</button></div>
    </div>`;
  }).join("") || `<div class="empty">No bots yet.</div>`;
  $$("[data-run]").forEach(b => b.onclick = () => runBotSheet(b.dataset.run));
  $$("[data-edit]").forEach(b => b.onclick = () => editBot(b.dataset.edit));
  $$("[data-stop]").forEach(b => b.onclick = async () => {
    const r = await api("/api/bots/stop", { id: b.dataset.stop });
    toast((r.stopped || []).length ? `Stopped ${botById(b.dataset.stop)?.name || "them"}` : `${botById(b.dataset.stop)?.name || "They"} isn't working on anything`);
  });
  const unfinished = r => /NOT FINISHED|❌|ERROR|used all \d+ steps|stopped early/i.test(r.full || r.preview || "");
  renderRuns();
}

/* ───────── recent runs: brand folders → runs numbered by day (13122026-01) → each person's step ───────── */
const unfinishedRun = r => /NOT FINISHED|❌|ERROR|used all \d+ steps|stopped early/i.test(r.full || r.preview || "");
const runIcon = r => r.status === "error" ? "❌" : unfinishedRun(r) ? "⚠️" : "✅";
let RUNS_OPEN = (() => { try { return JSON.parse(localStorage.getItem("grit.runsOpen") || "{}"); } catch (e) { return {}; } })();
function saveRunsOpen() { try { localStorage.setItem("grit.runsOpen", JSON.stringify(RUNS_OPEN)); } catch (e) {} }
function niceAt(at) {  // "2026-12-13 18:20" → "13 Dec, 18:20" (today: just the time)
  const m = /^(\d{4})-(\d\d)-(\d\d) (\d\d:\d\d)/.exec(at || ""); if (!m) return at || "";
  const today = new Date().toISOString().slice(0, 10) === `${m[1]}-${m[2]}-${m[3]}`;
  return today ? m[4] : `${+m[3]} ${"Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(" ")[+m[2] - 1]}, ${m[4]}`;
}
function runGroups() {
  // older runs (before run numbers) each become their own run, filed by the brand in their name
  const brands = new Map();
  (S.runs || []).forEach((r, i) => {
    const brand = r.brand || (r.name || "").split(" · ")[1] || "General";
    const day = (r.at || "").slice(0, 10).split("-").reverse().join("");
    const id = r.run || (day + "-" + "·" + i);
    if (!brands.has(brand)) brands.set(brand, new Map());
    const runs = brands.get(brand);
    if (!runs.has(id)) runs.set(id, { id, label: r.run || "Earlier run", title: r.title || r.name, at: r.at, steps: [] });
    runs.get(id).steps.push(Object.assign({ i }, r));
  });
  return [...brands].map(([name, runs]) => ({ name, runs: [...runs.values()].map(x => {
    x.steps.reverse();  // first step first
    x.state = x.steps.some(s => s.status === "error") ? "error" : x.steps.some(unfinishedRun) ? "warn" : "done";
    return x;
  }) }));
}
function renderRuns() {
  const groups = runGroups();
  if (!groups.length) { $("#runs").innerHTML = `<div class="empty">No runs yet. Tap Run on a bot or start a team.</div>`; return; }
  const live = new Map((WORK.jobs || []).filter(j => j.status === "running" && j.run).map(j => [j.run + "|" + j.brand, j]));
  $("#runs").innerHTML = groups.map((g, gi) => {
    const open = RUNS_OPEN["b:" + g.name] ?? gi === 0;
    const last = g.runs[0];
    return `<div class="rf ${open ? "open" : ""}" data-rf="${esc(g.name)}">
      <button class="rf-hd" data-rftoggle="${esc(g.name)}"><span class="rf-ic">📁</span><b>${esc(g.name)}</b>
        <span class="rf-meta">${g.runs.length} run${g.runs.length === 1 ? "" : "s"} · last ${esc(niceAt(last.at))}</span><span class="rf-car">›</span></button>
      <div class="rf-body">${g.runs.map(run => {
        const ropen = RUNS_OPEN["r:" + g.name + "|" + run.id], working = live.get(run.label + "|" + g.name);
        const icon = working ? "⏳" : run.state === "error" ? "❌" : run.state === "warn" ? "⚠️" : "✅";
        return `<div class="rr ${ropen ? "open" : ""}" data-rr="${esc(g.name + "|" + run.id)}">
          <button class="rr-hd" data-rrtoggle="${esc(g.name + "|" + run.id)}"><span>${icon}</span><span class="rr-id">${esc(run.label)}</span>
            <span class="rr-t">${esc(run.title || "")}</span><span class="rr-meta">${run.steps.length} step${run.steps.length === 1 ? "" : "s"} · ${esc(niceAt(run.at))}</span><span class="rf-car">›</span></button>
          <div class="rr-body">${run.steps.map(st => `<div class="run" data-runlog="${st.i}" title="Open the full report"><span>${runIcon(st)}</span>
            <div><b>${esc(st.step || st.name)}</b>${st.status === "error" ? ` <span class="tag" style="color:#ffb3b5">error</span>` : unfinishedRun(st) ? ` <span class="tag">not finished</span>` : ""}<div class="pv">${esc(st.preview)}</div></div>
            <span class="t">${esc((st.at || "").slice(11))}</span></div>`).join("")}</div></div>`;
      }).join("")}</div></div>`;
  }).join("");
  $$("[data-rftoggle]").forEach(b => b.onclick = () => { const k = "b:" + b.dataset.rftoggle; RUNS_OPEN[k] = !b.parentElement.classList.contains("open"); saveRunsOpen(); b.parentElement.classList.toggle("open", RUNS_OPEN[k]); });
  $$("[data-rrtoggle]").forEach(b => b.onclick = () => { const k = "r:" + b.dataset.rrtoggle; RUNS_OPEN[k] = !b.parentElement.classList.contains("open"); saveRunsOpen(); b.parentElement.classList.toggle("open", RUNS_OPEN[k]); });
  $$("[data-runlog]").forEach(el => el.onclick = () => openRunLog(+el.dataset.runlog));
}
async function openRunLog(i) {
  const r = Object.assign({}, S.runs[i], await api("/api/runlog?i=" + i).catch(() => ({})));
  const text = r.full || r.preview || "";
  openSheet(`<h2>${runIcon(r)} ${esc(r.step || r.name)}</h2>
    <div class="sub">${r.run ? esc((r.brand || "") + " · " + r.run + " · ") : ""}${esc(r.at)}${r.seconds ? " · " + Math.round(r.seconds / 60 * 10) / 10 + " min" : ""} · ${r.status === "error" ? "Error" : unfinishedRun(r) ? "Not finished" : "Done"}${r.full ? "" : " · (older run: only the preview was saved)"}</div>
    <div class="${isSi(text) ? "si" : ""}" style="display:block;white-space:pre-wrap;max-height:62vh;overflow:auto;user-select:text;padding:14px 16px;border-radius:14px;background:var(--glass2);border:1px solid var(--line);font-size:13px;line-height:1.55">${esc(text)}</div>
    <div class="sheet-actions"><button class="pill-btn" id="rlCopy">Copy</button>${r.path ? `<button class="pill-btn accent" id="rlOpen">Show in folder</button>` : ""}</div>`);
  $("#rlCopy").onclick = () => api("/api/copy", { text }).then(() => toast("Copied"));
  if (r.path) $("#rlOpen").onclick = () => api("/api/open", { path: r.path, reveal: true });
}
function showRun(brand, runId) {  // from the work box: open that run in Recent runs
  RUNS_OPEN["b:" + brand] = true; RUNS_OPEN["r:" + brand + "|" + runId] = true; saveRunsOpen();
  const go = () => { renderRuns(); const el = document.querySelector(`[data-rr="${CSS.escape(brand + "|" + runId)}"]`); el && el.scrollIntoView({ behavior: "smooth", block: "center" }); };
  document.querySelector(".tabs button[data-view=bots]")?.click();
  load().then(go);
}

/* ───────── the floating work box: every running team or bot, one click away from any screen ───────── */
const WORK = { jobs: [], open: false, hidden: new Set(), timer: null };
try { WORK.open = localStorage.getItem("grit.workOpen") === "1"; } catch (e) {}
async function pollWork() {
  clearTimeout(WORK.timer);
  let jobs = [];
  try { jobs = (await api("/api/jobs")).jobs || []; } catch (e) { jobs = WORK.jobs; }
  const wasRunning = new Set(WORK.jobs.filter(j => j.status === "running").map(j => j.id));
  const finished = jobs.filter(j => j.status !== "running" && wasRunning.has(j.id));
  if (finished.length) load();  // a run just finished: refresh Recent runs
  if (jobs.some(j => j.status === "running" && !WORK.jobs.some(x => x.id === j.id))) WORK.open = true;  // new work: show it
  WORK.jobs = jobs;
  drawWork();
  WORK.timer = setTimeout(pollWork, jobs.some(j => j.status === "running") ? 1500 : 6000);
}
function drawWork() {
  let box = $("#workDock");
  const jobs = WORK.jobs.filter(j => !WORK.hidden.has(j.id));
  if (!jobs.length) { box && box.remove(); return; }
  if (!box) { box = document.createElement("div"); box.id = "workDock"; document.body.appendChild(box); }
  const running = jobs.filter(j => j.status === "running");
  const head = running.length ? `${running.length} working · ${esc(running[0].title || "Your team")}` : `${jobs.length} finished`;
  box.className = "wd " + (WORK.open ? "open" : "") + (running.length ? " busy" : "");
  box.innerHTML = `<button class="wd-pill" id="wdToggle" title="${WORK.open ? "Minimise" : "Show what your team is doing"}"><span class="wd-dot"></span><span class="wd-head">${head}</span><span class="wd-car">${WORK.open ? "–" : "+"}</span></button>
    ${WORK.open ? `<div class="wd-list">${jobs.map(j => {
      const bad = j.status === "error" || j.outcome === "error";
      const st = j.status === "running" ? "⏳" : j.status === "stopped" ? "⏹" : bad ? "⚠️" : "✅";
      const mins = Math.max(1, Math.round(((j.ended || Date.now() / 1000) - j.started) / 60));
      const last = j.status === "running" ? null : j.status === "stopped" ? "Stopped" : j.status === "error" ? "Couldn't finish: " + j.error
        : bad ? `Finished with a problem after ${mins} min. Open it to see what happened.` : `Finished in ${mins} min`;
      return `<div class="wd-job"><div class="wd-jh"><span>${st}</span><b>${esc(j.title || (j.kind === "team" ? "Team" : "Bot"))}</b>
        ${j.status === "running" ? `<button class="act" data-wdstop="${j.id}" title="Stop">■</button>` : `<button class="act" data-wdhide="${j.id}" title="Clear">✕</button>`}</div>
        ${j.run ? `<div class="wd-run">📁 ${esc(j.brand)} › ${esc(j.run)}</div>` : ""}
        <div class="wd-steps">${(last ? j.steps.slice(-2) : j.steps.slice(-4)).map((s, k, a) => `<div class="wd-step ${!last && k === a.length - 1 ? "now" : ""}">${esc(s)}</div>`).join("") || (last ? "" : `<div class="wd-step now">Starting…</div>`)}
          ${last ? `<div class="wd-step now">${esc(last)}</div>` : ""}</div>
        ${j.run && j.status !== "running" ? `<button class="pill-btn" data-wdshow="${esc(j.brand + "|" + j.run)}">Open in Recent runs</button>` : ""}</div>`;
    }).join("")}</div>` : ""}`;
  $("#wdToggle").onclick = () => { WORK.open = !WORK.open; try { localStorage.setItem("grit.workOpen", WORK.open ? "1" : "0"); } catch (e) {} drawWork(); };
  $$("[data-wdstop]", box).forEach(b => b.onclick = () => api("/api/job/stop", { id: b.dataset.wdstop }).then(() => toast("Stopping…")).catch(e => toast(e.message)));
  $$("[data-wdhide]", box).forEach(b => b.onclick = () => { WORK.hidden.add(b.dataset.wdhide); drawWork(); });
  $$("[data-wdshow]", box).forEach(b => b.onclick = () => { const [br, id] = b.dataset.wdshow.split("|"); showRun(br, id); });
}
function watchWork() { WORK.open = true; pollWork(); }  // a run just started from a sheet
pollWork();
$("#newBot").onclick = () => newHire();

/* ───────── departments: each its own office; teams pass work along in order ───────── */
let DEPT = (() => { try { return localStorage.getItem("grit.dept") || ""; } catch (e) { return ""; } })();
const DEPS = () => S.departments || [];
function curDept() { return DEPS().find(d => d.id === DEPT) || null; }
function deptOf(id) { return DEPS().find(d => (d.members || []).includes(id)) || null; }
function deptBots() { const d = curDept(); return d ? S.bots.filter(b => (d.members || []).includes(b.id)) : S.bots; }
function pickDept(id) {
  DEPT = id; try { localStorage.setItem("grit.dept", id); } catch (e) {}
  renderBots(); renderOffices();
}
function renderDepartments() {
  if (DEPT && !curDept()) DEPT = "";
  const d = curDept();
  $("#deptBar").innerHTML = `<button class="dept ${!d ? "on" : ""}" data-dept="">🏢 Whole office <i>${S.bots.length}</i></button>
    ${DEPS().map(x => `<button class="dept ${d && d.id === x.id ? "on" : ""}" data-dept="${esc(x.id)}">${esc(x.emoji || "🏢")} ${esc(x.name)} <i>${(x.members || []).filter(botById).length}</i></button>`).join("")}
    <button class="dept add" id="newDept">+ Department</button>
    ${d ? `<div class="dept-about"><p>${esc(d.instructions || "No instructions yet.")}</p><button class="act" id="editDept">${ICON.edit}Edit department</button></div>` : ""}`;
  $$("[data-dept]").forEach(b => b.onclick = () => pickDept(b.dataset.dept));
  $("#newDept").onclick = () => editDept(null);
  if ($("#editDept")) $("#editDept").onclick = () => editDept(d.id);
  const list = DEPS().filter(x => !d || x.id === d.id).flatMap(x => (x.teams || []).map(t => [x, t]));
  $("#teams").innerHTML = list.map(([x, t]) => {
    const steps = (t.steps || []).map(botById).filter(Boolean), sch = t.schedule || {};
    const page = S.brands.find(z => z.id === t.brand);
    return `<div class="team dteam"><span class="lbl">${d ? "" : esc(x.emoji || "🏢") + " " + esc(x.name) + " · "}${esc(t.name)}${page ? " · for " + esc(page.name) : ""}${t.output === "video" ? " · 🎬 makes a video" : ""}${sch.enabled ? " · ⏰ " + esc(sch.time) : ""}</span>
      ${steps.map((b, j) => `${j ? '<span class="arrow">→</span>' : ""}<span class="node">${esc(b.emoji)} ${esc(b.name)}</span>`).join("") || `<span class="node">No one yet</span>`}
      <p class="tin">${esc(t.instructions || "")}</p>
      <div class="trow"><button class="act" data-tedit="${esc(x.id)}|${esc(t.id)}">${ICON.edit}Edit</button><button class="act primary" data-trun="${esc(x.id)}|${esc(t.id)}">${ICON.play}Run team</button></div>
    </div>`;
  }).join("") || `<div class="empty">${d ? "No teams in this department yet. Tap + Team." : "No teams yet."}</div>`;
  $$("[data-tedit]").forEach(b => b.onclick = () => editTeam(...b.dataset.tedit.split("|")));
  $$("[data-trun]").forEach(b => b.onclick = () => runTeamSheet(...b.dataset.trun.split("|")));
}
$("#newTeam").onclick = () => editTeam(DEPT || (DEPS()[0] || {}).id || "", null);

function editDept(id) {
  const d = id ? JSON.parse(JSON.stringify(DEPS().find(x => x.id === id))) : { name: "", emoji: "🏢", instructions: "", members: [], teams: [], brand: "" };
  openSheet(`<h2>${id ? "Edit department" : "New department"}</h2><div class="sub">A department is its own office. Its people live there, and its teams follow the instructions you write here.</div>
    <div class="two"><div class="field"><label>Name</label><input id="dName" value="${esc(d.name)}" placeholder="e.g. Sales"></div>
      <div class="field"><label>Emoji</label><input id="dEmoji" value="${esc(d.emoji || "🏢")}" maxlength="4"></div></div>
    <div class="field"><label>Instructions for everyone in this department</label><textarea id="dIns" rows="4" placeholder="e.g. We sell handmade cakes in Dubai. Keep everything friendly, short and honest.">${esc(d.instructions || "")}</textarea></div>
    <div class="field"><label>Brand they work for</label><select id="dBrand"><option value="">— none —</option>${S.brands.map(x => `<option value="${esc(x.id)}" ${x.id === d.brand ? "selected" : ""}>${esc(x.name)}</option>`).join("")}</select></div>
    <div class="field"><label>Who works here</label><div class="mem-pick">${S.bots.map(b => { const home = deptOf(b.id); const on = (d.members || []).includes(b.id);
      return `<button class="mem ${on ? "on" : ""}" data-mem="${esc(b.id)}">${esc(b.emoji)} ${esc(b.name)}<small>${esc(b.title || "")}${home && home.id !== d.id ? " · now in " + esc(home.name) : ""}</small></button>`; }).join("")}</div>
      <span class="hint">Someone you add here moves from their current department.</span></div>
    <div class="sheet-actions">${id ? `<button class="pill-btn danger" id="dDel">Delete</button>` : ""}<button class="pill-btn accent" id="dSave">${id ? "Save" : "Create department"}</button></div>`);
  $$("[data-mem]").forEach(b => b.onclick = () => b.classList.toggle("on"));
  $("#dSave").onclick = async () => {
    Object.assign(d, { name: $("#dName").value.trim(), emoji: $("#dEmoji").value.trim() || "🏢", instructions: $("#dIns").value.trim(),
      brand: $("#dBrand").value, members: $$("[data-mem].on").map(x => x.dataset.mem) });
    if (!d.name) return toast("Give the department a name");
    const r = await api("/api/departments/save", { department: d }); closeSheet(); toast(id ? "Saved" : `${d.name} is open`);
    await load(); pickDept(r.id);
  };
  if (id) $("#dDel").onclick = async () => {
    if (!(await ask({ text: `Delete the ${d.name} department? Its people stay in your office.`, ok: "Delete", danger: true }))) return;
    await api("/api/departments/delete", { id }); closeSheet(); await load(); pickDept("");
  };
}

function editTeam(did, tid) {
  if (!DEPS().length) return toast("Create a department first");
  const dep = DEPS().find(x => x.id === did) || DEPS()[0];
  const t = tid ? JSON.parse(JSON.stringify((dep.teams || []).find(x => x.id === tid))) :
    { name: "", instructions: "", steps: (dep.members || []).filter(botById), output: "files", schedule: { enabled: false, time: "09:00", days: [0, 1, 2, 3, 4] } };
  t.schedule = t.schedule || { enabled: false, time: "09:00", days: [0, 1, 2, 3, 4] };
  const opts = sel => S.bots.map(b => { const h = deptOf(b.id); return `<option value="${esc(b.id)}" ${b.id === sel ? "selected" : ""}>${esc(b.emoji)} ${esc(b.name)} · ${esc(b.title || "")}${h ? " (" + esc(h.name) + ")" : ""}</option>`; }).join("");
  const stepsHTML = () => t.steps.map((sid, i) => `<div class="tstep"><span class="n">${i + 1}</span><select data-si="${i}">${opts(sid)}</select>
      <button class="act" data-up="${i}" ${i ? "" : "disabled"} title="Earlier">↑</button><button class="act" data-down="${i}" ${i < t.steps.length - 1 ? "" : "disabled"} title="Later">↓</button><button class="act" data-rm="${i}" title="Remove">✕</button></div>`).join("")
    + `<button class="pill-btn" id="tAdd">+ Add a step</button>`;
  openSheet(`<h2>${tid ? "Edit team" : "New team"}</h2><div class="sub">The first person starts, then each one passes their work to the next.</div>
    ${tid ? "" : `<div class="field"><label>Department</label><select id="tDept">${DEPS().map(x => `<option value="${esc(x.id)}" ${x.id === dep.id ? "selected" : ""}>${esc(x.emoji)} ${esc(x.name)}</option>`).join("")}</select></div>`}
    <div class="field"><label>Team name</label><input id="tName" value="${esc(t.name)}" placeholder="e.g. Leads to emails"></div>
    <div class="field"><label>Instructions for the team</label><textarea id="tIns" rows="5" placeholder="Write it like you'd brief people, e.g. Find 10 cafés in Dubai with a public email, then write each one a short personal email about our website service.">${esc(t.instructions || "")}</textarea></div>
    <div class="field"><label>Who does what, in order</label><div id="tSteps">${stepsHTML()}</div></div>
    <div class="field"><label>For which page or brand</label><select id="tBrand"><option value="">Same as the department${dep.brand && S.brands.find(x => x.id === dep.brand) ? " (" + esc(S.brands.find(x => x.id === dep.brand).name) + ")" : ""}</option>
      ${S.brands.map(x => `<option value="${esc(x.id)}" ${x.id === t.brand ? "selected" : ""}>${esc(x.name)}</option>`).join("")}</select>
      <span class="hint">Running several YouTube or Facebook pages? Add each one in Brands, then give each its own team.</span></div>
    <div class="field"><label>What they deliver</label><div class="seg"><button data-outk="files" class="${t.output !== "video" ? "on" : ""}">📄 Files</button><button data-outk="video" class="${t.output === "video" ? "on" : ""}">🎬 A video</button></div>
      <span class="hint">Video teams go idea → research → script → brief → review → video.</span></div>
    <label class="switch"><span>⏰ Run every day</span><input type="checkbox" id="tSch" ${t.schedule.enabled ? "checked" : ""}><span class="k"></span></label>
    <div class="two"><div class="field"><label>Time</label><input type="time" id="tTime" value="${esc(t.schedule.time || "09:00")}"></div>
      <div class="field"><label>Days</label><div class="days tdays">${DAYS.map((x, i) => `<button data-day="${i}" class="${(t.schedule.days || []).includes(i) ? "on" : ""}">${x}</button>`).join("")}</div></div></div>
    <div class="sheet-actions">${tid ? `<button class="pill-btn danger" id="tDel">Delete</button>` : ""}<button class="pill-btn accent" id="tSave">${tid ? "Save" : "Create team"}</button></div>`);
  const wire = () => {
    $$("[data-si]").forEach(x => x.onchange = () => { t.steps[+x.dataset.si] = x.value; });
    $$("[data-up]").forEach(x => x.onclick = () => { const i = +x.dataset.up; [t.steps[i - 1], t.steps[i]] = [t.steps[i], t.steps[i - 1]]; redraw(); });
    $$("[data-down]").forEach(x => x.onclick = () => { const i = +x.dataset.down; [t.steps[i + 1], t.steps[i]] = [t.steps[i], t.steps[i + 1]]; redraw(); });
    $$("[data-rm]").forEach(x => x.onclick = () => { t.steps.splice(+x.dataset.rm, 1); redraw(); });
    $("#tAdd").onclick = () => { t.steps.push((S.bots.find(b => !t.steps.includes(b.id)) || S.bots[0]).id); redraw(); };
  };
  const redraw = () => { $("#tSteps").innerHTML = stepsHTML(); wire(); };
  wire();
  $$("[data-outk]").forEach(b => b.onclick = () => { $$("[data-outk]").forEach(x => x.classList.toggle("on", x === b)); t.output = b.dataset.outk; });
  $$(".tdays button").forEach(x => x.onclick = () => x.classList.toggle("on"));
  $("#tSave").onclick = async () => {
    Object.assign(t, { name: $("#tName").value.trim(), instructions: $("#tIns").value.trim(), brand: $("#tBrand").value,
      schedule: { enabled: $("#tSch").checked, time: $("#tTime").value || "09:00", days: $$(".tdays button.on").map(x => +x.dataset.day) } });
    if (!t.name) return toast("Give the team a name");
    if (!t.steps.length) return toast("Add at least one person");
    const target = JSON.parse(JSON.stringify(DEPS().find(x => x.id === ($("#tDept") ? $("#tDept").value : dep.id))));
    target.teams = target.teams || [];
    if (tid) target.teams = target.teams.map(x => x.id === tid ? t : x); else target.teams.push(t);
    await api("/api/departments/save", { department: target }); closeSheet(); toast(tid ? "Saved" : `${t.name} is ready`); load();
  };
  if (tid) $("#tDel").onclick = async () => {
    if (!(await ask({ text: `Delete the team "${t.name}"? The people stay.`, ok: "Delete", danger: true }))) return;
    const target = JSON.parse(JSON.stringify(dep)); target.teams = (target.teams || []).filter(x => x.id !== tid);
    await api("/api/departments/save", { department: target }); closeSheet(); load();
  };
}

async function runTeamSheet(did, tid) {
  const d = DEPS().find(x => x.id === did), t = (d?.teams || []).find(x => x.id === tid); if (!t) return;
  const steps = (t.steps || []).map(botById).filter(Boolean);
  openSheet(`<h2>${esc(d.emoji || "🏢")} ${esc(t.name)}</h2><div class="sub">${steps.map(b => esc(b.emoji) + " " + esc(b.name)).join(" → ")}</div>
    <div class="note" style="white-space:pre-wrap;margin-bottom:10px">${esc(t.instructions || "No instructions yet.")}</div>
    <div class="field"><label>Anything specific this time? (optional)</label><textarea id="rtIn" placeholder="e.g. this time focus on gyms in Sharjah"></textarea></div>
    <div class="sheet-actions"><button class="pill-btn accent" id="rtGo">▶ Start the team</button></div><div id="rtOut"></div>`);
  $("#rtGo").onclick = async () => {
    $("#rtGo").disabled = true; $("#rtGo").textContent = "Working…";
    const out = $("#rtOut"); out.innerHTML = `<div class="thinking" style="margin-top:12px"><div class="step">Starting</div></div>`;
    try {
      const { job } = await api("/api/departments/run", { department: did, team: tid, input: $("#rtIn").value });
      watchWork();
      const results = await waitJob(job, st => { $(".thinking", out).innerHTML = st.slice(-5).map(s => `<div class="step">${esc(s)}</div>`).join(""); });
      out.innerHTML = results.map((r, i) => `<div class="result"><div class="hd">${esc(r.emoji)} ${esc(r.name)} <span class="tag">${r.status === "done" ? r.seconds + "s" : "error"}</span></div>
        ${r.notes ? `<div class="note" style="white-space:pre-wrap;margin:0 0 8px">${esc(r.notes)}</div>` : ""}<div class="out ${isSi(r.output) ? "si" : ""}">${esc(r.output)}</div><div class="actions" data-i="${i}"></div></div>`).join("");
      results.forEach((r, i) => {
        const a = $(`.actions[data-i="${i}"]`, out);
        addAct(a, "Copy", ICON.copy, () => api("/api/copy", { text: r.output }).then(() => toast("Copied")));
        if (r.path) addAct(a, "Show in folder", ICON.file, () => api("/api/open", { path: r.path, reveal: true }));
      });
      $("#rtGo").textContent = "Run again"; $("#rtGo").disabled = false; load();
    } catch (e) { out.innerHTML = `<div class="note" style="color:#ffb3b5">⚠️ ${esc(e.message)}</div>`; $("#rtGo").textContent = "Try again"; $("#rtGo").disabled = false; }
  };
}


/* ───────── new hire: describe the job in plain English → GRIT designs the bot → review → Hire ───────── */
function newHire(text = "") {
  const ideas = [
    "Every Monday, find new businesses in my area with their website, phone, email and area, and add them to an Excel sheet with a new tab each week. Skip ones already found.",
    "Each morning, find 5 trending AI news stories and write a short LinkedIn post for my business, saved as a Word document.",
    "Every Friday, check my competitors' websites for new services or prices and write me a one-page summary in Pages.",
  ];
  openSheet(`
    <h2>New hire</h2><div class="sub">Describe the job like you'd brief a new employee. Your assistant designs the bot; you review it and press Hire.</div>
    <div class="field"><label>What should they do?</label><textarea id="hDesc" rows="5" placeholder="e.g. Every week, find … and put it in an Excel sheet …">${esc(text)}</textarea></div>
    <div class="field"><label>Ideas</label><div class="hire-ideas">${ideas.map(i => `<button class="chip">${esc(i)}</button>`).join("")}</div></div>
    <div class="sheet-actions"><button class="pill-btn" id="hManual">Set up manually</button><button class="pill-btn accent" id="hGo">✨ Design this hire</button></div>
    ${(S.ready_hires || []).length ? `<div class="field ready-hires"><label>Or add a ready-made hire</label>
      ${S.ready_hires.map(h => { const has = S.bots.some(x => x.id === h.id); return `<div class="rh">
        <span class="rh-ico" style="background:${esc(h.color)}22">${esc(h.emoji)}</span>
        <span class="rh-txt"><b>${esc(h.name)} · ${esc((h.title || "").toLowerCase().replace(/(^|[\s&])\w/g, m => m.toUpperCase()))}</b><small>${esc((BOT_ABOUT[h.id] || [botAbout(h).about])[0])}</small></span>
        <button class="pill-btn" data-rh="${esc(h.id)}" ${has ? "disabled" : ""}>${has ? "In your office" : "Add"}</button></div>`; }).join("")}</div>` : ""}`);
  $$("[data-rh]").forEach(x => x.onclick = () => editBot(null, JSON.parse(JSON.stringify(S.ready_hires.find(h => h.id === x.dataset.rh)))));
  $$(".hire-ideas .chip").forEach(c => c.onclick = () => { $("#hDesc").value = c.textContent; $("#hDesc").focus(); });
  $("#hManual").onclick = () => editBot(null);
  $("#hGo").onclick = async () => {
    const d = $("#hDesc").value.trim();
    if (!d) return $("#hDesc").focus();
    $("#hGo").disabled = true; $("#hGo").textContent = "Designing…";
    try {
      const r = await api("/api/hire/design", { description: d });
      if (r.error) throw new Error(r.error);
      editBot(null, r.bot);
    } catch (e) { toast("Couldn't design it: " + e.message); $("#hGo").disabled = false; $("#hGo").textContent = "✨ Design this hire"; }
  };
}

function editBot(id, preset) {
  const b = id ? JSON.parse(JSON.stringify(botById(id))) : preset || { name: "", emoji: "🤖", color: "#e5484d", tool: "agent", brand: "", role: "", task: "", next: "", schedule: { enabled: false, time: "09:00", days: [0, 1, 2, 3, 4, 5, 6] } };
  b.outputs = b.outputs || {}; b.schedule = b.schedule || { enabled: false, time: "09:00", days: [0, 1, 2, 3, 4, 5, 6] };
  const custom = b.tool === "agent";
  const brandOpts = `<option value="">— none —</option>` + S.brands.map(x => `<option value="${x.id}" ${x.id === b.brand ? "selected" : ""}>${esc(x.name)}</option>`).join("");
  const nextOpts = `<option value="">— stop here —</option>` + S.bots.filter(x => x.id !== b.id).map(x => `<option value="${x.id}" ${x.id === b.next ? "selected" : ""}>${esc(x.emoji)} ${esc(x.name)}</option>`).join("");
  openSheet(`
    <h2>${id ? "Edit " + esc(b.name) : preset ? "Meet your new hire" : "New bot"}</h2><div class="sub">${preset ? "Here's the hire your assistant designed from your description. Change anything, then press Hire." : custom ? "A custom job: they work it out step by step with web search and files." : "One clear job per bot works best with a small local model."}</div>
    <div class="emoji-row">
      <div class="field"><label>Icon</label><input id="bEmoji" value="${esc(b.emoji)}" maxlength="4" style="text-align:center;font-size:20px"></div>
      <div class="field"><label>Name</label><input id="bName" value="${esc(b.name)}" placeholder="e.g. Scout"></div>
    </div>
    <div class="field"><label>Avatar</label><div class="avatars">
      <button class="av ${!b.avatar ? "on" : ""}" data-av=""><span class="av-auto">Auto</span><small>By job</small></button>
      ${Object.entries(AVATARS).map(([k, A]) => `<button class="av ${b.avatar === k ? "on" : ""}" data-av="${k}" title="${esc(A.name)}">
        ${O3D() ? `<img class="av3d" src="${O3D().thumb(A, b.color || "#e5484d")}" alt="">` : `<span class="office av-stage"><span class="person idle ${avatarClass(A)}" style="--x:50%;--y:96%;${avatarVars(A, b.color)}">
          <span class="head"><i class="hair"></i><i class="face"></i><i class="extra"></i></span><span class="torso"><i class="d1"></i><i class="d2"></i></span><span class="legs"><i></i><i></i></span></span></span>`}
        <small>${esc(A.name)}</small></button>`).join("")}</div>
      <span class="hint">Their clothes take the bot's colour.</span></div>
    <div class="field"><label>Job title</label><input id="bTitle" value="${esc(b.title || "")}" placeholder="e.g. Lead researcher"></div>
    <div class="field"><label>Job</label><div class="jobs">${Object.entries(JOBS).map(([k, j]) => `<button class="job ${k === b.tool ? "on" : ""}" data-job="${k}"><b>${j.icon} ${j.label}</b><small>${j.hint}</small></button>`).join("")}</div></div>
    <div class="field"><label>Task</label><textarea id="bTask" placeholder="What should it do each run?">${esc(b.task)}</textarea><span class="hint">${custom ? "One line: what each run does. Input from the previous bot is added automatically." : b.tool === "research_write" ? "Leave empty and this bot works through every brand's daily tasks (Brands tab)." : "For research bots this is the topic. Input from the previous bot is added automatically."}</span></div>
    <div class="custom-only" ${custom ? "" : "hidden"}>
      <div class="field"><label>Files they make</label><div class="outs">
        ${[["excel", "📊 Excel"], ["numbers", "🍏 Numbers copy"], ["word", "📄 Word"], ["pages", "🍏 Pages copy"]].filter(([k]) => S.health.mac || !["numbers", "pages"].includes(k)).map(([k, l]) => `<label class="out"><input type="checkbox" data-out="${k}" ${b.outputs[k] ? "checked" : ""}> ${l}</label>`).join("")}</div>
        ${S.health.mac ? `<span class="hint">Numbers and Pages copies need those free Apple apps on this Mac.</span>` : ""}</div>
      <div class="field"><label>Work folder</label><input id="bFolder" value="${esc(b.folder || "")}" placeholder="AI Office Files › Team › (their name)"></div>
    </div>
    <div class="two">
      <div class="field"><label>Brand</label><select id="bBrand">${brandOpts}</select></div>
      <div class="field"><label>Then hand off to</label><select id="bNext">${nextOpts}</select></div>
    </div>
    <div class="field"><label class="role-label">${custom ? "Instructions (what they do, step by step)" : "Personality / rules"}</label><textarea id="bRole" rows="${custom ? 9 : 3}" placeholder="You are … Always …">${esc(b.role)}</textarea></div>
    <label class="switch"><span>⏰ Run on a schedule</span><input type="checkbox" id="bSch" ${b.schedule.enabled ? "checked" : ""}><span class="k"></span></label>
    <div class="two"><div class="field"><label>Time</label><input type="time" id="bTime" value="${esc(b.schedule.time)}"></div>
      <div class="field"><label>Colour</label><input type="color" id="bColor" value="${esc(b.color || "#e5484d")}" style="height:42px;padding:4px"></div></div>
    <div class="field"><label>Days</label><div class="days">${DAYS.map((d, i) => `<button data-day="${i}" class="${b.schedule.days.includes(i) ? "on" : ""}">${d}</button>`).join("")}</div>
      <span class="hint">Scheduled bots run while the app is open (it can start automatically at login).</span></div>
    <div class="sheet-actions">${id ? `<button class="pill-btn danger" id="bDel">Delete</button>` : ""}<button class="pill-btn accent" id="bSave">${id ? "Save" : "🤝 Hire " + esc(b.name || "")}</button></div>`);
  $$(".job").forEach(x => x.onclick = () => {
    $$(".job").forEach(y => y.classList.remove("on")); x.classList.add("on"); b.tool = x.dataset.job;
    const c = b.tool === "agent";
    $(".custom-only").hidden = !c; $(".role-label").textContent = c ? "Instructions (what they do, step by step)" : "Personality / rules";
  });
  $("#bName").oninput = () => { if (!id) $("#bSave").textContent = "🤝 Hire " + $("#bName").value.trim(); };
  $$(".days button").forEach(x => x.onclick = () => x.classList.toggle("on"));
  $$(".av").forEach(x => x.onclick = () => { $$(".av").forEach(y => y.classList.remove("on")); x.classList.add("on"); b.avatar = x.dataset.av; });
  $("#bColor").oninput = () => $$(".av .person").forEach(p => p.style.setProperty("--c", $("#bColor").value));
  $("#bSave").onclick = async () => {
    Object.assign(b, {
      name: $("#bName").value.trim() || "Bot", emoji: $("#bEmoji").value.trim() || "🤖", color: $("#bColor").value,
      title: $("#bTitle").value.trim().toUpperCase(), folder: ($("#bFolder")?.value || "").trim(),
      outputs: Object.fromEntries($$("[data-out]").map(x => [x.dataset.out, x.checked])),
      task: $("#bTask").value.trim(), role: $("#bRole").value.trim(), brand: $("#bBrand").value, next: $("#bNext").value,
      schedule: { enabled: $("#bSch").checked, time: $("#bTime").value || "09:00", days: $$(".days button.on").map(x => +x.dataset.day) },
    });
    await api("/api/bots/save", { bot: b, department: id ? "" : DEPT }); closeSheet(); toast(id ? "Saved" : `${b.name} has joined the team 🤝`); load();
  };
  if (id) $("#bDel").onclick = async () => { if (!(await ask({ text: `Delete ${b.name}?`, ok: "Delete", danger: true }))) return; await api("/api/bots/delete", { id }); closeSheet(); load(); };
}

/* who each starter teammate is, what they hand back, and an example job (hires use their own role and task) */
const BOT_ABOUT = {
  manager: ["Checks the team's drafts for quality and gives you short, honest reports on what's done and what isn't.", "A short report or a reviewed draft with notes.", "Review this caption and tell me what to fix: …"],
  researcher: ["Searches the web, reads the best sources and sums up the key facts, numbers and links.", "A clear summary with the facts and source links, saved as a file.", "Find the latest prices for sourdough classes in Dubai"],
  writer: ["Writes posts, articles and video scripts in your brand's voice, from a topic or from research.", "A ready-to-post draft, saved as a file.", "Write a 40-second Reel script on 3 ways to keep bread fresh"],
  planner: ["Turns rough notes, meeting notes and voice-note text into clean notes: summary, decisions and action items.", "Tidy notes saved as a Word document.", "Paste your rough notes here…"],
  inbox: ["Reads each lead's website and writes them a personal email with two follow-ups, then tracks who you've emailed, who's due a follow-up and who replied.", "An outreach desk: every lead's email, ready to send from your own mail app (nothing is sent for you).", "Write to the new leads offering a free tasting"],
  data: ["Finds businesses that match your target from public web pages and adds them to a leads spreadsheet.", "An Excel sheet of leads with website, phone, email and area.", "Find 20 cafés in Sharjah that don't have a website"],
  creative: ["Turns an approved script into a full video brief: what's said and shown in every scene, plus captions.", "A Word video brief, ready for the video editor.", "Make a video brief from this script: …"],
  editor: ["Makes a finished video from a description, a script, or a folder of your pictures and clips.", "A finished video file in the brand's folder.", "Make a 30-second video about our new cinnamon rolls"],
  support: ["Drafts friendly, accurate replies and FAQs to customer messages, from your own documents and notes.", "Reply drafts saved as a Word document.", "Reply to this customer asking about delivery times: …"],
  quotes: ["Turns a client's request into a clear quote or proposal with what's included, prices, timing and terms. Leaves a gap where a price isn't known.", "A quote or proposal saved as a Word document, for you to check before sending.", "Quote for a café that wants a 5-page website with online menu, by March"],
  spy: ["Watches your competitors' websites and YouTube channels every day: new offers, prices, pages, keywords, videos and hashtags, with ideas for you.", "A live dashboard for each competitor, with Word and Excel exports.", "Add a competitor's website and YouTube channel"],
};
function botAbout(b) {
  const a = BOT_ABOUT[b.id];
  if (a) return { about: a[0], out: a[1], ex: a[2] };
  const role = (b.role || "").replace(/^You are [^,.]+[,.]\s*(the team's [^.]+?\.\s*)?/i, "").split(/(?<=\.)\s/)[0] || b.task || "";
  return { about: role || "Does the job described in their settings.", out: "Their result, saved in their work folder.", ex: (b.task || "").slice(0, 90) || "Describe the job…" };
}
async function runBotSheet(id, preset = "", solo = false) {
  if ((botById(id) || {}).tool === "spy" && !preset && window.Spy) return Spy.open();  // Zane opens his dashboard
  if ((botById(id) || {}).tool === "outreach" && !preset && window.Outreach) return Outreach.open();  // so does Mateo
  const b = botById(id), A = botAbout(b);
  openSheet(`<h2>${esc(b.emoji)} ${esc(b.name)}${b.title ? ` <span class="tag">${esc(b.title.toLowerCase().replace(/\b\w/g, c => c.toUpperCase()))}</span>` : ""}</h2>
    <div class="bot-about"><p>${esc(A.about)}</p><p class="hint"><b>You get:</b> ${esc(A.out)}</p></div>
    <div class="sub">${b.tool === "video" ? "An individual run: describe the video, or pick a folder of your script, pictures and clips, choose a look and press Start." : `An individual run: ${esc(b.name)} starts as soon as you press Start and hands you the result. To pass work from person to person, run a team instead.`}</div>
    ${b.tool === "video" ? `<div class="field"><label>Folder</label><div class="vf-pick"><span id="vfPath" class="vf-path">No folder chosen</span><button class="pill-btn" id="vfChoose">Choose folder…</button></div>
        <span class="hint">The editor uses what's inside: your script, voice-over, pictures and clips.</span></div>
      <div class="field"><label>How should the editor work?</label><div class="seg"><button data-vmode="look" class="on">🎬 Make a video in a look</button><button data-vmode="open">✍️ Open: do exactly what I write</button></div></div>
      <div class="field" id="vLookF"><label>Look</label><select id="rLook"><option value="">The brand's own look</option>
        ${Object.entries(STYLE_GROUPS).map(([g, label]) => { const l = (S.video_styles || []).filter(x => (x.cat || "create") === g);
          return l.length ? `<optgroup label="${esc(label)}">${l.map(x => `<option value="${esc(x.id)}">${esc(x.name)}</option>`).join("")}</optgroup>` : ""; }).join("")}
        ${(S.settings.custom_styles || []).length ? `<optgroup label="Your own">${S.settings.custom_styles.map(c => `<option value="custom:${esc(c.id)}">${esc(c.name)} (${c.direction ? "your direction" : "your look"})</option>`).join("")}</optgroup>` : ""}</select>
        <span class="hint">A look's colours, music and other settings are set in the brand's guide (Brands › ✨ Guide › Video look).</span></div>` : ""}
    <div class="field"><label id="rInLabel">${b.tool === "research_write" ? "Topic (optional — if empty, the team picks one from the brand's usual brief)" : b.tool === "video" ? "No folder? Just describe the video. With a folder: anything to add, or the script if it has none." : `Give ${esc(b.name)} a job`}</label><textarea id="rIn" placeholder="${b.tool === "research_write" ? "e.g. why every small café needs a website" : b.tool === "video" ? "e.g. keep it under 40 seconds, use the photos in order, end on the logo" : "e.g. " + esc(A.ex)}">${esc(preset)}</textarea>${b.tool !== "video" && b.tool !== "research_write" ? `<span class="hint">${esc(b.name)} treats this as the job for this run. Leave it empty and they do their usual job.</span>` : ""}</div>
    ${b.tool === "research_write" ? `<div class="field"><label>Brand</label><select id="rBrand">
      ${S.brands.map(x => `<option value="${esc(x.id)}" ${x.id === b.brand ? "selected" : ""}>${esc(x.name)}</option>`).join("")}</select>
      <span class="hint">The whole team works for this brand: research, script, files and the video, in the brand's own style.</span></div>` : ""}
    ${b.tool === "agent" ? `<div class="field"><label>Brand</label><select id="rHireBrand">
      <option value="">— none —</option>
      ${S.brands.map(x => `<option value="${esc(x.id)}" ${x.id === b.brand ? "selected" : ""}>${esc(x.name)}</option>`).join("")}</select>
      <span class="hint">Which business is this for? ${esc(b.name)} uses its services, audience and voice.</span></div>` : ""}
    ${b.tool === "video" ? `<label class="switch" id="vOwnF"><span>🖼 Use only my pictures and clips in the folder (no internet search)</span><input type="checkbox" id="rOwnPics" checked><span class="k"></span></label>` : ""}
    ${b.next ? `<label class="switch"><span>Only ${esc(b.name)} (don't pass it to the next person)</span><input type="checkbox" id="rSolo" ${solo ? "checked" : ""}><span class="k"></span></label>` : ""}
    <div class="sheet-actions"><button class="pill-btn accent" id="rGo">${"Start"}</button></div><div id="rOut"></div>`);
  let vFolder = "", vMode = "look";
  if (b.tool === "video") {
    $("#vfChoose").onclick = async () => {
      $("#vfChoose").disabled = true;
      try { const r = await api("/api/folders/choose", { access: "readwrite" }); if (r.picked) { vFolder = r.picked; $("#vfPath").textContent = r.picked; } }
      finally { $("#vfChoose").disabled = false; }
    };
    $$("[data-vmode]").forEach(x => x.onclick = () => {
      vMode = x.dataset.vmode; $$("[data-vmode]").forEach(y => y.classList.toggle("on", y === x));
      $("#vLookF").hidden = $("#vOwnF").hidden = vMode === "open";
      $("#rInLabel").textContent = vMode === "open" ? "Tell the editor exactly what to do" : "No folder? Just describe the video. With a folder: anything to add, or the script if it has none.";
      $("#rIn").placeholder = vMode === "open" ? "e.g. cut the background of talk.mp4 and put me bottom-right on broll.mp4, add captions and soft music" : "e.g. keep it under 40 seconds, use the photos in order, end on the logo";
    });
  }
  $("#rGo").onclick = async () => {
    if (b.tool === "video" && !vFolder && (vMode === "open" || !$("#rIn").value.trim())) return toast("Choose a folder, or write what the video should be about");
    if (b.tool === "video" && vMode === "open" && !$("#rIn").value.trim()) return toast("Write what the editor should do");
    $("#rGo").disabled = true; $("#rGo").textContent = "Working…";
    const out = $("#rOut"); out.innerHTML = `<div class="thinking" style="margin-top:12px"><div class="step">Starting</div></div>`;
    try {
      const about = b.tool === "video" && !vFolder && !/\b(video|reel|short|clip)\b/i.test($("#rIn").value) ? "Make a video about " : "";
      const vid = b.tool === "video" ? (vFolder ? `folder: ${vFolder}\n` : "") + (vMode === "open" ? "style: open\n" : ($("#rLook").value ? `style: ${$("#rLook").value}\n` : "") + ($("#rOwnPics").checked ? "images: own\n" : "")) : "";
      const { job } = await api("/api/bots/run", { id, input: vid + about + $("#rIn").value + ($("#rHireBrand") ? "\nbrand: " + ($("#rHireBrand").value || "none") : ""), solo: b.tool === "video" ? true : !!$("#rSolo")?.checked, brand: $("#rBrand")?.value || "" });
      watchWork();
      const results = await waitJob(job, steps => { $(".thinking", out).innerHTML = steps.slice(-5).map(s => `<div class="step">${esc(s)}</div>`).join(""); });
      out.innerHTML = results.map((r, i) => `<div class="result"><div class="hd">${esc(r.emoji)} ${esc(r.name)}${r.brand ? ` <span class="tag">${esc(r.brand)}</span>` : ""} <span class="tag">${r.status === "done" ? r.seconds + "s" : "error"}</span></div>
        ${r.notes ? `<div class="note" style="white-space:pre-wrap;margin:0 0 8px">${esc(r.notes)}</div>` : ""}<div class="out ${isSi(r.output) ? "si" : ""}">${esc(r.output)}</div><div class="actions" data-i="${i}"></div></div>`).join("");
      results.forEach((r, i) => {
        const a = $(`.actions[data-i="${i}"]`, out);
        addAct(a, "Copy", ICON.copy, () => api("/api/copy", { text: r.output }).then(() => toast("Copied")));
        if (r.path) addAct(a, "Show in folder", ICON.file, () => api("/api/open", { path: r.path, reveal: true }));
        if (r.status === "done" && r.output.length > 120) addAct(a, "Polish in ChatGPT", ICON.spark, () => polish(r.output, botById(r.bot)?.brand), "primary");
      });
      $("#rGo").textContent = "Run again"; $("#rGo").disabled = false; load();
    } catch (e) { out.innerHTML = `<div class="note" style="color:#ffb3b5;border-color:rgba(229,72,77,.4);background:rgba(229,72,77,.08)">⚠️ ${esc(e.message)}</div>`; $("#rGo").textContent = "Try again"; $("#rGo").disabled = false; }
  };
}

/* ───────── brands ───────── */
function renderBrands() {
  const fresh = S.brands.find(brandUnset);
  $("#brandList").innerHTML = (fresh ? `<div class="guide-cta"><div><b>Set up your brand</b><p>Two minutes: what you do, who it's for, how your videos look and sound.</p></div><button class="pill-btn accent" data-guide="${esc(fresh.id)}">✨ Start</button></div>` : "")
    + S.brands.map(b => { const st = styleById(b.video_style);
    return `<div class="brand" data-brand="${b.id}" style="--c:${esc(b.color || "#888")}">${b.logo ? `<img class="blogo" src="/api/logo?t=${window.GRIT_TOKEN}&path=${encodeURIComponent(b.logo)}" alt="">` : `<span class="sw"></span>`}<div><h4>${esc(b.name)}</h4><p>${esc(b.about)}</p>
    <div class="tags" style="margin-top:6px">${st ? `<span class="tag">🎬 ${esc(st.name)}</span>` : ""}${(b.tasks || []).length ? `<span class="tag sch">✍️ ${b.tasks.length} daily task${b.tasks.length > 1 ? "s" : ""}</span>` : ""}${b.folder ? `<span class="tag">📁 ${esc(b.folder)}</span>` : ""}</div></div>
    <button class="act" data-guide="${esc(b.id)}" title="Step-by-step setup">✨ Guide</button></div>`; }).join("");
  $$("[data-brand]").forEach(el => el.onclick = e => { if (!e.target.closest("[data-guide]")) editBrand(el.dataset.brand); });
  $$("[data-guide]").forEach(el => el.onclick = () => brandGuide(el.dataset.guide));
}
$("#newBrand").onclick = () => brandGuide(null);
const brandUnset = b => b.id === "my-business" && /^Describe your business here/.test(b.about || "");
function styleById(id) {
  if (!id) return null;
  if (id.startsWith("custom:")) { const c = (S.settings.custom_styles || []).find(x => "custom:" + x.id === id); return c ? { id, name: c.name, custom: c } : null; }
  return (S.video_styles || []).find(x => x.id === id) || null;
}
/* the ready-made formats: background, accent, text, preview words */
const FMT_THUMB = {
  promo: ["#141018", "#FF5A36", "#fff", "NEW<br><b>AED 29</b>"], sale: ["#0F0F12", "#FF2E63", "#fff", "<b>30%</b><br>OFF"],
  beforeafter: ["#0E1116", "#2EC4B6", "#fff", "BEFORE ⇆ AFTER"], menu: ["#15120E", "#E9B44C", "#F5EBDD", "<em>Menu</em><br>Toast ··· 32"],
  property: ["#0B1220", "#3A86FF", "#fff", "3 BED VILLA<br><b>4.5M</b>"], review: ["#FFF8EE", "#FFB703", "#1D1D1F", "★★★★★<br><em>“Loved it”</em>"],
  event: ["#140B2E", "#8338EC", "#fff", "<b>14</b><br>MARCH"], hiring: ["#08201A", "#06D6A0", "#fff", "WE'RE<br><b>HIRING</b>"],
  top5: ["#0D0D12", "#F72585", "#fff", "<b>#1</b><br>TOP 5"], howto: ["#F4F6FB", "#4361EE", "#10131A", "STEP <b>1</b><br>of 4"],
  versus: ["#0D0D12", "#FF006E", "#fff", "THIS <b>VS</b><br>THAT"], myth: ["#101014", "#2EC4B6", "#fff", "✕ MYTH<br><b>✓ FACT</b>"],
  podcast: ["#130B26", "#7B61FF", "#fff", "▁▃▆█▆▃▁<br>🎙"], roundup: ["#F2F1EE", "#E63946", "#111", "<em>This Week</em><br>3 stories"],
  appshow: ["#0A0A18", "#5B5BFF", "#fff", "📱<br>Your app"], datastory: ["#061922", "#00B4D8", "#EAF7FB", "<b>7,900</b><br>▂▄▇"],
  diagram: ["#0D1918", "#2A9D8F", "#EAF5F3", "▢ → ▢ → ▢"], boldtype: ["#0A0A0A", "#FFFFFF", "#fff", "<b>NO</b><br>SHORTCUTS"],
  particles: ["#02040A", "#7DF9FF", "#fff", "✦ · ✧ · ✦"], liquid: ["#FFF0F6", "#FF7AB6", "#1B1020", "Soft &amp;<br>light"],
  terminal: ["#090C0A", "#3DDC84", "#D7FFE3", "❯ find leads<br>✓ done"], beat: ["#09090B", "#FFD60A", "#fff", "<b>WORK</b><br>HARD"],
  parallax: ["#0B0B0C", "#FFB86B", "#fff", "<em>The old<br>town</em>"], newsflash: ["#0A0F1E", "#E10600", "#fff", "<b>BREAKING</b><br>▬▬▬"],
};
const STYLE_GROUPS = { auto: "Let the director choose", sell: "For selling", create: "For creators", story: "Stories & characters", motion: "Motion & tech" };
/* the look's own settings (colours, size, pace, music…), saved with the brand */
function styleSettingsPanel(b, look) {
  const st = (S.video_styles || []).find(x => x.id === look);
  if (!st || !(st.settings || []).length) return "";
  const cur = Object.assign({}, st.defaults || {}, ((b.style_settings || {})[look]) || {});
  const NAMES = { s: "Small", m: "Medium", l: "Large", calm: "Calm", normal: "Normal", punchy: "Punchy", off: "No music" };
  const ctl = s => {
    const v = cur[s.key];
    if (s.kind === "colour") return `<input type="color" data-ss="${s.key}" value="${esc(v || "#888888")}"><button class="act" data-ssx="${s.key}" title="Use the look's own colour">↺</button>`;
    if (s.kind === "range") return `<input type="range" min="0" max="100" data-ss="${s.key}" value="${esc(v ?? 35)}">`;
    if (s.kind === "toggle") return `<label class="switch mini"><input type="checkbox" data-ss="${s.key}" ${v ? "checked" : ""}><span class="k"></span></label>`;
    if (s.kind === "text") return `<input data-ss="${s.key}" maxlength="8" value="${esc(v || "")}" placeholder="—">`;
    return `<select data-ss="${s.key}">${s.kind.map(o => `<option value="${esc(o)}" ${o === v ? "selected" : ""}>${esc(NAMES[o] || o.charAt(0).toUpperCase() + o.slice(1))}</option>`).join("")}</select>`;
  };
  return `<div class="st-set"><h4>⚙︎ ${esc(st.name)} settings</h4><div class="st-set-grid">${st.settings.map(s => `<label>${esc(s.label)}</label><div>${ctl(s)}</div>`).join("")}</div>
    <span class="hint">Colours left as they are use the look's own palette. Saved with this brand.</span></div>`;
}
function wireStyleSettings(b, look) {
  const save = (key, val) => { b.style_settings = b.style_settings || {}; b.style_settings[look] = Object.assign({}, b.style_settings[look] || {}, { [key]: val }); };
  $$("[data-ss]").forEach(el => el.oninput = el.onchange = () => save(el.dataset.ss, el.type === "checkbox" ? el.checked : el.type === "range" ? +el.value : el.value));
  $$("[data-ssx]").forEach(el => el.onclick = e => { e.preventDefault(); save(el.dataset.ssx, ""); const st = (S.video_styles || []).find(x => x.id === look);
    const inp = $(`[data-ss="${el.dataset.ssx}"]`); if (inp) inp.value = ((st && st.defaults) || {})[el.dataset.ssx] || "#888888"; });
}
/* a small drawn preview of each video look (CSS, not a render) */
function styleThumb(id, c) {
  const base = c ? c.base : id, col = c && c.accent ? c.accent : "";
  const T = {
    free: `<i class="st-auto">AUTO</i>`,
    matte: `<i class="st-h" style="color:#1c1d21">Fresh bread<br><u style="color:${col || "#B5471F"}">every day</u></i><i class="st-disc"></i>`,
    captions: `<i class="st-cap">THIS<br><u style="color:${col || "#FFD23F"}">CHANGES</u><br>EVERYTHING</i>`,
    anim: `<i class="st-anim"><b class="p1"></b><b class="p2"></b><b class="cat"></b></i><i class="st-bubble">Where's my fish?!</i>`,
    toon: `<i class="st-toon"><b>😏</b><b>🙄</b></i><i class="st-bubble">So I said…</i>`,
    shapes: `<i class="st-shapes"><b style="background:${col || "#FF4D6D"}">•‿•</b><b style="background:#4CC9F0">•o•</b></i>`,
    saga: `<i class="st-saga">THE GIRL<br>WHO RODE<br>ALONE</i>`,
    legend: `<i class="st-legend">FOLLOW<br><u>THE STORY</u></i>`,
    grit: `<i class="st-grit">Fix your<br><u style="color:${col || "#A6FF4D"}">website</u></i>`,
    build: `<i class="st-build">❯ npm run ship<br><u style="color:${col || "#7FD49B"}">✓ deployed</u></i>`,
    stick: `<i class="st-stickh">always broke?</i><svg class="st-stickf" viewBox="-70 -270 140 365"><g fill="none" stroke="#222" stroke-width="8" stroke-linecap="round"><circle cy="-222" r="40" fill="#fbf7ee"/><path d="M0 0V-175M0-150L-55-200M0-150L55-200M0 0L-30 85M0 0L30 85"/></g></svg>`,
    clay: `<i class="st-clayh" style="color:${col || "#FF8A5B"}">Save first</i><i class="st-claybean"></i><i class="st-claystage"></i>`,
    board: `<i class="st-boardh">How it works<u style="background:${col || "#2563EB"}"></u></i><i class="st-boardb">💡</i>`,
    kinetic: `<i class="st-kin">STOP<br><u style="background:${col || "#FFD23F"}">WAITING</u><br>START</i>`,
    chat: `<i class="st-chat"><b class="in">you up?</b><b class="out" style="background:${col || "#0A84FF"}">who is this</b><b class="in">…</b></i>`,
  };
  const F = FMT_THUMB[base];
  if (F) return `<span class="st-thumb st-fmt" style="background:${c && c.bg || F[0]};color:${F[2]}"><i>${F[3]}</i><u style="background:${col || F[1]}"></u></span>`;
  const bg = c && c.bg ? `background:${c.bg}` : "";
  return `<span class="st-thumb st-${base}" style="${bg}">${T[base] || T.matte}</span>`;
}

function brandGuide(id) {
  const b = id ? JSON.parse(JSON.stringify(S.brands.find(x => x.id === id))) : { name: "", about: "", audience: "", voice: "", color: "#e5484d" };
  if (brandUnset(b)) { b.about = ""; b.audience = ""; b.voice = ""; if (b.name === "My Business") b.name = ""; }
  let step = 0, ending = null, makeTeam = !id || !DEPS().some(d => (d.teams || []).some(t => t.output === "video" && (t.brand || d.brand) === b.id));
  if (id) api("/api/rules").then(r => { const e = (r.rules.endings || {})[id]; ending = e && e.mode === "custom" ? e.text : ""; if (step === 3 && $("#gEnd")) $("#gEnd").value = ending; }).catch(() => {});
  const TONES = ["Friendly", "Expert", "Funny", "Bold", "Calm", "Inspiring", "Straight-talking", "Warm"];
  const STEPS = ["Your brand", "Audience & voice", "Video look", "Narrator & ending", "Ready"];
  const keep = () => {
    const v = k => $("#" + k) ? $("#" + k).value.trim() : null;
    if (v("gName") !== null) { b.name = v("gName"); b.about = v("gAbout"); b.website = v("gWeb"); }
    if (v("gAud") !== null) { b.audience = v("gAud"); b.voice = v("gVoice"); }
    if (v("gNarr") !== null) { b.ai_voice = v("gNarr"); ending = v("gEnd"); }
    if ($("#gTeam")) makeTeam = $("#gTeam").checked;
  };
  const card = s => `<button class="st-card ${s.id === (b.video_style || "") ? "on" : ""}" data-st="${esc(s.id)}">${s.thumb}<b>${esc(s.name)}</b><small>${esc(s.about)}</small><em>Best for: ${esc(s.best || "")}</em></button>`;
  const styleCards = () => Object.entries(STYLE_GROUPS).map(([g, label]) => {
      const list = (S.video_styles || []).filter(s => (s.cat || "create") === g);
      return list.length ? `<h4 class="st-group">${esc(label)}</h4><div class="st-grid">${list.map(s => card({ id: s.id, name: s.name, about: s.looks, best: s.best, thumb: styleThumb(s.id) })).join("")}</div>` : "";
    }).join("") + `<h4 class="st-group">Your own</h4><div class="st-grid">` + [
    ...(S.settings.custom_styles || []).map(c => c.direction
      ? ({ id: "custom:" + c.id, name: c.name, about: c.direction.slice(0, 110) + (c.direction.length > 110 ? "…" : ""), best: "Your own direction", thumb: `<span class="st-thumb st-add">✍️</span>`, custom: true })
      : ({ id: "custom:" + c.id, name: c.name, about: c.notes || "Your own look", best: "Built on " + ((S.video_styles || []).find(x => x.id === c.base) || {}).name, thumb: styleThumb(c.base, c), custom: true }))]
    .map(card).join("")
    + `<button class="st-card add" id="gNewStyle"><span class="st-thumb st-add">＋</span><b>Write your own direction</b><small>Paste a detailed video direction. The video director follows it exactly, with no other rules.</small></button></div>`;
  const body = () => {
    if (step === 0) return `<div class="field"><label>Name of your page or brand</label><input id="gName" value="${esc(b.name)}" placeholder="e.g. Sunny Bakes"></div>
      <div class="field"><label>What you do, in a line or two</label><textarea id="gAbout" rows="3" placeholder="e.g. A small bakery in Dubai making sourdough and cakes to order.">${esc(b.about)}</textarea></div>
      <div class="field"><label>Website or page link (optional)</label><input id="gWeb" value="${esc(b.website || "")}" placeholder="e.g. sunnybakes.com"></div>
      <div class="field"><label>Logo (optional)</label><div class="logo-pick">${b.logo ? `<img src="/api/logo?t=${window.GRIT_TOKEN}&path=${encodeURIComponent(b.logo)}" alt="">` : `<span class="nologo">No logo</span>`}
        <label class="pill-btn">Choose picture…<input type="file" id="gLogo" accept=".png,.jpg,.jpeg,.webp" hidden></label>${b.logo ? `<button class="act" id="gLogoX">Remove</button>` : ""}</div>
        <span class="hint">Every video ends on a short card with your logo, name and link. The gold looks close on it as a gold emblem.</span></div>`;
    if (step === 1) return `<div class="field"><label>Who it's for</label><textarea id="gAud" rows="3" placeholder="e.g. Busy parents and office workers nearby who want fresh bread without the supermarket.">${esc(b.audience)}</textarea></div>
      <div class="field"><label>How it sounds</label><div class="chips">${TONES.map(t => `<button class="chip ${(b.voice || "").toLowerCase().includes(t.toLowerCase()) ? "on" : ""}" data-tone="${t}">${t}</button>`).join("")}</div>
        <input id="gVoice" value="${esc(b.voice)}" placeholder="Pick a few above, or write your own" style="margin-top:8px"></div>`;
    if (step === 2) return `<p class="sub" style="margin-top:0">Your videos will use this look. You can change it any time.</p><div id="gStSet">${styleSettingsPanel(b, b.video_style)}</div>${styleCards()}<div id="gStyleForm"></div>`;
    if (step === 3) return `<div class="field"><label>AI narrator</label><select id="gNarr"><option value="">Automatic (suits your look)</option>${Object.entries(S.voices || {}).map(([v, n]) => `<option value="${esc(v)}" ${v === b.ai_voice ? "selected" : ""}>${esc(n)}</option>`).join("")}</select>
        <span class="hint">Or drop your own voice recording into a video's folder; it's used instead.</span></div>
      <div class="field"><label>The last line of every video</label><input id="gEnd" value="${esc(ending || "")}" placeholder="${esc(b.name ? "Follow " + b.name + " for more." : "Follow for more.")}"><span class="hint">Leave empty for “Follow ${esc(b.name || "us")} for more.”</span></div>`;
    const st = styleById(b.video_style);
    return `<div class="g-sum">${b.logo ? `<img src="/api/logo?t=${window.GRIT_TOKEN}&path=${encodeURIComponent(b.logo)}" alt="">` : ""}<div><h3>${esc(b.name || "Your brand")}</h3><p>${esc(b.about || "")}</p>
      <div class="tags"><span class="tag">🎬 ${esc(st ? st.name : "Clean motion")}</span>${b.voice ? `<span class="tag">🗣 ${esc(b.voice)}</span>` : ""}</div></div></div>
      <label class="switch"><span>🎬 Make a daily video team for ${esc(b.name || "this brand")} (in Content; switch on its schedule when you're ready)</span><input type="checkbox" id="gTeam" ${makeTeam ? "checked" : ""}><span class="k"></span></label>`;
  };
  const draw = () => {
    openSheet(`<h2>${id ? "Brand guide" : "Set up a new brand"}</h2>
      <div class="g-steps">${STEPS.map((n, i) => `<span class="${i === step ? "on" : i < step ? "done" : ""}">${i < step ? "✓" : i + 1} ${n}</span>`).join("")}</div>
      ${body()}
      <div class="sheet-actions">${step ? `<button class="pill-btn" id="gBack">Back</button>` : ""}<button class="pill-btn accent" id="gNext">${step < STEPS.length - 1 ? "Next" : id ? "Save" : "Create brand"}</button></div>`);
    if ($("#gBack")) $("#gBack").onclick = () => { keep(); step--; draw(); };
    $("#gNext").onclick = async () => {
      keep();
      if (step === 0 && !b.name) return toast("Give it a name first");
      if (step < STEPS.length - 1) { step++; return draw(); }
      $("#gNext").disabled = true;
      const r = await api("/api/brands/save", { brand: Object.assign(b, { ending: ending || "" }) });
      const saved = (r.brands || []).find(x => x.name === b.name && (!id || x.id === id)) || (r.brands || []).slice(-1)[0];
      if (makeTeam && saved) {
        const dep = JSON.parse(JSON.stringify(DEPS().find(d => d.id === "content") || DEPS()[0] || null));
        if (dep) {
          const tpl = (dep.teams || []).find(t => t.output === "video") || { steps: ["researcher", "writer", "creative", "manager", "editor"], instructions: "" };
          dep.teams = (dep.teams || []).concat([{ name: "Daily video · " + saved.name, output: "video", brand: saved.id, steps: tpl.steps.slice(),
            instructions: `Pick one useful, timely topic for ${saved.name}'s audience. Research it, write a 60-second vertical video script, turn it into a video brief with picture prompts and captions, review it, then make the video.`,
            schedule: { enabled: false, time: "09:00", days: [0, 1, 2, 3, 4, 5, 6] } }]);
          await api("/api/departments/save", { department: dep });
        }
      }
      closeSheet(); toast(id ? "Brand saved" : `${b.name} is set up`); await load();
    };
    if (step === 0) {
      $("#gLogo").onchange = e => { const f = e.target.files[0]; if (!f) return; keep();
        const rd = new FileReader(); rd.onload = async () => {
          try { const r = await api("/api/brands/logo", { id: b.id || (b.name || "new").toLowerCase().replace(/[^a-z0-9]+/g, "-"), name: f.name, data: rd.result }); b.logo = r.path; draw(); }
          catch (err) { toast(err.message); } };
        rd.readAsDataURL(f); };
      if ($("#gLogoX")) $("#gLogoX").onclick = () => { keep(); b.logo = ""; draw(); };
    }
    if (step === 1) $$("[data-tone]").forEach(c => c.onclick = () => { c.classList.toggle("on"); $("#gVoice").value = $$("[data-tone].on").map(x => x.dataset.tone).join(", "); });
    if (step === 2) {
      const showSet = () => { $("#gStSet").innerHTML = styleSettingsPanel(b, b.video_style); wireStyleSettings(b, b.video_style); };
      showSet();
      $$("[data-st]").forEach(c => c.onclick = () => { b.video_style = c.dataset.st; $$("[data-st]").forEach(x => x.classList.toggle("on", x === c));
        showSet(); if ($("#gStSet").innerHTML) $("#gStSet").scrollIntoView({ behavior: "smooth", block: "nearest" }); });
      $("#gNewStyle").onclick = () => styleForm(async newId => { b.video_style = newId; await load(); draw(); });
    }
  };
  draw();
}

function styleForm(done) {  // the owner's own look: a written video direction, followed word for word
  $("#gStyleForm").innerHTML = `<div class="st-form"><h3>Your video direction</h3>
    <div class="field"><label>Name</label><input id="sfName" placeholder="e.g. Sunny Bakes promo"></div>
    <div class="field"><label>Paste or write your direction</label><textarea id="sfDir" rows="12" placeholder="Describe the video exactly as you want it, like a brief to a video editor. For example:

Vertical 9:16, 30–40 seconds. Open on a close-up of fresh bread with the hook in huge white bold text. Fast cuts on every sentence, upbeat music, a pop sound on each new word. Background #FFF4E6, accent #E8590C. Show the price big with a bounce. End on the logo with 'Order today'."></textarea>
      <span class="hint">The video director follows this exactly, with your brand's usual rules switched off for videos in this look. Name a look (e.g. whiteboard, kinetic type, text messages, stick figures) to use it; write colours as #RRGGBB.</span></div>
    <div class="sheet-actions"><button class="pill-btn accent" id="sfSave">Save my direction</button></div></div>`;
  $("#sfSave").onclick = async () => {
    const st = { name: $("#sfName").value.trim(), direction: $("#sfDir").value.trim() };
    if (!st.name) return toast("Give it a name");
    if (st.direction.length < 20) return toast("Write your video direction (a few sentences at least)");
    try { const r = await api("/api/video/styles/save", { style: st }); toast("Direction saved"); done(r.id); } catch (e) { toast(e.message); }
  };
  $("#gStyleForm").scrollIntoView({ behavior: "smooth", block: "start" });
}
function editBrand(id) {
  const b = id ? { ...S.brands.find(x => x.id === id) } : { name: "", about: "", audience: "", voice: "", rules: "", color: "#e5484d" };
  const f = (k, label, ph, area) => `<div class="field"><label>${label}</label>${area ? `<textarea id="br_${k}" placeholder="${ph}">${esc(b[k])}</textarea>` : `<input id="br_${k}" value="${esc(b[k])}" placeholder="${ph}">`}</div>`;
  openSheet(`<h2>${id ? esc(b.name) : "New brand"}</h2><div class="sub">This is what bots read before writing.</div>
    ${f("name", "Name", "Brand name")}${f("about", "What it is", "What the brand does", 1)}${f("audience", "Audience", "Who it talks to", 1)}
    ${f("voice", "Voice", "How it sounds", 1)}${f("rules", "Rules", "Always / never…", 1)}
    <div class="field"><label>Desktop folder</label><input id="br_folder" value="${esc(b.folder || "")}" placeholder="e.g. 04 New Brand"><span class="hint">Inside the AI Office Files folder in your home folder. Approved work goes to “${esc(b.ready_folder || "Ready to Post")}”.</span></div>
    <div class="field"><label>Daily tasks · done by the team at their scheduled time</label><div id="brTasks"></div>
      <button class="pill-btn" id="brAddTask" style="align-self:flex-start;margin-top:6px">+ Task</button><datalist id="brFolders"></datalist></div>
    <div class="field"><label>Colour</label><input type="color" id="br_color" value="${esc(b.color)}" style="height:42px;padding:4px"></div>
    <div class="sheet-actions">${id ? `<button class="pill-btn danger" id="brDel">Delete</button>` : ""}<button class="pill-btn accent" id="brSave">Save</button></div>`);
  const taskRow = t => { const d = document.createElement("div"); d.className = "task-row";
    d.innerHTML = `<textarea placeholder="What should the team do for this brand every day?">${esc(t.task || "")}</textarea>
      <div class="task-meta"><input list="brFolders" placeholder="Save to folder (e.g. 03 Scripts)" value="${esc(t.folder || "")}"><button class="act danger" title="Remove">✕</button></div>`;
    $(".act", d).onclick = () => d.remove(); $("#brTasks").appendChild(d); };
  (b.tasks || []).forEach(taskRow);
  $("#brAddTask").onclick = () => taskRow({});
  if (id) api("/api/brand_folders?id=" + encodeURIComponent(id)).then(r => { $("#brFolders").innerHTML = r.folders.map(f => `<option value="${esc(f)}">`).join(""); }).catch(() => {});
  $("#brSave").onclick = async () => {
    ["name", "about", "audience", "voice", "rules", "color", "folder"].forEach(k => b[k] = $("#br_" + k).value.trim());
    b.ready_folder = b.ready_folder || (b.folder ? "Ready to Post" : "");
    b.tasks = $$("#brTasks .task-row").map(r => ({ task: $("textarea", r).value.trim(), folder: $("input", r).value.trim() })).filter(t => t.task);
    await api("/api/brands/save", { brand: b }); closeSheet(); toast("Brand saved"); load();
  };
  if (id) $("#brDel").onclick = async () => { if (!(await ask({ text: "Delete this brand?", ok: "Delete", danger: true }))) return; await api("/api/brands/delete", { id }); closeSheet(); load(); };
}

/* ───────── rules ───────── */
let R = null;
async function loadRules() { R = await api("/api/rules"); renderRules(); }
const scopeName = s => s === "all" ? "Everyone" : s.startsWith("brand:") ? ((R.brands.find(b => b.id === s.slice(6)) || {}).name || s.slice(6))
  : s.startsWith("bot:") ? ((R.bots.find(b => b.id === s.slice(4)) || {}).name || s.slice(4)) : s;
async function saveRules(msg) { await api("/api/rules/save", { rules: R.rules }); if (msg) toast(msg); renderRules(); }
function renderRules() {
  const rs = R.rules.rules || [], en = R.rules.endings || {};
  $("#ruleList").innerHTML = rs.length ? rs.map((r, i) => `<div class="rule" data-rule="${i}"><span class="who">${esc(scopeName(r.scope || "all"))}</span>
    <span class="txt">${esc(r.text)}</span><button class="act" data-del="${i}" title="Delete">✕</button></div>`).join("")
    : `<div class="rule empty">No rules yet. Type one above, or tell me in chat (“from now on …”).</div>`;
  const rows = [["*", "Every brand"], ...R.brands.map(b => [b.id, b.name])];
  $("#endingList").innerHTML = rows.map(([k, n]) => { const e = en[k];
    const what = !e ? (k === "*" ? "Each brand's own ending" : (en["*"] ? "Same as every brand" : "Brand's own ending")) : e.mode === "off" ? "No ending line" : `“${esc(e.text)}”${e.button ? ` · button: ${esc(e.button)}` : ""}`;
    return `<div class="rule" data-end="${esc(k)}"><span class="who">${esc(n)}</span><span class="txt">${what}</span></div>`; }).join("");
  $$("[data-del]").forEach(b => b.onclick = async e => { e.stopPropagation(); R.rules.rules.splice(+b.dataset.del, 1); await saveRules("Rule deleted"); });
  $$("[data-rule]").forEach(el => el.onclick = () => editRule(+el.dataset.rule));
  $$("[data-end]").forEach(el => el.onclick = () => editEnding(el.dataset.end));
}
function scopeOptions(sel) {
  return [["all", "Everyone"], ...R.brands.map(b => ["brand:" + b.id, "Brand · " + b.name]), ...R.bots.map(b => ["bot:" + b.id, "Bot · " + b.name])]
    .map(([v, n]) => `<option value="${esc(v)}" ${v === sel ? "selected" : ""}>${esc(n)}</option>`).join("");
}
function editRule(i) {
  const r = i === null ? { scope: "all", text: "" } : R.rules.rules[i];
  openSheet(`<h2>${i === null ? "New rule" : "Edit rule"}</h2><div class="sub">Plain English. The bots read it before every job.</div>
    <div class="field"><label>Who follows it</label><select id="ru_scope">${scopeOptions(r.scope || "all")}</select></div>
    <div class="field"><label>Rule</label><textarea id="ru_text" placeholder="e.g. Always write in UK English">${esc(r.text)}</textarea></div>
    <div class="sheet-actions">${i !== null ? `<button class="pill-btn danger" id="ruDel">Delete</button>` : ""}<button class="pill-btn accent" id="ruSave">Save</button></div>`);
  $("#ruSave").onclick = async () => { const t = $("#ru_text").value.trim(); if (!t) return;
    const nr = { ...r, scope: $("#ru_scope").value, text: t, added: r.added || new Date().toISOString().slice(0, 10) };
    if (i === null) R.rules.rules.push(nr); else R.rules.rules[i] = nr; closeSheet(); await saveRules("Rule saved"); };
  if (i !== null) $("#ruDel").onclick = async () => { R.rules.rules.splice(i, 1); closeSheet(); await saveRules("Rule deleted"); };
}
function editEnding(k) {
  const e = (R.rules.endings || {})[k] || {}, mode = e.mode || "default";
  const name = k === "*" ? "every brand" : ((R.brands.find(b => b.id === k) || {}).name || k);
  openSheet(`<h2>Ending line · ${esc(name)}</h2><div class="sub">The call to action at the end of videos and scripts.</div>
    <div class="field"><label>Ending</label><select id="en_mode">
      <option value="default" ${mode === "default" ? "selected" : ""}>${k === "*" ? "Each brand's own ending" : "Same as every brand / brand's own"}</option>
      <option value="off" ${mode === "off" ? "selected" : ""}>No ending line</option>
      <option value="custom" ${mode === "custom" ? "selected" : ""}>My own ending</option></select></div>
    <div class="field" id="en_box"><label>Closing sentence (spoken and shown)</label><textarea id="en_text" placeholder="e.g. Call us today on +971 … to get started.">${esc(e.text || "")}</textarea>
      <label style="margin-top:8px">Button on the end screen</label><input id="en_btn" value="${esc(e.button || "")}" placeholder="e.g. Call now"></div>
    <div class="sheet-actions"><button class="pill-btn accent" id="enSave">Save</button></div>`);
  const sync = () => $("#en_box").style.display = $("#en_mode").value === "custom" ? "" : "none"; sync(); $("#en_mode").onchange = sync;
  $("#enSave").onclick = async () => { const m = $("#en_mode").value; R.rules.endings = R.rules.endings || {};
    if (m === "default") delete R.rules.endings[k];
    else if (m === "off") R.rules.endings[k] = { mode: "off", text: "", button: "" };
    else { const t = $("#en_text").value.trim(); if (!t) return toast("Write the closing sentence");
      R.rules.endings[k] = { mode: "custom", text: t, button: $("#en_btn").value.trim().slice(0, 24) }; }
    closeSheet(); await saveRules("Ending saved"); };
}
$("#newRule").onclick = () => editRule(null);
$("#ruleSayGo").onclick = async () => {
  const t = $("#ruleSay").value.trim(); if (!t) return;
  const b = $("#ruleSayGo"); b.disabled = true; b.textContent = "Working…";
  try { const r = await api("/api/rules/say", { text: t }); $("#ruleSay").value = ""; toast(r.reply || "Done"); await loadRules(); }
  catch (e) { toast(e.message); } finally { b.disabled = false; b.textContent = "Apply"; }
};

/* ───────── inbox ───────── */
function renderAccounts() {  // each email account is its own folder: its own summary, saved with the date
  const accs = S.settings.email_accounts || [];
  $("#accounts").innerHTML = accs.map(a => `<div class="account"><span class="av">${esc((a.label || a.user)[0].toUpperCase())}</span>
    <div><b>${esc(a.label || a.user)}</b><small>${esc(a.user)}</small></div>
    <div class="acc-btns"><button class="act" data-accsum="${esc(a.user)}">Summarise</button><button class="act" data-accdir="${esc(a.user)}" title="Open this account's summaries folder">📁</button><button class="act" data-rm="${esc(a.user)}">Remove</button></div></div>`).join("")
    + `<button class="pill-btn" id="addAcc" style="align-self:flex-start">+ Add email account</button>`;
  $$("[data-rm]").forEach(b => b.onclick = async () => { if (!(await ask({ text: "Remove " + b.dataset.rm + "?", ok: "Remove" }))) return; await api("/api/email/remove", { user: b.dataset.rm }); load(); });
  $$("[data-accsum]").forEach(b => b.onclick = () => summariseInbox(b.dataset.accsum));
  $$("[data-accdir]").forEach(b => b.onclick = () => api("/api/email/folder", { user: b.dataset.accdir }).then(r => api("/api/open", { path: r.path })).catch(e => toast(e.message)));
  $("#addAcc").onclick = addAccount;
  $("#summarise").disabled = !accs.length;
  $("#summarise").textContent = accs.length > 1 ? "Summarise all" : "Summarise";
}
function addAccount() {
  openSheet(`<h2>Add email account</h2><div class="sub">Read-only access. The password is stored in your Mac's Keychain, not in a file.</div>
    <div class="help"><b>Gmail:</b> use an <b>App Password</b>, not your normal password.<ol>
      <li>Turn on 2-Step Verification in your Google account.</li>
      <li>Open <a href="https://myaccount.google.com/apppasswords" target="_blank" style="color:#ff8f92">myaccount.google.com/apppasswords</a> and create one called “AI Office”.</li>
      <li>Paste the 16-letter code below.</li></ol>Outlook, iCloud and Yahoo also need an app password. Other providers: your normal IMAP password.</div>
    <div class="field"><label>Label</label><input id="eLabel" placeholder="e.g. Work"></div>
    <div class="field"><label>Email</label><input id="eUser" type="email" placeholder="you@gmail.com"></div>
    <div class="field"><label>App password</label><input id="ePass" type="password" placeholder="xxxx xxxx xxxx xxxx"></div>
    <div class="two"><div class="field"><label>IMAP server (auto)</label><input id="eHost" placeholder="imap.gmail.com"></div><div class="field"><label>Port</label><input id="ePort" value="993"></div></div>
    <div class="sheet-actions"><button class="pill-btn accent" id="eSave">Connect</button></div>`);
  $("#eSave").onclick = async () => {
    $("#eSave").disabled = true; $("#eSave").textContent = "Testing login…";
    try {
      await api("/api/email/add", { label: $("#eLabel").value.trim(), user: $("#eUser").value.trim(), password: $("#ePass").value, host: $("#eHost").value.trim(), port: $("#ePort").value });
      closeSheet(); toast("Account connected"); load();
    } catch (e) { toast(e.message.slice(0, 90)); $("#eSave").disabled = false; $("#eSave").textContent = "Connect"; }
  };
}
function mailList(mails) {
  return mails.map((m, i) => `<div class="mail"><small>${esc(m.date.slice(0, 16))}</small><span class="n">#${i + 1}</span><b>${esc(m.from)}</b><div>${esc(m.subject)}</div><p>${esc(m.snippet)}</p></div>`).join("");
}
async function summariseInbox(account = "") {
  const out = $("#inboxOut"), btn = $("#summarise");
  btn.disabled = true; out.innerHTML = `<div class="msg bot" style="max-width:100%"><div class="thinking"><div class="step">Connecting</div></div></div>`;
  try {
    const { job } = await api("/api/email/summary", { account });
    const r = await waitJob(job, steps => { $(".thinking", out).innerHTML = steps.map(s => `<div class="step">${esc(s)}</div>`).join(""); });
    const parts = r.accounts || [{ label: "Inbox", text: r.text, emails: r.emails }];
    out.innerHTML = parts.map((p, k) => `<div class="inbox-acc">
      <div class="section-head small"><h3>📁 ${esc(p.label)}</h3>${p.path ? `<button class="act" data-sumfile="${k}">Show saved summary</button>` : ""}</div>
      ${p.error && !p.text ? `<div class="msg bot err" style="max-width:100%">⚠️ ${esc(p.error)}</div>` : `<div class="msg bot" style="max-width:100%">${md(p.text)}<div class="actions" data-acts="${k}"></div></div>`}
      ${(p.emails || []).length ? `<details class="inbox-list"><summary>${p.emails.length} latest emails</summary>${mailList(p.emails)}</details>` : ""}</div>`).join("");
    parts.forEach((p, k) => { const a = $(`[data-acts="${k}"]`, out); if (a) addAct(a, "Speak", ICON.speak, () => speak(p.text, true)); });
    $$("[data-sumfile]", out).forEach(b => b.onclick = () => api("/api/open", { path: parts[+b.dataset.sumfile].path, reveal: true }));
  } catch (e) { out.innerHTML = `<div class="msg bot err" style="max-width:100%">⚠️ ${esc(e.message)}</div>`; }
  btn.disabled = false;
}
$("#summarise").onclick = () => summariseInbox("");

/* ───────── this computer & AI models (Phase 1: scan + honest model advice + owner-started downloads) ───────── */
const FIT = { comfortable: "Runs well", tight: "Just fits", split: "Runs, but slowly", no: "Too big", unknown: "Unknown" };
const AGENT = { poor: "Not for agents", basic: "Simple jobs only", good: "Good for agents", strong: "Strong for agents", unknown: "Not tested" };
function modelCard(c, label, cur, pulls) {
  if (!c) return "";
  const p = pulls[c.tag], busy = p && ["starting", "downloading", "verifying"].includes(p.status);
  const act = c.tag === cur ? `<span class="tag">✓ In use</span>`
    : c.installed ? `<button class="pill-btn accent" data-use="${esc(c.tag)}">Use this</button>`
    : busy ? `<span class="tag">⬇ ${p.percent || 0}%${p.total_gb ? " of " + p.total_gb + " GB" : ""}</span>`
    : c.disk_ok === false ? `<span class="tag">Not enough disk space</span>`
    : `<button class="pill-btn" data-pull="${esc(c.tag)}" data-gb="${c.download_gb}">⬇ Download ${c.download_gb} GB</button>`;
  return `<div class="help" style="margin-bottom:10px">
    ${label ? `<div style="font-size:11px;letter-spacing:.08em;text-transform:uppercase;opacity:.7;margin-bottom:4px">${esc(label)}</div>` : ""}
    <div style="display:flex;justify-content:space-between;gap:10px;align-items:center"><b style="color:var(--ink,#fff);font-size:14px">${esc(c.tag)}</b>${act}</div>
    <div class="tags" style="display:flex;gap:5px;flex-wrap:wrap;margin:6px 0">
      <span class="tag">${FIT[c.fit] || c.fit}</span><span class="tag">${AGENT[c.agent] || c.agent}</span>
      ${c.need_gb ? `<span class="tag">needs about ${c.need_gb} GB memory</span>` : ""}${c.speed ? `<span class="tag">speed: ${esc(c.speed)}</span>` : ""}
      ${c.tools === false ? `<span class="tag">no tool calling</span>` : ""}${c.vision ? `<span class="tag">reads images</span>` : ""}</div>
    ${c.strengths ? `<div>${esc(c.strengths)}</div>` : ""}${c.limits ? `<div style="opacity:.75">${esc(c.limits)}</div>` : ""}
    ${p && p.status === "failed" ? `<div style="color:#ff8f92">Download failed: ${esc(p.error)}</div>` : ""}
    <div style="opacity:.55;font-size:11px;margin-top:4px">Licence: ${esc(c.licence || "see the model page")}</div></div>`;
}
let engineTimer = null;
async function openEngine(fresh) {
  clearTimeout(engineTimer);
  if (!$("#sheet").classList.contains("on") || !$("#engine")) openSheet(`<h2>This computer & AI models</h2><div class="sub">Scanning…</div><div id="engine"></div>`);
  let d;
  try { d = await api("/api/system" + (fresh ? "?fresh=1" : "")); }
  catch (e) { $("#engine").innerHTML = `<div class="msg bot err">⚠️ ${esc(e.message)}</div>`; return; }
  const sc = d.scan, a = d.advice, o = sc.ollama || {}, pulls = d.pulls || {};
  const gpu = (sc.gpus || []).map(g => g.name + (g.unified ? " (shares memory)" : g.vram_gb ? " · " + g.vram_gb + " GB" : g.vram_note ? " · " + g.vram_note : "")).join(", ") || "None found";
  const row = (k, v) => `<div style="display:flex;justify-content:space-between;gap:12px"><span style="opacity:.7">${k}</span><b style="text-align:right">${esc(v ?? "Unknown")}</b></div>`;
  $("#sheetBody .sub").textContent = "Scanned " + (sc.saved_at || "just now").replace("T", " ") + ". Nothing is downloaded unless you press Download.";
  $("#engine").innerHTML = `
    <div class="help" style="display:grid;gap:5px">
      ${row("System", (sc.os || {}).name + " · " + (sc.os || {}).arch)}${row("Processor", (sc.cpu || {}).name + " · " + (sc.cpu || {}).cores + " cores")}
      ${row("Memory", (sc.memory || {}).total_gb ? sc.memory.total_gb + " GB" : null)}${row("Graphics", gpu)}
      ${row("Runs models on", a.budget.where)}${row("Memory for models", a.budget.gb != null ? "about " + a.budget.gb + " GB" : null)}
      ${row("Free disk for models", ((sc.disk || {}).models || {}).free_gb != null ? sc.disk.models.free_gb + " GB" : null)}
      ${row("Ollama", o.running ? "Running · " + (o.version || "") : o.installed ? "Installed, not running" : "Not installed")}</div>
    ${(a.warnings || []).map(w => `<div class="help" style="border-color:rgba(245,181,70,.35)">⚠️ ${esc(w)}</div>`).join("")}
    ${!o.installed ? `<div class="help">Ollama is the free app that runs AI models on your computer. <a href="https://ollama.com/download" target="_blank" style="color:#ff8f92">Download Ollama</a>, open it, then press Scan again.</div>` : ""}
    ${modelCard(a.recommended, "Recommended for this computer", d.current, pulls)}
    ${modelCard(a.lighter, "Lighter and faster", d.current, pulls)}
    ${modelCard(a.stronger, "Stronger (if you can wait)", d.current, pulls)}
    ${(a.installed || []).length ? `<h3 style="margin:16px 0 8px;font-size:13px">Already on this computer</h3>` + a.installed.map(c => modelCard(c, "", d.current, pulls)).join("") : ""}
    <div class="sheet-actions"><button class="pill-btn" id="eScan">↻ Scan again</button><button class="pill-btn" id="eAll">All models</button></div>
    <div id="eAllList" style="display:none;margin-top:12px">${(a.all || []).map(c => modelCard(c, "", d.current, pulls)).join("")}</div>`;
  $("#eScan").onclick = () => openEngine(true);
  $("#eAll").onclick = () => { const l = $("#eAllList"); l.style.display = l.style.display === "none" ? "" : "none"; };
  $$("#engine [data-pull]").forEach(b => b.onclick = async () => {
    if (!(await ask({ text: `Download ${b.dataset.pull} (about ${b.dataset.gb} GB) from Ollama's library? It can take a while.`, ok: "Download" }))) return;
    try { await api("/api/models/pull", { name: b.dataset.pull }); toast("Download started"); openEngine(false); } catch (e) { toast(e.message); }
  });
  $$("#engine [data-use]").forEach(b => b.onclick = async () => {
    try { await api("/api/models/use", { name: b.dataset.use }); toast("Now using " + b.dataset.use); load(); openEngine(false); } catch (e) { toast(e.message); }
  });
  if (Object.values(pulls).some(p => ["starting", "downloading", "verifying"].includes(p.status)))
    engineTimer = setTimeout(() => { if ($("#engine")) openEngine(false); }, 2000);
}

/* ───────── folders: which folders the team creates and edits files in ───────── */
function folderView(d) {
  const all = d.mode === "all";
  const opt = (m, t, sub) => `<button class="theme-card ${d.mode === m ? "on" : ""}" data-fmode="${m}" style="text-align:left;padding:12px 14px;width:100%;display:block;margin-bottom:8px">
      <b style="display:block;margin-bottom:3px">${d.mode === m ? "● " : "○ "}${t}</b><span style="opacity:.75;font-size:12.5px">${sub}</span></button>`;
  $("#folders").innerHTML = `
    ${opt("chosen", "Folders I choose", "Your office folder plus any folders you choose or create below.")}
    ${opt("all", "All folders", "Your team can open, create and edit files in any folder on this computer, whenever you ask.")}
    <div id="fList" style="${all ? "opacity:.55" : ""}">
      <h3 style="margin:14px 0 8px;font-size:13px">${all ? "Your folders (all folders are open to the team)" : "Your team's folders"}</h3>
      ${d.folders.map(f => `<div class="help" style="display:flex;justify-content:space-between;gap:10px;align-items:center;margin-bottom:8px">
        <div style="min-width:0"><b style="display:block">${esc(f.builtin ? "Office folder" : f.path.split(/[\\/]/).filter(Boolean).pop() || f.path)}</b>
          <span style="opacity:.7;font-size:11.5px;word-break:break-all">${esc(f.path)}${f.exists ? "" : " · not found"}${f.access === "read" ? " · read only" : ""}</span></div>
        ${f.builtin ? `<span style="display:flex;gap:6px;align-items:center"><span class="tag">Always on</span><button class="pill-btn" id="fSave" title="Where your team saves its work">Change…</button></span>` : `<button class="pill-btn" data-frm="${f.id}">Remove</button>`}</div>`).join("")}
      <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:6px"><button class="pill-btn accent" id="fChoose">Choose folder…</button><button class="pill-btn" id="fNew">+ New folder</button></div>
      <div class="field" style="margin-top:12px"><label>Or paste a folder's location</label>
        <div class="task-meta"><input id="fPath" placeholder="e.g. /Users/you/Documents/Clients"><button class="pill-btn" id="fAdd">Add</button></div></div>
    </div>`;
  const done = r => { folderView(r); };
  $$("#folders [data-fmode]").forEach(b => b.onclick = async () => done(await api("/api/folders/mode", { mode: b.dataset.fmode })));
  $$("#folders [data-frm]").forEach(b => b.onclick = async () => done(await api("/api/folders/remove", { id: +b.dataset.frm })));
  if ($("#fSave")) $("#fSave").onclick = async () => {  // move where the team saves its work (earlier files stay put)
    $("#fSave").disabled = true; $("#fSave").textContent = "Choosing…";
    try {
      const r = await api("/api/files-dir", { choose: true });
      if (r.picked) { done(r); toast("Your team saves its work here now. Earlier files stay where they were."); }
      else { $("#fSave").disabled = false; $("#fSave").textContent = "Change…"; }
    } catch (e) { toast(e.message); $("#fSave").disabled = false; $("#fSave").textContent = "Change…"; }
  };
  $("#fChoose").onclick = async () => {
    $("#fChoose").disabled = true; $("#fChoose").textContent = "Choosing…";
    try { const r = await api("/api/folders/choose", {}); done(r); toast(r.picked ? "Folder added" : "No folder chosen"); }
    catch (e) { toast(e.message); $("#fChoose").disabled = false; $("#fChoose").textContent = "Choose folder…"; }
  };
  $("#fNew").onclick = async () => {
    const name = await ask({ text: "Name for the new folder (it goes in Documents):", input: true, ok: "Create", placeholder: "e.g. Clients" }); if (!name) return;
    try { const r = await api("/api/folders/create", { name }); done(r); toast("Created " + r.created); } catch (e) { toast(e.message); }
  };
  $("#fAdd").onclick = async () => {
    const path = $("#fPath").value.trim(); if (!path) return;
    try { done(await api("/api/folders/add", { path })); toast("Folder added"); } catch (e) { toast(e.message); }
  };
}
async function openFolders() {
  openSheet(`<h2>Folders</h2><div class="sub">Your team creates and edits files in these folders, just as you ask. You can change this any time.</div><div id="folders"></div>`);
  try { folderView(await api("/api/folders")); } catch (e) { $("#folders").innerHTML = `<div class="msg bot err">⚠️ ${esc(e.message)}</div>`; }
}

/* ───────── settings ───────── */
$("#openSettings").onclick = () => {
  const s = S.settings, h = S.health;
  const row = (ok, t, optional) => `<div><i class="dot ${ok ? "ok" : optional ? "" : "bad"}"></i>${t}</div>`;  // optional extras that are off: a grey dot, not a red one
  openSheet(`<h2>Settings</h2><div class="sub">Everything runs on this computer.</div>
    <div class="health">${row(h.ollama, "Ollama running")}${row(h.model_ok, "Model <b>" + esc(s.model) + "</b> installed")}
      ${row(h.ddgs, "Web search package" + (h.ddgs ? "" : " (using fallback)"))}${row(!!SR, "Voice input (Chrome)")}
      ${row(h.gemini, h.gemini ? "Gemini connected (optional boost)" : "Gemini not connected (optional boost)", true)}${row(h.groq, h.groq ? "Groq connected (optional boost)" : "Groq not connected (optional boost)", true)}${row(h.word, "Word file export")}</div>
    <div class="field"><label>Gemini API key (free)</label>
      <div class="task-meta"><input id="sGemini" type="password" placeholder="${h.gemini ? "•••••••• saved securely on this computer" : "Paste your key"}"><button class="pill-btn" id="sGemSave">${h.gemini ? "Replace" : "Connect"}</button></div>
      <span class="hint">Get one free at <a href="https://aistudio.google.com/apikey" target="_blank" style="color:#ff8f92">aistudio.google.com/apikey</a> (sign in with Google → Create API key). No card needed. Google may use free-tier prompts to improve its products.</span></div>
    <div class="field"><label>Groq API key (free backup)</label>
      <div class="task-meta"><input id="sGroq" type="password" placeholder="${h.groq ? "•••••••• saved securely on this computer" : "Paste your key"}"><button class="pill-btn" id="sGroqSave">${h.groq ? "Replace" : "Connect"}</button></div>
      <span class="hint">From <a href="https://console.groq.com/keys" target="_blank" style="color:#ff8f92">console.groq.com/keys</a>. When Gemini's free limit runs out, the team carries on with Groq instead of the local model on your computer.</span></div>
    <div class="two"><div class="field"><label>Office name</label><input id="sOffice" value="${esc(s.office_name || "")}" placeholder="e.g. Sunny Studio"><span class="hint">Shown on the office wall. Add a second line with |, e.g. Sunny Studio | Design team</span></div>
      <div class="field"><label>Your name</label><input id="sUser" value="${esc(s.user_name || "")}" placeholder="What the team calls you"></div></div>
    <div class="field"><label>About your work</label><textarea id="sBiz" placeholder="One or two lines: what you do and who for. The team uses this.">${esc(s.business || "")}</textarea></div>
    <div class="two"><div class="field"><label>Assistant name</label><input id="sName" value="${esc(s.assistant_name)}"></div>
      <div class="field"><label>Model</label><select id="sModel">${(h.models.length ? h.models : [s.model]).map(m => `<option ${m === s.model ? "selected" : ""}>${esc(m)}</option>`).join("")}</select></div></div>
    <div style="display:flex;gap:8px;flex-wrap:wrap;margin:-4px 0 14px"><button class="pill-btn" id="sEngine">🖥 This computer & AI models</button><button class="pill-btn" id="sFolders">📁 Folders</button><button class="pill-btn" id="sSetup">✨ Run setup again</button><button class="pill-btn" id="sQuit">⏹ Quit the office</button><button class="pill-btn danger" id="sFactory">⚠️ Factory reset</button></div>
    ${window.Maintain ? `<div style="display:flex;gap:8px;flex-wrap:wrap;margin:-4px 0 14px"><button class="pill-btn" id="sUpd">⬇ Updates</button><button class="pill-btn" id="sDev">🔗 Developer: connect your AI agent</button><button class="pill-btn" id="sBug">⚠ Report a problem</button><button class="pill-btn" id="sKey">Product key</button><button class="pill-btn" id="sAbout">About GRIT AI Office</button></div>` : ""}
    <label class="switch"><span>🔊 Speak replies out loud</span><input type="checkbox" id="sSpeak" ${s.speak_replies ? "checked" : ""}><span class="k"></span></label>
    <div class="field"><label>Look</label><div id="apPick">${appearancePicker()}</div><span class="hint">Pick Dark, Light or Midnight, then any accent colour.</span></div>
    ${window.Avatar ? `<div class="field"><label>Assistant look</label><div class="avp">${Object.entries(Avatar.STYLES).map(([k, n]) => `<button class="avp-o ${k === (s.avatar_style || "orb") ? "on" : ""}" data-avp="${k}"><canvas></canvas><b>${n}</b></button>`).join("")}</div><span class="hint">Follows your accent colour and moves when the assistant listens, thinks or speaks.</span></div>` : ""}
    <div class="field"><label>Voice</label><div class="task-meta"><select id="sVoice">${Object.entries(S.voices || {}).map(([id, n]) => `<option value="${esc(id)}" ${id === (s.voice || "en-GB-RyanNeural") ? "selected" : ""}>${esc(n)}</option>`).join("")}</select>
      <button class="pill-btn" id="sVoiceTry">▶ Try</button></div><span class="hint">Free natural voices (needs internet). Offline, the Mac's own voice takes over.</span></div>
    <label class="switch"><span>🎙 Keep the mic open after the assistant answers (when you spoke)</span><input type="checkbox" id="sListen" ${s.auto_listen !== false ? "checked" : ""}><span class="k"></span></label>
    <label class="switch"><span>👋 Wake word: say "Hey GRIT" (beta) <small id="wakeStatus" style="opacity:.6">${window.wakeText ? "· " + window.wakeText : ""}</small></span><input type="checkbox" id="sWake" ${s.wake_word !== false ? "checked" : ""}><span class="k"></span></label>
    <label class="switch"><span>⚡ Fast replies (free Groq/Gemini online; your local model offline)</span><input type="checkbox" id="sFast" ${s.fast_chat !== false ? "checked" : ""}><span class="k"></span></label>
    <label class="switch"><span>🌐 Internet access (search)</span><input type="checkbox" id="sNet" ${s.internet ? "checked" : ""}><span class="k"></span></label>
    <div class="two"><div class="field"><label>Emails to read</label><input id="sCount" type="number" min="5" max="50" value="${esc(s.email_count)}"></div>
      <div class="field"><label>Ollama URL</label><input id="sUrl" value="${esc(s.ollama_url)}"></div></div>
    <label class="switch"><span>🏢 Show the 3D office</span><input type="checkbox" id="sOffice3d" ${s.office_3d !== false ? "checked" : ""}><span class="k"></span></label>
    <label class="switch"><span>🍕 Pizza party button in the office</span><input type="checkbox" id="sPizza" ${s.pizza_party !== false ? "checked" : ""}><span class="k"></span></label>
    <label class="switch"><span>🎨 The video editor designs each scene (needs a Gemini key)</span><input type="checkbox" id="sScenes" ${s.custom_scenes !== false ? "checked" : ""}><span class="k"></span></label>
    <div class="two"><div class="field"><label>Unsplash key (free)</label><input id="sUnsplash" type="password" value="${esc(s.unsplash_key || "")}" placeholder="unsplash.com/developers"></div>
      <div class="field"><label>Pixabay key (free)</label><input id="sPixabay" type="password" value="${esc(s.pixabay_key || "")}" placeholder="pixabay.com/api/docs"></div></div>
    <span class="hint" style="display:block;margin:-6px 0 12px">The video editor finds every picture as a free stock photo. These two keys add the best libraries for modern scenes; without them it uses Openverse and Wikimedia Commons.</span>
    <div class="field"><label>Polish prompt (Gemini & ChatGPT)</label><textarea id="sPolish" style="min-height:110px" placeholder="Write how you want drafts polished, e.g. Make it shorter and punchier for Instagram. Leave empty to use the built-in polish.">${esc(s.polish_prompt || "")}</textarea><span class="hint">Optional. Write {brand} where the brand details should go and {text} where the draft goes; otherwise the draft is added at the end.</span></div>
    <div class="field"><label>Saved outputs</label><div class="hint">${esc(S.outputs_dir)}</div></div>
    <div class="sheet-actions"><button class="pill-btn" id="sClear">Clear chat</button><button class="pill-btn accent" id="sSave">Save</button></div>`);
  $("#sGemSave").onclick = async () => {
    const k = $("#sGemini").value.trim(); if (!k) return toast("Paste your Gemini key first");
    $("#sGemSave").disabled = true; $("#sGemSave").textContent = "Testing…";
    try { await api("/api/gemini/key", { key: k }); toast("Gemini connected ✓"); closeSheet(); load(); }
    catch (e) { toast(e.message.slice(0, 90)); $("#sGemSave").disabled = false; $("#sGemSave").textContent = "Connect"; }
  };
  $("#sGroqSave").onclick = async () => {
    const k = $("#sGroq").value.trim(); if (!k) return toast("Paste your Groq key first");
    $("#sGroqSave").disabled = true; $("#sGroqSave").textContent = "Testing…";
    try { await api("/api/groq/key", { key: k }); toast("Groq connected ✓"); closeSheet(); load(); }
    catch (e) { toast(e.message.slice(0, 90)); $("#sGroqSave").disabled = false; $("#sGroqSave").textContent = "Connect"; }
  };
  $("#sEngine").onclick = () => openEngine(false);
  $("#sFolders").onclick = () => openFolders();
  wireAppearance($("#apPick"));
  $("#sSetup").onclick = () => { closeSheet(); window.Setup && Setup.open(); };
  $("#sFactory").onclick = () => window.Maintain && Maintain.openFactory();
  if (window.Maintain) { $("#sUpd").onclick = () => Maintain.openUpdates(); $("#sDev").onclick = () => Maintain.openDeveloper(); $("#sBug").onclick = () => Maintain.openReport(); $("#sAbout").onclick = () => Maintain.openAbout(); $("#sKey").onclick = () => Maintain.openLicense(); }
  $("#sQuit").onclick = async () => {
    if (!(await ask({ text: "Quit GRIT AI Office? Scheduled teams stop until you open it again.", ok: "Quit" }))) return;
    await api("/api/quit", {}).catch(() => {}); document.body.innerHTML = '<p style="padding:40px;font:15px Inter,system-ui;color:#888">GRIT AI Office has stopped. You can close this window.</p>';
  };
  $$("[data-avp]").forEach(b => {
    Avatar.preview(b.querySelector("canvas"), b.dataset.avp);
    b.onclick = () => {
      $$("[data-avp]").forEach(x => x.classList.toggle("on", x === b));
      S.settings.avatar_style = b.dataset.avp; Avatar.mount($("#heroOrb"), b.dataset.avp);
      api("/api/settings", { avatar_style: b.dataset.avp }).catch(() => {});
    };
  });
  $("#sVoiceTry").onclick = () => speak("Good evening. Everything is running smoothly. What shall we make today?", true, $("#sVoice").value);
  $("#sSave").onclick = async () => {
    try { await api("/api/settings", { assistant_name: $("#sName").value.trim() || "GRIT AI", office_name: $("#sOffice").value.trim(), user_name: $("#sUser").value.trim(), business: $("#sBiz").value.trim(), model: $("#sModel").value, speak_replies: $("#sSpeak").checked,
      internet: $("#sNet").checked, email_count: +$("#sCount").value || 15, ollama_url: $("#sUrl").value.trim(), polish_prompt: $("#sPolish").value,
      voice: $("#sVoice").value || "en-GB-RyanNeural", fast_chat: $("#sFast").checked, auto_listen: $("#sListen").checked, wake_word: $("#sWake").checked, custom_scenes: $("#sScenes").checked, office_3d: $("#sOffice3d").checked, pizza_party: $("#sPizza").checked,
      unsplash_key: $("#sUnsplash").value.trim(), pixabay_key: $("#sPixabay").value.trim() }); } catch (e) { toast(e.message); return; }
    closeSheet(); toast("Saved"); load();
  };
  $("#sClear").onclick = async () => { await api("/api/chat/clear", {}); await api("/api/meeting/clear", {}); $$("#meetFeed .msg").forEach(m => m.remove()); $("#meetHero").style.display = ""; $$("#feed .msg").forEach(m => m.remove()); $("#view-talk").classList.remove("chatting"); closeSheet(); };
};

/* ───────── team meeting ───────── */
function setMode(m) {
  mode = m; localStorage.setItem("grit.mode", m);
  $$(".modes button").forEach(b => b.classList.toggle("on", b.dataset.mode === m));
  $("#feed").hidden = m === "meeting"; $("#hero").hidden = m === "meeting"; $("#meetFeed").hidden = m !== "meeting";
  input.placeholder = m === "meeting" ? "Talk to the team… (@Name for one person)" : "Ask anything…";
  renderOffices();
}
$$(".modes button").forEach(b => b.onclick = () => setMode(b.dataset.mode));
$("#callMeeting").onclick = () => { $(".tabs button[data-view=talk]").click(); setMode("meeting"); input.focus(); };

function addMember(r, waiting) {
  $("#meetHero").style.display = "none";
  const d = document.createElement("div");
  d.className = "msg bot member" + (waiting ? " waiting" : "") + (isSi(r.text) ? " si" : "");
  d.style.setProperty("--c", r.color || "#e5484d");
  d.innerHTML = `<span class="av">${esc(r.emoji || "🤖")}</span><div><div class="who">${esc(r.name)}<small>${esc(jobLabel(r.bot))}</small></div>
    <div class="txt">${waiting ? "" : md(r.text)}</div><div class="actions"></div></div>`;
  $("#meetFeed").appendChild(d); $("#meetFeed").scrollTop = 1e9;
  if (!waiting) memberActions(d, r);
  return d;
}
function jobLabel(id) { const b = botById(id); return b ? (JOBS[b.tool]?.label || "") : ""; }
function memberActions(d, r) {
  const a = $(".actions", d);
  addAct(a, "Do it", ICON.play, () => runBotSheet(r.bot, (lastMeetingAsk() + "\n\n" + r.name + " said: " + r.text).trim(), true), "primary");
  addAct(a, "Speak", ICON.speak, () => speakAs(r.text, r.bot, true));
}
function lastMeetingAsk() { const u = (S.meeting || []).filter(m => m.who === "user").pop(); return u ? "The owner asked: " + u.text : ""; }
function restoreMeeting() {
  (S.meeting || []).slice(-16).forEach(m => {
    if (m.who === "user") { $("#meetHero").style.display = "none"; const d = document.createElement("div"); d.className = "msg user" + (isSi(m.text) ? " si" : ""); d.textContent = m.text; $("#meetFeed").appendChild(d); }
    else { const b = botById(m.who) || {}; addMember({ bot: m.who, name: m.name, emoji: b.emoji, color: b.color, text: m.text }); }
  });
}
async function sendMeeting(text) {
  busy = true; stopReq = false; stopSpeaking(); updateStop(); input.value = ""; autoGrow();
  $("#meetHero").style.display = "none";
  const u = document.createElement("div"); u.className = "msg user" + (isSi(text) ? " si" : ""); u.textContent = text; $("#meetFeed").appendChild(u);
  const low = text.toLowerCase();
  const speakers = S.bots.filter(b => low.includes("@" + b.name.toLowerCase()));
  const base = speakers.length ? speakers : S.bots;
  const order = base.filter(b => b.tool !== "manage").concat(base.filter(b => b.tool === "manage")); // the boss speaks last
  const slots = order.map(b => addMember({ bot: b.id, name: b.name, emoji: b.emoji, color: b.color, text: "" }, true));
  setStatus("busy", "Meeting in progress…");
  try {
    const { job } = await api("/api/meeting", { text });
    currentJob = job;
    let shown = 0;
    for (;;) {
      if (stopReq) throw new Error("Stopped");
      await new Promise(r => setTimeout(r, 700));
      const j = await api("/api/job/" + job);
      const parts = j.partial || [];
      while (shown < parts.length) {
        const r = parts[shown], el = slots[shown];
        el.classList.remove("waiting"); el.classList.toggle("si", isSi(r.text));
        $(".txt", el).innerHTML = md(r.text); memberActions(el, r);
        $("#meetFeed").scrollTop = 1e9;
        if (S.settings.speak_replies) speakAs(r.text, r.bot);
        shown++;
      }
      if (j.status === "done") break;
      if (j.status === "stopped") throw new Error("Stopped");
      if (j.status === "error" || j.status === "missing") throw new Error(j.error || "Meeting was interrupted");
    }
  } catch (e) {
    const stopped = e.message === "Stopped";
    slots.filter(s => s.classList.contains("waiting")).forEach(s => stopped ? s.remove() : (s.classList.remove("waiting"), $(".txt", s).textContent = "⚠️ " + e.message));
  } finally { busy = false; currentJob = null; updateStop(); load(); }
}

/* per-person voices so the team sounds different */
function speakAs(text, botId, force) {
  if (!force && !S.settings.speak_replies) return;
  const t = plain(text).slice(0, 500); if (!t) return;
  const voices = speechSynthesis.getVoices().filter(v => v.lang.startsWith("en"));
  const i = Math.max(0, S.bots.findIndex(b => b.id === botId));
  const prefer = ["Daniel", "Alex", "Fred", "Tom", "Aaron", "Arthur", "Samantha", "Karen"];
  const pick = prefer.map(n => voices.find(v => v.name.includes(n))).filter(Boolean);
  const pool = pick.length >= 2 ? pick : voices;
  const u = new SpeechSynthesisUtterance(t);
  if (pool.length) u.voice = pool[i % pool.length];
  u.pitch = [1, .85, 1.15, .95, 1.1, .9][i % 6]; u.rate = [1.05, 1, 1.08, .97, 1.02, 1.04][i % 6];
  speechSynthesis.speak(u); // queued: everyone speaks in turn
}

/* ───────── office scene ───────── */
// Positions are [x %, y units]: the room is 100 units tall with 5 people and grows downwards when more join,
// so the walls, coffee corner and WC keep their size and every desk, name and seat stays inside the room.
const MAX_CREW = 12;
const SPOTS = { coffee: [85, 41], wc: [8.5, 39.5], window: [36, 41] };
let OH = 100;   // the main office's height in units (set by the layout)
function officeLayout(n) {
  const rows = Math.max(1, Math.ceil((n - 1) / 2));           // the boss on top, everyone else in two columns
  const rowTop = r => 59 + 25 * r;
  const last = rowTop(rows - 1);
  const H = Math.max(100, last + 17);                          // room for the desk, its nameplate and the person's tag
  const desks = [[50, 46]];
  for (let i = 1; i < n; i++) desks.push([(i % 2 ? 19 : 81), rowTop(Math.floor((i - 1) / 2))]);
  const table = Math.max(79, (59 + last) / 2 + 13);          // meeting table in the middle of the room
  const seats = ring(n, 50, table, 15 + Math.max(0, n - 6) * 1.6, 10 + Math.max(0, n - 6) * 1.2);
  return { H, desks, table, seats };
}
function ring(n, cx, cy, rx, ry) {   // seats around an oval table: first at the head, the rest spread around it
  return Array.from({ length: n }, (_, i) => {
    const a = -Math.PI / 2 + (i * 2 * Math.PI) / n;
    return [cx + Math.cos(a) * rx * (n > 2 ? 1 : 0), cy + Math.sin(a) * ry + (Math.sin(a) > 0 ? 6 : 0)];
  });
}
const pctY = (y, H) => (y * 100) / H;
// each person has their own look: hair, face details, clothes (their colour stays on the clothes)
// Avatars the owner can pick for a bot (New bot / Edit bot). "Auto" picks one by the bot's job.
const AVATARS = {
  "m-boss":    { name: "The boss",   skin: "#c49a78", hair: "#1f1915", style: "slick",  extra: "stubble", wear: "suit",     pants: "#222227" },
  "m-curly":   { name: "Creator",    skin: "#a97c5b", hair: "#151210", style: "curly",  extra: "",        wear: "hoodie",   pants: "#3a4a63" },
  "m-beard":   { name: "Senior",     skin: "#d4ad8b", hair: "#3b2c22", style: "bald",   extra: "beard",   wear: "cardigan", pants: "#7d6f57" },
  "m-spy":     { name: "Detective",  skin: "#c9a07c", hair: "#2a1f17", style: "detective", extra: "magnifier", wear: "trench", pants: "#3a3129" },
  "m-beanie":  { name: "Editor",     skin: "#8f6548", hair: "#2b2b30", style: "beanie", extra: "phones",  wear: "tee",      pants: "#2a2a2e" },
  "m-glasses": { name: "Analyst",    skin: "#b98d6c", hair: "#4a3426", style: "neat",   extra: "glasses", wear: "shirt",    pants: "#33363d" },
  "f-long":    { name: "Long hair",  skin: "#d9b090", hair: "#2a1d16", style: "long",   extra: "lips",    wear: "blouse",   pants: "#2b2a33" },
  "f-hijab":   { name: "Hijab",      skin: "#c29474", hair: "#2f2b36", style: "hijab",  extra: "lips",    wear: "abaya",    pants: "#18171c" },
  "f-bob":     { name: "Bob",        skin: "#e2bf9f", hair: "#6b4a2f", style: "bob",    extra: "glasses", wear: "blazer",   pants: "#26262b" },
  "f-pony":    { name: "Ponytail",   skin: "#9b7052", hair: "#1a1512", style: "pony",   extra: "lips",    wear: "tee",      pants: "#4a3f35" },
  "f-bun":     { name: "Bun",        skin: "#c7a07f", hair: "#5a4a3c", style: "bun",    extra: "glasses", wear: "blouse",   pants: "#2f3a4d" },
};
const LOOKS = {
  manage:         { skin: "#c49a78", hair: "#1f1915", style: "slick",  extra: "stubble",   wear: "suit",     pants: "#222227" },
  research_write: { skin: "#a97c5b", hair: "#151210", style: "curly",  extra: "",          wear: "hoodie",   pants: "#3a4a63" },
  polish:         { skin: "#d4ad8b", hair: "#3b2c22", style: "bald",   extra: "beard",     wear: "cardigan", pants: "#7d6f57" },
  video:          { skin: "#8f6548", hair: "#2b2b30", style: "beanie", extra: "phones",    wear: "tee",      pants: "#2a2a2e" },
  email:          { skin: "#b98d6c", hair: "#4a3426", style: "neat",   extra: "glasses",   wear: "shirt",    pants: "#33363d" },
  _: [
    { skin: "#c7a07f", hair: "#5a4a3c", style: "pony",   extra: "",        wear: "blazer",   pants: "#26262b" },
    { skin: "#9b7052", hair: "#1a1512", style: "bun",    extra: "glasses", wear: "tee",      pants: "#4a3f35" },
    { skin: "#d9b596", hair: "#8a6a45", style: "neat",   extra: "beard",   wear: "hoodie",   pants: "#2f3a4d" },
  ],
};
function lookFor(b, i) {
  if (b.avatar && AVATARS[b.avatar]) return AVATARS[b.avatar];
  const same = S.bots.slice(0, i).filter(x => x.tool === b.tool).length;  // a second writer gets a different look
  return (!same && LOOKS[b.tool]) || LOOKS._[(i + same) % LOOKS._.length];
}
const DESK_TITLES = {};
let officeStatus = {};
const crew = {};   // id → { el, home, seat, trip }

function avatarClass(L) { return `hair-${L.style} wear-${L.wear}${L.extra ? " x-" + L.extra : ""}`; }
function avatarVars(L, color) { return `--c:${esc(color || "#e5484d")};--skin:${L.skin};--hair:${L.hair};--pants:${L.pants}`; }
function personHTML(b, i, x, y, H = 100) {
  const L = lookFor(b, i);
  return `<div class="person idle ${avatarClass(L)}" data-person="${b.id}" title="${esc(b.name)}"
    style="--x:${x}%;--y:${pctY(y, H)}%;--c:${esc(b.color)};--skin:${L.skin};--hair:${L.hair};--pants:${L.pants};z-index:${Math.round(y * 10)}">
    <div class="bubble"></div><div class="head"><i class="hair"></i><i class="face"></i><i class="extra"></i></div>
    <div class="torso"><i class="d1"></i><i class="d2"></i></div><div class="legs"><i></i><i></i></div><span class="tag">${esc(b.name)}</span></div>`;
}
function officeHTML(meeting, small) {
  const bots = S.bots.slice(0, MAX_CREW);
  const wall = `<div class="wall"></div><div class="floor"></div><div class="skirting"></div>
    <div class="letters"><b>${esc((S.settings.office_name || "My AI Office").split("|")[0].trim())}</b>${esc(((S.settings.office_name || "").split("|")[1] || "").trim())}</div>`;
  if (small) {
    const seats = ring(bots.length, 50, 60, 23 + Math.max(0, bots.length - 6) * 1.5, 13);
    return `<div class="office meeting small">${wall}<div class="rug"></div>
      <div class="table" style="z-index:${62 * 10}"></div>
      ${bots.map((b, i) => personHTML(b, i, seats[i][0], Math.min(96, seats[i][1]))).join("")}</div>`;
  }
  const Lo = officeLayout(bots.length), H = Lo.H, k = 100 / H;
  const desks = bots.map((b, i) => {
    const [x, top] = Lo.desks[i];
    return `<div class="chair" style="left:${x + 4}%;top:${pctY(top + 1, H)}%;z-index:${top * 10 - 1}"></div>
      <div class="desk ${i === 0 ? "boss" : ""}" data-desk="${b.id}" style="left:${x}%;top:${pctY(top, H)}%;z-index:${Math.round((top + 7) * 10)}">
        <div class="monitor"><i></i><i></i><i></i></div><span class="lamp"></span><span class="paper"></span><span class="jobtitle">${esc(b.title || DESK_TITLES[b.id] || (JOBS[b.tool]?.label || "").toUpperCase())}</span><span class="nameplate">${esc(b.name)}</span></div>`;
  }).join("");
  return `<div class="office" style="--k:${k};aspect-ratio:4/${(3.7 / k).toFixed(3)};max-height:${Math.round(440 / k)}px">${wall}
    <div class="win w1"></div><div class="win w2"></div><div class="clock"><i class="h"></i><i class="m"></i></div>
    <div class="door"><span class="plate">WC</span><span class="occ"></span></div>
    <div class="counter"></div><div class="machine"></div><div class="steam"></div><span class="mug" style="right:14%"></span><span class="mug" style="right:4%"></span>
    <span class="plant" style="left:19%;top:${pctY(40, H)}%">🪴</span><span class="plant" style="left:96%;top:99%">🪴</span><span class="plant" style="left:4%;top:99%">🌿</span>
    <div class="rug" style="top:${pctY(Lo.table, H)}%"></div><div class="table" style="top:${pctY(Lo.table, H)}%;z-index:${Math.round(Lo.table + 5) * 10}"></div>
    ${desks}${bots.map((b, i) => personHTML(b, i, Lo.desks[i][0] + 4, Lo.desks[i][1] + 1.5, H)).join("")}</div>`;
}

/* 3D office (ui/office3d.js, three.js): the same team, desks, meetings and pizza party in 3D; the 2D office is the fallback
   when WebGL isn't there */
const O3D = () => (window.Office3D && window.Office3D.ok ? window.Office3D : null);
function crew3d(all) {
  return (all ? S.bots : deptBots()).slice(0, MAX_CREW).map((b, i) => ({ id: b.id, name: b.name, color: b.color || "#e5484d", look: lookFor(b, i),
    title: b.title || DESK_TITLES[b.id] || (JOBS[b.tool]?.label || "").toUpperCase() }));
}
let o3dKey = "";
function render3d(force) {
  const O = O3D(); if (!O || !S.bots || !S.bots.length) return false;
  const crewList = crew3d(), key = JSON.stringify(crewList) + "|" + (document.documentElement.dataset.theme || "") + "|" + currentTheme() + "|" + (S.settings.office_name || "") + "|" + DEPT;
  const d = curDept(), office = (S.settings.office_name || "My AI Office").split("|")[0].trim();
  if (force || key !== o3dKey) {
    o3dKey = key;
    [["#officeScene", false], ["#meetScene", true]].forEach(([sel, meeting]) => {
      const host = $(sel); if (!host) return;
      host.innerHTML = `<div class="office3d ${meeting ? "o3d-meet" : ""}"></div>`; host._key = "3d";
      const inst = O.mount($(".office3d", host), meeting ? crew3d(true) : crewList, { meeting, sign: !meeting && d ? `${d.name} | ${office}` : S.settings.office_name || "My AI Office", onClick: id => runBotSheet(id) });
      warm3d(inst, meeting);
    });
    Object.keys(crew).forEach(id => delete crew[id]);
  }
  O.paint(officeStatus);
  return true;
}
window.addEventListener("office3d-ready", () => { if (S.bots && officeOn()) render3d(true); });
/* The meeting room is built while it's hidden, so its first frame used to compile every shader at the moment Meeting
   was pressed (a visible stall). Compile both rooms in idle time instead, and draw the meeting room at a lighter
   resolution: it's a small view, and it halves the work on Retina screens. */
function warm3d(inst, meeting) {
  if (!inst || !inst.renderer) return;
  try { if (meeting) { inst.renderer.setPixelRatio(Math.min(1.25, window.devicePixelRatio || 1)); inst.resize && inst.resize(); } } catch (e) {}
  const go = () => { try { inst.renderer.compile(inst.scene, inst.camera); inst.renderer.render(inst.scene, inst.camera); } catch (e) {} };  // one hidden frame uploads its textures too
  (window.requestIdleCallback || (f => setTimeout(f, 300)))(go, { timeout: 2000 });
}

function officeOn() { return S.settings.office_3d !== false; }
function applyOfficePrefs() {
  const on = officeOn();
  ["#officeScene", "#meetScene"].forEach(sel => { const h = $(sel); if (!h) return; h.hidden = !on; if (!on && h._key) { h.innerHTML = ""; h._key = ""; } });
  if (!on) o3dKey = "";
  if ($("#office3dBtn")) $("#office3dBtn").textContent = "3D office: " + (on ? "on" : "off");
  if ($("#pizzaParty")) $("#pizzaParty").hidden = !on || S.settings.pizza_party === false;
}
$("#office3dBtn").onclick = async () => {
  S.settings.office_3d = !officeOn(); applyOfficePrefs(); renderOffices();
  api("/api/settings", { office_3d: S.settings.office_3d }).catch(() => {});
};
function renderOffices() {
  applyOfficePrefs();
  if (!officeOn()) return;
  if (!S.bots || !S.bots.length) return;
  if (render3d()) return;
  const key = JSON.stringify(S.bots.map(b => [b.id, b.name, b.color, b.avatar || "", b.title || ""])) ;
  const office = $("#officeScene"), meet = $("#meetScene");
  if (office._key !== key) {
    office.innerHTML = officeHTML(false, false); office._key = key;
    const Lo = officeLayout(Math.min(S.bots.length, MAX_CREW)); OH = Lo.H;
    Object.keys(crew).forEach(id => delete crew[id]);
    S.bots.slice(0, MAX_CREW).forEach((b, i) => {
      crew[b.id] = { el: $(`[data-person="${b.id}"]`, office), home: [Lo.desks[i][0] + 4, Lo.desks[i][1] + 1.5], seat: Lo.seats[i], trip: null, at: "home" };
    });
    tickClock();
  }
  if (meet._key !== key) { meet.innerHTML = officeHTML(true, true); meet._key = key; }
  $$("[data-person]").forEach(p => p.onclick = () => runBotSheet(p.dataset.person));
  paintOffice(officeStatus);
}

function moveTo(c, [x, y], then) {
  const el = c.el; if (!el) return;
  const cx = parseFloat(el.style.getPropertyValue("--x")), cy = parseFloat(el.style.getPropertyValue("--y")) * OH / 100;
  const secs = Math.min(5, Math.max(.4, Math.hypot(x - cx, (y - cy) * 1.2) * .07));
  el.style.setProperty("--t", secs + "s");
  el.style.zIndex = Math.round(Math.max(y, cy) * 10);
  el.classList.add("walking");
  el.style.setProperty("--x", x + "%"); el.style.setProperty("--y", pctY(y, OH) + "%");
  clearTimeout(c.walkT);
  c.walkT = setTimeout(() => { el.classList.remove("walking"); el.style.zIndex = Math.round(y * 10); then && then(); }, secs * 1000);
}
function say(c, text, ms) {
  const el = c.el; if (!el || el.classList.contains("working") || el.classList.contains("talking")) return;
  $(".bubble", el).textContent = text; el.classList.add("say");
  clearTimeout(c.sayT); c.sayT = setTimeout(() => el.classList.remove("say"), ms || 2500);
}
function goHome(c) {
  if (!c) return;
  clearTimeout(c.tripT); c.trip = null;
  c.el.classList.remove("inside"); $(".door")?.classList.toggle("busy", Object.values(crew).some(x => x.trip === "wc" && x !== c));
  if (c.at !== "home") { c.at = "home"; moveTo(c, c.home); }
}
function startTrip(id) {
  const c = crew[id]; if (!c || c.trip) return;
  const others = Object.keys(crew).filter(k => k !== id);
  const kinds = ["coffee", "coffee", "wc", "visit", "visit", "window"];
  let kind = kinds[Math.floor(Math.random() * kinds.length)];
  if (kind === "wc" && Object.values(crew).some(x => x.trip === "wc")) kind = "coffee";
  c.trip = kind; c.at = kind;
  const back = (ms) => { c.tripT = setTimeout(() => { if (c.trip === kind) { c.trip = null; c.at = "home"; c.el.classList.remove("inside"); $(".door")?.classList.remove("busy"); moveTo(c, c.home); } }, ms); };
  if (kind === "coffee") {
    moveTo(c, SPOTS.coffee, () => { $("#officeScene .office")?.classList.add("brewing"); say(c, "☕ coffee", 4500);
      setTimeout(() => { if (!Object.values(crew).some(x => x.trip === "coffee" && x !== c)) $("#officeScene .office")?.classList.remove("brewing"); }, 5000); back(5200 + Math.random() * 3000); });
  } else if (kind === "wc") {
    moveTo(c, SPOTS.wc, () => { c.el.classList.add("inside"); $(".door")?.classList.add("busy"); back(7000 + Math.random() * 6000); });
  } else if (kind === "window") {
    moveTo(c, [SPOTS.window[0] + Math.random() * 28, SPOTS.window[1]], () => { say(c, ["nice view", "🤔", "thinking…"][Math.floor(Math.random() * 3)], 3000); back(4500 + Math.random() * 3000); });
  } else {
    const mate = crew[others[Math.floor(Math.random() * others.length)]];
    if (!mate) { c.trip = null; c.at = "home"; return; }
    moveTo(c, [mate.home[0] - 9, mate.home[1] + 9], () => {
      say(c, ["got a sec?", "check this out", "😂", "nice work"][Math.floor(Math.random() * 4)], 2600);
      setTimeout(() => say(mate, ["sure", "on it", "haha", "thanks!"][Math.floor(Math.random() * 4)], 2400), 1600);
      back(4800 + Math.random() * 2500);
    });
  }
}
/* ───────── pizza party: a box lands on every desk, everyone thanks the boss and dances ───────── */
let partyOn = false;
const PARTY_MOVES = ["groove", "hop", "shuffle", "groove", "hop", "shuffle"];
function pizzaParty() {
  if (O3D() && !partyOn) {  // the 3D office throws its own party
    partyOn = true; $("#pizzaParty").disabled = true;
    const ms = O3D().party() || 9000;
    setTimeout(() => { partyOn = false; $("#pizzaParty").disabled = false; }, ms);
    return;
  }
  const office = $("#officeScene .office"); if (!office || partyOn) return;
  partyOn = true; $("#pizzaParty").disabled = true;
  $$(".pizza", office).forEach(p => p.remove());
  Object.values(crew).forEach(c => { if (c.trip || c.at !== "home") goHome(c); });
  const ids = Object.keys(crew);
  ids.forEach((id, i) => {
    const desk = $(`.desk[data-desk="${id}"]`, office); if (!desk) return;
    setTimeout(() => {
      const p = document.createElement("span"); p.className = "pizza";
      p.innerHTML = `<i class="lid"></i><i class="box"></i><i class="pie"></i>`;
      desk.appendChild(p);
    }, 300 + i * 260);
  });
  const start = 300 + ids.length * 260 + 500;
  ids.forEach((id, i) => {
    const c = crew[id]; if (!c || !c.el) return;
    setTimeout(() => {
      const el = c.el;
      $(".bubble", el).textContent = i % 2 ? "Thank you boss! 🍕" : "Thank you boss! 🙌";
      el.style.setProperty("--dd", (i * 0.07) + "s");
      el.classList.add("party", "say", "dance", "move-" + PARTY_MOVES[i % PARTY_MOVES.length]);
    }, start + i * 180);
  });
  const end = start + ids.length * 180 + 5200;
  setTimeout(() => {
    Object.values(crew).forEach(c => c.el && c.el.classList.remove("party", "say", "dance", ...PARTY_MOVES.map(m => "move-" + m)));
    $$(".pizza", office).forEach(p => p.classList.add("eaten"));
    partyOn = false; $("#pizzaParty").disabled = false;
    paintOffice(officeStatus);
  }, end);
  setTimeout(() => $$(".pizza.eaten", office).forEach(p => p.classList.add("gone")), end + 14000);
  setTimeout(() => $$(".pizza.gone", office).forEach(p => p.remove()), end + 15000);
}
$("#pizzaParty").onclick = pizzaParty;

let inMeeting = false;
function paintOffice(st) {
  officeStatus = st || {};
  if (O3D() && o3dKey) { O3D().paint(officeStatus); return; }
  const talking = Object.values(officeStatus).some(s => s.state === "talking");
  const main = $("#officeScene .office");
  if (main && talking !== inMeeting) {        // meeting: everyone walks to the table
    inMeeting = talking; main.classList.toggle("meeting", talking);
    Object.values(crew).forEach(c => { clearTimeout(c.tripT); c.trip = null; c.el.classList.remove("inside");
      if (talking) { c.at = "meeting"; moveTo(c, c.seat); } else goHome(c); });
  }
  $$("[data-person]").forEach(p => {
    const s = officeStatus[p.dataset.person] || { state: "idle" };
    const c = crew[p.dataset.person];
    ["idle", "working", "talking", "error"].forEach(k => p.classList.toggle(k, k === s.state));
    if (s.state === "working" && c && p.closest("#officeScene") && c.trip) goHome(c);
    if (!p.classList.contains("party") && (!p.classList.contains("say") || s.state !== "idle"))
      $(".bubble", p).textContent = s.state === "talking" ? "💬 talking…" : s.state === "error" ? "⚠️ " + (s.text || "problem") : (s.text || "");
  });
  $$("[data-desk]").forEach(d => d.classList.toggle("on", (officeStatus[d.dataset.desk] || {}).state === "working"));
}
// people get up now and then: coffee, washroom, a chat at someone's desk
setInterval(() => {
  if (!$("#view-bots").classList.contains("on") || document.hidden || inMeeting || partyOn) return;
  const ids = Object.keys(crew);
  const away = ids.filter(id => crew[id].trip).length;
  ids.forEach(id => {
    const st = (officeStatus[id] || {}).state || "idle";
    if (st === "idle" && !crew[id].trip && away < 2 && Math.random() < .07) startTrip(id);
  });
}, 3000);
function tickClock() {
  const d = new Date(), h = $("#officeScene .clock .h"), m = $("#officeScene .clock .m");
  if (!h) return;
  h.style.transform = `translateX(-50%) rotate(${(d.getHours() % 12) * 30 + d.getMinutes() / 2}deg)`;
  m.style.transform = `translateX(-50%) rotate(${d.getMinutes() * 6}deg)`;
}
setInterval(tickClock, 30000);
setInterval(() => {
  const visible = $("#view-bots").classList.contains("on") || mode === "meeting" || busy;
  if (!visible || document.hidden) return;
  api("/api/office").then(d => paintOffice(d.office)).catch(() => {});
}, 1200);

/* ───────── boot ───────── */
setLang(voiceLang);
setMode(mode);
load();
setInterval(() => { if (!busy && !listening) api("/api/state").then(d => { S = d; const h = d.health; if (!h.ollama) setStatus("bad", "Ollama is off — open the Ollama app"); else if (h.model_ok) setStatus("ok", d.settings.model.replace(":", " · ") + " · local"); }).catch(() => setStatus("bad", "GRIT stopped")); }, 15000);
speechSynthesis.onvoiceschanged = () => {};

/* ───────── warm-up: when Qwen will answer, load it as soon as the owner starts typing or talking ───────── */
let lastWarm = 0;
function warmUp() {
  const fast = S.settings && S.settings.fast_chat !== false && S.health && (S.health.groq || S.health.gemini);
  if (fast || Date.now() - lastWarm < 240000) return;
  lastWarm = Date.now(); api("/api/warm", {}).catch(() => {});
}
$("#input").addEventListener("focus", warmUp);
$("#input").addEventListener("input", warmUp);

/* ───────── themes: Matte (default) · Glass · Light, one click in the header ───────── */
// Look = mode + accent colour, saved together as "mode:accent" (e.g. "dark:blue"). Older saved looks are mapped.
const MODES = { dark: "Dark", light: "Light", midnight: "Midnight" };
const ACCENTS = { blue: ["Blue", "#4F7CFF"], pink: ["Pink", "#EC4899"], rosegold: ["Rose gold", "#D4A08C"], maroon: ["Dull maroon", "#8E3B46"],
  lime: ["Lime green", "#A3E635"], emerald: ["Emerald", "#10B981"], violet: ["Violet", "#8B5CF6"], amber: ["Amber", "#F59E0B"],
  teal: ["Teal", "#14B8A6"], graphite: ["Graphite", "#6B7280"] };
const LEGACY_THEMES = { matte: "dark:lime", glass: "midnight:blue", light: "light:blue" };
function parseTheme(t) {
  t = LEGACY_THEMES[t] || t || "dark:blue";
  const [m, a] = String(t).split(":");
  return { mode: MODES[m] ? m : "dark", accent: ACCENTS[a] ? a : "blue" };
}
function applyTheme(t, save) {
  const { mode, accent } = parseTheme(t), root = document.documentElement, key = mode + ":" + accent;
  root.classList.add("theming");
  root.dataset.mode = mode; root.dataset.accent = accent;
  if (mode === "light") root.dataset.theme = "light"; else delete root.dataset.theme;   // light keeps its daytime office
  setTimeout(() => root.classList.remove("theming"), 500);
  try { localStorage.setItem("grit-theme", key); } catch (e) {}
  if ($("#themeBtn")) $("#themeBtn").title = `Look: ${MODES[mode]} · ${ACCENTS[accent][0]} (click to switch mode)`;
  if (save) { S.settings.theme = key; api("/api/settings", { theme: key }).catch(() => {}); }
  return key;
}
function currentTheme() { const r = document.documentElement.dataset; return parseTheme((r.mode || "dark") + ":" + (r.accent || "blue")).mode + ":" + parseTheme((r.mode || "dark") + ":" + (r.accent || "blue")).accent; }
function appearancePicker() {
  const { mode, accent } = parseTheme(currentTheme());
  return `<div class="ap-modes">${Object.entries(MODES).map(([k, n]) => `<button class="ap-mode m-${k} ${k === mode ? "on" : ""}" data-ap-mode="${k}"><span class="pv"><i></i><i></i></span><b>${n}</b></button>`).join("")}</div>
    <div class="ap-accents">${Object.entries(ACCENTS).map(([k, [n, c]]) => `<button class="ap-accent ${k === accent ? "on" : ""}" data-ap-accent="${k}"><i style="background:${c}"></i>${n}</button>`).join("")}</div>`;
}
function wireAppearance(host) {
  const redraw = () => { host.innerHTML = appearancePicker(); wireAppearance(host); };
  $$("[data-ap-mode]", host).forEach(b => b.onclick = () => { applyTheme(b.dataset.apMode + ":" + parseTheme(currentTheme()).accent, true); redraw(); });
  $$("[data-ap-accent]", host).forEach(b => b.onclick = () => { applyTheme(parseTheme(currentTheme()).mode + ":" + b.dataset.apAccent, true); redraw(); });
}
$("#themeBtn").onclick = () => {
  const { mode, accent } = parseTheme(currentTheme()), keys = Object.keys(MODES), next = keys[(keys.indexOf(mode) + 1) % keys.length];
  applyTheme(next + ":" + accent, true); toast(`${MODES[next]} mode`);
};
