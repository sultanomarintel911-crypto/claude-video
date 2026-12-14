# The Grinds — reel "best coffee & best view"

9:16 · 1080×1920 · 30 fps · 26.8 s · lagu pilihan pengguna (`bahan/lagu.mp3`, mula 1:16.88, 161.4 BPM).
Potongan tepat pada rentak; 'drop' lagu jatuh pada beat 16 (bunga pantai).

## Susunan
| Beat | Babak | Teks |
|---|---|---|
| 0–16 | rumput & pokok → berjalan ke pantai (dipercepat 1.5×) | COFFEE TO GO · *a cup by the sea* |
| 16–24 | bunga tapak kuda → kayu hanyut (drop lagu) | |
| 24–32 | awan besar atas laut | *Dungun,* TERENGGANU |
| 32–44 | kopi atas kayu hanyut → close-up logo cawan | THE BEST *coffee.* |
| 44–52 | kopi gelas dalam kedai (orbit) | BREWED AT *The Grinds.* |
| 52–56 | barista di kaunter | |
| 56–60 | latte art di kaunter ungu | |
| 60–72 | kad penutup: logo syiling 3D (`logo3d.py`) + tajuk timbul THE GRINDS · COFFEE & PIZZA | |

Bahagian klip yang ada budak sengaja tidak digunakan (lihat `note` dalam `timeline.json`).

## Rupa
- **Stabilize**: vidstab 2 laluan (gegaran berkurang ~80%), `stabil.sh`
- **Grading**: `assets/eterna_kaya.cube`, filem pekat & vibrant: langit biru dalam, laut teal,
  hijau zamrud, oren/kuning dikawal (tak oren). Ditambah bloom highlight halus, vignette dan grain.
  LUT boleh diimport ke CapCut / VN / Premiere / DaVinci.
- **Shot kopi**: tambahan `assets/kopi.cube` (`buat_lut_kopi.py`): lebih terang, coklat susu jadi
  karamel pekat & menyelerakan, buih susu krim bersih; vignette lebih ringan.
- **Logo**: `assets/logo_grinds.png`, dibina semula dari gambar kaunter (diluruskan, dibersihkan).

## Render semula
```
./stabil.sh <6 klip ikut susunan>      # -> bahan/c1..c6.mp4
cp gambar_latte.jpg bahan/latte_kaunter.jpg
python3 buat_lut_kaya.py               # (jika ubah grading)
cp lagu.mp3 bahan/lagu.mp3             # (tanpa 'music' dalam timeline.json: python3 mix.py bahan/c4.mp4)
python3 build.py                       # -> out/the_grinds_reel.mp4
```
Ubah masa/babak/teks dalam `timeline.json`.
