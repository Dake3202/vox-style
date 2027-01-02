#!/usr/bin/env bash
# Renders metro_9x16.mp4 (35 s) and cover.png
set -euo pipefail
cd "$(dirname "$0")"
python3 ../tungi/prep.py
python3 timing.py
python3 audio.py
pids=()
for k in 0 1 2 3; do node render.js "$k" $((k * 1050 / 4)) $(((k + 1) * 1050 / 4)) & pids+=($!); done
for k in "${pids[@]}"; do wait "$k"; done
printf 'file part%d.mp4\n' 0 1 2 3 > l.txt
ffmpeg -y -v error -f concat -i l.txt -i audio/mix.wav -c:v copy \
  -af loudnorm=I=-15:TP=-2 -ar 48000 -c:a aac -b:a 192k -t 35 -movflags +faststart metro_9x16.mp4
rm -f l.txt part[0-3].mp4
node render.js cover
