#!/bin/bash
# bash scripts/verify_video.sh <slug> [min_s=45] [max_s=80]  — final technical checks + contact sheet (out/<slug>/contact.png)
cd "$(dirname "$0")/.." || exit 1
F=out/$1/$1.mp4; MIN=${2:-45}; MAX=${3:-80}; FAIL=0
[ -f "$F" ] || { echo "missing $F"; exit 1; }
eval "$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,pix_fmt,duration -of default=nw=1 "$F" | sed 's/^/V_/')"
W=$V_width; H=$V_height; FPS=$V_r_frame_rate; PIX=$V_pix_fmt; DUR=$V_duration
HAS_A=$(ffprobe -v error -select_streams a -show_entries stream=codec_name -of csv=p=0 "$F" | head -1)
LOUD=$(ffmpeg -hide_banner -i "$F" -af ebur128=peak=true -f null - 2>&1)
LUFS=$(echo "$LOUD" | grep -E "^\s+I:" | tail -1 | awk '{print $2}'); TP=$(echo "$LOUD" | grep -E "Peak:" | tail -1 | awk '{print $2}')
chk() { if [ "$2" = "1" ]; then echo "PASS  $1"; else echo "FAIL  $1"; FAIL=1; fi; }
chk "size ${W}x${H} (want 1080x1920)" $([ "$W" = 1080 ] && [ "$H" = 1920 ] && echo 1 || echo 0)
chk "fps $FPS (want 30/1)" $([ "$FPS" = "30/1" ] && echo 1 || echo 0)
chk "pixel format $PIX (want yuv420p)" $([ "$PIX" = yuv420p ] && echo 1 || echo 0)
chk "duration ${DUR}s (want $MIN-$MAX)" $(python3 -c "print(1 if $MIN <= float('$DUR') <= $MAX else 0)")
chk "audio track present ($HAS_A)" $([ -n "$HAS_A" ] && echo 1 || echo 0)
chk "loudness $LUFS LUFS (want -14 +-0.6)" $(python3 -c "print(1 if abs(float('$LUFS')+14)<=0.6 else 0)")
chk "true peak $TP dB (want <= -1)" $(python3 -c "print(1 if float('$TP')<=-1 else 0)")
N=12; ffmpeg -loglevel error -y -i "$F" -vf "fps=$N/$(python3 -c "print(float('$DUR'))"),scale=270:480,tile=6x2:padding=6:color=0x555555" -frames:v 1 out/$1/contact.png && echo "contact sheet: out/$1/contact.png (LOOK at it)"
exit $FAIL
