#!/usr/bin/env bash
# Renders the second set: five separate 15 s clips into clips/. Pass clip indexes (0-4) to render only those.
set -euo pipefail
cd "$(dirname "$0")"
[ -d node_modules/three ] || npm ci
python3 audio2.py
mkdir -p clips
names=(driver firefighter nurse miner soldier)
clip() {
  SET=2 node render.js "s2_$1" $(($1 * 450)) $((($1 + 1) * 450))
  ffmpeg -y -v error -i "parts2_$1.mp4" -i "audio/mix2_$1.wav" -c:v copy -af loudnorm=I=-14:TP=-1.5 -ar 48000 \
    -c:a aac -b:a 192k -t 15 -movflags +faststart "clips/$(($1 + 6))_${names[$1]}.mp4"
  rm -f "parts2_$1.mp4"
}
pids=()
[ $# -gt 0 ] || set -- 0 1 2 3 4
for k in "$@"; do clip "$k" & pids+=($!); done
for k in "${pids[@]}"; do wait "$k"; done
