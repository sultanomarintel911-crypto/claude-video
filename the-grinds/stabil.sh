#!/usr/bin/env bash
# Stabilize klip mentah (vidstab 2 laluan) -> bahan/c1..c6.mp4
# Guna: ./stabil.sh klip1.mp4 klip2.mp4 ...   (ikut susunan c1, c2, ...)
set -e
cd "$(dirname "$0")"; mkdir -p bahan
i=1
for f in "$@"; do
  ffmpeg -v error -y -i "$f" -vf "scale=1080:1920:flags=lanczos,vidstabdetect=shakiness=7:accuracy=15:result=bahan/c$i.trf" -f null -
  ffmpeg -v error -y -i "$f" -vf "scale=1080:1920:flags=lanczos,vidstabtransform=input=bahan/c$i.trf:smoothing=30:zoom=6:optzoom=0:interpol=bicubic,unsharp=5:5:0.6" \
    -c:v libx264 -crf 14 -preset fast -c:a aac -b:a 192k "bahan/c$i.mp4"
  i=$((i+1))
done
