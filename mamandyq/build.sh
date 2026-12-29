#!/usr/bin/env bash
# Renders mamandyq_9x16.mp4 and one clip per profession into clips/
set -euo pipefail
cd "$(dirname "$0")"
[ -d node_modules/three ] || npm ci
python3 audio.py
pids=()
for k in 0 1 2 3; do node render.js "$k" $((k * 420)) $(((k + 1) * 420)) & pids+=($!); done
for k in "${pids[@]}"; do wait "$k"; done
printf 'file part%d.mp4\n' 0 1 2 3 > l.txt
ffmpeg -y -v error -f concat -i l.txt -i audio/mix.wav -c:v copy \
  -af loudnorm=I=-14:TP=-1.5 -ar 48000 -c:a aac -b:a 192k -t 56 -movflags +faststart mamandyq_9x16.mp4
rm -f l.txt part[0-3].mp4
mkdir -p clips
i=0
for n in police doctor teacher builder chef; do
  ffmpeg -y -v error -ss $((i * 10)) -t 10 -i mamandyq_9x16.mp4 -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p \
    -af afade=t=in:d=0.05,afade=t=out:st=9.6:d=0.4 -c:a aac -b:a 192k -movflags +faststart "clips/$((i + 1))_$n.mp4"
  i=$((i + 1))
done
