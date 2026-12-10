#!/usr/bin/env python3
"""python3 scripts/prep_media.py <file> [<file> ...]
Normalises the user's uploads into public/media/ and writes public/media/manifest.json (kind, size, orientation, duration, suggested fit).
Images: auto-orient, sRGB, longest side <= 2400 px (PNG kept if it has transparency, else JPEG q92).
Videos: H.264 yuv420p, 30 fps, longest side <= 1920, audio removed (the voiceover is the soundtrack), faststart.
Source files are never modified."""
import json, os, subprocess, sys
from PIL import Image, ImageOps
os.makedirs('public/media', exist_ok=True)
mf = 'public/media/manifest.json'; man = json.load(open(mf)) if os.path.exists(mf) else {}
for src in sys.argv[1:]:
    name = os.path.splitext(os.path.basename(src))[0].replace(' ', '-').lower(); ext = os.path.splitext(src)[1].lower()
    if ext in ('.mp4', '.mov', '.m4v', '.webm', '.mkv', '.avi'):
        out = f'public/media/{name}.mp4'; tmp = out + '.tmp.mp4'
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', src, '-an', '-vf', "scale='if(gt(iw,ih),min(1920,iw),-2)':'if(gt(iw,ih),-2,min(1920,ih))',fps=30,format=yuv420p", '-c:v', 'libx264', '-crf', '20', '-preset', 'fast', '-movflags', '+faststart', tmp], check=True); os.replace(tmp, out)
        pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,duration', '-of', 'json', out], capture_output=True, text=True).stdout)['streams'][0]
        w, h, d = int(pr['width']), int(pr['height']), float(pr.get('duration') or 0)
        man[f'media/{name}.mp4'] = {'kind': 'video', 'w': w, 'h': h, 'seconds': round(d, 2), 'orientation': 'portrait' if h > w else 'landscape' if w > h else 'square', 'fit': 'cover'}
    else:
        im = ImageOps.exif_transpose(Image.open(src)); alpha = im.mode in ('RGBA', 'LA') or 'transparency' in im.info
        im = im.convert('RGBA' if alpha else 'RGB'); im.thumbnail((2400, 2400))
        out = f'public/media/{name}.' + ('png' if alpha else 'jpg')
        im.save(out, optimize=True) if alpha else im.save(out, quality=92, optimize=True)
        w, h = im.size
        man[f'media/{os.path.basename(out)}'] = {'kind': 'image', 'w': w, 'h': h, 'orientation': 'portrait' if h > w else 'landscape' if w > h else 'square',
                                                 'fit': 'contain' if alpha else 'cover', 'note': 'transparent: probably a logo, use LogoTile' if alpha else ''}
    print('prepared', out)
json.dump(man, open(mf, 'w'), indent=1); print('manifest:', mf)
