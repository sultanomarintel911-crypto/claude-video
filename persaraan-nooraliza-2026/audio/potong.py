#!/usr/bin/env python3
"""Potong lagu (audio/src/lagu.mp3, 64 BPM, bar pertama pada 0.48 s) → out/mix.wav, tepat 30 s & gelung lancar.
Susunan: intro bar 0–1 (0.48–7.98 s) + korus kedua bar 23–28 (86.73–109.23 s).
Sambungan: lebur silang kuasa-sama 0.5 s pada garis bar; ekor 1.6 s selepas 30 s dipudarkan dan dilipat ke awal."""
import os, subprocess, wave
import numpy as np
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR = 48000
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(D, 'audio/src/lagu.mp3'), '-f', 's16le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
a = np.frombuffer(raw, '<i2').reshape(-1, 2) / 32767.0
s = lambda t: int(round(t * SR))
BAR, B0 = 3.75, .48
INTRO = (B0, B0 + 2 * BAR); KORUS = (B0 + 23 * BAR, B0 + 29 * BAR)
X, TAIL, N = .5, 1.6, s(30)
out = np.zeros((N + s(TAIL) + s(X), 2))
def place(src0, src1, dst, fin, fout):
    seg = a[s(src0):s(src1)].copy(); n = len(seg); tt = np.arange(n) / SR
    if fin: seg *= np.sin(np.clip(tt / fin, 0, 1) * np.pi / 2)[:, None]
    if fout: seg *= np.cos(np.clip((tt - (n / SR - fout)) / fout, 0, 1) * np.pi / 2)[:, None]
    out[s(dst):s(dst) + n] += seg
L1 = INTRO[1] - INTRO[0]
place(INTRO[0], INTRO[1] + X / 2, 0, 0, X)                                   # intro, pudar keluar di sambungan
place(KORUS[0] - X / 2, KORUS[1] + TAIL, L1 - X / 2, X, TAIL)                 # korus, pudar keluar 1.6 s di hujung
y = out[:N].copy(); y[:len(out) - N] += out[N:]                              # lipat ekor ke awal
y *= .95 / np.max(np.abs(y))
os.makedirs(os.path.join(D, 'out'), exist_ok=True)
with wave.open(os.path.join(D, 'out/mix.wav'), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype('<i2').tobytes())
print('out/mix.wav 30 s: intro %.2f–%.2f + korus %.2f–%.2f' % (*INTRO, *KORUS))
