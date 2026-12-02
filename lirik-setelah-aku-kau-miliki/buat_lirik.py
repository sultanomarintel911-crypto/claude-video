#!/usr/bin/env python3
"""Video lirik 'Setelah Aku Kau Miliki' (Shima): latar plain, lirik bergulir dengan sorotan karaoke.

Guna:  python3 buat_lirik.py lagu.mp4 keluar.mp4
Masa setiap frasa diambil dari sari kata karaoke video asal (ketepatan ~0.3 s).
"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

SRC, OUT = sys.argv[1:3]
W, H, FPS = 1920, 1080, 24
DUR = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                            "-of", "csv=p=0", SRC], capture_output=True, text=True).stdout)

# (baris, mula sorotan, tamat sorotan) — diambil dari sari kata karaoke video asal
RAW1 = [
    ("Mereka lihat kutersenyum", 9.5, 14.0),
    ("Gembira bagai tiada duka", 17.5, 22.0),
    ("Begitu indah di pandangan", 26.0, 30.5),
    ("Tapi hatiku", 34.5, 36.5),
    ("Keretakan bagai sinar", 37.0, 40.5),
    ("Purnama terang", 42.0, 44.5),
    ("Yang terbakar", 44.5, 47.0),
    ("Setelah aku kau miliki", 51.0, 55.0),
    ("Mana janjimu yang sejati?", 59.0, 63.0),
    ("Segala bagai kiambang", 67.0, 72.0),
    ("Zahirnya nampak", 75.5, 77.5),
    ("Berkembangan", 78.5, 81.0),
    ("Akar tak jejak di dasaran", 83.5, 88.0),
    ("Teguhkah cintamu itu", 89.5, 92.0),
    ("Jelmaan yang mendatang", 97.0, 100.5),
    ("Meragut menggoda", 101.5, 103.0),
    ("Membenam binasa cinta", 103.5, 106.5),
    ("Aku di genggaman", 108.0, 110.5),
    ("Engkau lepaskan", 114.0, 115.5),
    ("Kerna memburu khayalanmu", 116.0, 120.0),
    ("Yang menjanjikan", 120.5, 122.5),
    ("Rembulan keribaanmu", 125.0, 127.5),
    ("Engkau kehancuran", 129.0, 131.0),
]
RAW2 = [
    ("Jelmaan yang mendatang", 181.8, 185.0),
    ("Meragut menggoda", 186.0, 187.5),
    ("Membenam binasa cinta", 188.0, 190.5),
    ("Aku di genggaman", 192.5, 195.0),
    ("Engkau lepaskan", 198.5, 200.0),
    ("Kerna memburu khayalanmu", 200.5, 204.0),
    ("Yang menjanjikan", 205.0, 206.5),
    ("Rembulan keribaanmu", 209.5, 212.0),
    ("Engkau kehancuran", 213.5, 215.5),
    ("Tidak kumampu membencimu", 224.0, 228.0),
    ("Biarpun cuba kulepaskan", 232.0, 237.0),
    ("Tapi rantaimu mengunciku", 240.5, 245.0),
    ("Di kota cinta jelmaanmu", 248.5, 252.5),
    ("Tidak kurela dibinasa", 257.0, 261.0),
    ("Bersama khayalan itu", 262.5, 265.0),
]
def words(raw):
    """pecah baris kepada perkataan; masa setiap perkataan diselang ikut bilangan huruf"""
    out = []
    for text, a, b in raw:
        ws = text.split(); n = sum(len(w) for w in ws); acc = 0; ln = []
        for w in ws:
            ln.append((w, a + (b - a) * acc / n)); acc += len(w)
        out.append(ln)
    return out
SECTIONS = [(words(RAW1), 133.0), (words(RAW2), 267.5)]   # (baris, tamat bahagian)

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

def card(d, t, t0, t1, big, small, tiny=None, size=150):
    a = ease((t - t0) / 1.0) * (1 - ease((t - (t1 - 1.0)) / 1.0))
    if a <= 0: return
    d.text((W / 2, H / 2 - 40), big, font=font(FN if big == "♪" else FB, size), fill=SUNG + (int(255 * a),), anchor="mm")
    d.text((W / 2, H / 2 + 70), small, font=font(FL, 52), fill=SUNG + (int(200 * a),), anchor="mm")
    if tiny:
        d.text((W / 2, H / 2 + 140), tiny, font=font(FL, 30), fill=SUNG + (int(140 * a),), anchor="mm")

def frame(t):
    im = Image.new("RGBA", (W, H), BG + (255,))
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    card(d, t, 0.3, 8.2, "SETELAH AKU KAU MILIKI", "Shima", None, 104)
    card(d, t, 135.0, 180.5, "♪", "muzik", None)
    card(d, t, 268.0, DUR + 1.0, "SETELAH AKU KAU MILIKI", "Shima", None, 104)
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
