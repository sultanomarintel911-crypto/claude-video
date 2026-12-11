#!/usr/bin/env python3
"""Lagu asli "manis" 96 BPM (C major) + kesan bunyi -> out/mix.wav (48 kHz stereo, 16-bit).

Semua bunyi disintesis dengan numpy/scipy: ukulele (Karplus-Strong), kotak muzik/glockenspiel,
pad lembut, bass, dram ringan, whoosh, riser, boom, klik rana kamera. Tiada sampel pihak ketiga.
Audio asal video dibisukan sepenuhnya; hanya fail ini dimasukkan.
"""
import os, wave
import numpy as np
from scipy.signal import butter, sosfilt, lfilter, fftconvolve
from timeline import BEAT, DUR, CUT_AB, CUT_BC, CUT_CD, DROP, CUT_EG, SHUTTER, COUNT, HEARTS, b

SR = 48000
N = int(DUR * SR) + SR
rng = np.random.default_rng(11)
D = os.path.dirname(os.path.abspath(__file__))

bus = {k: np.zeros((N, 2)) for k in ('pad', 'uke', 'glock', 'bass', 'drum', 'fx')}
sends = {'pad': .25, 'uke': .22, 'glock': .45, 'bass': 0, 'drum': .08, 'fx': .25}

def t_(d): return np.arange(int(d * SR)) / SR
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def filt(x, kind, f, order=2):
    return sosfilt(butter(order, f, btype=kind, fs=SR, output='sos'), x, axis=0)
def add(name, t, x, gain=1.0, pan=0.0):
    i = int(t * SR)
    if x.ndim == 1:
        l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
        x = np.stack([x * l, x * r], 1) * 1.414
    i0, i1 = max(i, 0), min(i + len(x), N)
    if i1 > i0: bus[name][i0:i1] += x[i0 - i:i1 - i] * gain
def smooth(x):  # ease in-out 0..1
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)

# ── Instrumen ──
def pluck(f, d=1.6, bright=.5):
    n = len(t_(d)); P = int(round(SR / f))
    exc = np.zeros(n); burst = rng.standard_normal(P)
    burst = lfilter([bright], [1, -(1 - bright)], burst)  # lembutkan serangan (tali nilon)
    exc[:P] = burst
    a = np.zeros(P + 2); a[0] = 1; a[P] = -.4985; a[P + 1] = -.4985
    y = lfilter([1], a, exc)
    y *= np.minimum(1, np.linspace(1, 0, n) * 6)            # lepas di hujung
    return y / (np.abs(y).max() + 1e-9)

def bell(f, d=1.8):
    tt = t_(d)
    parts = [(1, 1, 1.6), (2.76, .35, 4.5), (5.40, .14, 8), (8.93, .05, 12)]
    y = sum(a * np.sin(2 * np.pi * f * r * tt) * np.exp(-tt * k) for r, a, k in parts)
    y *= np.minimum(1, tt / .002)
    return y

def pad_chord(notes, d, a=.6, r=.8):
    tt = t_(d); y = np.zeros((len(tt), 2))
    for m in notes:
        for det, pan in ((-.0035, -.6), (.0035, .6), (0, 0)):
            f = hz(m) * (1 + det)
            s = np.sin(2 * np.pi * f * tt) + .25 * np.sin(4 * np.pi * f * tt) + .08 * np.sin(6 * np.pi * f * tt)
            l, rr = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
            y[:, 0] += s * l; y[:, 1] += s * rr
    env = smooth(tt / a) * smooth((d - tt) / r)
    y *= env[:, None] * (1 + .15 * np.sin(2 * np.pi * .3 * tt))[:, None]
    return filt(y, 'low', 2400) / (len(notes) * 3)

def bass_note(m, d):
    tt = t_(d); f = hz(m)
    y = np.sin(2 * np.pi * f * tt) + .2 * np.sin(4 * np.pi * f * tt)
    return y * np.minimum(1, tt / .008) * np.exp(-tt * 2.2) * smooth((d - tt) / .05)

def kick(v=1.):
    tt = t_(.4); f = 48 + 70 * np.exp(-tt / .03)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9) * v
def snap(v=1.):
    d = .22; x = np.zeros(len(t_(d)))
    for o, g in ((0, 1), (.009, .7), (.019, .5)):
        n0 = int(o * SR); s = filt(rng.standard_normal(len(t_(d - o))), 'band', [1200, 6000]) * np.exp(-t_(d - o) * (60 if o < .015 else 22))
        x[n0:n0 + len(s)] += s * g
    return x * v * .5
def shaker(v=1.):
    d = .09; return filt(rng.standard_normal(len(t_(d))), 'band', [6000, 11000]) * np.sin(np.pi * t_(d) / d) ** 2 * v * .35
def block(f=1400, v=1.):   # detik kiraan undur
    tt = t_(.12); return (np.sin(2 * np.pi * f * tt) + .4 * np.sin(2 * np.pi * f * 2.3 * tt)) * np.exp(-tt * 45) * v

def whoosh(d=.7, f0=300, f1=3500, peak=.75):
    n = len(t_(d)); x = rng.standard_normal((n, 2)); y = np.zeros_like(x); seg = 1024
    for i in range(0, n, seg):
        p = i / n; fc = f0 * (f1 / f0) ** p
        y[i:i + seg] = filt(x[max(0, i - 4096):i + seg], 'band', [fc * .6, min(fc * 1.6, SR / 2 - 100)])[-len(x[i:i + seg]):]
    tt = np.linspace(0, 1, n); env = np.where(tt < peak, smooth(tt / peak) ** 1.5, smooth((1 - tt) / (1 - peak)))
    return y * env[:, None]

# ── Harmoni ── (ketukan_mula, nama, nota pad, akar bass)
CH = {'C': [60, 64, 67, 72], 'G': [59, 62, 67, 71], 'Am': [57, 60, 64, 69], 'F': [57, 60, 65, 69],
      'Fmaj7': [57, 60, 64, 65], 'Cadd9': [60, 62, 67, 72], 'Gsus': [60, 62, 67, 72]}
ROOT = {'C': 36, 'G': 43, 'Am': 45, 'F': 41, 'Fmaj7': 41, 'Cadd9': 36, 'Gsus': 43}
PROG = [(0, 'C'), (4, 'G'), (8, 'Am'), (12, 'F'), (16, 'C'), (20, 'Gsus'), (22, 'G'), (24, 'C'), (28, 'G'),
        (32, 'Am'), (34, 'Fmaj7'), (36, 'Cadd9'), (40, None)]
GAP = (b(23.5), DROP)          # senyap sekejap sebelum drop = kejutan

for (s, c), (e, _) in zip(PROG, PROG[1:]):
    d = b(e - s) + (2.5 if c == 'Cadd9' else .35)
    add('pad', b(s), pad_chord(CH[c], d, a=.9 if s == 0 else .25, r=1.8 if c == 'Cadd9' else .4), .5)

def chord_at(beat):
    c = None
    for s, name in PROG:
        if name and beat >= s: c = name
    return c

# Ukulele: corak strum D . D U . U D U  (ketukan 0 .. 4)
STRUM = [(0, 1, 'd'), (1, .7, 'd'), (1.5, .5, 'u'), (2.5, .55, 'u'), (3, .75, 'd'), (3.5, .5, 'u')]
for bar in range(1, 9):
    for o, v, dirn in STRUM:
        beat = bar * 4 + o
        if beat < 6 or 23.5 <= beat < 24 or beat >= 34: continue
        if bar < 2 and o not in (0, 3): continue          # masuk perlahan-lahan
        notes = [n + 12 for n in CH[chord_at(beat)][:3]] + [CH[chord_at(beat)][3]]
        if dirn == 'u': notes = notes[::-1]
        for k, m in enumerate(notes):
            add('uke', b(beat) + k * .012, pluck(hz(m), 1.2, .45 if dirn == 'd' else .6), v * .27, pan=-.25 + k * .05)

# Kotak muzik: arpeggio di intro, melodi cangkuk selepas drop
for beat in np.arange(0, 22, .5):
    c = chord_at(beat); tones = [n + 12 for n in CH[c]]
    pat = [0, 1, 2, 3, 2, 1, 2, 1]
    m = tones[pat[int(beat * 2) % 8]]
    v = .11 if beat < 8 else .07
    add('glock', b(beat), bell(hz(m), 1.4), v, pan=.35 * np.sin(beat))
HOOK = [(24, 76, 1), (25, 79, .5), (25.5, 81, .5), (26, 79, 1), (27, 76, .5), (27.5, 74, .5),
        (28, 74, 1), (29, 71, .5), (29.5, 74, .5), (30, 79, 1.5), (31.5, 81, .5),
        (32, 84, 1), (33, 83, .5), (33.5, 81, .5), (34, 81, 2), (36, 79, .5), (36.5, 76, .5), (37, 84, 3)]
for beat, m, dur in HOOK:
    add('glock', b(beat), bell(hz(m), 2.2 if dur >= 2 else 1.6), .2, pan=.15)
    add('glock', b(beat) + .006, bell(hz(m + 12), 1.0), .045, pan=-.3)

# Dram ringan: bar 2 hingga shutter (kecuali celah senyap)
for beat in np.arange(8, 34, .5):
    if GAP[0] <= b(beat) < GAP[1]: continue
    o = beat % 4; full = beat >= 24
    if o in (0, 2.5) or (full and o == 1.5): add('drum', b(beat), kick(1 if full else .75), .55)
    if o in (1, 3): add('drum', b(beat), snap(), .5 if full else .38, pan=.1)
    add('drum', b(beat), shaker(1 if beat % 1 == .5 else .6), .5, pan=.35)
    if full: add('drum', b(beat) + BEAT / 4, shaker(.35), .5, pan=-.35)

# Bass selepas drop
for beat in np.arange(24, 34, .5):
    o = beat % 4
    if o in (0, 1.5, 2, 3.5):
        add('bass', b(beat), bass_note(ROOT[chord_at(beat)], BEAT * .95), .42)

# ── Kesan bunyi ──
for t in (CUT_AB, CUT_BC, CUT_CD, CUT_EG):            # whoosh lembut pada setiap lebur silang
    w = whoosh(.8, 250, 2800, .7); add('fx', t - .56, w, .09)
add('fx', b(16) + .05, whoosh(.65, 400, 5000, .85), .07)  # zum masuk babak D
for i, m in enumerate([84, 88, 91, 96, 100]):           # kilauan semasa zum
    add('fx', 10.55 + i * .055, bell(hz(m), 1.2), .07, pan=-.4 + i * .2)
for i, t in enumerate(HEARTS):                          # bunyi "bloop" hati
    tt = t_(.18); f = 700 + 900 * (1 - np.exp(-tt / .04)) + i * 120
    add('fx', t, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 20), .12, pan=.2 + i * .15)

# Riser sebelum drop + celah senyap + boom
r0, r1 = b(20), GAP[0]
rn = len(t_(r1 - r0)); rt = np.linspace(0, 1, rn)
ris = whoosh(r1 - r0, 200, 9000, .995) * (rt ** 2)[:, None] * 1.4
tone = np.sin(2 * np.pi * np.cumsum(220 * 4 ** rt) / SR) * rt ** 3 * .25
add('fx', r0, ris, .22); add('fx', r0, tone, .5)
for k in range(8):                                     # snap makin rapat
    t = b(22) + b(1.5) * (1 - .5 ** (k * .6 + .01)) / 1.0
    if t < GAP[0]: add('drum', t, snap(.4 + .08 * k), .5)
tt = t_(1.6)
boom = np.sin(2 * np.pi * np.cumsum(38 + 60 * np.exp(-tt / .05)) / SR) * np.exp(-tt * 2.6)
boom += filt(rng.standard_normal(len(tt)), 'low', 1800) * np.exp(-tt * 9) * .5
add('fx', DROP, boom, .55)
add('fx', DROP - .35, whoosh(.4, 600, 7000, .98), .2)

for t in COUNT:                                       # 3 · 2 · 1
    add('fx', t, block(1500 if t < COUNT[-1] else 1900), .18)
# Rana kamera
tt = t_(.08)
click = filt(rng.standard_normal(len(tt)), 'band', [1500, 9000]) * np.exp(-tt * 90)
add('fx', SHUTTER - .002, click, .4); add('fx', SHUTTER + .07, click * .7, .35)
add('fx', SHUTTER, filt(rng.standard_normal(len(t_(1.2))), 'band', [300, 3000]) * np.exp(-t_(1.2) * 4), .05)
for i, m in enumerate([72, 79, 84, 88]):              # loceng tajuk penutup
    add('fx', b(36) + i * .09, bell(hz(m), 2.5), .08, pan=-.3 + i * .2)

# ── Celah senyap, gema, mix ──
g = np.ones(N); i0, i1 = int(GAP[0] * SR), int(GAP[1] * SR); f = int(.03 * SR)
g[i0:i1] = 0; g[i0 - f:i0] = np.linspace(1, 0, f)
for k in ('pad', 'uke', 'glock', 'drum'): bus[k] *= g[:, None]
bus['pad'][:int(b(8) * SR)] *= .75   # intro lebih lembut

# sidechain lembut: pad & ukulele "bernafas" pada kick selepas drop
duck = np.ones(N)
for beat in np.arange(24, 34, 1):
    i = int(b(beat) * SR); n = int(.3 * SR); duck[i:i + n] = np.minimum(duck[i:i + n], 1 - .35 * np.exp(-np.arange(n) / SR / .09))
bus['pad'] *= duck[:, None]; bus['uke'] *= (.5 + .5 * duck)[:, None]

dry = sum(bus.values())
send = sum(bus[k] * v for k, v in sends.items())
irn = int(2.4 * SR); it = np.arange(irn) / SR
ir = rng.standard_normal((irn, 2)) * np.exp(-it * 2.6)[:, None]
ir = filt(ir, 'low', 5500); ir[:int(.02 * SR)] = 0
wet = np.stack([fftconvolve(send[:, c], ir[:, c])[:N] for c in range(2)], 1) * .09
mix = filt(dry + wet, 'high', 30)

# fade masuk/keluar mengikut garis masa video
tt = np.arange(N) / SR
mix *= smooth(tt / .4)[:, None] * smooth((DUR - tt) / 1.6)[:, None]
mix = mix[:int(DUR * SR)]
peak = np.abs(mix).max(); mix = mix / peak * .89
mix = np.tanh(mix * 1.15) / np.tanh(1.15) * .92          # pengehad lembut
os.makedirs(os.path.join(D, 'out'), exist_ok=True)
pcm = (np.clip(mix, -1, 1) * 32767).astype('<i2')
with wave.open(os.path.join(D, 'out', 'mix.wav'), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('out/mix.wav', f'{DUR:.2f}s', 'puncak', round(float(peak), 3))
