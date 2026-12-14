#!/usr/bin/env python3
"""LUT "Eterna Kaya": rupa filem yang pekat & vibrant, tapi TAK oren.

Beza dengan vlog-filem/eterna_lembut.cube (yang pudar/matte):
  - kontras filem S-curve sederhana, hitam dalam (angkat sangat sikit), highlight digulung lembut
  - saturasi naik (vibrance: warna pudar naik lebih banyak, warna dah tepu tak 'pecah')
  - "ketumpatan filem": warna tepu digelapkan sedikit -> warna nampak pekat, bukan neon
  - langit/laut biru lebih dalam ke arah teal, hijau ke arah zamrud
  - oren & kuning dikawal (tak naik sangat) supaya kulit/kopi kekal natural
  - bayang teal-biru, highlight krim neutral

Jalankan:  python3 the-grinds/buat_lut_kaya.py  ->  the-grinds/assets/eterna_kaya.cube
"""
import os

import numpy as np

N = 33
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "eterna_kaya.cube")


def rgb2hsv(c):
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    mx, mn = c.max(-1), c.min(-1)
    d = mx - mn
    h = np.zeros_like(mx)
    m = d > 1e-9
    rm = m & (mx == r)
    gm = m & (mx == g) & ~rm
    bm = m & ~rm & ~gm
    h[rm] = ((g - b)[rm] / d[rm]) % 6
    h[gm] = (b - r)[gm] / d[gm] + 2
    h[bm] = (r - g)[bm] / d[bm] + 4
    s = np.where(mx > 1e-9, d / np.maximum(mx, 1e-9), 0)
    return h * 60, s, mx


def hsv2rgb(h, s, v):
    h = (h % 360) / 60
    i = np.floor(h).astype(int) % 6
    f = h - np.floor(h)
    p, q, t = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
    out = np.stack([np.choose(i, [v, q, p, p, t, v]),
                    np.choose(i, [t, v, v, q, p, p]),
                    np.choose(i, [p, p, t, v, v, q])], -1)
    return out


def bump(h, c, w):
    d = (h - c + 180) % 360 - 180
    return np.exp(-0.5 * (d / (w * 0.6)) ** 2)


def tone(x):
    # S-curve filem: kontras tengah ~1.15, kaki & bahu lembut
    k = 6.5
    s = 1 / (1 + np.exp(-k * (x - 0.47)))
    s0, s1 = 1 / (1 + np.exp(k * 0.47)), 1 / (1 + np.exp(-k * 0.53))
    s = (s - s0) / (s1 - s0)
    s = 0.72 * s + 0.28 * x          # campur dengan linear supaya tak terlalu keras
    return 0.012 + 0.968 * s          # hitam dalam (angkat sikit), putih bergulung


def grade(c):
    y = c @ np.array([0.2126, 0.7152, 0.0722])
    yt = tone(y)
    m = np.clip(y / 0.2, 0, 1)[..., None]
    sc = np.minimum(2.0, (yt + 1e-4) / (y + 1e-4))[..., None]
    c = np.clip(m * c * sc + (1 - m) * (c + (yt - y)[..., None]), 0, 1)

    h, s, v = rgb2hsv(c)
    w_or, w_ye = bump(h, 30, 22), bump(h, 56, 14)
    w_gr, w_bl, w_rd = bump(h, 115, 50), bump(h, 205, 40), bump(h, 350, 25)
    w_pu = bump(h, 285, 35)
    sat = 1.06 + 0.38 * (1 - s) ** 1.5             # vibrance
    sat *= 1 + 0.22 * w_bl + 0.14 * w_gr + 0.08 * w_rd + 0.10 * w_pu
    sat *= 1 - 0.14 * w_or - 0.10 * w_ye          # kawal oren/kuning
    sat *= 1 - 0.15 * np.clip((v - 0.85) / 0.15, 0, 1)   # highlight tak menyala
    sat *= 0.55 + 0.45 * np.clip(v / 0.25, 0, 1)         # bayang sangat gelap kekal bersih
    h = h - 3 * w_or + 10 * w_gr - 8 * w_bl
    s = np.clip(s * sat, 0, 1)
    v = v * (1 - 0.30 * s ** 1.2 * np.clip(v, 0, 1)) * (1 - 0.10 * w_bl * s)      # ketumpatan filem
    c = hsv2rgb(h, s, v)

    y = c @ np.array([0.2126, 0.7152, 0.0722])
    k = (1 - 0.5 * s)[..., None]
    sh = ((1 - y) ** 2.6)[..., None] * k
    hi = (y ** 3)[..., None] * k
    c = c + sh * np.array([-0.018, 0.006, 0.020]) + hi * np.array([0.010, 0.006, -0.008])
    return np.clip(c, 0, 1)


def main():
    g = np.linspace(0, 1, N)
    b, gg, r = np.meshgrid(g, g, g, indexing="ij")    # r paling laju
    out = grade(np.stack([r, gg, b], -1).reshape(-1, 3))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        f.write(f'TITLE "Eterna Kaya"\nLUT_3D_SIZE {N}\n\n')
        np.savetxt(f, out, fmt="%.6f")
    print("LUT:", OUT)


if __name__ == "__main__":
    main()
