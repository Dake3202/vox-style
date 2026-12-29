#!/usr/bin/env bash
# Renders the 15 s parents video into clips/
set -euo pipefail
cd "$(dirname "$0")"
[ -d node_modules/three ] || npm ci
python3 audio2.py family
mkdir -p clips
pids=()
for k in 0 1 2 3; do end=$(((k + 1) * 113)); [ "$end" -gt 450 ] && end=450; SET=3 node render.js "s3_$k" $((k * 113)) "$end" & pids+=($!); done
for k in "${pids[@]}"; do wait "$k"; done
printf 'file parts3_%d.mp4\n' 0 1 2 3 > l3.txt
ffmpeg -y -v error -f concat -i l3.txt -i audio/mix3.wav -c:v copy -af loudnorm=I=-14:TP=-1.5 -ar 48000 \
  -c:a aac -b:a 192k -t 15 -movflags +faststart clips/ata_ana.mp4
rm -f l3.txt parts3_[0-3].mp4
