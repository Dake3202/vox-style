#!/usr/bin/env bash
# Renders shymkent_vox_9x16.mp4
set -euo pipefail
cd "$(dirname "$0")"
python3 prep.py
python3 audio.py
pids=()
for k in 0 1 2 3; do
  end=$(((k + 1) * 368)); [ "$end" -gt 1470 ] && end=1470
  node render.js "$k" $((k * 368)) "$end" & pids+=($!)
done
for k in "${pids[@]}"; do wait "$k"; done
printf 'file part%d.mp4\n' 0 1 2 3 > l.txt
ffmpeg -y -v error -f concat -i l.txt -i audio/mix.wav -c:v copy \
  -af loudnorm=I=-15:TP=-2 -ar 48000 -c:a aac -b:a 192k -t 49 -movflags +faststart shymkent_vox_9x16.mp4
rm -f l.txt part[0-3].mp4
