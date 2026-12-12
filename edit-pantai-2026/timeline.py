"""Garis masa bersama untuk render.py (gambar) dan mix.py (audio).

Lagu: "Above and Beyond" (Silent Partner), 105.5 BPM: 1 ketukan = 0.569 s, 1 bar = 2.275 s.
Video bermula pada bahagian lembut lagu (SONG0 = 77.64 s); lagu "meletup" tepat pada DROP (ketukan 24).
Setiap potongan jatuh pada ketukan, jadi gambar dan muzik bergerak serentak.
"""
BPM = 105.5
BEAT = 60 / BPM            # 0.5687 s
SONG0 = 77.64              # saat dalam lagu yang jadi 0.0 dalam video (awal breakdown, bar 34)
FPS = 48                   # 2x 24 fps sumber: gerakan kamera lebih licin, isi lukisan tidak bergegar
W, H = 1920, 1080
DUR = 40 * BEAT            # 22.75 s
XF = 0.5                   # panjang lebur silang (s)

def b(n):                  # ketukan -> saat
    return n * BEAT

# Titik potong (saat)
CUT_AB, CUT_BC, CUT_CD = b(6), b(10), b(16)     # 3.41, 5.69, 9.10
DROP = b(24)                                     # 13.65 kejutan: kilat + tumbukan zum + muzik "drop"
CUT_EG = b(28)                                   # 15.93 matahari terbenam
SHUTTER = b(34)                                  # 19.34 kejutan: rana kamera -> polaroid
COUNT = [b(31), b(32), b(33)]                    # 3 · 2 · 1

# Babak terpilih (julat sumber yang bersih, tanpa lebur silang asal)
# vis = julat kelihatan dalam output; src = julat dalam video asal
# kb  = Ken Burns: (zum_mula, zum_akhir, (cx0, cy0), (cx1, cy1)) dalam koordinat ternormal sumber
# Zum dihadkan ≤ 1.07 dan pusat menegak "disemat ke atas" (cy = 0.5/zum) supaya kepala tidak terpotong.
def top(z): return 0.5 / z
CLIPS = [
    dict(id='A', src=(0.30, 3.95), vis=(0.0, CUT_AB + XF / 2),
         kb=(1.07, 1.0, (0.50, top(1.07)), (0.50, 0.50)), grade='day'),
    dict(id='B', src=(5.90, 8.10), vis=(CUT_AB - XF / 2, CUT_BC + XF / 2),
         kb=(1.0, 1.07, (0.50, 0.50), (0.54, 0.50)), grade='day'),
    dict(id='C', src=(8.95, 12.95), vis=(CUT_BC - XF / 2, CUT_CD + XF / 2),
         kb=(1.0, 1.06, (0.50, 0.50), (0.48, top(1.06))), grade='day'),
    # Babak D: zum kejutan ke Mama menyuap adik + gerak perlahan (speed ramp)
    dict(id='D', src=(14.00, 17.85), vis=(CUT_CD - XF / 2, DROP),
         kb=(1.0, 1.04, (0.50, 0.50), (0.50, top(1.04))), grade='day',
         punch=dict(t_in=(b(16), b(17)), t_out=(b(20), b(21.25)), z=1.38, c=(0.72, 0.40)),
         slow=dict(t=(b(16.5), b(20)), k=0.35)),
    # Babak E: potong keras pada DROP, tumbukan zum + kilat + aberasi warna
    dict(id='E', src=(18.75, 21.30), vis=(DROP, CUT_EG + XF / 2),
         kb=(1.0, 1.03, (0.50, 0.50), (0.50, 0.50)), grade='day',
         impact=dict(t=DROP, z=1.2, dur=0.7),
         ramp=dict(t=(DROP, DROP + 0.8), k0=0.45, k1=1.15)),
    dict(id='G', src=(26.00, 29.98), vis=(CUT_EG - XF / 2, SHUTTER),
         kb=(1.0, 1.06, (0.50, 0.50), (0.50, top(1.06))), grade='sunset'),
]

# Kapsyen gaya tipografi kinetik (ikut rujukan pengguna): huruf muncul satu demi satu, tiga lapis:
#   it  = serif italic putih kecil   big/bigc = huruf sempit gergasi merah/krim   sans = sans tebal putih
#   itr = serif italic merah besar
# Item: (teks, gaya, (x, y_atas), jajaran l/c/r) dalam piksel skrin 1920x1080.
# Gaya big/bigc/mega diletak DI BELAKANG orang (topeng segmentasi), yang lain di depan.
GROUPS = [
    dict(t=(b(1.5), b(5.75)), items=[('hari ini', 'it', (1000, 55), 'l'), ('CUTI', 'big', (995, 135), 'l'),
                               ('keluarga', 'sans', (1885, 430), 'r')]),
    dict(t=(b(6.4), b(9.75)), items=[('layang-layang', 'it', (395, 160), 'l'), ('TERBANG', 'bigc', (385, 235), 'l'),
                               ('tinggi', 'itr', (1890, 250), 'r')]),
    dict(t=(b(10.5), b(15.6)), items=[('kita bina', 'it', (970, 18), 'l'), ('ISTANA', 'big', (960, 95), 'l'),
                                ('pasir', 'sans', (1890, 430), 'r')]),
    dict(t=(b(17.1), b(21.5)), items=[('suap sikit,', 'it', (900, 45), 'l'), ('SAYANG', 'big', (890, 120), 'l')]),
    dict(t=(b(24), b(27.7)), glitch=True, items=[('jom', 'it', (45, 8), 'l'), ('KEJAR', 'big@260', (640, 75), 'r'),
                                             ('OMBAK!', 'big@260', (870, 75), 'l')]),
    dict(t=(b(28.6), b(30.9)), items=[('semua...', 'it', (1890, 22), 'r'), ('SENYUM!', 'bigc@240', (1895, 95), 'r')]),
]
# Versi 9:16 (TikTok, 1080x1920): video penuh dalam panel di tengah (tiada orang dipotong), latar kabur atas/bawah.
# Perkataan gergasi duduk di atas panel dan bahagian bawahnya terlindung di belakang kepala dalam panel.
PW, PH = 1080, 1920
PANEL_Y = 640                                     # panel 1080x608 pada y 640..1248
GROUPS_P = [
    dict(t=GROUPS[0]['t'], items=[('hari ini', 'it', (540, 270), 'c'), ('CUTI', 'big@460', (540, 345), 'c'),
                                  ('keluarga', 'sans', (540, 1290), 'c')]),
    dict(t=GROUPS[1]['t'], items=[('layang-layang', 'it', (540, 470), 'c'), ('TERBANG', 'bigc@280', (540, 550), 'c'),
                                  ('tinggi', 'itr', (540, 1280), 'c')]),
    dict(t=GROUPS[2]['t'], items=[('kita bina', 'it', (540, 330), 'c'), ('ISTANA', 'big@360', (540, 405), 'c'),
                                  ('pasir', 'sans', (540, 1290), 'c')]),
    dict(t=GROUPS[3]['t'], items=[('suap sikit,', 'it', (540, 395), 'c'), ('SAYANG', 'big@330', (540, 470), 'c')]),
    dict(t=GROUPS[4]['t'], glitch=True, items=[('jom kejar', 'itr', (540, 300), 'c'), ('OMBAK!', 'big@330', (540, 440), 'c')]),
    dict(t=GROUPS[5]['t'], items=[('semua...', 'it', (540, 350), 'c'), ('SENYUM!', 'bigc@280', (540, 425), 'c')]),
]
COUNT_POS_P = (540, 1470)
OUTRO_TITLE = 'Abi, Umi, Abang, Adik'
OUTRO_SUB = ('kenangan', 'PALING MANIS')
HEART_POS = [(1790, 600), (1865, 495), (1725, 470)]
HEARTS = [b(18), b(18.5), b(19)]                  # pop pada 1/8 ketukan selepas zum masuk
FADE_IN = (0.0, 0.9)
FADE_OUT = (DUR - 0.9, DUR)
