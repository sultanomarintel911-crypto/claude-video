#!/usr/bin/env bash
# Bina semula video penuh: muzik -> gambar -> gabung. Letak video asal di bahan/asal.mp4 dahulu.
set -euo pipefail
cd "$(dirname "$0")"
pip install -q numpy scipy pillow >/dev/null
python3 mix.py
python3 render.py
ffmpeg -v error -y -i out/video.mp4 -i out/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k \
  -movflags +faststart -shortest hari-pantai-kita.mp4
ffmpeg -v error -y -ss 22.9 -i hari-pantai-kita.mp4 -frames:v 1 -q:v 3 poster.jpg
echo "siap: hari-pantai-kita.mp4"
