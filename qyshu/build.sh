#!/usr/bin/env bash
# Renders qyshu_9x16.mp4 (40 s)
set -euo pipefail
cd "$(dirname "$0")"
python3 timing.py
python3 audio.py
pids=()
for k in 0 1 2 3; do node render.js "$k" $((k * 300)) $(((k + 1) * 300)) & pids+=($!); done
for k in "${pids[@]}"; do wait "$k"; done
printf 'file part%d.mp4\n' 0 1 2 3 > l.txt
ffmpeg -y -v error -f concat -i l.txt -i audio/mix.wav -c:v copy \
  -af loudnorm=I=-15:TP=-2 -ar 48000 -c:a aac -b:a 192k -t 40 -movflags +faststart qyshu_9x16.mp4
rm -f l.txt part[0-3].mp4
