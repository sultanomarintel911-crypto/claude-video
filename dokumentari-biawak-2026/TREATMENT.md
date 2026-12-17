# Dokumentari pendek: "GUARDIAN OF THE BREAKWATER": The Asian Water Monitor of Pantai Dungun

- **Status:** siap. Video: `Guardian_of_the_Breakwater.mp4` (master, 145 MB) dan `Guardian_of_the_Breakwater_share.mp4` (41 MB). Kedua-duanya tidak disimpan dalam git; bina semula dengan `python3 build.py`.
- **Format:** 16:9, 1920×1080, 30 fps, bar sinema 2.39:1. Video pendek: sasaran 40–50 s (ikut lagu).
- **Bahasa teks:** Inggeris, gaya profesional.
- **Lokasi:** Pantai Dungun, Terengganu, Malaysia.
- **Bahan:** 4 klip X-T3, 1280×720 25 fps (DSCF9467–9470), ≈ 62 s mentah. Klip tidak disimpan dalam repo.
- **Gajet:** FUJIFILM X-T3 · FUJINON XC50-230mm F4.5-6.7 OIS II.
- **Subjek:** biawak air (*Varanus salvator*) di benteng batu pemecah ombak.

## Gred warna (gaya dokumentari alam semula jadi)

Rujukan: rupa dokumentari alam semula jadi. Hanya rupanya yang diikut; logo dan bingkai kuning jenama tidak digunakan.

- Bayang condong ke teal, tona tengah hangat (dagu dan sisik biawak jadi jingga keemasan), sorotan dikekalkan neutral supaya buih ombak kekal putih.
- Bahagian gelap diangkat (lengkung bermula 0.03, gamma 1.05) supaya batu dan sisik tidak tenggelam.
- Lengkung S yang lembut, saturasi +22%, vibrance berat ke biru (laut jadi teal).
- Unsharp ringan (bahan 720p dinaikkan ke 1080p), vignette sangat lembut, butiran filem halus.
- Rantaian penuh ffmpeg: `gred.txt`. Pratonton: `pratonton/gred_sebelum_selepas.jpg`.

## Senarai syot

Masa sumber dalam saat. Masa sebenar setiap syot akan dipotong ikut rentak lagu.

| # | Klip | Sumber | Syot dan gerakan | Teks |
|---|---|---|---|---|
| 1 | 9469 | 8.0–10.5 | **Cold open:** ombak pecah ke atas batu, gerak perlahan 50%, zum masuk 1.00→1.12 | (bunyi ombak sahaja) |
| 2 | 9467 | 0.0–6.0 | **Syot penetapan (wide):** biawak meniti benteng, ombak di belakang. Zum masuk perlahan | Pantai Dungun · TERENGGANU, MALAYSIA |
| 3 | 9469 | 11.0–13.5 | **Kad tajuk:** biawak di celah batu, tajuk di ruang laut | A SHORT DOCUMENTARY / GUARDIAN OF THE BREAKWATER / The Asian Water Monitor of Pantai Dungun |
| 4 | 9468 | 0.0–7.0 | **Low angle, profil:** zum perlahan 1.00→1.25 ke arah kepala | |
| 5 | 9470 | 0.0–1.8 | **Close-up lidah menjulur:** gerak perlahan 40%, *punch-in* ke kepala | Asian Water Monitor · *Varanus salvator* |
| 6 | 9469 | 2.5–7.5 | Biawak memanjat batu sambil ombak memecah | |
| 7 | 9467 | 14.0–18.0 | Low angle di permatang batu, buih ombak di belakang. Zum masuk perlahan | |
| 8 | 9470 | 2.0–7.5 | **Tracking:** kerangka ikut biawak melepasi kayu hanyut (pan + zum digital) | |
| 9 | 9468 | 8.0–14.0 | Profil tenang, zum keluar perlahan | SHOT ON / FUJIFILM X-T3 / FUJINON XC50-230mm F4.5-6.7 OIS II |
| 10 | 9470 | 7.5–10.0 | **Penutup:** biawak keluar kerangka, tinggal kayu hanyut kosong, pudar ke hitam | Kad akhir: GUARDIAN OF THE BREAKWATER · Pantai Dungun, Terengganu |

- Klip 9467 selepas 19.5 s tidak digunakan kerana ada kerusi plastik dalam kerangka.
- Teks bawah (lokasi, spesies, gajet) di kiri bawah dengan kecerunan gelap lembut (`aset/grad_low.png`). Tajuk di ruang laut dengan kecerunan atas (`aset/grad_top.png`).
- Zum digital dihadkan ≤ 1.3× kerana bahan sumber 720p.
- Lebur silang pendek (8–12 bingkai) antara babak. Potongan keras jatuh pada rentak utama lagu.

## Bunyi

- **Lagu:** *Water Under the Ice*, 80 BPM. Video bermula pada 15.114 s lagu (tiga bar sebelum rentak masuk pada 24.102 s), jadi rentak masuk jatuh tepat pada kad tajuk (8.99 s video). Pada 48.089 s (hujung frasa 8 bar) lagu bersambung ke frasa outro pada 156.085 s dengan lebur silang 0.4 s, jadi lagu tamat dengan outronya sendiri.
- **Narasi:** suara Inggeris 44.8 s, mula pada 0.8 s. Setiap ayat jatuh pada syot yang sepadan (ombak, tajuk, close-up lidah, kad akhir). Lagu turun automatik bila narasi bercakap (sidechain).
- **Ombak:** bunyi asal klip DSCF9469, lebih kuat pada pembukaan dan perlahan selepas itu.
- **Kekuatan bunyi:** −14.4 LUFS, puncak −1.5 dBFS.

## Binaan

`python3 build.py` melukis lapisan teks (PIL), me-render setiap babak sebagai satu fail, menyambungnya dengan concat `-c copy`, kemudian menambah bunyi. `--only s03,s05` me-render babak tertentu sahaja; `--audio` hanya mengadun semula bunyi. Bahan sumber dibaca dari `../bahan/biawak/` (tidak disimpan dalam git).
