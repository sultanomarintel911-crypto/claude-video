#!/usr/bin/env python3
"""Video lirik 'Hajat' (Haida): latar plain, lirik bergulir dengan sorotan karaoke.

Guna:  python3 buat_lirik.py lagu.mp4 keluar.mp4
Masa setiap frasa diambil dari sari kata karaoke video asal (ketepatan ~0.3 s).
"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

SRC, OUT = sys.argv[1:3]
W, H, FPS = 1920, 1080, 24
DUR = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                            "-of", "csv=p=0", SRC], capture_output=True, text=True).stdout)

# (frasa, masa mula nyanyi) — setiap baris ialah senarai frasa
V = [
    [("Bisakah kau", 21.0), ("tempuh", 24.0)],
    [("Ranjau ini...", 26.5), ("yang pastinya", 30.5)],
    [("Jurang", 33.5), ("menghalang", 36.0)],
    [("Sanggupkah", 39.5), ("engkau", 41.3)],
    [("Susah payah", 43.0), ("bersamaku...", 45.5)],
    [("Janganlah", 49.0), ("pula", 50.0)],
    [("Nanti", 52.0), ("kau menyesali", 54.0)],
    [("Setelah", 58.0), ("melalui", 59.0)],
    [("Kusekadar", 63.5), ("mawar", 66.5)],
    [("Di dalaman...", 68.5), ("tak bererti", 73.0)],
    [("Budi", 75.5), ("yang dipandang", 78.0)],
    [("Rupa adalah", 82.0), ("diangankan", 85.0)],
    [("Setiap insan", 87.0)],
    [("Betapa jauh", 91.0), ("jarak", 94.5), ("kita berdua...", 96.0)],
    [("Janggal", 100.0), ("digandingkan...", 101.0)],
]
KORUS = [
    [("Pernahkah kau", 0.0), ("fikir", 2.0)],
    [("Suatu masa", 3.0), ("nanti", 4.5)],
    [("Sayangku", 5.5), ("apakan", 7.8), ("terjadi", 8.5)],
    [("Pasti gelora", 14.0), ("yang", 16.5), ("akan", 17.3)],
    [("Melanda....", 18.0), ("kita berdua", 21.5)],
    [("Akan karam...", 22.5), ("oh kasih", 27.0)],
    [("Sungguh", 31.5), ("kumengerti", 32.0)],
    [("Tulus benar", 35.5), ("oh kasihmu", 36.5)],
    [("Tak", 38.3), ("kusangsikan", 39.0)],
    [("Seputih", 41.0), ("hatiku", 42.0)],
    [("Itulah", 43.0), ("kasihmu", 44.0)],
    [("Dari dulu", 45.5), ("dan kini", 47.5)],
    [("Oh sayangku", 50.3), ("lupakanlah", 54.5)],
    [("Semua", 57.0), ("hajat untuk", 59.5)],
    [("Memiliki", 60.0), ("diriku ini", 62.0)],
    [("Tak sanggup", 64.0), ("rasanya", 65.5)],
    [("Dirimu", 66.5), ("dicerca", 67.5)],
    [("Maka retak", 68.5), ("kasih", 70.0)],
    [("Saudara...", 71.0), ("kita saling", 74.0)],
    [("Kasihi", 76.0), ("jadikanlah", 78.0)],
    [("Itu memori", 80.5), ("sayangku", 83.3)],
    [("Moga engkau", 85.0), ("tahu", 86.3)],
    [("Tidak semua...", 88.0), ("cinta bersatu", 90.0)],
]
# korus pertama bermula 112.0; ulangan pada 236.0 (masa dibetulkan per frasa)
K1 = [[(s, 112.0 + o) for s, o in ln] for ln in KORUS]
K2_ON = [236.0, 238.0, 239.5, 240.5, 242.0, 244.0, 245.0, 250.0, 252.5, 253.5, 254.0, 257.0,
         258.5, 263.0, 267.5, 268.0, 271.5, 272.5, 274.5, 275.0, 277.0, 278.0, 279.5, 280.5,
         282.0, 283.0, 286.3, 290.8, 293.5, 294.8, 295.8, 297.5, 300.3, 301.5, 302.8, 303.8,
         304.8, 306.3, 307.3, 310.3, 312.0, 314.8, 316.5, 319.3, 320.8, 322.8, 324.0, 326.3]
it = iter(K2_ON)
K2 = [[(s, next(it)) for s, _ in ln] for ln in KORUS]
SECTIONS = [(V + K1, 206.0), (K2, 330.0)]   # (baris, tamat bahagian)

BG = (14, 18, 30)
SUNG = (255, 246, 228)
FB = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
FN = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FL = "/usr/share/fonts/opentype/inter/InterDisplay-Light.otf"
_fc = {}
def font(p, s):
    k = (p, int(s))
    if k not in _fc: _fc[k] = ImageFont.truetype(p, int(s))
    return _fc[k]
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)

def draw_line(d, ln, y, size, alpha, t, current):
    f = font(FB, size)
    words = [s for s, _ in ln]
    sp = d.textlength(" ", font=f)
    ws = [d.textlength(s, font=f) for s in words]
    x = (W - (sum(ws) + sp * (len(ws) - 1))) / 2
    for (s, on), w in zip(ln, ws):
        k = clamp((t - on) / 0.3) if current else (1.0 if t > on else 0.0)
        a = alpha * (0.42 + 0.58 * k)
        d.text((x, y), s, font=f, fill=SUNG + (int(255 * a),), anchor="lm")
        x += w + sp

def lyric_layer(d, t):
    for lines, end in SECTIONS:
        st = [ln[0][1] for ln in lines]
        a_sec = ease((t - (st[0] - 1.2)) / 0.8) * (1 - ease((t - end) / 0.8))
        if a_sec <= 0: continue
        # kedudukan berterusan p
        p = 0.0
        for k in range(len(lines)):
            if t >= st[k] - 0.45: p = k
        k = int(p)
        if k + 1 < len(lines):
            p = k + ease((t - (st[k + 1] - 0.45)) / 0.45)
        for i in range(max(0, k - 2), min(len(lines), k + 4)):
            dist = i - p
            if abs(dist) > 2.2: continue
            ad = abs(dist)
            size = 92 - 34 * clamp(ad)
            alpha = a_sec * (1 - 0.4 * clamp(ad)) * (1 - clamp(ad - 1.2))
            draw_line(d, lines[i], H / 2 + dist * 120, size, alpha, t, current=(round(p) == i))

def card(d, t, t0, t1, big, small, tiny=None):
    a = ease((t - t0) / 1.0) * (1 - ease((t - (t1 - 1.0)) / 1.0))
    if a <= 0: return
    d.text((W / 2, H / 2 - 40), big, font=font(FN if big == "♪" else FB, 150), fill=SUNG + (int(255 * a),), anchor="mm")
    d.text((W / 2, H / 2 + 70), small, font=font(FL, 52), fill=SUNG + (int(200 * a),), anchor="mm")
    if tiny:
        d.text((W / 2, H / 2 + 140), tiny, font=font(FL, 30), fill=SUNG + (int(140 * a),), anchor="mm")

def frame(t):
    im = Image.new("RGBA", (W, H), BG + (255,))
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    card(d, t, 0.5, 19.0, "HAJAT", "Haida", "Lagu & Lirik: Saari Amri")
    card(d, t, 208.0, 234.0, "♪", "muzik", None)
    card(d, t, 331.0, DUR + 1.0, "HAJAT", "Haida", None)
    lyric_layer(d, t)
    im = Image.alpha_composite(im, L)
    a = 1 - ease((t - (DUR - 1.5)) / 1.5)
    if a < 1:
        im = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), im, a)
    return im.convert("RGB")

if __name__ == "__main__":
    if os.environ.get("PRATONTON"):
        for tt in map(float, os.environ["PRATONTON"].split(",")):
            frame(tt).save(os.path.join(os.path.dirname(OUT) or ".", f"p_{tt:06.2f}.jpg"), quality=88)
        sys.exit()
    n = int(DUR * FPS)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", SRC, "-map", "0:v", "-map", "1:a",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-tune", "stillimage",
                            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
                            "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for i in range(n):
        enc.stdin.write(frame(i / FPS).tobytes())
        if i % 1200 == 0: print(f"  {i}/{n}", flush=True)
    enc.stdin.close(); enc.wait()
    print("siap:", OUT)
