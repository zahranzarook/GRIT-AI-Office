/* GRIT AI Office — one set of drawn line icons (same stroke, same size) instead of emojis.
   Any emoji in the interface's text is swapped for its icon as it appears; text people type is never touched.
   Options in drop-down lists can't hold drawings, so there the emoji is simply left out. */
(function () {
  "use strict";
  const P = {
    alert: '<path d="M12 4 2.8 19.5h18.4Z"/><path d="M12 10v4.5M12 17.2v.1"/>',
    film: '<rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="M7 5v14M17 5v14M3 9.5h4M3 14.5h4M17 9.5h4M17 14.5h4"/>',
    sparkle: '<path d="M12 3.5l1.9 5.1 5.1 1.9-5.1 1.9L12 17.5l-1.9-5.1-5.1-1.9 5.1-1.9Z"/><path d="M19 15.5l.7 1.8 1.8.7-1.8.7-.7 1.8-.7-1.8-1.8-.7 1.8-.7Z"/>',
    building: '<path d="M4 20.5h16M6 20.5V5.5l6-2 6 2v15M10 8.5h.01M14 8.5h.01M10 12.5h.01M14 12.5h.01M10.5 20.5v-4h3v4"/>',
    pen: '<path d="M4 20h4L19 9a2.8 2.8 0 0 0-4-4L4 16Z"/><path d="M13.5 6.5l4 4"/>',
    check: '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    bot: '<rect x="4.5" y="8" width="15" height="11" rx="3"/><path d="M12 4.5V8M9 13h.01M15 13h.01M9.5 16.2h5"/>',
    clock: '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    briefcase: '<rect x="3.5" y="7.5" width="17" height="12" rx="2.5"/><path d="M9 7.5V5.8A1.8 1.8 0 0 1 10.8 4h2.4A1.8 1.8 0 0 1 15 5.8v1.7M3.5 12.5h17"/>',
    xcircle: '<circle cx="12" cy="12" r="8.5"/><path d="M9.2 9.2l5.6 5.6M14.8 9.2l-5.6 5.6"/>',
    x: '<path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/>',
    users: '<circle cx="9" cy="8.5" r="3.2"/><path d="M3.5 19.5c.6-3.2 2.8-5 5.5-5s4.9 1.8 5.5 5"/><circle cx="16.5" cy="9.5" r="2.6"/><path d="M16.5 14.5c2.2 0 3.7 1.5 4.1 4"/>',
    search: '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>',
    checkcircle: '<circle cx="12" cy="12" r="8.5"/><path d="M8.3 12.3l2.6 2.6 4.8-5"/>',
    file: '<path d="M6.5 3.5h7l4 4v13h-11Z"/><path d="M13.5 3.5v4h4M9 12.5h6M9 16h6"/>',
    folder: '<path d="M3.5 7.2A1.7 1.7 0 0 1 5.2 5.5h4.3l2 2.2h7.3a1.7 1.7 0 0 1 1.7 1.7v8.9a1.7 1.7 0 0 1-1.7 1.7H5.2a1.7 1.7 0 0 1-1.7-1.7Z"/>',
    download: '<path d="M12 4v11M7.5 10.5 12 15l4.5-4.5M5 19.5h14"/>',
    plant: '<path d="M12 20v-8M12 12c0-3.5 2.5-6 6-6 0 3.5-2.5 6-6 6ZM12 14.5c0-2.8-2-4.8-5-4.8 0 2.8 2 4.8 5 4.8Z"/><path d="M8.5 20h7"/>',
    pizza: '<path d="M4 7.5C9 4.2 15 4.2 20 7.5L12 21Z"/><path d="M5.6 10.2c4.2-2.2 8.6-2.2 12.8 0"/><circle cx="11" cy="12" r=".9"/><circle cx="13.6" cy="15" r=".9"/>',
    chat: '<path d="M20 12a7.5 7.5 0 0 1-10.9 6.7L4 20l1.3-4.4A7.5 7.5 0 1 1 20 12Z"/>',
    inbox: '<path d="M3.5 13.5 6 6h12l2.5 7.5v5h-17Z"/><path d="M3.5 13.5h5l1 2h5l1-2h5"/>',
    brain: '<path d="M9 4.5a3 3 0 0 0-3 3 3 3 0 0 0-2 5 3 3 0 0 0 2 5 3 3 0 0 0 3 2.5V4.5ZM15 4.5a3 3 0 0 1 3 3 3 3 0 0 1 2 5 3 3 0 0 1-2 5 3 3 0 0 1-3 2.5V4.5Z"/>',
    stop: '<rect x="6" y="6" width="12" height="12" rx="2"/>',
    chart: '<path d="M4 19.5h16M7 16v-5M12 16V7M17 16v-8"/>',
    image: '<rect x="3.5" y="5" width="17" height="14" rx="2.5"/><circle cx="9" cy="10" r="1.6"/><path d="M4 17l5-4.5 3.5 3 3-2.5 4.5 4"/>',
    voice: '<path d="M4 9.5v5M8 7v10M12 4.5v15M16 7v10M20 9.5v5"/>',
    monitor: '<rect x="3.5" y="4.5" width="17" height="11.5" rx="2"/><path d="M9 20h6M12 16v4"/>',
    volume: '<path d="M4.5 9.5h3l4.5-4v13l-4.5-4h-3Z"/><path d="M15.5 9a4 4 0 0 1 0 6M18 6.5a7.5 7.5 0 0 1 0 11"/>',
    mic: '<rect x="9" y="3.5" width="6" height="11" rx="3"/><path d="M5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v2.5"/>',
    hand: '<path d="M8 12.5V6.8a1.4 1.4 0 0 1 2.8 0V11M10.8 11V5.4a1.4 1.4 0 0 1 2.8 0V11M13.6 11V6.6a1.4 1.4 0 0 1 2.8 0v6.9c0 4-2.3 6.5-5.6 6.5-2.4 0-3.8-1-5-3.2L4.4 13a1.3 1.3 0 0 1 2.2-1.4L8 13.5"/>',
    zap: '<path d="M13 3.5 5.5 13.5H12l-1 7 7.5-10H12Z"/>',
    globe: '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.5 2.5 3.5 5.3 3.5 8.5s-1 6-3.5 8.5c-2.5-2.5-3.5-5.3-3.5-8.5s1-6 3.5-8.5Z"/>',
    palette: '<path d="M12 3.5a8.5 8.5 0 1 0 0 17c1 0 1.5-.8 1.5-1.5 0-.5-.2-.8-.5-1.1a1.5 1.5 0 0 1 1.1-2.5H16a4.5 4.5 0 0 0 4.5-4.5c0-4.3-3.8-7.4-8.5-7.4Z"/><circle cx="7.8" cy="11" r=".9"/><circle cx="10.5" cy="7.5" r=".9"/><circle cx="15" cy="8" r=".9"/>',
    brush: '<path d="M14.5 4.5l5 5-7.5 7.5-5-5ZM7 12l-2 2c-1 1-1 3.5-2 5 1.5-1 4-1 5-2l2-2"/>',
    coffee: '<path d="M5 9h11v5.5a4.5 4.5 0 0 1-4.5 4.5h-2A4.5 4.5 0 0 1 5 14.5Z"/><path d="M16 10.5h1.5a2.3 2.3 0 0 1 0 4.6H16M8 3.5v2.5M11.5 3.5v2.5"/>',
    smile: '<circle cx="12" cy="12" r="8.5"/><path d="M8.5 14c.9 1.3 2.1 2 3.5 2s2.6-.7 3.5-2M9.5 9.5h.01M14.5 9.5h.01"/>',
    megaphone: '<path d="M4 10v4h3l8 4.5V5.5L7 10Z"/><path d="M7 14l1 5h2.5l-1-4.5M18 9.5a3 3 0 0 1 0 5"/>',
    folders: '<path d="M7 8.2A1.7 1.7 0 0 1 8.7 6.5h3.3l1.7 1.8h5.6A1.7 1.7 0 0 1 21 10v7.5a1.7 1.7 0 0 1-1.7 1.7H8.7A1.7 1.7 0 0 1 7 17.5Z"/><path d="M3.5 15.5V7a2 2 0 0 1 2-2"/>',
    note: '<rect x="5" y="3.5" width="14" height="17" rx="2.5"/><path d="M8.5 8.5h7M8.5 12h7M8.5 15.5h4"/>',
    mail: '<rect x="3.5" y="5.5" width="17" height="13" rx="2.5"/><path d="M4 7l8 6 8-6"/>',
    target: '<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4.5"/><circle cx="12" cy="12" r=".8"/>',
    unlock: '<rect x="5" y="10.5" width="14" height="10" rx="2.5"/><path d="M8.5 10.5V7.5a3.5 3.5 0 0 1 6.8-1.2"/>',
    play: '<path d="M8 5.5v13l10.5-6.5Z"/>',
    calendar: '<rect x="4" y="5.5" width="16" height="15" rx="2.5"/><path d="M4 10h16M8.5 3.5v4M15.5 3.5v4"/>',
    gift: '<rect x="4" y="9" width="16" height="11" rx="1.5"/><path d="M3.5 9h17M12 9v11M12 9C10.5 5 6.5 5.5 7.5 8 8 9 12 9 12 9ZM12 9c1.5-4 5.5-3.5 4.5-1C16 9 12 9 12 9Z"/>',
    link: '<path d="M10 14a4 4 0 0 0 6 .5l2.5-2.5a4 4 0 0 0-5.6-5.6L11.5 7.8M14 10a4 4 0 0 0-6-.5L5.5 12a4 4 0 0 0 5.6 5.6l1.4-1.4"/>',
    key: '<circle cx="8" cy="15" r="3.5"/><path d="M10.5 12.5 19 4M16 7l2.5 2.5M14 9l2 2"/>',
  };
  const MAP = {
    "⚠": "alert", "🎬": "film", "🎞": "film", "✨": "sparkle", "🏢": "building", "✍": "pen", "✓": "check", "🤖": "bot", "⏰": "clock",
    "👔": "briefcase", "❌": "xcircle", "✕": "x", "🤝": "users", "🔎": "search", "🔍": "search", "✅": "checkcircle", "📄": "file", "🍏": "file",
    "📁": "folder", "📂": "folder", "⬇": "download", "🪴": "plant", "🌿": "plant", "🍕": "pizza", "💬": "chat", "👥": "users", "📬": "inbox",
    "🧠": "brain", "⏹": "stop", "■": "stop", "📊": "chart", "🖼": "image", "🗣": "voice", "🖥": "monitor", "🔊": "volume", "🎙": "mic",
    "👋": "hand", "⚡": "zap", "🌐": "globe", "🎨": "palette", "🖌": "brush", "☕": "coffee", "🤔": "smile", "😂": "smile", "🙌": "hand",
    "📣": "megaphone", "🗂": "folders", "📝": "note", "✉": "mail", "📧": "mail", "🎯": "target", "🔓": "unlock", "▶": "play", "🗓": "calendar",
    "📅": "calendar", "🎁": "gift", "🔗": "link", "🔑": "key", "📷": "image", "📋": "note", "🛒": "gift", "⭐": "sparkle", "🎉": "sparkle",
  };
  const keys = Object.keys(MAP).sort((a, b) => b.length - a.length).map((k) => k.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
  const RX = new RegExp("(" + keys.join("|") + ")\\uFE0F?", "g");
  const SKIP = "textarea,input,select,script,style,svg,canvas,.office,.st-thumb,[data-noicon]";
  const svg = (n) => `<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${P[n]}</svg>`;
  const escText = (t) => t.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

  function swap(root) {
    if (!root || root.nodeType !== 1 && root.nodeType !== 3) return;
    if (root.nodeType === 3) root = root.parentNode;
    if (!root || (root.closest && root.closest(SKIP))) return;
    root.querySelectorAll && root.querySelectorAll("option").forEach((o) => {  // drop-downs: words only
      if (RX.test(o.textContent)) o.textContent = o.textContent.replace(RX, "").replace(/^\s+/, "");
      RX.lastIndex = 0;
    });
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode(t) {
        RX.lastIndex = 0;
        if (!RX.test(t.nodeValue)) return NodeFilter.FILTER_REJECT;
        const p = t.parentElement;
        return !p || p.closest(SKIP) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT;
      },
    });
    const list = [];
    while (walker.nextNode()) list.push(walker.currentNode);
    list.forEach((t) => {
      RX.lastIndex = 0;
      const tmp = document.createElement("span");
      tmp.innerHTML = escText(t.nodeValue).replace(RX, (m, e) => svg(MAP[e]));
      t.replaceWith(...tmp.childNodes);
    });
  }
  const start = () => {
    swap(document.body);
    // New text is swapped once per frame, in one go, so typing, timers and streamed replies stay smooth
    const pending = new Set();
    let queued = false;
    const flush = () => {
      queued = false;
      const nodes = [...pending];
      pending.clear();
      nodes.forEach((n) => { if (n.isConnected) swap(n); });
    };
    new MutationObserver((muts) => {
      muts.forEach((m) => {
        if (m.type === "characterData") pending.add(m.target);
        else m.addedNodes.forEach((n) => { if (n.nodeType === 1 || n.nodeType === 3) pending.add(n); });
      });
      if (pending.size && !queued) { queued = true; requestAnimationFrame(flush); }
    }).observe(document.body, { childList: true, subtree: true, characterData: true });
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
  window.Icons = { svg: (n) => (P[n] ? svg(n) : ""), swap };
})();
