#!/usr/bin/env python3
"""Lagu asli 'Lambaian Kasih' — 64 BPM, D major, 8 bar = tepat 30 s, gelung lancar → out/mix.wav (48 kHz stereo).
Piano (arpeggio + melodi), pad strings, kotak muzik pada separuh kedua, gema. Semua disintesis dengan numpy.
Ekor gema di hujung dilipat ke awal supaya gelung tidak berbunyi 'terpotong'."""
import os, wave
import numpy as np
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 48000; DUR = 30.0; N = int(DUR * SR); TAIL = int(6 * SR)
BEAT = 60 / 64; BAR = BEAT * 4
rng = np.random.default_rng(3)
L = np.zeros((N + TAIL, 2))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)

def put(sig, t, pan=0.0, g=1.0):
    i = int(t * SR); n = min(len(sig), len(L) - i)
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    L[i:i + n, 0] += sig[:n] * l * g; L[i:i + n, 1] += sig[:n] * r * g

def piano(m, d, v=1.0):
    f = hz(m); n = int((d + 1.6) * SR); t = np.arange(n) / SR; x = np.zeros(n)
    B = 0.0004
    for h, a in [(1, 1), (2, .45), (3, .22), (4, .12), (5, .06), (6, .03)]:
        fh = f * h * np.sqrt(1 + B * h * h)
        if fh > 16000: break
        x += a * np.sin(2 * np.pi * fh * t + rng.random() * 6) * np.exp(-t * (1.1 + h * .55) * (f / 300) ** .35)
    x *= np.minimum(1, t / .004)
    rel = np.ones(n); k = int(d * SR); rel[k:] = np.exp(-(t[k:] - d) / .35); x *= rel
    hammer = rng.standard_normal(int(.01 * SR)) * np.exp(-np.arange(int(.01 * SR)) / (.002 * SR)) * .05
    x[:len(hammer)] += hammer
    return x * v * .22

def strings(m, d, v=1.0):
    n = int((d + 1.2) * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for det in (-.006, -.002, .003, .007):
        ph = hz(m) * (1 + det) * t + rng.random(); x += 2 * (ph - np.floor(ph + .5))
    # lowpass satu kutub (lembut)
    a = np.exp(-2 * np.pi * 1400 / SR); y = np.zeros(n); acc = 0.0
    y = lowpass(x, 1400); y = lowpass(y, 2200)
    env = np.minimum(1, t / 1.1) * np.where(t > d, np.exp(-(t - d) / .5), 1)
    vib = 1 + .02 * np.sin(2 * np.pi * 4.8 * t)
    return y * env * vib * v * .028

def lowpass(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / np.sqrt(1 + (f / fc) ** 4), len(x))

def musicbox(m, v=1.0):
    n = int(2.5 * SR); t = np.arange(n) / SR; f = hz(m)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 2.2) + .35 * np.sin(2 * np.pi * f * 4.2 * t) * np.exp(-t * 7) + .15 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 4)
    return x * np.minimum(1, t / .002) * v * .08

# Progresi (bar): Dmaj7 | A/C# | Bm7 | Gmaj7 | Em7 | F#m7 | Gmaj7 | A7sus4→A7
BASS = [38, 37, 35, 31, 40, 42, 43, 33]
CH = [[62, 66, 69, 73], [61, 64, 69, 73], [59, 62, 66, 69], [55, 59, 62, 66], [52, 55, 59, 62], [54, 57, 61, 64], [55, 59, 62, 66], [57, 62, 64, 67]]
MEL = [[(78, 0, 2), (76, 2, 1), (74, 3, 1)], [(76, 0, 3), (73, 3, 1)], [(74, 0, 2), (78, 2, 2)], [(79, 0, 3), (78, 3, .5), (76, 3.5, .5)],
       [(74, 0, 2), (76, 2, 1), (79, 3, 1)], [(81, 0, 3), (78, 3, 1)], [(83, 0, 2), (81, 2, 1), (79, 3, 1)], [(76, 0, 2), (79, 2, 1), (73, 3, 1)]]
ARP = [0, 1, 2, 3, 2, 1, 2, 3]
for b in range(8):
    t0 = b * BAR; dyn = [.7, .72, .78, .82, .9, .95, 1.0, .9][b]
    put(piano(BASS[b], BAR * .95, .9 * dyn), t0, -.15)
    put(piano(BASS[b] + 12, BAR * .45, .45 * dyn), t0 + BEAT * 2, -.15)
    for i, k in enumerate(ARP):
        hum = (rng.random() - .5) * .012
        put(piano(CH[b][k], BEAT * .55, (.38 + .08 * (i % 2 == 0)) * dyn), t0 + i * BEAT / 2 + hum, -.35 + .2 * k)
    if b == 7: put(piano(61, BEAT, .3), t0 + BEAT * 3, .1)    # A7: C# memimpin balik ke D
    for m, s, d in MEL[b]:
        put(piano(m, d * BEAT, .75 * dyn), t0 + s * BEAT + .008, .12)
        if b >= 4: put(musicbox(m + 12, .9), t0 + s * BEAT + .01, .35)
    for m in CH[b][:3]: put(strings(m, BAR, .55 + .6 * (b >= 4)), t0, (m % 3 - 1) * .4)
    put(strings(BASS[b] + 12, BAR, .5 + .4 * (b >= 4)), t0, 0)

# Gema: IR hingar menyusut (stereo, nyahkorelasi), via FFT
def reverb(x, sec=3.2, wet=.32):
    n = int(sec * SR); t = np.arange(n) / SR; out = np.zeros_like(x)
    for c in range(2):
        ir = rng.standard_normal(n) * np.exp(-t * 6.9 / sec); ir = lowpass(ir, 5000); ir[:int(.02 * SR)] *= np.linspace(0, 1, int(.02 * SR)); ir /= np.sqrt(np.sum(ir ** 2))
        m = len(x) + n; F = 1 << (m - 1).bit_length()
        out[:, c] = np.fft.irfft(np.fft.rfft(x[:, c], F) * np.fft.rfft(ir, F), F)[:len(x)]
    return x * (1 - wet) + out * wet * 1.3
L = reverb(L)
Y = L[:N].copy(); Y[:TAIL] += L[N:N + TAIL]          # lipat ekor → gelung lancar
Y /= np.max(np.abs(Y)) / .89
os.makedirs(os.path.join(D, 'out'), exist_ok=True)
with wave.open(os.path.join(D, 'out/mix.wav'), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((Y * 32767).astype('<i2').tobytes())
print('out/mix.wav', DUR, 's')
