"""Lagu piano asli untuk video hari jadi (D major, 80 BPM, 4/4). Tiada kesan bunyi, piano + gesekan lembut sahaja.
python3 muzik.py  ->  out/muzik.wav  (48 kHz stereo)
Struktur bar (1 bar = 3 s) diselaraskan dengan babak dalam render.py:
  bar 0 pengenalan (kiraan filem) | bar 1-2 tajuk | bar 3-59 babak | bar 60-63 penutup | bar 64 gema
"""
import numpy as np, wave, os

SR = 48000
BPM = 80
BEAT = 60 / BPM
BAR = 4 * BEAT
NBARS = 65
TOTAL = NBARS * BAR + 2.0
N = int(TOTAL * SR)
rng = np.random.default_rng(7)

def hz(m): return 440.0 * 2 ** ((m - 69) / 12)

L = np.zeros(N); R = np.zeros(N)

def piano(m, t, dur, vel, pan=0.0):
    """Piano sintetik: separa harmonik tak harmonik, tiga tali sedikit sumbang, ketukan tukul lembut."""
    f0 = hz(m)
    ring = min(dur + 1.6, 7.0)
    n = int(ring * SR); tt = np.arange(n) / SR
    B = 0.00035
    out = np.zeros(n)
    bright = 0.55 + 0.6 * vel
    for k in range(1, 13):
        fk = f0 * k * np.sqrt(1 + B * k * k)
        if fk > 12000: break
        amp = (1.0 / k ** (1.45 - 0.5 * vel)) * (bright if k > 3 else 1.0)
        dec = (0.55 + 0.012 * f0 / 10) * (1 + 0.35 * (k - 1))   # separa tinggi pudar lebih cepat
        env = 0.72 * np.exp(-tt * dec) + 0.28 * np.exp(-tt * dec * 0.22)
        for d in (-0.9, 0.0, 1.1):                                 # tiga tali
            out += amp * env * np.sin(2 * np.pi * (fk * (1 + d * 0.00035)) * tt + rng.uniform(0, 6.28)) / 3
    att = np.minimum(1, tt / 0.004)
    # lepas pedal
    rel_t = dur + 0.25
    rel = np.where(tt < rel_t, 1.0, np.exp(-(tt - rel_t) * 3.5))
    out *= att * rel
    # tukul: hingar pendek ditapis
    hn = int(0.025 * SR)
    noise = rng.standard_normal(hn) * np.exp(-np.arange(hn) / (0.004 * SR))
    noise = np.convolve(noise, np.ones(12) / 12, 'same')
    out[:hn] += noise * 0.02 * vel
    out *= vel * 0.22 * (1.0 if m > 50 else 0.85)
    i0 = int(t * SR); i1 = min(N, i0 + n)
    gl = np.sqrt(0.5 * (1 - pan)); gr = np.sqrt(0.5 * (1 + pan))
    L[i0:i1] += out[:i1 - i0] * gl; R[i0:i1] += out[:i1 - i0] * gr

def strings(notes, t0, t1, level):
    """Gesekan lembut: harmonik terhad, vibrato perlahan, serangan dan lepasan panjang."""
    i0 = int(t0 * SR); i1 = min(N, int((t1 + 1.8) * SR))
    tt = np.arange(i1 - i0) / SR
    dur = t1 - t0
    env = np.minimum(1, tt / 1.4) * np.where(tt < dur, 1.0, np.exp(-(tt - dur) * 2.2))
    for j, m in enumerate(notes):
        f = hz(m)
        for side, det in ((0, -0.0025), (1, 0.0028)):
            vib = 1 + 0.0022 * np.sin(2 * np.pi * (4.6 + 0.3 * j) * tt + j)
            ph = 2 * np.pi * np.cumsum(f * (1 + det) * vib) / SR
            sig = sum(np.sin(k * ph) / k ** 1.8 for k in range(1, 6))
            sig *= env * level * 0.05
            (L if side == 0 else R)[i0:i1] += sig

# ---------- harmoni ----------
# akord: (bass, [nada tangan kiri arpeggio], [nada gesekan])
C = {
 'D':     (38, [50, 57, 62, 66], [62, 66, 69]),
 'Dadd9': (38, [50, 57, 64, 66], [62, 64, 69]),
 'A/C#':  (37, [49, 57, 61, 64], [61, 64, 69]),
 'Bm7':   (35, [47, 54, 57, 62], [59, 62, 66]),
 'Gmaj7': (31, [43, 50, 54, 59], [59, 62, 66]),
 'G':     (31, [43, 50, 55, 59], [59, 62, 67]),
 'A':     (33, [45, 52, 57, 61], [61, 64, 69]),
 'Em7':   (28, [40, 47, 55, 59], [59, 62, 67]),
 'F#m7':  (30, [42, 49, 57, 61], [61, 64, 69]),
 'Asus':  (33, [45, 52, 57, 62], [62, 64, 69]),
}
A  = ['D', 'A/C#', 'Bm7', 'Gmaj7']
LF = ['Em7', 'F#m7', 'Gmaj7', 'A']
BR = ['Bm7', 'Gmaj7', 'D', 'A']
mA  = [[(0, 78, 1.5), (1.5, 76, .5), (2, 74, 1), (3, 69, 1)], [(0, 73, 1.5), (1.5, 74, .5), (2, 76, 2)],
       [(0, 74, 1.5), (1.5, 73, .5), (2, 71, 1), (3, 66, 1)], [(0, 67, 1), (1, 69, 1), (2, 71, 2)]]
mA2 = [[(0, 78, 1.5), (1.5, 76, .5), (2, 74, 1), (3, 78, 1)], [(0, 76, 1), (1, 78, 1), (2, 76, 1), (3, 73, 1)],
       [(0, 74, 2), (2, 71, 1), (3, 74, 1)], [(0, 76, 3), (3, 74, 1)]]
mLF = [[(0, 71, 1), (1, 76, 1), (2, 79, 2)], [(0, 81, 1.5), (1.5, 79, .5), (2, 78, 2)],
       [(0, 76, 1), (1, 78, 1), (2, 79, 1), (3, 74, 1)], [(0, 76, 2), (2, 73, 1), (3, 69, 1)]]
mBR = [[(0, 78, 2), (2, 74, 2)], [(0, 71, 1), (1, 74, 1), (2, 76, 2)],
       [(0, 78, 1.5), (1.5, 76, .5), (2, 74, 2)], [(0, 73, 2), (2, 76, 2)]]
mFI = [[(0, 71, 1), (1, 74, 1), (2, 78, 2)], [(0, 76, 1), (1, 78, 1), (2, 81, 2)],
       [(0, 78, 2), (2, 76, 1), (3, 74, 1)], [(0, 76, 4)]]
AG = A[:3] + ['G']
# (akord, melodi, tahap gesekan, jarang?) bagi setiap bahagian 4 bar dalam badan lagu
SECT = [(A, mA, 0, False), (A, mA2, 0.45, False), (LF, mLF, 0.7, False), (BR, mBR, 0.4, True),
        (A, mA, 0.8, False), (A, mA2, 0.85, False), (LF, mLF, 0.95, False), (AG, mA, 0.9, False),
        (BR, mBR, 0.5, True), (A, mA, 0.8, False), (A, mA2, 0.85, False), (LF, mLF, 1.0, False),
        (BR, mBR, 0.6, True), (AG, mA, 1.1, False)]
prog = ['Dadd9', 'Gmaj7', 'A']
mel = {1: [(0, 74, 2), (2, 71, 2)], 2: [(0, 73, 2), (2, 76, 2)]}
SLV = {}; SPARSE = {0, 1, 2}; DOUBLE = set()
for ch, ph, lv, sp in SECT:
    for i in range(4):
        b0 = len(prog); prog.append(ch[i]); mel[b0] = ph[i]; SLV[b0] = lv
        if sp: SPARSE.add(b0)
for b0 in range(len(prog) - 4, len(prog)): DOUBLE.add(b0)
b0 = len(prog); prog.append('A'); mel[b0] = [(0, 76, 2), (2, 73, 2)]; SLV[b0] = 1.0     # peralihan
for i, ch in enumerate(['Gmaj7', 'A', 'Bm7', 'Asus']):
    b0 = len(prog); prog.append(ch); mel[b0] = mFI[i]; SLV[b0] = 1.1
prog.append('D')
assert len(prog) == NBARS, len(prog)
LAST = NBARS - 1
def strings_level(b): return SLV.get(b, 0)
def lh_level(b):
    if b < 3: return 0.27
    if b in SPARSE: return 0.28
    return 0.33

def bar_t(b): return b * BAR

for b, name in enumerate(prog):
    bass, lh, st = C[name]
    t0 = bar_t(b)
    if b == 0:
        for i, m in enumerate([bass + 12] + lh):                       # akord digulung perlahan
            piano(m, t0 + 0.6 + i * 0.22, 2.6, 0.30, pan=-0.2 + 0.1 * i)
        continue
    if b == LAST:
        for i, m in enumerate([bass, bass + 12] + lh + [74, 78, 81]):
            piano(m, t0 + i * 0.12, 4.5, 0.42 if m < 70 else 0.38, pan=-0.3 + 0.07 * i)
        strings(st, t0, t0 + 3.5, 0.9)
        continue
    soft = lh_level(b)
    piano(bass, t0, BAR * 0.95, soft + 0.05, pan=-0.25)
    sparse = b in SPARSE
    pat = [0, 1, 2, 3] if sparse else [0, 1, 2, 3, 2, 1, 2, 3]
    step = BEAT if sparse else BEAT / 2
    for i, idx in enumerate(pat):
        sw = rng.uniform(-0.008, 0.008)
        piano(lh[idx], t0 + i * step + sw, BAR - i * step, soft * (1.0 if i % 2 == 0 else 0.85), pan=-0.15 + 0.08 * idx)
    for (bt, m, d) in mel.get(b, []):
        v = 0.50 if b < 7 else (0.55 if b in SPARSE else 0.6)
        piano(m, t0 + bt * BEAT + rng.uniform(0, 0.01), d * BEAT, v, pan=0.18)
        if b in DOUBLE:
            piano(m - 12, t0 + bt * BEAT + 0.005, d * BEAT, v * 0.45, pan=0.1)  # gandaan oktaf
    if strings_level(b):
        strings(st, t0, t0 + BAR, strings_level(b))

# ---------- gema (konvolusi IR sintetik) ----------
def reverb(x, seed, secs=2.8):
    r = np.random.default_rng(seed)
    n = int(secs * SR); t = np.arange(n) / SR
    ir = r.standard_normal(n) * np.exp(-t * 6.9 / secs)
    ir = np.convolve(ir, np.ones(6) / 6, 'same')                  # redup frekuensi tinggi
    ir[:int(0.012 * SR)] = 0
    ir /= np.sqrt((ir ** 2).sum())
    m = len(x) + n - 1; nf = 1 << (m - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, nf) * np.fft.rfft(ir, nf), nf)[:len(x)]
    return y

wetL = reverb(L, 1); wetR = reverb(R, 2)
outL = L * 0.78 + wetL * 0.42
outR = R * 0.78 + wetR * 0.42
# pudar akhir
fade = np.ones(N); fs = int((TOTAL - 2.2) * SR); fade[fs:] = np.linspace(1, 0, N - fs) ** 2
outL *= fade; outR *= fade
peak = max(np.abs(outL).max(), np.abs(outR).max())
st = np.stack([outL, outR], 1) / peak * 0.89
os.makedirs('out', exist_ok=True)
with wave.open('out/muzik.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes())
print('out/muzik.wav', round(TOTAL, 2), 's')
