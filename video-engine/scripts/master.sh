#!/bin/bash
# bash scripts/master.sh <slug>
# audio: out/<slug>/mix_raw.wav (voice + sfx, from mix.py) -> two-pass loudnorm -14 LUFS, true peak <= -1.5 dBTP
# video: Remotion render re-encoded to limited-range yuv420p H.264 (jpeg frames come out full-range), muxed with mastered audio
set -e
cd "$(dirname "$0")/.."
D=out/$1; RAW=$D/raw.mp4
M=$(ffmpeg -hide_banner -i $D/mix_raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
echo "$M" > $D/loudnorm_pass1.json
g() { echo "$M" | python3 -c "import sys,json; print(json.load(sys.stdin)['$1'])"; }
ffmpeg -loglevel error -y -i $D/mix_raw.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true" -ar 48000 $D/mix_norm.wav
ffmpeg -loglevel error -y -i $RAW -i $D/mix_norm.wav -map 0:v -map 1:a -vf "scale=in_range=pc:out_range=tv:flags=accurate_rnd,format=yuv420p" -c:v libx264 -preset medium -crf 17 -profile:v high -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -r 30 -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart $D/$1.mp4
echo "mastered: $D/$1.mp4"
