# The Grinds — reel "best coffee & best view"

9:16 · 1080×1920 · 30 fps · 20 s · lagu lo-fi asli 90 BPM (potongan tepat pada rentak).

## Susunan
| Beat | Babak | Teks |
|---|---|---|
| 0–6 | rumput & pokok → berjalan ke pantai (dipercepat 1.5×) | THE GRINDS · *coffee & a view* |
| 6–10 | bunga tapak kuda → kayu hanyut | |
| 10–14 | awan besar atas laut | THE BEST *view.* |
| 14–20 | kopi atas kayu hanyut → tolak masuk ke logo cawan | THE BEST *coffee.* |
| 20–24 | latte art di kaunter ungu | |
| 24–30 | kad penutup: logo + THE GRINDS · COFFEE & PIZZA | |

## Rupa
- **Stabilize**: vidstab 2 laluan (gegaran berkurang ~80%), `stabil.sh`
- **Grading**: `assets/eterna_kaya.cube`, filem pekat & vibrant: langit biru dalam, laut teal,
  hijau zamrud, oren/kuning dikawal (tak oren). Ditambah bloom highlight halus, vignette dan grain.
  LUT boleh diimport ke CapCut / VN / Premiere / DaVinci.
- **Logo**: `assets/logo_grinds.png`, dibina semula dari gambar kaunter (diluruskan, dibersihkan).

## Render semula
```
./stabil.sh <6 klip ikut susunan>      # -> bahan/c1..c6.mp4
cp gambar_latte.jpg bahan/latte_kaunter.jpg
python3 buat_lut_kaya.py               # (jika ubah grading)
python3 mix.py bahan/c4.mp4            # lagu + bunyi ombak -> out/mix.wav
python3 build.py                       # -> out/the_grinds_reel.mp4
```
Ubah masa/babak/teks dalam `timeline.json`.
