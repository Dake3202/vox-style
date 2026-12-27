#!/usr/bin/env bash
# Renders almaty_vox_9x16.mp4
set -euo pipefail
cd "$(dirname "$0")"
python3 prep.py
python3 audio.py
pids=()
for k in 0 1 2 3; do
  end=$(((k + 1) * 342)); [ "$end" -gt 1365 ] && end=1365
  node render.js "$k" $((k * 342)) "$end" & pids+=($!)
done
for k in "${pids[@]}"; do wait "$k"; done
printf 'file part%d.mp4\n' 0 1 2 3 > l.txt
ffmpeg -y -v error -f concat -i l.txt -i audio/mix.wav -c:v copy \
  -af loudnorm=I=-15:TP=-2 -ar 48000 -c:a aac -b:a 192k -t 45.5 -movflags +faststart almaty_vox_9x16.mp4
rm -f l.txt part[0-3].mp4
