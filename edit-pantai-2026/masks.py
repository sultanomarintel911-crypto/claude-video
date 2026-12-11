#!/usr/bin/env python3
"""Topeng orang (segmentasi) untuk setiap bingkai sumber yang dipakai -> out/masks.npy (640x360, uint8).

Teks besar diletak di belakang orang: kanvas -> teks "belakang" -> orang ditampal semula ikut topeng -> teks depan.
Model: rembg u2net_human_seg (pip install "rembg[cpu]"; model dimuat turun automatik kali pertama).
Topeng dilicinkan merentas masa (±2 bingkai) supaya tepi tidak berkelip pada tekstur lukisan.
"""
import os, subprocess
import numpy as np
from PIL import Image
from rembg import new_session, remove
import timeline as T

D = os.path.dirname(os.path.abspath(__file__))
SW, SH, SFPS, MW, MH = 1280, 720, 24, 640, 360

raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(D, 'bahan', 'asal.mp4'), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                     capture_output=True, check=True).stdout
frames = np.frombuffer(raw, np.uint8).reshape(-1, SH, SW, 3)
need = sorted({i for c in T.CLIPS for i in range(int(c['src'][0] * SFPS) - 3, int(c['src'][1] * SFPS) + 4) if 0 <= i < len(frames)})
sess = new_session('u2net_human_seg')
masks = np.zeros((len(frames), MH, MW), np.uint8)
for n, i in enumerate(need):
    m = remove(Image.fromarray(frames[i]), session=sess, only_mask=True)
    masks[i] = np.asarray(m.resize((MW, MH), Image.BILINEAR))
    if n % 50 == 0: print(f'{n}/{len(need)}', flush=True)
sm = masks.astype(np.float32)
out = sm.copy()
for i in need:                                   # purata masa berwajaran 1-2-3-2-1
    ks = [(j, w) for j, w in zip(range(i - 2, i + 3), (1, 2, 3, 2, 1)) if j in set(need)]
    out[i] = sum(sm[j] * w for j, w in ks) / sum(w for _, w in ks)
np.save(os.path.join(D, 'out', 'masks.npy'), out.astype(np.uint8))
print('siap out/masks.npy', len(need), 'bingkai')
