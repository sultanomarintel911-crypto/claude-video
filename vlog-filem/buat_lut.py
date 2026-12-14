#!/usr/bin/env python3
"""Jana LUT 3D gaya "Eterna" (filem sinema Fujifilm) — versi TIDAK oren.

Ciri rupa:
  - kontras lembut: hitam diangkat sedikit, highlight digulung lembut (tak pecah)
  - warna pudar/matte: saturasi dikurangkan, warna terang lebih dikurangkan
  - bayang sedikit teal-biru, highlight hampir neutral (bukan oren/kuning)
  - oren & kuning ditarik balik supaya kulit/bangunan tak jadi "oren sangat"
  - hijau jadi zaitun-sejuk, biru langit jadi sedikit cyan & lembut

Jalankan:  python3 vlog-filem/buat_lut.py
Hasil:     vlog-filem/eterna_lembut.cube  (boleh guna dalam CapCut / VN / Premiere / DaVinci)
"""
import colorsys
import os

import numpy as np

N = 33
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "eterna_lembut.cube")


def tone(x):
    """Lengkung filem lembut: angkat hitam, gulung highlight, kontras tengah rendah."""
    black, white = 0.04, 0.975
    # S-curve lembut sekitar 0.5 (kontras tengah ~0.92)
    s = x + 0.06 * np.sin(2 * np.pi * x) * -0.5  # kurangkan kontras sedikit di tengah
    # shoulder: gulung highlight
    s = np.where(s > 0.75, 0.75 + (s - 0.75) * (1 - 0.22 * (s - 0.75) / 0.25), s)
    s = np.clip(s, 0, 1) ** 0.94  # tengah cerah sikit
    return black + (white - black) * s


def bump(hd, centre, width):
    """Pemberat licin (0..1) untuk julat hue sekitar `centre` darjah."""
    d = (hd - centre + 180) % 360 - 180
    return float(np.exp(-0.5 * (d / (width * 0.6)) ** 2))


def grade(rgb):
    r, g, b = rgb
    # 1) lengkung ton pada luma, kekalkan nisbah warna
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    yt = tone(y)
    scale = min(1.6, (yt + 1e-4) / (y + 1e-4))
    # dekat hitam: angkat secara tambah (jadi kelabu matte, tak membesarkan warna);
    # tona tengah/atas: separuh darab supaya warna kekal
    m = 0.5 * min(1.0, y / 0.25)
    r, g, b = [float(np.clip(m * c * scale + (1 - m) * (c + yt - y), 0, 1)) for c in (r, g, b)]

    # 2) HSV: saturasi & anjakan hue ikut julat warna (pemberat licin, tiada sempadan keras)
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    hd = h * 360
    w_or = bump(hd, 32, 20)   # oren
    w_ye = bump(hd, 58, 14)   # kuning
    w_gr = bump(hd, 115, 45)  # hijau
    w_bl = bump(hd, 210, 35)  # biru / cyan
    sat = 0.84                                  # pudar keseluruhan
    sat *= 1 - 0.22 * s                         # warna terlalu tepu dipudarkan lagi
    sat *= 1 - 0.18 * max(0.0, v - 0.7) / 0.3   # highlight kurang tepu
    sat *= 0.35 + 0.65 * min(1.0, v / 0.4) ** 1.5  # bayang gelap hampir kelabu (sorok bunyi warna)
    sat *= 1 - 0.20 * w_or - 0.15 * w_ye - 0.20 * w_gr - 0.12 * w_bl
    hd += -2.5 * w_or + 6 * w_gr - 5 * w_bl
    s = min(1.0, s * sat)
    r, g, b = colorsys.hsv_to_rgb((hd % 360) / 360, s, v)

    # 3) split-tone: bayang teal (hijau+biru), highlight neutral; kurang pada warna tepu
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    k = 1 - 0.6 * s
    sh = (1 - y) ** 2.5 * k
    hi = y ** 2.5 * k
    r += -0.008 * sh + 0.004 * hi
    g += 0.006 * sh + 0.002 * hi
    b += 0.008 * sh - 0.006 * hi
    return [min(1.0, max(0.0, c)) for c in (r, g, b)]


def main():
    lines = ['TITLE "Eterna Lembut (tak oren)"', f"LUT_3D_SIZE {N}", ""]
    for bi in range(N):
        for gi in range(N):
            for ri in range(N):
                out = grade([ri / (N - 1), gi / (N - 1), bi / (N - 1)])
                lines.append("%.6f %.6f %.6f" % tuple(out))
    with open(OUT, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("LUT disimpan:", OUT)


if __name__ == "__main__":
    main()
