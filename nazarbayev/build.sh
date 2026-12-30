#!/usr/bin/env bash
# Renders nazarbayev_9x16.mp4 (50 s)
set -euo pipefail
cd "$(dirname "$0")"
python3 timing.py
python3 audio.py
pids=()
for k in 0 1 2 3; do node render.js "$k" $((k * 375)) $(((k + 1) * 375)) & pids+=($!); done
for k in "${pids[@]}"; do wait "$k"; done
printf 'file part%d.mp4\n' 0 1 2 3 > l.txt
ffmpeg -y -v error -f concat -i l.txt -i audio/mix.wav -c:v copy \
  -af loudnorm=I=-15:TP=-2 -ar 48000 -c:a aac -b:a 192k -t 50 -movflags +faststart nazarbayev_9x16.mp4
rm -f l.txt part[0-3].mp4
