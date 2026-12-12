#!/usr/bin/env bash
# Bina semula kedua-dua versi. Perlu bahan/asal.mp4, bahan/lagu.mp3, bahan/percikan.mp3.
#   hari-pantai-kita.mp4       16:9, lagu + percikan sahaja (tanpa whoosh/hati/boom/detik/loceng)
#   hari-pantai-kita-9x16.mp4  9:16 TikTok, lagu + percikan + semua kesan bunyi
set -euo pipefail
cd "$(dirname "$0")"
pip install -q numpy scipy pillow "rembg[cpu]" >/dev/null
python3 mix.py               # out/mix.wav        (dengan kesan bunyi)
python3 mix.py --bersih      # out/mix_bersih.wav (tanpa kesan bunyi)
python3 masks.py             # topeng orang untuk teks di belakang orang
python3 render.py            # out/video.mp4
python3 render.py --portrait # out/video_9x16.mp4
enc() { ffmpeg -v error -y -i "$1" -i "$2" -map 0:v -map 1:a -c:v libx264 -preset slow -crf 23 -tune film -pix_fmt yuv420p \
        -c:a aac -b:a 192k -movflags +faststart -shortest "$3"; }
enc out/video.mp4      out/mix_bersih.wav hari-pantai-kita.mp4
enc out/video_9x16.mp4 out/mix.wav        hari-pantai-kita-9x16.mp4
ffmpeg -v error -y -ss 21.0 -i hari-pantai-kita.mp4 -frames:v 1 -q:v 3 poster.jpg
echo "siap: hari-pantai-kita.mp4, hari-pantai-kita-9x16.mp4"
