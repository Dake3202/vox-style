#!/usr/bin/env bash
# Usage: ./build.sh [wide|vertical|all]
set -euo pipefail
cd "$(dirname "$0")"

render() { # script, part prefix, frames, audio, output
  local n=$((($3 + 3) / 4)) pids=() k end
  for k in 0 1 2 3; do
    end=$(((k + 1) * n)); [ "$end" -gt "$3" ] && end=$3
    node "$1" "$k" $((k * n)) "$end" & pids+=($!)
  done
  for k in "${pids[@]}"; do wait "$k"; done
  printf "file $2%d.mp4\n" 0 1 2 3 > "$2.txt"
  ffmpeg -y -v error -f concat -i "$2.txt" -i "$4" -c:v copy \
    -af loudnorm=I=-15:TP=-2 -ar 48000 -c:a aac -b:a 192k -movflags +faststart \
    -t "$(awk "BEGIN{print $3/30}")" "$5"
  rm -f "$2".txt "$2"[0-3].mp4
}

python3 prep.py
case "${1:-all}" in wide|all)
  python3 audio.py
  render render.js part 1350 audio/mix.wav astana_vox_45s.mp4 ;;
esac
case "${1:-all}" in vertical|all)
  python3 prepv.py
  python3 audiov.py
  render renderv.js vpart 1485 audio/mixv.wav astana_vox_9x16.mp4 ;;
esac
