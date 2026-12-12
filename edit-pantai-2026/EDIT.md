# Abi, Umi, Abang, Adik — suntingan sinematik (22.75 s, 1920×1080, 48 fps)

Sumber: video lukisan keluarga di pantai (30 s, 1280×720, 7 babak dengan lebur silang asal).
Hasil: `hari-pantai-kita.mp4` (16:9) · `hari-pantai-kita-9x16.mp4` (9:16 TikTok) · poster `poster.jpg` · bina semula dengan `./build.sh`
(perlu `bahan/asal.mp4`, `bahan/lagu.mp3`, `bahan/percikan.mp3`; folder `bahan/` tidak dimasukkan ke git).

## Momen terbaik yang dipilih
| Output | Babak | Sumber | Nota |
|---|---|---|---|
| 0.00–3.41 | Tiba di pantai | 0.30–3.95 | pudar masuk dari hitam |
| 3.41–5.69 | Layang-layang | 5.90–8.10 | gerak perlahan, bingkai diadun |
| 5.69–9.10 | Istana pasir | 8.95–12.95 | |
| 9.10–13.65 | Umi suap Adik | 14.00–17.85 | **kejutan 1**: zum masuk + speed ramp 0.35× + hati pop |
| 13.65–15.93 | Kejar ombak | 18.75–21.30 | **kejutan 2**: senyap ½ ketukan → lagu "meletup" + kilat + tumbukan zum + glitch RGB + percikan air |
| 15.93–19.34 | Selfie matahari terbenam | 26.00–29.98 | kiraan undur 3·2·1 |
| 19.34–22.75 | Penutup | bingkai terakhir | **kejutan 3**: rana kamera → polaroid "Abi, Umi, Abang, Adik" |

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
- **Audio**: audio asal dibisukan. `mix.py` menggunakan lagu "Above and Beyond" (Silent Partner, YouTube Audio Library)
  pada 105.5 BPM, dari saat 77.64 (awal breakdown). Bahagian lembut lagu mengiringi babak awal, bahagian yang membina naik
  mengiringi babak suap, dan lagu meletup tepat pada babak kejar ombak (saat 91.29 dalam lagu). Semua potongan jatuh pada ketukan.
  "Splashing Water" (YouTube Audio Library) dipakai sebagai bunyi ombak latar dan percikan semasa kejar ombak. Kesan bunyi lain
  (whoosh, kilauan, hati, boom, detik kiraan, rana, loceng) disintesis. Sebelum memuat naik ke platform awam, semak syarat lesen
  kedua-dua trek dalam YouTube Audio Library.

## Versi 9:16 (TikTok)
`render.py --portrait` → 1080×1920. Video penuh dalam panel 1080×608 di tengah (y 640), jadi tiada orang dipotong. Latar
atas dan bawah ialah potongan tengah babak yang dikaburkan. Perkataan gergasi duduk di atas panel, dan bahagian bawahnya
terlindung di belakang kepala (susun atur `GROUPS_P` dalam `timeline.py`). Kiraan 3·2·1 dan polaroid dibesarkan,
dan teks dijauhkan dari zon butang TikTok.

## Audio setiap versi
- 16:9: `mix.py --bersih`, iaitu lagu + percikan air + kilauan + klik rana sahaja.
- 9:16: `mix.py`, iaitu lagu + percikan air + semua kesan bunyi.

## Fon (SIL OFL 1.1, lesen dalam `fonts/`)
Playfair Display, Anton, Montserrat, Caveat, Fraunces (Google Fonts).
