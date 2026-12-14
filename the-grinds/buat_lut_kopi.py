#!/usr/bin/env python3
"""LUT tambahan "Kopi Menyelerakan": dipakai SELEPAS eterna_kaya.cube pada shot kopi.

  - dedahan naik sedikit (tona tengah lebih cerah, highlight dilindungi), jadi shot tak gelap
  - tona coklat/karamel (kopi susu) lebih pekat & hangat, ditarik ke karamel (bukan oren)
  - buih susu/putih jadi krim bersih
  - warna lain (biru laut, langit) hampir tak berubah

Jalankan:  python3 the-grinds/buat_lut_kopi.py  ->  the-grinds/assets/kopi.cube
"""
import os

import numpy as np

from buat_lut_kaya import bump, hsv2rgb, rgb2hsv

N = 33
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "kopi.cube")


def smooth(x, a, b):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def grade(c):
    h, s, v = rgb2hsv(c)
    # dedahan: angkat tona tengah, lindungi highlight
    v = v + 0.16 * v * (1 - v) * 2.2
    v = np.minimum(v, 1.0)
    # tona kopi: hue 15-50, saturasi rendah-sederhana
    w = bump(h, 32, 26) * smooth(s, 0.05, 0.18) * smooth(v, 0.12, 0.3)
    s = np.clip(s * (1 + 0.48 * w), 0, 1)
    h = h + (33 - h) * 0.35 * w           # tarik ke karamel
    v = v * (1 + 0.03 * w)
    c = hsv2rgb(h, s, v)
    # putih/buih jadi krim bersih
    y = c @ np.array([0.2126, 0.7152, 0.0722])
    cream = (smooth(y, 0.7, 0.95) * (1 - smooth(s, 0.08, 0.2)))[..., None]
    c = c + cream * np.array([0.012, 0.004, -0.012])
    return np.clip(c, 0, 1)


def main():
    g = np.linspace(0, 1, N)
    b, gg, r = np.meshgrid(g, g, g, indexing="ij")
    out = grade(np.stack([r, gg, b], -1).reshape(-1, 3))
    with open(OUT, "w") as f:
        f.write(f'TITLE "Kopi Menyelerakan"\nLUT_3D_SIZE {N}\n\n')
        np.savetxt(f, out, fmt="%.6f")
    print("LUT:", OUT)


if __name__ == "__main__":
    main()
