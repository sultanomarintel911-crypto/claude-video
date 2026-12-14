#!/usr/bin/env python3
"""Lagu asli lo-fi chill 90 BPM untuk reel The Grinds -> out/mix.wav (48 kHz stereo).

Semua bunyi disintesis dalam kod: piano elektrik (FM), bes lembut, dram lo-fi berayun,
desis piring hitam, ditambah bunyi ombak sebenar dari klip pantai (jika ada).
Struktur ikut timeline.json: intro (kunci sahaja) -> groove -> outro (kord akhir bergema).
"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

D = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(D, "timeline.json")))
SR = 48000
BPM = TL["bpm"]
B = 60 / BPM
DUR = TL["beats_total"] * B + 2.0  # ekor gema
N = int(DUR * SR)
rng = np.random.default_rng(11)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def t_(d):
    return np.arange(int(d * SR)) / SR


def add(buf, x, t, g=1.0, pan=0.0):
    n0 = int(t * SR)
    if n0 >= len(buf):
        return
    x = x[: len(buf) - n0]
    if x.ndim == 1:
        l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
        buf[n0:n0 + len(x), 0] += x * g * l * 1.414
        buf[n0:n0 + len(x), 1] += x * g * r * 1.414
    else:
        buf[n0:n0 + len(x)] += x * g


def onepole_lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    from scipy.signal import lfilter
    return lfilter([1 - a], [1, -a], x, axis=0)


def biquad(x, kind, fc, q=0.707):
    from scipy.signal import butter, sosfilt
    sos = butter(2, fc, btype=kind, fs=SR, output="sos")
    return sosfilt(sos, x, axis=0)


# ---------------------------------------------------------------- instrumen
def epiano(f, d, v=1.0):
    """Piano elektrik gaya Rhodes: FM 1:1 dengan indeks menyusut + sedikit 'tine'."""
    tt = t_(d)
    idx = 1.6 * np.exp(-tt / 0.35) + 0.25
    mod = np.sin(2 * np.pi * f * tt) * idx
    car = np.sin(2 * np.pi * f * tt + mod)
    tine = np.sin(2 * np.pi * f * 7.0 * tt) * np.exp(-tt / 0.03) * 0.15
    env = np.exp(-tt / 1.6) * (1 - np.exp(-tt / 0.004))
    rel = np.ones_like(tt)
    nr = int(0.25 * SR)
    rel[-nr:] = np.linspace(1, 0, nr)
    return (car + tine) * env * rel * v


def bass(f, d, v=1.0):
    tt = t_(d)
    x = np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 2 * f * tt)
    env = (1 - np.exp(-tt / 0.01)) * np.exp(-tt / 0.9)
    nr = int(0.08 * SR)
    env[-nr:] *= np.linspace(1, 0, nr)
    return np.tanh(x * 1.3) * env * v


def kick(v=1.0):
    tt = t_(0.5)
    f = 48 + 70 * np.exp(-tt / 0.04)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-tt / 0.18) * v


def snare(v=1.0):
    tt = t_(0.35)
    nz = biquad(rng.standard_normal(len(tt)), "bandpass", [900, 6000]) * np.exp(-tt / 0.09)
    tone = np.sin(2 * np.pi * 185 * tt) * np.exp(-tt / 0.05)
    return (nz * 0.9 + tone * 0.5) * v


def hat(v=1.0, open_=False):
    d = 0.2 if open_ else 0.06
    tt = t_(d)
    return biquad(rng.standard_normal(len(tt)), "highpass", 7000) * np.exp(-tt / (0.07 if open_ else 0.015)) * v


# ---------------------------------------------------------------- susunan
# Kord (MIDI) satu bar setiap satu: Gmaj7 - F#m7 - Em9 - A13sus  (D major, lo-fi)
CH = [[55, 59, 62, 66], [54, 57, 61, 64], [52, 55, 59, 62, 66], [57, 62, 64, 67, 71]]
ROOT = [43, 42, 40, 45]
G0, G1 = TL["groove"]  # beat mula/tamat groove penuh
BT = TL["beats_total"]

keys = np.zeros((N, 2))
drm = np.zeros((N, 2))
bs = np.zeros((N, 2))

for bar in range(int(np.ceil(BT / 4)) + 1):
    t0 = bar * 4 * B
    if t0 >= BT * B:
        # kord akhir bergema
        for k, m in enumerate(CH[0] + [69]):
            add(keys, epiano(hz(m), 3.5, 0.32), t0 + k * 0.03, 1, pan=-0.3 + 0.15 * k)
        break
    c = CH[bar % 4]
    # kord dimainkan sedikit 'strum' (lambat sikit setiap not), dan ulang pada beat 2.5
    for k, m in enumerate(c):
        add(keys, epiano(hz(m), 4 * B, 0.30), t0 + k * 0.018, 1, pan=-0.35 + 0.18 * k)
    for k, m in enumerate(c[1:]):
        add(keys, epiano(hz(m + 12), 1.2 * B, 0.12), t0 + 2.5 * B + k * 0.015, 1, pan=0.3)
    if G0 * B <= t0 < G1 * B:
        r = ROOT[bar % 4]
        add(bs, bass(hz(r), 1.4 * B, 0.55), t0)
        add(bs, bass(hz(r), 0.9 * B, 0.40), t0 + 2.5 * B)
        add(bs, bass(hz(r + 7), 0.8 * B, 0.35), t0 + 3.25 * B)

swing = 0.06 * B
for b in range(BT):
    t = b * B
    if not (G0 <= b < G1):
        continue
    if b % 4 in (0,):
        add(drm, kick(0.95), t)
    if b % 4 == 2:
        add(drm, kick(0.6), t + 0.5 * B + swing)
        add(drm, kick(0.8), t)
    if b % 2 == 1:
        add(drm, snare(0.55), t + 0.01)
    add(drm, hat(0.22), t, pan=0.25)
    add(drm, hat(0.14), t + 0.5 * B + swing, pan=0.25)
    if b % 8 == 7:
        add(drm, hat(0.12, True), t + 0.5 * B + swing, pan=0.25)

# sidechain lembut dari kick
sc = np.ones(N)
for b in range(G0, G1):
    if b % 2 == 0:
        n0 = int(b * B * SR)
        n1 = min(N, n0 + int(0.3 * SR))
        tt = np.arange(n1 - n0) / SR
        sc[n0:n1] = np.minimum(sc[n0:n1], 1 - 0.35 * np.exp(-tt / 0.12))

keys = onepole_lp(keys, 3800)
bs = biquad(bs, "lowpass", 300)
drm = biquad(drm, "lowpass", 9000)

# gema ringkas (bilik) untuk kunci
def reverb(x, mix=0.25):
    out = x.copy()
    for dly, g in [(0.031, 0.5), (0.047, 0.42), (0.071, 0.36), (0.113, 0.3), (0.173, 0.22), (0.241, 0.16)]:
        n = int(dly * SR)
        out[n:, 0] += x[:-n, 1] * g * mix
        out[n:, 1] += x[:-n, 0] * g * mix
    return onepole_lp(out, 5000)


keys = reverb(keys, 0.5)
mus = keys * sc[:, None] * 0.9 + bs * sc[:, None] + drm * 0.8

# desis piring hitam + 'wow' halus
crackle = np.zeros(N)
idx = rng.integers(0, N, int(DUR * 25))
crackle[idx] = rng.standard_normal(len(idx)) * 0.25
crackle = biquad(crackle, "highpass", 1500)
hiss = biquad(rng.standard_normal(N) * 0.004, "bandpass", [2000, 8000])
mus += np.stack([crackle + hiss, crackle * 0.8 + hiss], 1) * 0.5

# ombak sebenar dari klip pantai
wave_src = sys.argv[1] if len(sys.argv) > 1 else ""
if wave_src and os.path.exists(wave_src):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", wave_src, "-ac", "2", "-ar", str(SR),
                          "-f", "f32le", "-"], capture_output=True).stdout
    w = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
    w = biquad(w, "highpass", 120)
    reps = int(np.ceil(N / len(w)))
    w = np.concatenate([w] * reps)[:N]
    w /= np.max(np.abs(w)) + 1e-9
    mus += w * 0.10

# fade masuk/keluar dan normalisasi
fade_in = int(0.3 * SR)
mus[:fade_in] *= np.linspace(0, 1, fade_in)[:, None]
fo0 = int((BT * B - 1.5) * SR)
mus[fo0:] *= np.linspace(1, 0, N - fo0)[:, None] ** 1.5
mus = np.tanh(mus / (np.max(np.abs(mus)) + 1e-9) * 1.2) * 0.89
os.makedirs(os.path.join(D, "out"), exist_ok=True)
sf.write(os.path.join(D, "out", "mix.wav"), mus.astype(np.float32), SR)
print("mix.wav", round(DUR, 2), "s")
