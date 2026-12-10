#!/usr/bin/env python3
"""python3 scripts/make_samples.py — generates neutral sample images/clips in public/media/ for the StyleShowcase composition."""
import os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter
os.makedirs('public/media', exist_ok=True)
rng = np.random.default_rng(3)
def landscape(name, c1, c2, c3, size=(1800, 1200)):
    w, h = size; y, x = np.mgrid[0:h, 0:w]; t = (x / w * 0.6 + y / h * 0.4)[..., None]
    base = np.array(c1) * (1 - t) + np.array(c2) * t
    img = Image.fromarray(base.clip(0, 255).astype('uint8')); d = ImageDraw.Draw(img)
    d.ellipse((w * 0.58, h * 0.14, w * 0.58 + 300, h * 0.14 + 300), fill=c3)                       # sun
    for k, col in enumerate([(70, 85, 120), (45, 58, 92), (28, 36, 62)]):                           # layered hills
        pts = [(0, h)] + [(i * w / 12, h * (0.62 + 0.08 * k) - rng.integers(40, 160)) for i in range(13)] + [(w, h)]
        d.polygon(pts, fill=col)
    img.filter(ImageFilter.GaussianBlur(1.2)).save(f'public/media/{name}.jpg', quality=92)
landscape('sample-landscape', (250, 190, 140), (120, 140, 200), (255, 240, 210))
landscape('sample-portrait', (190, 210, 235), (90, 100, 170), (255, 250, 235), size=(1200, 1800))
# logo-like transparent mark
im = Image.new('RGBA', (600, 600), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.ellipse((60, 60, 540, 540), outline=(47, 123, 255, 255), width=46); d.rectangle((230, 230, 370, 370), fill=(43, 47, 54, 255)); im.save('public/media/sample-logo.png')
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'gradients=s=1080x1920:d=6:speed=0.02:c0=0xc9d6ff:c1=0x7b8cde:c2=0xf6d1b8:c3=0x4a5a9a:nb_colors=4:type=linear', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-r', '30', 'public/media/sample-clip.mp4'], check=True)
print('samples written to public/media/')
