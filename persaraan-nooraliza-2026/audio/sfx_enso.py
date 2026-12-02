#!/usr/bin/env python3
"""Kesan bunyi versi Ensō di atas out/mix_ceria.wav → out/mix_enso.wav.
Sapuan berus (hingar band-pass, ikut laju berus 0.9–6.9 s), hentakan cop (22.95 s), dan 'klik' lampu menyala (7.3 s).
Semua dalam satu bilik (gema pendek dikongsi). Berkala: tiada bunyi melintasi sambungan gelung."""
import os, wave
import numpy as np
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR = 48000
w = wave.open(os.path.join(D, 'out/mix_ceria.wav')); m = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2) / 32767.0; N = len(m)
rng = np.random.default_rng(11); t = np.arange(N) / SR
def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
fx = np.zeros(N)
# sapuan berus: laju = terbitan eio
u = np.clip((t - .9) / 6.0, 0, 1); sp = np.where(u < .5, 12 * u * u, 12 * (1 - u) ** 2) * ((t > .9) & (t < 6.9))
brush = bp(rng.standard_normal(N), 1800, 7000) * .55 + bp(rng.standard_normal(N), 300, 1200) * .3
grain = 1 + .5 * bp(rng.standard_normal(N), 20, 60) / .05
fx += brush * np.clip(sp, 0, 3) / 3 * np.clip(grain, .3, 2) * .09
# lift berus (hembusan pendek) pada 6.9
k = (t > 6.85) & (t < 7.2); fx[k] += bp(rng.standard_normal(k.sum()), 2000, 8000) * np.exp(-(t[k] - 6.85) / .06) * .05
# klik lampu menyala
i = int(7.30 * SR); n = int(.04 * SR); fx[i:i + n] += bp(rng.standard_normal(n), 1500, 6000) * np.exp(-np.arange(n) / (.004 * SR)) * .25
# hentakan cop
i = int(22.95 * SR); n = int(.35 * SR); tt = np.arange(n) / SR
fx[i:i + n] += (np.sin(2 * np.pi * (70 + 60 * np.exp(-tt / .02)) * tt) * np.exp(-tt / .09) * .5 + bp(rng.standard_normal(n), 400, 3000) * np.exp(-tt / .015) * .3)
# bilik: gema pendek
ir = rng.standard_normal(int(.6 * SR)) * np.exp(-np.arange(int(.6 * SR)) / (.12 * SR)); ir /= np.sqrt((ir ** 2).sum())
L = len(fx) + len(ir); F = 1 << (L - 1).bit_length(); wet = np.fft.irfft(np.fft.rfft(fx, F) * np.fft.rfft(ir, F), F)[:N]
fx = fx + wet * .25
y = m + np.stack([fx * .95, fx], 1)
y *= .95 / max(1e-9, np.abs(y).max()) if np.abs(y).max() > .95 else 1
with wave.open(os.path.join(D, 'out/mix_enso.wav'), 'wb') as o:
    o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((y * 32767).astype('<i2').tobytes())
print('out/mix_enso.wav')
