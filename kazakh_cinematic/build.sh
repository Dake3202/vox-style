#!/bin/sh
# Build the shot 01 test: voice and mouth track, 3D frames, composite, final MP4.
set -e
cd "$(dirname "$0")"
PY=${PYTHON:-python3}
$PY scripts/voice.py
$PY scripts/render_shot.py renders/shot01/char --samples 14
$PY scripts/composite.py renders/shot01/char renders/shot01/comp
ffmpeg -v error -y -framerate 24 -i renders/shot01/comp/%04d.png -i audio/shot01_mix.wav \
  -vf "scale=1440:1080:flags=lanczos,format=yuv420p" -c:v libx264 -preset slow -crf 16 \
  -c:a aac -b:a 256k -shortest -movflags +faststart final/shot01_test.mp4
