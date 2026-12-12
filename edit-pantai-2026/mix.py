#!/usr/bin/env python3
"""Audio video -> out/mix.wav (48 kHz stereo, 16-bit).

  muzik : bahan/lagu.mp3       "Above and Beyond" (Silent Partner, YouTube Audio Library), dari SONG0
  ombak : bahan/percikan.mp3   "Splashing Water" (YouTube Audio Library): latar ombak + percikan kejar ombak
  kesan : disintesis (whoosh, kilauan, "bloop" hati, boom, detik kiraan, rana kamera, loceng)
Audio asal video dibisukan sepenuhnya.
"""
import os, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from timeline import BEAT, DUR, SONG0, CUT_AB, CUT_BC, CUT_CD, DROP, CUT_EG, SHUTTER, COUNT, HEARTS, b

SR = 48000
N = int(DUR * SR)
D = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(11)
# --bersih: tanpa whoosh, bunyi hati, boom, detik kiraan dan loceng penutup (lagu + percikan + kilauan + rana sahaja)
BERSIH = '--bersih' in __import__('sys').argv
OUTNAME = 'mix_bersih.wav' if BERSIH else 'mix.wav'

def load(path, start, dur):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{start:.4f}', '-t', f'{dur:.4f}', '-i', path,
                          '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
    out = np.zeros((int(dur * SR), 2)); out[:min(len(x), len(out))] = x[:len(out)]
    return out
def t_(d): return np.arange(int(d * SR)) / SR
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def filt(x, kind, f, order=2): return sosfilt(butter(order, f, btype=kind, fs=SR, output='sos'), x, axis=0)
def smooth(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def ramp(n0, n1, n):  # lengkung 0..1 licin antara sampel n0..n1
    k = np.arange(n); return smooth((k - n0) / max(1, n1 - n0))
fx = np.zeros((N, 2))
def add(t, x, gain=1.0, pan=0.0):
    i = int(t * SR)
    if x.ndim == 1:
        x = np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * 1.414
    i0, i1 = max(i, 0), min(i + len(x), N)
    if i1 > i0: fx[i0:i1] += x[i0 - i:i1 - i] * gain

# ── Muzik ──
song = load(os.path.join(D, 'bahan', 'lagu.mp3'), SONG0, DUR)
n = np.arange(N); tt = n / SR
g = smooth(tt / .35) * smooth((DUR - tt) / 2.3)                       # pudar masuk / keluar
gap0, gap1 = int(b(23.5) * SR), int(DROP * SR); f = int(.025 * SR)    # kejutan: senyap ½ ketukan sebelum drop
g[gap0:gap1] = 0; g[gap0 - f:gap0] *= np.linspace(1, 0, f); g[gap1:gap1 + f] *= np.linspace(0, 1, f)
song *= g[:, None] * .78

# ── Ombak / percikan ──
SPL = os.path.join(D, 'bahan', 'percikan.mp3')
bed = filt(load(SPL, 20.0, DUR), 'low', 3500)                         # ombak jauh di babak pantai
bg = smooth(tt / 1.0) * (1 - ramp(int((SHUTTER - .8) * SR), int(SHUTTER * SR), N))
bg = bg * (1 - .6 * ramp(int(b(15.5) * SR), int(b(16.5) * SR), N) * (1 - ramp(int(b(22) * SR), int(DROP * SR), N)))  # lebih perlahan semasa suap
bed *= bg[:, None] * 2.2
splash = load(SPL, 6.75, 3.2)                                         # percikan kuat semasa kejar ombak
ks = np.arange(len(splash)); splash *= (smooth(ks / (.03 * SR)) * smooth((len(splash) - ks) / (1.0 * SR)))[:, None]
add(DROP - .02, splash, 1.7)

# ── Kesan bunyi ──
def bell(fr, d=1.8):
    t = t_(d); parts = [(1, 1, 1.6), (2.76, .35, 4.5), (5.40, .14, 8), (8.93, .05, 12)]
    return sum(a * np.sin(2 * np.pi * fr * r * t) * np.exp(-t * k) for r, a, k in parts) * np.minimum(1, t / .002)
def whoosh(d=.7, f0=300, f1=3500, peak=.75):
    n_ = len(t_(d)); x = rng.standard_normal((n_, 2)); y = np.zeros_like(x); seg = 1024
    for i in range(0, n_, seg):
        fc = f0 * (f1 / f0) ** (i / n_)
        y[i:i + seg] = filt(x[max(0, i - 4096):i + seg], 'band', [fc * .6, min(fc * 1.6, SR / 2 - 100)])[-len(x[i:i + seg]):]
    u = np.linspace(0, 1, n_); env = np.where(u < peak, smooth(u / peak) ** 1.5, smooth((1 - u) / (1 - peak)))
    return y * env[:, None]
def block(fr=1400):
    t = t_(.12); return (np.sin(2 * np.pi * fr * t) + .4 * np.sin(2 * np.pi * fr * 2.3 * t)) * np.exp(-t * 45)

for t in (CUT_AB, CUT_BC, CUT_CD, CUT_EG):                              # whoosh lembut pada lebur silang
    if not BERSIH: add(t - .5, whoosh(.72, 250, 2800, .7), .10)
for i, m in enumerate([84, 88, 91, 96, 100]):                           # kilauan semasa zum ke Mama & adik
    add(b(17) - .1 + i * .05, bell(hz(m), 1.2), .07, pan=-.4 + i * .2)
for i, t in enumerate([] if BERSIH else HEARTS):                        # "bloop" hati
    u = t_(.18); fr = 700 + 900 * (1 - np.exp(-u / .04)) + i * 120
    add(t, np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-u * 20), .14, pan=.3 + i * .15)
if not BERSIH: add(DROP - .3, whoosh(.32, 600, 8000, .97), .22)                       # sedutan sebelum boom
u = t_(1.4)
boom = np.sin(2 * np.pi * np.cumsum(38 + 60 * np.exp(-u / .05)) / SR) * np.exp(-u * 3.2)
boom += filt(rng.standard_normal(len(u)), 'low', 1800) * np.exp(-u * 10) * .4
if not BERSIH: add(DROP, boom, .5)
for t in ([] if BERSIH else COUNT):                                     # 3 · 2 · 1
    add(t, block(1500 if t < COUNT[-1] else 1900), .2)
u = t_(.08); click = filt(rng.standard_normal(len(u)), 'band', [1500, 9000]) * np.exp(-u * 90)
add(SHUTTER - .002, click, .45); add(SHUTTER + .07, click * .7, .4)     # rana kamera
add(SHUTTER, filt(rng.standard_normal(len(t_(1.2))), 'band', [300, 3000]) * np.exp(-t_(1.2) * 4), .06)
for i, m in enumerate([] if BERSIH else [72, 79, 84, 88]):              # loceng tajuk penutup
    add(b(36) + i * .09, bell(hz(m), 2.5), .07, pan=-.3 + i * .2)

# gema kecil untuk kesan bunyi sahaja
irn = int(1.6 * SR); it = np.arange(irn) / SR
ir = filt(rng.standard_normal((irn, 2)) * np.exp(-it * 3.5)[:, None], 'low', 6000); ir[:int(.015 * SR)] = 0
ir /= np.sqrt((ir ** 2).sum(0))                                        # tenaga IR = 1
fxw = np.stack([fftconvolve(fx[:, c], ir[:, c])[:N] for c in range(2)], 1) * .35

mix = song + bed + fx + fxw
mix = filt(mix, 'high', 25)
mix *= smooth((DUR - tt) / 1.2)[:, None]
pk = np.abs(mix).max()
mix = np.tanh(mix / max(pk, 1e-9) * 1.25) / np.tanh(1.25) * .93       # pengehad lembut, puncak ≈ -0.6 dBFS
os.makedirs(os.path.join(D, 'out'), exist_ok=True)
with wave.open(os.path.join(D, 'out', OUTNAME), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype('<i2').tobytes())
print('out/' + OUTNAME, f'{DUR:.2f}s', 'puncak mentah', round(float(pk), 3))
