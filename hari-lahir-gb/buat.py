#!/usr/bin/env python3
"""Selamat Hari Lahir, Guru Besar — gaya "Emas & Bokeh".
Gabung dua klip (helikopter mendarat + Guru Besar keluar) dengan pembukaan kaligrafi emas,
bokeh terapung, kebocoran cahaya, konfeti, kad doa, dan muzik kotak muzik Happy Birthday
(melodi domain awam, disintesis sendiri).

Guna:  python3 buat.py klip_helikopter.mp4 klip_gb.mp4 keluar.mp4
"""
import math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

A_PATH, B_PATH, OUT = sys.argv[1:4]
W, H, FPS, SR = 1920, 1080, 24, 48000
HERE = os.path.dirname(os.path.abspath(__file__))

T_A = 5.4                    # klip A mula
DUR_A = 15.083
XF = 0.8                     # kebocoran cahaya A -> B
T_B = T_A + DUR_A - XF
DUR_B = 15.083
T_END = T_B + DUR_B          # kad doa
TOTAL = T_END + 7.0
NF = int(round(TOTAL * FPS))

GOLD = (236, 196, 120)
GOLD_HI = (255, 228, 170)
CREAM = (252, 244, 228)
ROSE = (232, 170, 160)

def F(name, size, var=None):
    f = ImageFont.truetype(os.path.join(HERE, "fonts", name), size)
    if var: f.set_variation_by_name(var)
    return f
F_SCRIPT = F("GreatVibes-Regular.ttf", 230)
F_SCRIPT_M = F("GreatVibes-Regular.ttf", 120)
F_SCRIPT_S = F("GreatVibes-Regular.ttf", 84)
F_CAPS = F("PlayfairDisplay.ttf", 96, "SemiBold")
F_SMALL = F("PlayfairDisplay.ttf", 34, "Regular")
F_ITAL = F("PlayfairDisplay-Italic.ttf", 40)
F_ITAL_S = F("PlayfairDisplay-Italic.ttf", 32)

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp(x); return x * x * (3 - 2 * x)
def seg(t, a, b): return clamp((t - a) / (b - a))

# ---------- klip ----------
def read_frames(path):
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={W}:-2:flags=lanczos,crop={W}:{H}",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
print("membaca klip…")
FA, FB = read_frames(A_PATH), read_frames(B_PATH)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
RAD = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
VIG = (1 - 0.38 * np.clip(RAD - 0.5, 0, 1) ** 1.5)[..., None]

def bloom(x):
    small = Image.fromarray(np.clip(x, 0, 255).astype(np.uint8)).resize((W // 8, H // 8), Image.BILINEAR)
    s = np.asarray(small).astype(np.float32)
    s = np.clip(s - 170, 0, None) * 1.4
    b = Image.fromarray(np.clip(s, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR)
    return x + np.asarray(b).astype(np.float32) * np.array([1.0, 0.82, 0.55]) * 0.55

def grade(f):
    x = f.astype(np.float32) / 255.0
    lum = x.mean(axis=2, keepdims=True)
    x = x + (1 - lum) * np.array([0.035, 0.012, -0.02]) + lum * np.array([0.05, 0.02, -0.045])   # emas
    x = (x - 0.5) * 1.05 + 0.5
    x = lum + (x - lum) * 1.05
    x = np.clip(x, 0, 1) ** 0.95 * VIG
    return bloom(x * 255)

def push(f, s):
    if s <= 1.0005: return f
    w, h = W / s, H / s; x0, y0 = (W - w) / 2, (H - h) / 2
    return np.asarray(Image.fromarray(f).resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h)))

# ---------- zarah ----------
rng = np.random.default_rng(11)
NB = 70
BOK = dict(x=rng.uniform(0, 1, NB), y=rng.uniform(0, 1, NB), r=rng.uniform(4, 22, NB),
           v=rng.uniform(0.006, 0.03, NB), ph=rng.uniform(0, 6.28, NB), a=rng.uniform(0.25, 0.9, NB))
def bokeh(t, strength):
    if strength <= 0: return None
    sw, sh = W // 4, H // 4
    L = Image.new("RGB", (sw, sh), (0, 0, 0)); d = ImageDraw.Draw(L)
    for i in range(NB):
        x = (BOK["x"][i] + 0.02 * math.sin(t * 0.6 + BOK["ph"][i])) * sw
        y = ((BOK["y"][i] - BOK["v"][i] * t) % 1.15 - 0.075) * sh
        r = BOK["r"][i] / 2
        tw = 0.6 + 0.4 * math.sin(t * 2.2 + BOK["ph"][i] * 3)
        a = BOK["a"][i] * tw * strength
        c = tuple(int(v * a) for v in (GOLD_HI if i % 3 else ROSE))
        d.ellipse([x - r, y - r, x + r, y + r], fill=c)
    L = L.filter(ImageFilter.GaussianBlur(1.6)).resize((W, H), Image.BILINEAR)
    return np.asarray(L).astype(np.float32)

NC = 140
CON = dict(x=rng.uniform(-0.05, 1.05, NC), y0=rng.uniform(-1.6, -0.02, NC), v=rng.uniform(0.10, 0.22, NC),
           sw=rng.uniform(0.01, 0.04, NC), ph=rng.uniform(0, 6.28, NC), rs=rng.uniform(1.5, 6, NC),
           w=rng.uniform(10, 20, NC), h=rng.uniform(5, 10, NC), c=rng.integers(0, 4, NC))
CON_COL = [GOLD, GOLD_HI, CREAM, ROSE]
def confetti(d, t, t0, alpha=1.0):
    if t < t0 or alpha <= 0: return
    dt = t - t0
    for i in range(NC):
        y = (CON["y0"][i] + CON["v"][i] * dt) * H
        if y < -30 or y > H + 30: continue
        x = (CON["x"][i] + CON["sw"][i] * math.sin(dt * 2 + CON["ph"][i])) * W
        ang = CON["ph"][i] + dt * CON["rs"][i]
        flip = abs(math.cos(dt * CON["rs"][i] * 0.8 + CON["ph"][i]))
        w, h = CON["w"][i], CON["h"][i] * (0.25 + 0.75 * flip)
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [(x + ca * px - sa * py, y + sa * px + ca * py) for px, py in
               ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
        shade = 0.7 + 0.3 * flip
        col = tuple(int(v * shade) for v in CON_COL[CON["c"][i]])
        d.polygon(pts, fill=col + (int(235 * alpha),))

def leak(t, tc, width=0.9):
    """kebocoran cahaya hangat berpusat pada tc"""
    k = 1 - clamp(abs(t - tc) / width)
    if k <= 0: return None, 0
    k = ease_io(k)
    cx = W * (0.2 + 0.6 * seg(t, tc - width, tc + width))
    g = np.exp(-(((xx - cx) / (W * 0.45)) ** 2 + ((yy - H * 0.4) / (H * 0.8)) ** 2))[..., None]
    return g * np.array([255, 190, 120]) * 1.3 * k, k

# ---------- teks ----------
def layer(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))
def glow(L, rad=12, k=0.8):
    g = L.filter(ImageFilter.GaussianBlur(rad))
    if k != 1:
        a = np.asarray(g).copy(); a[..., 3] = (a[..., 3] * k).astype(np.uint8); g = Image.fromarray(a)
    return Image.alpha_composite(g, L)
def over(base, L):
    a = np.asarray(L).astype(np.float32); al = a[..., 3:4] / 255.0
    return base * (1 - al) + a[..., :3] * al

def gold_text(text, font, xy, anchor="mm", reveal=1.0, alpha=1.0, track=0):
    """teks dengan gradien emas + pendedahan kiri->kanan (macam ditulis)"""
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    if track:
        ws = [d.textlength(c, font=font) for c in text]; tot = sum(ws) + track * (len(text) - 1)
        x = xy[0] - tot / 2
        for c, w in zip(text, ws):
            d.text((x, xy[1]), c, font=font, fill=255, anchor="l" + anchor[1]); x += w + track
    else:
        d.text(xy, text, font=font, fill=255, anchor=anchor)
    bb = m.getbbox()
    if not bb: return layer()
    M = np.asarray(m).astype(np.float32) / 255.0
    if reveal < 1:
        edge = bb[0] + (bb[2] - bb[0] + 80) * reveal
        M = M * np.clip((edge - xx) / 80, 0, 1)
    grad = np.clip((yy - bb[1]) / max(1, bb[3] - bb[1]), 0, 1)[..., None]
    col = np.array(GOLD_HI) * (1 - grad) + np.array((198, 150, 78)) * grad
    rgba = np.concatenate([col, (M * 255 * alpha)[..., None]], axis=2)
    return Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8))

# ---------- babak ----------
BG_TOP, BG_BOT = np.array([58, 22, 40]), np.array([12, 6, 14])
BG = (BG_TOP * (1 - yy[..., None] / H) + BG_BOT * (yy[..., None] / H))
BG = BG * (1 - 0.5 * np.clip(RAD - 0.3, 0, 1)[..., None])

_cache = {}
def cached(key, fn):
    if key not in _cache: _cache[key] = fn()
    return _cache[key]

def intro(t):
    img = BG * ease_out(seg(t, 0, 0.8))
    b = bokeh(t, ease_out(seg(t, 0.2, 1.5)))
    if b is not None: img = img + b * 0.8
    # garis emas melebar
    L = layer(); d = ImageDraw.Draw(L)
    ln = 330 * ease_out(seg(t, 0.4, 1.4))
    d.rectangle([W / 2 - ln, H / 2 + 92, W / 2 + ln, H / 2 + 94], fill=GOLD + (220,))
    img = over(img, glow(L, 6))
    # "Selamat" ditulis
    rv = ease_io(seg(t, 0.7, 2.1))
    if rv > 0:
        img = over(img, glow(gold_text("Selamat", F_SCRIPT, (W / 2, H / 2 - 110), reveal=rv), 16, 0.6))
    p = seg(t, 1.9, 2.9)
    if p > 0:
        img = over(img, glow(gold_text("HARI LAHIR", F_CAPS, (W / 2, H / 2 + 30), alpha=ease_out(p),
                                       track=int(60 * (1 - ease_out(p)) + 16)), 10, 0.5))
    p2 = seg(t, 2.8, 3.6)
    if p2 > 0:
        L = layer(); d = ImageDraw.Draw(L)
        d.text((W / 2, H / 2 + 150), "Guru Besar SK Sultan Omar", font=F_ITAL, fill=CREAM + (int(230 * ease_out(p2)),), anchor="mm")
        img = over(img, L)
    return img

def title_over_a(t):
    """sisa tajuk bertahan sebentar atas klip A, pudar"""
    k = 1 - ease_io(seg(t, T_A + 0.6, T_A + 1.8))
    if k <= 0: return None
    L = layer()
    L = Image.alpha_composite(L, gold_text("Selamat", F_SCRIPT, (W / 2, H / 2 - 110), alpha=k))
    L = Image.alpha_composite(L, gold_text("HARI LAHIR", F_CAPS, (W / 2, H / 2 + 30), alpha=k, track=16))
    return glow(L, 14, 0.6)

def caption(t, t0, t1, text):
    k = ease_out(seg(t, t0, t0 + 0.8)) * (1 - ease_io(seg(t, t1 - 0.8, t1)))
    if k <= 0: return None
    L = layer(); d = ImageDraw.Draw(L)
    d.text((W / 2, H - 120), text, font=F_ITAL, fill=CREAM + (int(240 * k),), anchor="mm")
    return glow(L, 8, 0.7)

def lower_third(t, t0, t1):
    k = ease_out(seg(t, t0, t0 + 1.0)) * (1 - ease_io(seg(t, t1 - 0.8, t1)))
    if k <= 0: return None
    x0, y0 = 150, H - 250
    L = layer(); d = ImageDraw.Draw(L)
    # latar lembut
    sh = Image.new("L", (W, H), 0); ds = ImageDraw.Draw(sh)
    ds.rectangle([0, y0 - 110, 1100, H], fill=int(140 * k))
    sh = sh.filter(ImageFilter.GaussianBlur(60))
    L.putalpha(sh)
    L = Image.alpha_composite(L, gold_text("Selamat Hari Lahir", F_SCRIPT_M, (x0, y0), anchor="lm",
                                           reveal=ease_io(seg(t, t0 + 0.2, t0 + 1.6)), alpha=k))
    d = ImageDraw.Draw(L)
    ln = 520 * ease_out(seg(t, t0 + 0.8, t0 + 1.6))
    d.rectangle([x0 + 6, y0 + 72, x0 + 6 + ln, y0 + 74], fill=GOLD + (int(220 * k),))
    d.text((x0 + 8, y0 + 118), "GURU BESAR  ·  SK SULTAN OMAR", font=F_SMALL,
           fill=CREAM + (int(235 * k * ease_out(seg(t, t0 + 1.0, t0 + 1.8))),), anchor="lm")
    return glow(L, 8, 0.5)

END_BG = None
DOA = ["Semoga dipanjangkan umur, dimurahkan rezeki,",
       "dikurniakan kesihatan yang baik dan sentiasa dalam rahmat-Nya."]
def end_card(t):
    global END_BG
    if END_BG is None:
        bl = Image.fromarray(np.clip(grade(FB[-1]), 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(18))
        END_BG = np.asarray(bl).astype(np.float32)
    p = ease_io(seg(t, T_END, T_END + 1.2))
    img = grade(FB[-1]) * (1 - p) + END_BG * p
    img = img * (1 - 0.55 * p) + BG * 0.35 * p
    b = bokeh(t, 0.8 * p)
    if b is not None: img = img + b * 0.7
    rv = ease_io(seg(t, T_END + 0.5, T_END + 2.0))
    if rv > 0:
        img = over(img, glow(gold_text("Selamat Hari Lahir", F_SCRIPT, (W / 2, H / 2 - 150), reveal=rv), 18, 0.6))
    L = layer(); d = ImageDraw.Draw(L)
    k1 = ease_out(seg(t, T_END + 1.8, T_END + 2.6))
    ln = 300 * k1
    d.rectangle([W / 2 - ln, H / 2 - 30, W / 2 + ln, H / 2 - 28], fill=GOLD + (int(220 * k1),))
    d.text((W / 2, H / 2 + 20), "GURU BESAR SK SULTAN OMAR", font=F_SMALL, fill=GOLD_HI + (int(240 * k1),), anchor="mm")
    for i, s in enumerate(DOA):
        k = ease_out(seg(t, T_END + 2.6 + i * 0.5, T_END + 3.4 + i * 0.5))
        d.text((W / 2, H / 2 + 105 + i * 54), s, font=F_ITAL, fill=CREAM + (int(235 * k),), anchor="mm")
    k3 = ease_out(seg(t, T_END + 4.0, T_END + 4.8))
    d.text((W / 2, H / 2 + 250), "— Daripada seluruh warga SK Sultan Omar —", font=F_ITAL_S,
           fill=GOLD + (int(220 * k3),), anchor="mm")
    img = over(img, glow(L, 8, 0.5))
    return img

def frame(i):
    t = i / FPS
    Lc = layer(); dc = ImageDraw.Draw(Lc)
    if t < T_A:
        img = intro(t)
    elif t < T_END:
        if t < T_B + XF:
            ia = min(int((t - T_A) * FPS), len(FA) - 1)
            img = grade(push(FA[ia], 1.08 - 0.06 * ease_out(seg(t, T_A, T_A + 2.5)) + 0.03 * seg(t, T_A + 2.5, T_B)))
            img = img * (0.55 + 0.45 * ease_out(seg(t, T_A, T_A + 1.4)))
        if t >= T_B:
            ib = min(int((t - T_B) * FPS), len(FB) - 1)
            imb = grade(push(FB[ib], 1.0 + 0.05 * (1 - ease_out(seg(t, T_B, T_B + 2.0)))))
            q = ease_io(seg(t, T_B, T_B + XF))
            img = imb if t >= T_B + XF else img * (1 - q) + imb * q
        b = bokeh(t, 0.35)
        img = img + b * 0.45
        for lay in (title_over_a(t), caption(t, T_A + 4.0, T_A + 10.5, "Hari istimewa, untuk insan yang istimewa"),
                    lower_third(t, T_B + 2.2, T_B + 9.5)):
            if lay is not None: img = over(img, lay)
        confetti(dc, t, T_B + 0.4, 1.0)
    else:
        img = end_card(t)
        confetti(dc, t, T_B + 0.4, 1.0 - seg(t, TOTAL - 2.0, TOTAL))
    for tc in (T_A, T_B + XF / 2):
        lk, k = leak(t, tc, 0.8 if tc == T_A else 0.9)
        if lk is not None: img = img + lk
    img = over(img, Lc)
    img = img * (1 - ease_io(seg(t, TOTAL - 1.2, TOTAL)))
    return np.clip(img, 0, 255).astype(np.uint8)

def render(path):
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "18",
                            "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for i in range(NF):
        enc.stdin.write(frame(i).tobytes())
        if i % 96 == 0: print(f"  bingkai {i}/{NF}", flush=True)
    enc.stdin.close(); enc.wait()

# ---------- audio: kotak muzik Happy Birthday ----------
def hz(n): return 440 * 2 ** ((n - 69) / 12)
G4, A4, B4, C5, D5, E5, F5, G5 = 67, 69, 71, 72, 74, 76, 77, 79
MEL = [(G4, .75), (G4, .25), (A4, 1), (G4, 1), (C5, 1), (B4, 2),
       (G4, .75), (G4, .25), (A4, 1), (G4, 1), (D5, 1), (C5, 2),
       (G4, .75), (G4, .25), (G5, 1), (E5, 1), (C5, 1), (B4, 1), (A4, 2),
       (F5, .75), (F5, .25), (E5, 1), (C5, 1), (D5, 1), (C5, 3)]
# kord setiap bar 3/4 (selepas anacrusis 1 ketuk)
CH = {"C": [48, 55, 60, 64], "G": [43, 50, 59, 62], "F": [41, 53, 57, 60], "G7": [43, 53, 59, 62]}
BARS = ["C", "G", "G", "C", "C", "F", "C", "G7", "C"]

def bell(f, dur, amp=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * f * t) * np.exp(-t * 3.2) + 0.45 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t * 6)
         + 0.25 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 9) + 0.12 * np.sin(2 * np.pi * f * 4.17 * t) * np.exp(-t * 14))
    return s * np.minimum(1, t / 0.003) * amp

def pad(notes, dur, amp=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * hz(m) * t) + 0.3 * np.sin(2 * np.pi * hz(m) * 2.003 * t) for m in notes) / len(notes)
    env = np.minimum(1, t / 0.4) * np.minimum(1, (dur - t) / 0.6)
    return s * env * amp

def place(buf, sig, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= len(buf): return
    j = min(len(buf), i + len(sig))
    buf[i:j, 0] += sig[: j - i] * g * (1 - pan) ; buf[i:j, 1] += sig[: j - i] * g * (1 + pan)

def play_song(buf, t0, beat, full):
    tt = t0
    for k, (n, d) in enumerate(MEL):
        place(buf, bell(hz(n + 12), 2.5), tt, 0.42)
        if full: place(buf, bell(hz(n), 2.0), tt, 0.18, -0.3)
        tt += d * beat
    if full:
        tb = t0 + beat
        for k, c in enumerate(BARS):
            dur = beat * (3 if k < len(BARS) - 1 else 5)
            place(buf, pad(CH[c], dur + 0.5), tb - 0.1, 0.22)
            place(buf, bell(hz(CH[c][0]), 2.5), tb, 0.25, 0.3)          # bass lembut
            for j in range(3):                                             # arpeggio
                place(buf, bell(hz(CH[c][1 + j] + 12), 1.0), tb + j * beat, 0.08, 0.5)
            tb += beat * 3
    return tt

def shimmer(dur=1.6):
    out = np.zeros(int(dur * SR) + SR)
    for k, m in enumerate([84, 88, 91, 96, 100, 103]):
        s = bell(hz(m), 1.2, 0.5); i = int(k * 0.06 * SR); out[i:i + len(s)] += s
    return out

def reverb(x, secs=2.4, mix=0.3):
    n = int(secs * SR)
    ir = np.random.default_rng(5).normal(0, 1, n) * np.exp(-np.arange(n) / SR * 2.6); ir /= np.sqrt((ir ** 2).sum())
    from numpy.fft import rfft, irfft
    nf = 1 << (len(x) + n - 1).bit_length(); out = np.empty_like(x)
    for c in range(2): out[:, c] = irfft(rfft(x[:, c], nf) * rfft(ir, nf), nf)[: len(x)]
    return x + out * mix

def load_audio(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)

def build_audio(path):
    N = int(TOTAL * SR) + SR
    mus = np.zeros((N, 2))
    play_song(mus, 0.6, 0.62, full=False)              # kotak muzik sahaja (pembukaan + pendaratan)
    end = play_song(mus, T_B + 0.4, 0.66, full=True)   # versi penuh semasa GB muncul
    place(mus, pad(CH["C"] + [67], 6.0), end - 0.2, 0.2)
    for tc in (0.7, T_A - 0.2, T_B + 0.2, T_END + 0.4):
        place(mus, shimmer(), tc, 0.35, 0.2)
    mus = reverb(mus, 2.6, 0.45)
    a, b = load_audio(A_PATH), load_audio(B_PATH)
    def fade(x, fi, fo):
        x = x.copy(); ni, no = int(fi * SR), int(fo * SR)
        if ni: x[:ni] *= np.linspace(0, 1, ni)[:, None]
        if no: x[-no:] *= np.linspace(1, 0, no)[:, None]
        return x
    amb = np.zeros_like(mus)
    place(amb, fade(a, 1.0, XF)[:, 0], T_A, 0.28); amb[:, 1] = amb[:, 0]
    tmp = np.zeros_like(mus); place(tmp, fade(b, XF, 2.0)[:, 0], T_B, 0.35); amb += tmp
    mix = mus + amb
    mix = mix[: int(TOTAL * SR)]
    n = int(1.2 * SR); mix[-n:] *= np.linspace(1, 0, n)[:, None]
    mix = np.tanh(mix / np.abs(mix).max() * 1.3); mix = mix / np.abs(mix).max() * 0.9
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix * 32767).astype("<i2").tobytes())

if __name__ == "__main__":
    import tempfile
    if os.environ.get("PRATONTON"):
        for tt in map(float, os.environ["PRATONTON"].split(",")):
            Image.fromarray(frame(int(tt * FPS))).save(os.path.join(os.path.dirname(OUT) or ".", f"p_{tt:05.2f}.jpg"), quality=88)
        sys.exit()
    tmp = tempfile.mkdtemp()
    print("audio…"); build_audio(os.path.join(tmp, "a.wav"))
    if os.environ.get("AUDIO_SAHAJA"):
        os.replace(os.path.join(tmp, "a.wav"), OUT); sys.exit()
    print(f"video… {NF} bingkai ({TOTAL:.1f} s)"); render(os.path.join(tmp, "v.mp4"))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(tmp, "v.mp4"), "-i", os.path.join(tmp, "a.wav"),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", OUT], check=True)
    print("siap:", OUT)
