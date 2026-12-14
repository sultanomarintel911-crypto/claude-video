# Vlog Filem — edit ringkas + grading Eterna (tak oren)

Gaya: video menegak 9:16, potongan terus ~1.2 s setiap babak, tajuk serif berjarak
lebar di atas tengah + subtajuk italik, muzik latar.

## Grading
`eterna_lembut.cube` — LUT 3D gaya filem sinema Fujifilm Eterna:
kontras lembut, hitam matte, warna pudar, bayang sedikit teal, highlight neutral.
Oren & kuning sengaja dikurangkan supaya **tak jadi oren sangat**.
LUT ini juga boleh diimport terus ke CapCut / VN / Premiere / DaVinci.
Ubah rupa: sunting `buat_lut.py`, kemudian `python3 vlog-filem/buat_lut.py`.

## Cara render
1. Letak klip/gambar dalam `vlog-filem/bahan/` (susunan ikut nama: 01.mp4, 02.mp4, ...).
2. Jalankan:
   ```
   python3 vlog-filem/edit.py --tajuk "ITALY" --subtajuk "Lake Como" --muzik lagu.mp3
   ```
   Pilihan: `--durasi 1.2`, `--mula 0.5`, `--tajuk-saat 3.6`, `--tanpa-grading`, `--out x.mp4`.
