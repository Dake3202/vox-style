#!/bin/sh
# Build shots: sound and mouth track, 3D frames, composite, final MP4.   ./build.sh shot01 shot02
set -e
cd "$(dirname "$0")"
PY=${PYTHON:-python3}
mkdir -p final
for s in "${@:-shot01}"; do
  case $s in shot01) $PY scripts/voice.py ;; *) $PY scripts/voice${s#shot}.py ;; esac
  $PY scripts/render_shot.py $s renders/$s/char --samples 18
  $PY scripts/composite.py renders/$s/char renders/$s/comp --shot $s
  ffmpeg -v error -y -framerate 24 -i renders/$s/comp/%04d.png -i audio/${s}_mix.wav \
    -vf "scale=1440:1080:flags=lanczos,format=yuv420p" -c:v libx264 -preset slow -crf 16 \
    -c:a aac -b:a 256k -shortest -movflags +faststart final/${s}_test.mp4
done
