#!/usr/bin/env bash
# Renders remont_9x16.mp4
set -euo pipefail
cd "$(dirname "$0")"
echo "const TIMING=$(cat timing.json)" > timing.js
[ "${1:-}" = stills ] && { shift; exec node render.js stills "$@"; }
python3 audio.py
pids=()
for k in 0 1 2 3; do node render.js "$k" $((k * 150)) $(((k + 1) * 150)) & pids+=($!); done
for k in "${pids[@]}"; do wait "$k"; done
printf 'file part%d.mp4\n' 0 1 2 3 > l.txt
ffmpeg -y -v error -f concat -i l.txt -i audio/mix.wav -c:v copy \
  -af loudnorm=I=-15:TP=-2 -ar 48000 -c:a aac -b:a 192k -t 20 -movflags +faststart remont_9x16.mp4
rm -f l.txt part[0-3].mp4
