# Hari Pantai Kita — suntingan sinematik (25 s, 1920×1080, 48 fps)

Sumber: video lukisan keluarga di pantai (30 s, 1280×720, 7 babak dengan lebur silang asal).
Hasil: `hari-pantai-kita.mp4` · poster `poster.jpg` · bina semula dengan `./build.sh`.

## Momen terbaik yang dipilih
| Output | Babak | Sumber | Nota |
|---|---|---|---|
| 0.00–3.75 | Tiba di pantai | 0.30–3.95 | pudar masuk dari hitam |
| 3.75–6.25 | Layang-layang | 5.90–8.10 | gerak perlahan, bingkai diadun |
| 6.25–10.00 | Istana pasir | 8.95–12.95 | |
| 10.00–15.00 | Mama suap adik | 14.00–17.85 | **kejutan 1**: zum masuk + speed ramp 0.35× + hati pop |
| 15.00–17.50 | Kejar ombak | 18.75–21.30 | **kejutan 2**: senyap 0.3 s → kilat + tumbukan zum + glitch RGB + muzik "drop" |
| 17.50–21.25 | Selfie matahari terbenam | 26.00–29.98 | kiraan undur 3·2·1 |
| 21.25–25.00 | Penutup | bingkai terakhir | **kejutan 3**: rana kamera → polaroid |

Dibuang: babak layang-layang kedua (ulang) dan semua lebur silang asal (bayang berganda).

## Teknik
- **Gred warna** (`render.py: grade`): ketepuan diturunkan, lengkung-S filem, bayang teal + sorotan oren,
  hitam "matte", halasi pada sorotan, vignet, butiran filem; babak matahari terbenam lebih keemasan.
- **Gerakan**: semua gerakan kamera, lebur silang dan teks guna easing (sine/cubic/smootherstep in-out).
  Output 48 fps supaya Ken Burns licin. Bingkai penuh 16:9 (tiada jalur letterbox); zum dihadkan ≤ 1.07
  dan disemat ke atas supaya kepala dan kaki tidak terpotong.
- **Kapsyen**: tipografi kinetik ikut rujukan. Huruf muncul satu demi satu dalam tiga lapis: serif italic putih
  (Playfair Display), huruf sempit gergasi merah/krim (Anton) dan sans tebal (Montserrat).
  Perkataan gergasi diletak **di belakang orang**: `masks.py` menjana topeng orang setiap bingkai (rembg
  `u2net_human_seg`, dilicinkan merentas masa), dan `render.py` melukis teks, kemudian menampal semula orang di atasnya.
- **Audio**: audio asal dibisukan. `mix.py` mensintesis lagu asli 96 BPM (C–G–Am–F): ukulele, kotak muzik, pad,
  bass dan dram ringan, serta whoosh, riser, boom, "bloop" hati, detik kiraan dan klik rana. Semua potongan jatuh pada ketukan.

## Fon (SIL OFL 1.1, lesen dalam `fonts/`)
Playfair Display, Anton, Montserrat, Caveat, Fraunces (Google Fonts).
