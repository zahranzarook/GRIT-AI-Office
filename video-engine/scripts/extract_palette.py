#!/usr/bin/env python3
"""python3 scripts/extract_palette.py <image> [--json]
Picks the video's ONE accent colour from a reference image (a logo, brand shot or product photo) so the whole matte design adopts it.
Rules: most prominent saturated colour; darkened until it has >= 3:1 contrast on the #e0e0e0 canvas and is not neon.
Prints the hex (e.g. #2F7BFF-like) plus the nearest house accent, and a ready-to-paste line for Video.tsx."""
import colorsys, json, sys
from PIL import Image
path = sys.argv[1]
im = Image.open(path).convert('RGB'); im.thumbnail((96, 96))
q = im.quantize(colors=10, method=Image.Quantize.MEDIANCUT); pal = q.getpalette()[:30]; counts = sorted(q.getcolors(), reverse=True)
def lum(c):
    f = lambda v: (v / 255 / 12.92) if v / 255 <= 0.03928 else (((v / 255 + 0.055) / 1.055) ** 2.4)
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2])
def contrast(a, b): la, lb = sorted((lum(a), lum(b)), reverse=True); return (la + 0.05) / (lb + 0.05)
best = None
for n, idx in counts:
    c = tuple(pal[idx * 3: idx * 3 + 3]); h, s, v = colorsys.rgb_to_hsv(*[x / 255 for x in c])
    if s < 0.35 or v < 0.25: continue                      # skip greys, near-blacks
    score = n * s * (1 - abs(v - 0.8))
    if best is None or score > best[0]: best = (score, c)
if best is None: print('no saturated colour found: keep a house accent (blue #2F7BFF)'); sys.exit(0)
r, g, b = best[1]; h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255); s = min(s, 0.85)
canvas = (224, 224, 224)
while True:
    c = tuple(int(round(x * 255)) for x in colorsys.hsv_to_rgb(h, s, v))
    if contrast(c, canvas) >= 3.0 or v < 0.35: break
    v -= 0.03
hexs = '#%02X%02X%02X' % c
house = {'blue': (0x2F, 0x7B, 0xFF), 'purple': (0x7C, 0x5C, 0xF0), 'teal': (0x0A, 0x8F, 0xA8)}
near = min(house, key=lambda k: sum((a - b) ** 2 for a, b in zip(house[k], c)))
if '--json' in sys.argv: print(json.dumps({'accent': hexs, 'nearest_house_accent': near, 'contrast_on_canvas': round(contrast(c, canvas), 2)}))
else: print(f"accent {hexs}  (contrast {contrast(c, canvas):.1f}:1 on the canvas; nearest house accent: {near})\nconst ACCENT = '{hexs}';")
