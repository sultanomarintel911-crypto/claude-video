#!/usr/bin/env python3
"""Jemputan Ucapan Guru Besar, Majlis Akhir Tahun Pengawas 2026: gabung dua klip (helikopter mendarat + Guru Besar keluar)
dengan pembukaan HUD sinematik, gred warna, lower third dan kad penutup.

Guna:  python3 buat.py klip_helikopter.mp4 klip_tokoh.mp4 keluar.mp4
Keperluan: ffmpeg, numpy, Pillow.
"""
import math, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

A_PATH, B_PATH, OUT = sys.argv[1:4]
W, H, FPS = 1920, 1080, 24
SR = 48000

# ---------- garis masa (saat) ----------
T_A = 4.2                       # klip A mula (di belakang tajuk)
DUR_A = 15.083
XF = 0.5                        # peralihan A -> B
T_B = T_A + DUR_A - XF
DUR_B = 15.083
T_END = T_B + DUR_B             # kad penutup bermula (bingkai akhir B dibekukan)
TOTAL = T_END + 4.0
NF = int(round(TOTAL * FPS))

GOLD = (232, 190, 98)
CYAN = (120, 225, 255)
WHITE = (245, 245, 240)
FD = "/usr/share/fonts/opentype/inter/"
FM = "/usr/share/fonts/truetype/jetbrains-mono/"
def font(p, s): return ImageFont.truetype(p, s)
F_TITLE = font(FD + "InterDisplay-Black.otf", 150)
F_SUB = font(FD + "InterDisplay-Light.otf", 44)
F_CNT = font(FD + "InterDisplay-Black.otf", 420)
F_LT1 = font(FD + "InterDisplay-ExtraBold.otf", 58)
F_LT2 = font(FD + "InterDisplay-Light.otf", 30)
F_MONO = font(FM + "JetBrainsMono-Medium.ttf", 24)
F_MONO_S = font(FM + "JetBrainsMono-Regular.ttf", 18)
F_MONO_B = font(FM + "JetBrainsMono-Bold.ttf", 34)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp(x); return x * x * (3 - 2 * x)
def seg(t, a, b): return clamp((t - a) / (b - a))

# ---------- baca klip ----------
def read_frames(path):
    # skala ke lebar 1920 (tinggi 1097), potong tengah ke 1080
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-vf",
           f"scale={W}:-2:flags=lanczos,crop={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)

print("membaca klip…")
FA, FB = read_frames(A_PATH), read_frames(B_PATH)

# ---------- gred warna ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
VIG = (1 - 0.42 * np.clip(r - 0.45, 0, 1) ** 1.6)[..., None].astype(np.float32)
rng = np.random.default_rng(7)

def grade(f):
    x = f.astype(np.float32) / 255.0
    lum = x.mean(axis=2, keepdims=True)
    # bayang teal, sorotan keemasan
    x = x + (1 - lum) * np.array([-0.03, 0.01, 0.035]) * 1.0 + lum * np.array([0.04, 0.012, -0.03])
    x = (x - 0.5) * 1.12 + 0.5                      # kontras
    x = lum + (x - lum) * 1.08                      # saturasi
    x = x * VIG
    return np.clip(x * 255, 0, 255)

def grain(img, amt=5.0):
    g = rng.normal(0, amt, (H // 2, W // 2, 1)).astype(np.float32)
    g = np.repeat(np.repeat(g, 2, 0), 2, 1)
    return img + g

def push(f, s, cx=0.5, cy=0.5):
    """zoom ke dalam sebanyak s (>=1)"""
    if s <= 1.0005: return f
    im = Image.fromarray(f)
    w, h = W / s, H / s
    x0, y0 = (W - w) * cx, (H - h) * cy
    return np.asarray(im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h)))

def chroma(img, d):
    if d < 1: return img
    d = int(d); out = img.copy()
    out[:, d:, 0] = img[:, :-d, 0]; out[:, :-d, 2] = img[:, d:, 2]
    return out

# ---------- utiliti teks ----------
def text_layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))

def draw_tracked(d, xy, s, f, fill, track=0, anchor="mm"):
    widths = [d.textlength(c, font=f) for c in s]
    total = sum(widths) + track * (len(s) - 1)
    x, y = xy
    if anchor[0] == "m": x -= total / 2
    for c, w in zip(s, widths):
        d.text((x, y), c, font=f, fill=fill, anchor="l" + anchor[1])
        x += w + track
    return total

def glow(layer, rad=14, k=1.0):
    g = layer.filter(ImageFilter.GaussianBlur(rad))
    if k != 1.0:
        a = np.asarray(g).astype(np.float32); a[..., 3] *= k
        g = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    out = Image.alpha_composite(g, layer)
    return out

def over(base, layer):
    a = np.asarray(layer).astype(np.float32)
    al = a[..., 3:4] / 255.0
    return base * (1 - al) + a[..., :3] * al

def add(base, layer, k=1.0):
    a = np.asarray(layer).astype(np.float32)
    return base + a[..., :3] * (a[..., 3:4] / 255.0) * k

def typed(s, p): return s[: int(len(s) * clamp(p))]

# ---------- babak 1: pembukaan HUD (0 – 4.2 s) ----------
HUD_LINES = ["SK SULTAN OMAR · DUNGUN, TERENGGANU",
             "04°45'N  103°25'E",
             "MAJLIS AKHIR TAHUN PENGAWAS 2026",
             "ACARA SETERUSNYA: UCAPAN GURU BESAR"]

def hud_intro(t):
    img = np.zeros((H, W, 3), np.float32)
    # latar: grid samar + gelap berwarna
    img[:] = (6, 10, 16)
    L = text_layer(); d = ImageDraw.Draw(L)
    on = ease_out(seg(t, 0.0, 0.5))
    # garis imbas mendatar membuka bingkai
    half = int(W / 2 * ease_out(seg(t, 0.0, 0.55)))
    a = int(255 * (1 - seg(t, 0.55, 1.1)))
    if a > 0:
        d.rectangle([W / 2 - half, H / 2 - 1, W / 2 + half, H / 2 + 1], fill=CYAN + (a,))
    ga = int(26 * on)
    for gx in range(0, W, 80): d.line([(gx, 0), (gx, H)], fill=CYAN + (ga,))
    for gy in range(0, H, 80): d.line([(0, gy), (W, gy)], fill=CYAN + (ga,))
    # kurungan sudut
    c = int(255 * ease_out(seg(t, 0.4, 0.8)))
    m, k = 70, 60
    for (x, y, sx, sy) in [(m, m, 1, 1), (W - m, m, -1, 1), (m, H - m, 1, -1), (W - m, H - m, -1, -1)]:
        d.line([(x, y), (x + sx * k, y)], fill=CYAN + (c,), width=3)
        d.line([(x, y), (x, y + sy * k)], fill=CYAN + (c,), width=3)
    # teks bertaip kiri atas
    for i, s in enumerate(HUD_LINES):
        p = seg(t, 0.55 + i * 0.32, 0.55 + i * 0.32 + 0.4)
        if p > 0:
            col = GOLD if i == 3 else CYAN
            d.text((m + 20, m + 40 + i * 38), "> " + typed(s, p), font=F_MONO, fill=col + (230,))
    # radar tengah
    rp = ease_out(seg(t, 0.6, 1.2))
    cx, cy, R = W / 2, H / 2, 300 * rp
    ra = int(200 * rp * (1 - seg(t, 2.5, 2.7)))
    if R > 5 and ra > 0:
        for rr in (R, R * 0.66, R * 0.33):
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=CYAN + (ra // 2,), width=2)
        d.line([(cx - R, cy), (cx + R, cy)], fill=CYAN + (ra // 3,))
        d.line([(cx, cy - R), (cx, cy + R)], fill=CYAN + (ra // 3,))
        ang = t * 4.2
        for j in range(18):  # ekor sapuan
            aj = ang - j * 0.04
            d.line([(cx, cy), (cx + R * math.cos(aj), cy + R * math.sin(aj))],
                   fill=CYAN + (int(ra * (1 - j / 18) * 0.7),), width=3)
        # sasaran menghampiri pusat
        bp = ease_io(seg(t, 0.8, 2.5))
        bx = cx + R * 0.85 * (1 - bp) * math.cos(-0.7)
        by = cy + R * 0.85 * (1 - bp) * math.sin(-0.7)
        pulse = 10 + 6 * math.sin(t * 18)
        d.ellipse([bx - pulse, by - pulse, bx + pulse, by + pulse], outline=GOLD + (ra,), width=3)
        d.ellipse([bx - 5, by - 5, bx + 5, by + 5], fill=GOLD + (ra,))
        d.text((bx + 24, by - 12), f"ALT {int(300 * (1 - bp)):03d} m", font=F_MONO_S, fill=GOLD + (ra,))
        if t > 2.0:
            d.text((cx, cy + R + 40), "SASARAN DIKUNCI", font=F_MONO_B, fill=GOLD + (ra,), anchor="mm")
    # bar bawah: pemasa
    d.text((W - m - 20, H - m - 30), f"T-{max(0.0, T_A - t):05.2f}", font=F_MONO_B, fill=CYAN + (c,), anchor="rs")
    img = over(img, glow(L, 6))
    # kiraan turun 3-2-1 (2.6 – 4.2)
    for i, n in enumerate("321"):
        t0 = 2.6 + i * 0.53
        p = seg(t, t0, t0 + 0.53)
        if 0 < p < 1:
            L2 = text_layer(); d2 = ImageDraw.Draw(L2)
            sc = 1.35 - 0.35 * ease_out(p * 2)
            al = int(255 * (1 - seg(p, 0.6, 1.0)))
            f = font(FD + "InterDisplay-Black.otf", int(420 * sc))
            d2.text((W / 2, H / 2), n, font=f, fill=WHITE + (al,), anchor="mm")
            img = over(img, glow(L2, 22))
            img = chroma(np.clip(img, 0, 255), 14 * (1 - p))
    return img

# ---------- tajuk di atas klip A (4.2 – 7.0 s) ----------
def title_layer(t):
    p_in = seg(t, T_A + 0.05, T_A + 1.1)
    p_out = seg(t, T_A + 2.4, T_A + 3.0)
    if p_in <= 0 or p_out >= 1: return None
    L = text_layer(); d = ImageDraw.Draw(L)
    al = int(255 * ease_out(p_in * 1.6) * (1 - ease_io(p_out)))
    track = 90 * (1 - ease_out(p_in)) + 22
    tw = draw_tracked(d, (W / 2, H / 2 - 30), "PENGAWAS", F_TITLE, WHITE + (al,), track)
    line = tw / 2 * ease_out(seg(t, T_A + 0.4, T_A + 1.2))
    d.rectangle([W / 2 - line, H / 2 + 62, W / 2 + line, H / 2 + 64], fill=GOLD + (al,))
    draw_tracked(d, (W / 2, H / 2 + 120), "MAJLIS AKHIR TAHUN 2026", F_SUB, GOLD + (al,), 18 * (1 + (1 - ease_out(p_in))))
    out = glow(L, 18)
    # kilauan cahaya melintasi tajuk
    sp = seg(t, T_A + 0.9, T_A + 1.7)
    if 0 < sp < 1:
        mask = Image.new("L", (W, H), 0); dm = ImageDraw.Draw(mask)
        x = -300 + (W + 600) * sp
        dm.polygon([(x, 0), (x + 120, 0), (x - 80, H), (x - 200, H)], fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(30))
        a = np.asarray(out).astype(np.float32)
        a[..., :3] = a[..., :3] + (np.asarray(mask)[..., None] / 255.0) * 200 * (a[..., 3:4] / 255.0)
        out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return out

# ---------- lower third ----------
def lower_third(t, t0, t1, l1, l2, label):
    p_in, p_out = seg(t, t0, t0 + 0.7), seg(t, t1 - 0.5, t1)
    if p_in <= 0 or p_out >= 1: return None
    L = text_layer(); d = ImageDraw.Draw(L)
    al = int(255 * (1 - ease_io(p_out)))
    x0, y0 = 150, H - 300
    bw = 780 * ease_out(p_in)
    d.rectangle([x0, y0, x0 + 6, y0 + 120], fill=GOLD + (al,))
    d.rectangle([x0 + 6, y0, x0 + 6 + bw, y0 + 120], fill=(8, 12, 18, int(150 * al / 255)))
    d.text((x0 + 30, y0 - 14), label, font=F_MONO_S, fill=GOLD + (al,), anchor="ls")
    tp = seg(t, t0 + 0.3, t0 + 0.9)
    d.text((x0 + 30, y0 + 50), typed(l1, tp * 1.0001), font=F_LT1, fill=WHITE + (al,), anchor="lm")
    d.text((x0 + 32, y0 + 96), typed(l2, seg(t, t0 + 0.6, t0 + 1.2)), font=F_LT2, fill=GOLD + (al,), anchor="lm")
    return glow(L, 8, 0.6)

def hud_clip(t):
    """HUD kecil semasa pendaratan"""
    if not (T_A + 3.0 < t < T_B): return None
    L = text_layer(); d = ImageDraw.Draw(L)
    al = int(200 * seg(t, T_A + 3.0, T_A + 3.6) * (1 - seg(t, T_B - 0.6, T_B)))
    p = seg(t, T_A + 2.0, T_A + 12.5)
    alt = int(round(45 * (1 - ease_io(p))))
    x, y = W - 150, 170
    d.text((x, y), "FASA 01 · PENDARATAN", font=F_MONO, fill=CYAN + (al,), anchor="rs")
    d.text((x, y + 36), f"ALT {alt:02d} m   VS -{2.1 * (1 - p):.1f} m/s", font=F_MONO_S, fill=WHITE + (al,), anchor="rs")
    st = "MENDARAT ✓" if p >= 1 else "MENGHAMPIRI PAD H"
    d.text((x, y + 66), "STATUS: " + st, font=F_MONO_S, fill=(GOLD if p >= 1 else CYAN) + (al,), anchor="rs")
    return glow(L, 5, 0.6)

LB = 96  # bar letterbox
def letterbox(img, k=1.0):
    h = int(LB * k)
    if h > 0:
        img[:h] = 0; img[H - h:] = 0
    return img

# ---------- kad penutup ----------
END_BG = None
def end_card(t):
    global END_BG
    if END_BG is None:
        f = FB[-1]
        END_BG = np.asarray(Image.fromarray(f).filter(ImageFilter.GaussianBlur(14))).astype(np.float32)
    p = seg(t, T_END, T_END + 1.0)
    base = grade(FB[-1]) * (1 - p) + END_BG * p
    base = base * (1 - 0.6 * ease_io(p))
    L = text_layer(); d = ImageDraw.Draw(L)
    pi = seg(t, T_END + 0.3, T_END + 1.4)
    al = int(255 * ease_out(pi))
    draw_tracked(d, (W / 2, H / 2 - 30), "DIPERSILAKAN", font(FD + "InterDisplay-Black.otf", 120),
                 WHITE + (al,), 40 * (1 - ease_out(pi)) + 10)
    ln = 380 * ease_out(seg(t, T_END + 0.8, T_END + 1.6))
    d.rectangle([W / 2 - ln, H / 2 + 50, W / 2 + ln, H / 2 + 52], fill=GOLD + (al,))
    draw_tracked(d, (W / 2, H / 2 + 110), "GURU BESAR SK SULTAN OMAR", F_SUB, GOLD + (int(al * ease_out(seg(t, T_END + 1.0, T_END + 1.8))),), 14)
    d.text((W / 2, H / 2 + 175), "untuk menyampaikan ucapan · Majlis Akhir Tahun Pengawas 2026", font=F_LT2,
           fill=WHITE + (int(220 * ease_out(seg(t, T_END + 1.4, T_END + 2.2))),), anchor="mm")
    base = over(base, glow(L, 20))
    fo = seg(t, TOTAL - 1.0, TOTAL)
    return base * (1 - ease_io(fo))

# ---------- render ----------
def frame(i):
    t = i / FPS
    if t < T_A:
        img = hud_intro(t)
        lb = 0.0
    elif t < T_END:
        if t < T_B:
            ia = min(int((t - T_A) * FPS), len(FA) - 1)
            fa = FA[ia]
            # tolak perlahan; hentakan zum 1.12 -> 1.0 pada pembukaan
            s = 1.0 + 0.12 * (1 - ease_out(seg(t, T_A, T_A + 1.6))) + 0.03 * seg(t, T_A, T_B)
            img = grade(push(fa, s))
            # tajuk: gelapkan latar
            dk = 0.55 * (1 - ease_io(seg(t, T_A + 2.2, T_A + 3.0)))
            img = img * (1 - dk)
        if t >= T_B - XF / 2 and t < T_B + XF:
            pass
        if t >= T_B:
            ib = min(int((t - T_B) * FPS), len(FB) - 1)
            s = 1.0 + 0.06 * (1 - ease_out(seg(t, T_B, T_B + 1.2)))
            img_b = grade(push(FB[ib], s))
            if t < T_A + DUR_A:  # bertindih dengan A
                q = seg(t, T_B, T_A + DUR_A)
                ia = min(int((t - T_A) * FPS), len(FA) - 1)
                img_a = grade(push(FA[ia], 1.03 + 0.25 * ease_io(q) ** 2))
                img = img_a * (1 - q) + img_b * q
            else:
                img = img_b
        lb = ease_out(seg(t, T_A, T_A + 0.6))
        # kilat putih pada setiap potongan besar
        fl = max(0.0, 1 - (t - T_A) / 0.35) if t >= T_A else 0
        fl = max(fl, max(0.0, 1 - abs(t - (T_B + XF / 2)) / 0.22) * 0.85)
        img = img + (255 - img) * fl
        if abs(t - (T_B + XF / 2)) < 0.25:
            img = chroma(np.clip(img, 0, 255), 12 * (1 - abs(t - (T_B + XF / 2)) / 0.25))
        for lay in (title_layer(t), hud_clip(t),
                    lower_third(t, T_B + 2.0, T_B + 7.5, "UCAPAN GURU BESAR", "SK Sultan Omar, Dungun", "// ACARA SETERUSNYA"),
                    ):
            if lay is not None: img = over(img, lay)
    else:
        img = end_card(t)
        lb = 1.0 - ease_io(seg(t, T_END, T_END + 1.0))
    img = grain(img, 4.0)
    img = letterbox(np.clip(img, 0, 255).astype(np.uint8), lb)
    return img

def render(path_vid):
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                            "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", path_vid],
                           stdin=subprocess.PIPE)
    for i in range(NF):
        enc.stdin.write(frame(i).tobytes())
        if i % 48 == 0: print(f"  bingkai {i}/{NF}", flush=True)
    enc.stdin.close(); enc.wait()

# ---------- audio ----------
def load_audio(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "2", "-ar", str(SR),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()

def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)

def boom(dur=3.0, f0=70, f1=32):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 6)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * env(n, 0.003, 0.9)
    nz = np.random.default_rng(1).normal(0, 1, n)
    nz = np.convolve(nz, np.ones(40) / 40, "same") * env(n, 0.001, 0.12) * 0.8
    return s + nz

def hit(dur=2.5):
    n = int(dur * SR)
    nz = np.random.default_rng(2).normal(0, 1, n)
    return nz * env(n, 0.001, 0.05) * 0.6 + boom(dur, 90, 40) * 0.9

def riser(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    nz = np.random.default_rng(3).normal(0, 1, n)
    k = np.linspace(200, 6, n).astype(int)  # makin cerah
    out = np.empty(n); acc = 0; c = np.cumsum(nz)
    for i in range(0, n, 512):
        kk = k[i]; j = np.arange(i, min(n, i + 512))
        out[j] = (c[j] - c[np.maximum(j - kk, 0)]) / kk
    f = 120 * 2 ** (t / dur * 3)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25
    return (out * 3 + tone) * (t / dur) ** 2

def tick(f=1800, d=0.06):
    n = int(d * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * env(n, 0.001, 0.015)

def drone(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t + p) * a for f, p, a in [(55, 0, .5), (82.4, 1, .3), (110.3, 2, .2), (164.8, .5, .08)])
    return s * (0.6 + 0.4 * np.sin(2 * np.pi * 0.25 * t))

def place(buf, sig, t, g=1.0):
    i = int(t * SR)
    if sig.ndim == 1: sig = np.stack([sig, sig], 1)
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[: j - i] * g

def reverb(x, secs=1.8, mix=0.25):
    n = int(secs * SR)
    ir = np.random.default_rng(9).normal(0, 1, n) * np.exp(-np.arange(n) / SR * 3.5)
    ir /= np.sqrt((ir ** 2).sum())
    from numpy.fft import rfft, irfft
    m = len(x) + n
    nf = 1 << (m - 1).bit_length()
    out = np.empty((len(x), 2))
    for c in range(2):
        out[:, c] = irfft(rfft(x[:, c], nf) * rfft(ir, nf), nf)[: len(x)]
    return x + out * mix

def build_audio(path_wav):
    N = int(TOTAL * SR) + SR
    fx = np.zeros((N, 2))
    # drone pembukaan
    dr = drone(T_A + 0.3); dr *= np.minimum(1, np.arange(len(dr)) / SR / 0.8)[:]; dr[-int(.3 * SR):] *= np.linspace(1, 0, int(.3 * SR))
    place(fx, dr, 0, 0.22)
    place(fx, boom(3.5), 0.0, 0.9)
    for i in range(4):  # ping radar
        place(fx, tick(2400, 0.25) * np.exp(-np.arange(int(.25 * SR)) / SR * 10), 0.9 + i * 0.5, 0.25)
    for i in range(len(HUD_LINES)):  # bunyi taip
        for k in range(8): place(fx, tick(3200 + 400 * (k % 3), 0.02), 0.55 + i * 0.32 + k * 0.05, 0.08)
    for i in range(3): place(fx, hit(1.2), 2.6 + i * 0.53, 0.45); place(fx, tick(900, 0.1), 2.6 + i * 0.53, 0.4)
    place(fx, riser(1.6), T_A - 1.6, 0.55)
    place(fx, hit(4.0), T_A, 1.0)
    place(fx, riser(1.0), T_B - 0.9, 0.4)
    place(fx, hit(3.0), T_B + XF / 2, 0.75)
    place(fx, hit(4.0), T_END, 0.6)
    # drone lembut penutup
    d2 = drone(4.0) * np.minimum(1, np.arange(int(4 * SR)) / SR / 0.6) * np.linspace(1, 0, int(4 * SR))
    place(fx, d2, T_END, 0.18)
    fx = reverb(fx, 2.2, 0.35)
    # audio asal klip
    a, b = load_audio(A_PATH), load_audio(B_PATH)
    def fade(x, fi, fo):
        x = x.copy(); ni, no = int(fi * SR), int(fo * SR)
        if ni: x[:ni] *= np.linspace(0, 1, ni)[:, None]
        if no: x[-no:] *= np.linspace(1, 0, no)[:, None]
        return x
    orig = np.zeros_like(fx)
    place(orig, fade(a, 0.3, XF), T_A, 0.9)
    place(orig, fade(b, XF, 1.5), T_B, 1.0)
    mix = fx + orig
    mix = mix[: int(TOTAL * SR)]
    mix = np.tanh(mix / (np.abs(mix).max() + 1e-9) * 1.6) * 0.92
    mix = mix / np.abs(mix).max() * 0.89
    with wave.open(path_wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix * 32767).astype("<i2").tobytes())

if __name__ == "__main__":
    import os, tempfile
    tmp = tempfile.mkdtemp()
    if os.environ.get("PRATONTON"):
        for tt in map(float, os.environ["PRATONTON"].split(",")):
            Image.fromarray(frame(int(tt * FPS))).save(os.path.join(os.path.dirname(OUT), f"p_{tt:05.2f}.jpg"), quality=88)
        sys.exit()
    print("audio…"); build_audio(os.path.join(tmp, "a.wav"))
    print(f"video… {NF} bingkai ({TOTAL:.2f} s)"); render(os.path.join(tmp, "v.mp4"))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(tmp, "v.mp4"), "-i", os.path.join(tmp, "a.wav"),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", OUT], check=True)
    print("siap:", OUT)
