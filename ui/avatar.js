/* GRIT AI Office — the assistant's look, drawn with particles on a canvas (no images, no libraries).
   Styles: "orb" (pixels only, no face) · "face" (dotted wire-mesh face) · "stardust" (glowing particle portrait).
   Colours follow the app's accent (--mt-accent) plus a second shade, so every theme gets its own version.
   The host element's classes drive the motion: .listening, .thinking, .speaking.
   API: Avatar.mount(hostEl, style) · Avatar.setStyle(style) · Avatar.preview(canvas, style) (small, for Settings). */
(function () {
  "use strict";
  const TAU = Math.PI * 2;
  const STYLES = { orb: "Orb", face: "Face", stardust: "Stardust" };

  /* ── colours: accent + a second shade a little further round the colour wheel ── */
  function parseColor(c) {
    c = (c || "").trim();
    let m = c.match(/^#([0-9a-f]{6})$/i);
    if (m) { const n = parseInt(m[1], 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; }
    m = c.match(/rgba?\(([^)]+)\)/);
    if (m) { const p = m[1].split(",").map(parseFloat); return [p[0], p[1], p[2]]; }
    return [79, 124, 255];
  }
  function toHsl([r, g, b]) {
    r /= 255; g /= 255; b /= 255;
    const mx = Math.max(r, g, b), mn = Math.min(r, g, b), l = (mx + mn) / 2;
    if (mx === mn) return [0, 0, l];
    const d = mx - mn, s = l > .5 ? d / (2 - mx - mn) : d / (mx + mn);
    const h = mx === r ? (g - b) / d + (g < b ? 6 : 0) : mx === g ? (b - r) / d + 2 : (r - g) / d + 4;
    return [h / 6, s, l];
  }
  function fromHsl([h, s, l]) {
    const f = n => { const k = (n + h * 12) % 12, a = s * Math.min(l, 1 - l); return l - a * Math.max(-1, Math.min(k - 3, 9 - k, 1)); };
    return [f(0) * 255, f(8) * 255, f(4) * 255];
  }
  function palette() {
    const css = getComputedStyle(document.documentElement);
    const a = parseColor(css.getPropertyValue("--mt-accent"));
    const [h, s, l] = toHsl(a);
    const sat = Math.max(s, .55), lum = Math.min(Math.max(l, .55), .7);
    const light = document.documentElement.dataset.mode === "light";
    return { c1: fromHsl([h, sat, lum]), c2: fromHsl([(h + .13) % 1, sat, Math.min(lum + .05, .72)]),
             hi: fromHsl([h, sat * .6, .88]), light, grey: s < .15 };
  }
  const mix = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
  const rgba = (c, a) => "rgba(" + (c[0] | 0) + "," + (c[1] | 0) + "," + (c[2] | 0) + "," + a.toFixed(3) + ")";

  /* ── a smooth "noise" from sines (no randomness, so it loops softly) ── */
  function wave(x, y, z, t) {
    return Math.sin(x * 2.1 + t) * Math.sin(y * 1.7 - t * .8) * .5 + Math.sin(z * 2.6 + x * 1.3 + t * 1.3) * .3 +
           Math.sin((x + y + z) * 3.1 - t * 1.7) * .2;
  }

  /* ── the head: a sculpted shape (signed distance field), sampled into points once ── */
  const len3 = (x, y, z) => Math.sqrt(x * x + y * y + z * z);
  function ell(px, py, pz, cx, cy, cz, rx, ry, rz) {
    const x = px - cx, y = py - cy, z = pz - cz;
    const k0 = len3(x / rx, y / ry, z / rz), k1 = len3(x / (rx * rx), y / (ry * ry), z / (rz * rz));
    return k1 === 0 ? -Math.min(rx, ry, rz) : k0 * (k0 - 1) / k1;
  }
  function smin(a, b, k) { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * .25; }
  function smax(a, b, k) { return -smin(-a, -b, k); }
  function headSdf(x, y, z, shoulders) {
    let d = ell(x, y, z, 0, .15, 0, .7, .88, .8);                         // skull
    d = smin(d, ell(x, y, z, 0, -.42, .16, .48, .42, .55), .28);            // jaw + chin
    d = smin(d, ell(x, y, z, .36, -.12, .36, .26, .24, .24), .18);          // cheeks
    d = smin(d, ell(x, y, z, -.36, -.12, .36, .26, .24, .24), .18);
    d = smin(d, ell(x, y, z, 0, .25, .6, .52, .1, .18), .1);                // brow
    d = smin(d, ell(x, y, z, 0, -.05, .76, .09, .25, .13), .08);            // nose bridge
    d = smin(d, ell(x, y, z, 0, -.23, .84, .1, .08, .09), .06);             // nose tip
    d = smax(d, -ell(x, y, z, .24, .07, .74, .15, .1, .14), .08);           // eye sockets
    d = smax(d, -ell(x, y, z, -.24, .07, .74, .15, .1, .14), .08);
    d = smin(d, ell(x, y, z, .24, .07, .63, .11, .08, .1), .03);            // eyes
    d = smin(d, ell(x, y, z, -.24, .07, .63, .11, .08, .1), .03);
    d = smin(d, ell(x, y, z, 0, -.42, .7, .19, .05, .08), .05);             // lips
    d = smin(d, ell(x, y, z, 0, -.52, .68, .16, .06, .08), .05);
    d = smax(d, -ell(x, y, z, 0, -.47, .78, .17, .012, .1), .02);           // mouth line
    d = smin(d, ell(x, y, z, .7, .0, -.02, .08, .2, .13), .06);             // ears
    d = smin(d, ell(x, y, z, -.7, .0, -.02, .08, .2, .13), .06);
    const neck = Math.max(Math.hypot(x, z + .05) - .33, Math.abs(y + 1.0) - .45);
    d = smin(d, neck, .15);
    if (shoulders) d = smin(d, ell(x, y, z, 0, -1.45, -.05, 1.15, .32, .48), .3);
    return d;
  }
  function sampleHead(count, shoulders) {
    const pts = [], cy = shoulders ? -.35 : -.15, R = shoulders ? 2.1 : 1.7;
    const g = Math.PI * (3 - Math.sqrt(5));
    for (let i = 0; i < count; i++) {
      const yy = 1 - (i + .5) / count * 2, rr = Math.sqrt(1 - yy * yy), th = g * i;
      const dx = Math.cos(th) * rr, dy = yy, dz = Math.sin(th) * rr;
      if (dz < -.35) continue;                                              // the back of the head is never seen
      let t = 0, ox = dx * R, oy = cy + dy * R, oz = dz * R, hit = false;
      for (let s = 0; s < 60; s++) {
        const px = ox - dx * t, py = oy - dy * t, pz = oz - dz * t;
        const d = headSdf(px, py, pz, shoulders);
        if (d < .004) { hit = true; break; }
        t += Math.max(d * .9, .004);
        if (t > R * 2) break;
      }
      if (!hit) continue;
      const px = ox - dx * t, py = oy - dy * t, pz = oz - dz * t, e = .01;
      let nx = headSdf(px + e, py, pz, shoulders) - headSdf(px - e, py, pz, shoulders);
      let ny = headSdf(px, py + e, pz, shoulders) - headSdf(px, py - e, pz, shoulders);
      let nz = headSdf(px, py, pz + e, shoulders) - headSdf(px, py, pz - e, shoulders);
      const nl = len3(nx, ny, nz) || 1;
      pts.push({ x: px, y: py, z: pz, nx: nx / nl, ny: ny / nl, nz: nz / nl, r: Math.random(),
                 mouth: pz > .45 && py < -.44 && py > -.75 && Math.abs(px) < .32 });
    }
    return pts;
  }
  function links(pts, n) {                                                  // a light wire mesh between nearby points
    const pick = [], out = [];
    for (let i = 0; i < pts.length; i += Math.max(1, Math.floor(pts.length / n))) if (pts[i].nz > -.2) pick.push(pts[i]);
    for (const a of pick) {
      const near = pick.map(b => [b, (a.x - b.x) ** 2 + (a.y - b.y) ** 2 + (a.z - b.z) ** 2]).filter(q => q[1] > 0)
        .sort((p, q) => p[1] - q[1]).slice(0, 3);
      for (const [b, d2] of near) if (d2 < .09) out.push([a, b]);
    }
    return out;
  }
  let HEAD = null, BUST = null;
  const head = () => HEAD || (HEAD = { pts: sampleHead(5200, false), lines: null });
  const bust = () => BUST || (BUST = { pts: sampleHead(6800, false) });

  /* ── one renderer per canvas ── */
  function Renderer(canvas, style, host) {
    this.cv = canvas; this.g = canvas.getContext("2d"); this.style = style; this.host = host;
    this.t = Math.random() * 10; this.amp = 0; this.pal = palette(); this.palAt = 0; this.dust = [];
    if (style === "orb") {
      const N = 2400, g = Math.PI * (3 - Math.sqrt(5)); this.dirs = [];
      for (let i = 0; i < N; i++) { const y = 1 - (i + .5) / N * 2, r = Math.sqrt(1 - y * y), th = g * i; this.dirs.push([Math.cos(th) * r, y, Math.sin(th) * r]); }
    }
  }
  Renderer.prototype.state = function () {
    const c = this.host ? this.host.classList : { contains: () => false };
    return c.contains("speaking") ? "speaking" : c.contains("listening") ? "listening" : c.contains("thinking") ? "thinking" : "idle";
  };
  Renderer.prototype.size = function () {
    const r = this.cv.getBoundingClientRect(), dpr = Math.min(2, window.devicePixelRatio || 1);
    const w = Math.max(10, Math.round(r.width * dpr)), h = Math.max(10, Math.round(r.height * dpr));
    if (this.cv.width !== w || this.cv.height !== h) { this.cv.width = w; this.cv.height = h; }
    return [w, h, dpr];
  };
  Renderer.prototype.frame = function (dt) {
    const st = this.state(), [W, H, dpr] = this.size(), g = this.g;
    if ((this.palAt -= dt) <= 0) { this.pal = palette(); this.palAt = .8; }
    const speed = st === "thinking" ? 2.2 : st === "speaking" ? 1.6 : st === "listening" ? 1.3 : 1;
    this.t += dt * speed;
    const talk = st === "speaking" ? .55 + .45 * Math.abs(Math.sin(this.t * 9.3) * Math.sin(this.t * 4.1)) : 0;
    this.amp += ((st === "speaking" ? talk : st === "listening" ? .35 + .15 * Math.sin(this.t * 3) : st === "thinking" ? .25 : 0) - this.amp) * Math.min(1, dt * 8);
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.clearRect(0, 0, W, H);
    g.globalCompositeOperation = "source-over";  // matte: dots, not light
    const S = Math.min(W, H);
    if (this.style === "orb") this.orb(g, W, H, S, dpr);
    else if (this.style === "face") this.face(g, W, H, S, dpr, false);
    else this.face(g, W, H, S, dpr, true);
    g.globalCompositeOperation = "source-over";
  };
  Renderer.prototype.orb = function (g, W, H, S, dpr) {
    const t = this.t * .55, A = .14 + this.amp * .16, P = this.pal, cam = 3.4, sc = S * .3;
    const ry = t * .35, rx = .35 + Math.sin(t * .4) * .12, cyr = Math.cos(ry), syr = Math.sin(ry), cxr = Math.cos(rx), sxr = Math.sin(rx);
    const dot = Math.max(1, 1.5 * dpr * (S / (220 * dpr)));
    for (const [x, y, z] of this.dirs) {
      const r = 1 + A * wave(x * 1.4, y * 1.4, z * 1.4, t * 1.8) + this.amp * .05 * Math.sin(t * 7 + y * 6);
      let px = x * r, py = y * r, pz = z * r;
      const x1 = px * cyr + pz * syr, z1 = -px * syr + pz * cyr;               // turn
      const y2 = py * cxr - z1 * sxr, z2 = py * sxr + z1 * cxr;               // tilt
      const k = cam / (cam - z2), sx = W / 2 + x1 * sc * k, sy = H / 2 + y2 * sc * k;
      const front = (z2 + 1.2) / 2.4;                                          // 0 back … 1 front
      const c = mix(P.c1, P.c2, Math.min(1, Math.max(0, (y2 + .9) / 1.6 * -1 + 1)));
      const a = (P.light ? .25 + .75 * front : .12 + .78 * front * front);
      g.fillStyle = rgba(c, a);
      const s = dot * (.6 + front * .8) * k;
      g.fillRect(sx - s / 2, sy - s / 2, s, s);
    }
  };
  Renderer.prototype.face = function (g, W, H, S, dpr, stardust) {
    const model = stardust ? bust() : head(), P = this.pal, t = this.t;
    const yaw = stardust ? Math.sin(t * .25) * .18 - .12 : Math.sin(t * .3) * .45, pitch = .05 + Math.sin(t * .21) * .05;
    const cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
    const cam = 4.2, sc = S * (stardust ? .32 : .34), oy = H * .5;
    const L = [.45, .35, .82], jaw = this.amp * .06, scanY = ((t * .5) % 2.4) - 1.2;
    const dot = Math.max(1, 1.3 * dpr * (S / (220 * dpr)));
    const proj = (x, y, z) => {
      const x1 = x * cy + z * sy, z1 = -x * sy + z * cy, y2 = y * cp - z1 * sp, z2 = y * sp + z1 * cp, k = cam / (cam - z2);
      return [W / 2 + x1 * sc * k, oy - (y2 + .15) * sc * k, z2, k];
    };
    for (const p of model.pts) {
      const nx = p.nx * cy + p.nz * sy, nz0 = -p.nx * sy + p.nz * cy, ny = p.ny * cp - nz0 * sp, nz = p.ny * sp + nz0 * cp;
      if (nz < -.15) continue;
      const lit = Math.max(0, nx * L[0] + ny * L[1] + nz * L[2]);
      let y = p.y;
      if (p.mouth && p.y < -.47) y -= jaw;
      const [sx, sy2, z2, k] = proj(p.x, y, p.z);
      let bright = (stardust ? .3 : .18) + (stardust ? .7 : .82) * lit * lit;
      if (this.state() === "thinking") bright += Math.max(0, .5 - Math.abs(p.y - scanY) * 3);
      let c, a, s;
      if (stardust) {
        const side = Math.min(1, Math.max(0, (p.x + .5)));                     // one shade on the left, the other on the right
        c = mix(P.c1, P.c2, side);
        if (p.r > .92) c = mix(c, P.hi, .6);
        const tw = .6 + .4 * Math.sin(t * 2 + p.r * 40);
        a = Math.min(1, bright * (P.light ? 1 : .85) * tw);
        s = dot * (p.r > .85 ? 1.9 : 1.1) * k;
      } else {
        c = mix(P.c1, P.hi, lit * .55);
        a = Math.min(1, bright * (P.light ? .95 : .8));
        s = dot * .95 * k;
      }
      g.fillStyle = rgba(c, a * Math.min(1, (nz + .15) * 3));
      g.fillRect(sx - s / 2, sy2 - s / 2, s, s);
    }
    if (!stardust) {                                                            // faint wire mesh, like a scan
      if (!model.lines) model.lines = links(model.pts, 320);
      g.lineWidth = Math.max(.6, .5 * dpr);
      g.strokeStyle = rgba(P.c1, P.light ? .22 : .16 + this.amp * .12);
      g.beginPath();
      for (const [a, b] of model.lines) {
        const an = -a.nx * sy + a.nz * cy; if (an < .05) continue;
        const pa = proj(a.x, a.y, a.z), pb = proj(b.x, b.y, b.z);
        g.moveTo(pa[0], pa[1]); g.lineTo(pb[0], pb[1]);
      }
      g.stroke();
    } else {                                                                    // particles drifting up off the head
      const want = 40 + this.amp * 90;
      while (this.dust.length < want) {
        const p = model.pts[(Math.random() * model.pts.length) | 0];
        if (p.y > .2 && p.nz > 0) this.dust.push({ x: p.x, y: p.y, z: p.z, vx: (Math.random() - .5) * .15, vy: .15 + Math.random() * .35, life: 1, r: Math.random() });
        else if (Math.random() < .02) break;
      }
      const dt = 1 / 60;
      this.dust = this.dust.filter(d => (d.life -= dt * (.35 + d.r * .3)) > 0);
      for (const d of this.dust) {
        d.x += d.vx * dt; d.y += d.vy * dt;
        const [sx, sy2, , k] = proj(d.x, d.y, d.z), s = dot * (d.r > .7 ? 2 : 1.2) * k;
        g.fillStyle = rgba(mix(P.c2, P.hi, d.r * .5), d.life * (P.light ? .9 : .8));
        g.fillRect(sx - s / 2, sy2 - s / 2, s, s);
      }
    }
  };

  /* ── loop: one animation frame for every live canvas; paused when hidden ── */
  const live = new Set();
  let last = 0, running = false;
  function loop(now) {
    const dt = Math.min(.05, (now - (last || now)) / 1000); last = now;
    for (const r of live) {
      if (!r.cv.isConnected) { live.delete(r); continue; }
      if (document.hidden || r.cv.offsetParent === null) continue;
      r.frame(dt);
    }
    if (live.size) requestAnimationFrame(loop); else running = false;
  }
  function start(r) { live.add(r); if (!running) { running = true; last = 0; requestAnimationFrame(loop); } }

  let main = null;
  const Avatar = {
    STYLES,
    mount(host, style) {
      style = STYLES[style] ? style : "orb";
      let cv = host.querySelector("canvas.agent-canvas");
      if (!cv) { cv = document.createElement("canvas"); cv.className = "agent-canvas"; host.prepend(cv); }
      if (main) live.delete(main);
      main = new Renderer(cv, style, host);
      host.dataset.avatar = style;
      start(main);
      return main;
    },
    setStyle(style) { if (main) Avatar.mount(main.host, style); },
    preview(canvas, style) { const r = new Renderer(canvas, STYLES[style] ? style : "orb", canvas.parentElement); start(r); return r; },
  };
  if (window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches) Renderer.prototype._slow = true;
  window.Avatar = Avatar;
})();
