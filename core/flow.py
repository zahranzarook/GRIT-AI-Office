"""Google Flow: make an episode's pictures with Flow's agent, in your own signed-in browser, and save them into the folder.

How it works:
  1. GRIT opens a normal Chrome window with its own profile (first time: sign in to Google there once; it stays signed in).
  2. It starts a new Flow project, pastes the image brief into Flow's agent ("create N separate images...") and sends it.
  3. It waits for the pictures, matches each one to its prompt, and saves them full size as <keyword>.jpg in the episode folder.
If Google shows a "verify you're human" check, GRIT stops and asks you to finish it in that window (it never solves it).
"""
import base64
import io
import os
import re
import socket
import subprocess
import sys
import time

from . import store

PORT = 9333
PROFILE = os.path.join(store.DATA_DIR, "flow-browser")
HOME_URL = os.environ.get("GRIT_FLOW_URL", "https://flow.google.com/")
BROWSERS = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    os.path.expanduser("~/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
]

# Collect the project's pictures: Flow puts the prompt in each tile's alt text; "=s0" asks for the full-size file.
COLLECT_JS = r"""
async () => {
  const seen = {};
  const grab = () => {
    for (const i of document.querySelectorAll('img')) {
      if (!i.src.includes('/asb/') || !i.alt || i.alt.startsWith('Tile displaying') || i.alt.startsWith('Read-only')) continue;
      if (!seen[i.alt]) seen[i.alt] = i.src.replace(/=s\d+[^/=]*$/, '=s0').replace(/=w\d+[^/=]*$/, '=s0');
    }
  };
  grab();
  const boxes = [...document.querySelectorAll('*')].filter(e => e.scrollHeight > e.clientHeight + 40 && getComputedStyle(e).overflowY.match(/auto|scroll/));
  for (const box of boxes) {
    const start = box.scrollTop;
    for (let k = 0; k < 12; k++) { box.scrollTop += box.clientHeight * 0.8; await new Promise(r => setTimeout(r, 250)); grab(); }
    box.scrollTop = start;
  }
  return seen;
}
"""
FETCH_JS = r"""
async (url) => {
  const r = await fetch(url, {credentials: 'include'});
  if (!r.ok) return {error: r.status};
  const b = await r.blob();
  const buf = new Uint8Array(await b.arrayBuffer());
  let s = ''; for (let i = 0; i < buf.length; i += 0x8000) s += String.fromCharCode.apply(null, buf.subarray(i, i + 0x8000));
  return {type: b.type, data: btoa(s)};
}
"""
CHALLENGE_JS = r"""
() => [...document.querySelectorAll('iframe')].some(f => /recaptcha|challenge/i.test(f.src + ' ' + (f.title || ''))
      && /challenge/i.test(f.src + ' ' + (f.title || '')) && f.getBoundingClientRect().height > 100)
"""


def brief(items, look):
    lines = ["Create %d SEPARATE images, one image for each prompt below. Do not combine prompts into one picture and do "
             "not make a collage or grid. Every image is vertical 9:16, realistic, with no text, no captions, no logos and "
             "no watermarks. Keep the same look across all of them: %s. Label each image with its name. Don't ask me "
             "questions, just make the images." % (len(items), look), ""]
    for i, (kw, p) in enumerate(items, 1):
        lines += ["Image %d of %d — name: %s" % (i, len(items), kw), p, ""]
    return "\n".join(lines).strip()


def _browser():
    if os.environ.get("GRIT_FLOW_BROWSER"):
        return os.environ["GRIT_FLOW_BROWSER"]
    return next((b for b in BROWSERS if os.path.exists(b)), None)


def _port_open():
    try:
        with socket.create_connection(("127.0.0.1", PORT), timeout=1):
            return True
    except OSError:
        return False


def _launch():
    if _port_open():
        return
    exe = _browser()
    if not exe:
        raise RuntimeError("Google Chrome isn't installed. Install Chrome (free), then run this again.")
    os.makedirs(PROFILE, exist_ok=True)
    subprocess.Popen([exe, "--remote-debugging-port=%d" % PORT, "--user-data-dir=%s" % PROFILE, "--no-first-run",
                      "--no-default-browser-check", "--window-size=1280,900"] + os.environ.get("GRIT_FLOW_ARGS", "").split() + ["about:blank"],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    for _ in range(60):
        if _port_open():
            return
        time.sleep(0.5)
    raise RuntimeError("The browser for Flow didn't start.")


def _playwright():
    try:
        from playwright.sync_api import sync_playwright  # noqa
    except ImportError:
        from . import runtime
        if runtime.ms_store():  # the Store version ships its packages and installs none
            raise RuntimeError(runtime.STORE_NOTE)
        subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "playwright"], check=False, timeout=600)
        from playwright.sync_api import sync_playwright  # noqa
    return sync_playwright


def _words(t):
    return set(w for w in re.findall(r"[a-z0-9]+", t.lower()) if len(w) > 2)


def _match(items, found):
    """Pair each prompt with the picture whose prompt text overlaps it most (Flow keeps our prompt as the alt text)."""
    pairs, used = {}, set()
    scores = sorted(((len(_words(p) & _words(alt)) / max(1, len(_words(p))), kw, alt)
                     for kw, p in items for alt in found), reverse=True)
    for sc, kw, alt in scores:
        if sc < 0.35 or kw in pairs or alt in used:
            continue
        pairs[kw] = alt
        used.add(alt)
    return pairs


def make(folder, items, look, step=None, timeout=900):
    """items = [(keyword, prompt)]. Saves <keyword>.jpg files into folder; returns the list of saved file names."""
    step = step or (lambda s: None)
    if not items:
        return []
    sync_playwright = _playwright()
    step("Opening Google Flow")
    _launch()
    saved = []
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp("http://127.0.0.1:%d" % PORT)
        ctx = browser.contexts[0] if browser.contexts else browser.new_context()
        page = ctx.new_page()
        try:
            page.goto(HOME_URL, wait_until="domcontentloaded", timeout=60000)
            page.bring_to_front()
            # first time: wait for you to sign in to Google in this window
            deadline = time.time() + 600
            while not page.get_by_text(re.compile(r"new project", re.I)).count():
                if time.time() > deadline:
                    raise RuntimeError("Not signed in to Google Flow. Sign in once in the Flow window, then run again.")
                if "accounts.google.com" in page.url or page.get_by_text(re.compile(r"^sign in$", re.I)).count():
                    step("Sign in to Google in the Flow window (only the first time)")
                page.wait_for_timeout(3000)
                if "flow.google.com" in page.url and "/project/" not in page.url and not page.get_by_text(re.compile(r"new project", re.I)).count():
                    page.goto(HOME_URL, wait_until="domcontentloaded")
            step("Starting a new Flow project")
            page.get_by_text(re.compile(r"new project", re.I)).first.click()
            page.wait_for_url(re.compile(r"/project/"), timeout=60000)
            editor = page.locator('.ProseMirror[contenteditable="true"]').first
            editor.wait_for(timeout=60000)
            editor.click()
            page.keyboard.insert_text(brief(items, look))
            page.wait_for_timeout(800)
            send = page.get_by_role("button", name=re.compile(r"start generation|send|submit", re.I)).last
            send.click(timeout=30000)
            step("Flow is making %d pictures" % len(items))
            deadline, found, pairs = time.time() + timeout, {}, {}
            while time.time() < deadline:
                page.wait_for_timeout(8000)
                if page.evaluate(CHALLENGE_JS):
                    step("Google wants a quick human check in the Flow window. Please finish it there.")
                    deadline = max(deadline, time.time() + 300)
                    continue
                found = page.evaluate(COLLECT_JS) or {}
                pairs = _match(items, found)
                if len(pairs) >= len(items):
                    break
                step("Flow made %d of %d pictures" % (len(pairs), len(items)))
            page.wait_for_timeout(3000)  # let the last picture finish writing
            found = page.evaluate(COLLECT_JS) or found
            pairs = _match(items, found)
            for kw, alt in pairs.items():
                r = page.evaluate(FETCH_JS, found[alt])
                if not r or r.get("error"):
                    continue
                raw = base64.b64decode(r["data"])
                path = os.path.join(folder, kw + ".jpg")
                if "jpeg" in (r.get("type") or ""):
                    open(path, "wb").write(raw)
                else:  # webp/png from Flow: save as jpg so every tool can read it
                    from PIL import Image
                    Image.open(io.BytesIO(raw)).convert("RGB").save(path, "JPEG", quality=92)
                saved.append(os.path.basename(path))
            os.makedirs(os.path.join(folder, ".greenday"), exist_ok=True)
            with open(os.path.join(folder, ".greenday", "flow project.txt"), "w") as f:
                f.write("The Google Flow project with these pictures:\n%s\n" % page.url.split("/edit/")[0])
        finally:
            try:
                page.close()
            except Exception:
                pass
            browser.close()  # only disconnects: the browser stays open and signed in for next time
    return saved
