#!/bin/sh
# Build shots: sound and mouth track, 3D frames, composite, final MP4.   ./build.sh shot01 shot02 endcard
set -e
cd "$(dirname "$0")"
PY=${PYTHON:-python3}
mkdir -p final
[ $# -gt 0 ] || set -- shot01
for s in "$@"; do
  rm -rf renders/$s
  case $s in shot01) v=voice ;; endcard) v=voice_endcard ;; *) v=voice${s#shot} ;; esac
  $PY scripts/$v.py
  $PY scripts/render_shot.py $s renders/$s/char --samples ${SAMPLES:-11}
  $PY scripts/composite.py renders/$s/char renders/$s/comp --shot $s
  src=comp
  if [ $s = endcard ]; then $PY scripts/endcard.py renders/$s/comp renders/$s/card; src=card; fi
  ffmpeg -v error -y -framerate 24 -i renders/$s/$src/%04d.png -i audio/${s}_mix.wav \
    -vf "scale=1440:1080:flags=lanczos,format=yuv420p" -c:v libx264 -preset slow -crf 16 \
    -c:a aac -b:a 256k -shortest -movflags +faststart final/${s}_test.mp4
done
