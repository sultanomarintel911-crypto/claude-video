"""Garis masa bersama untuk render.py (gambar) dan mix.py (muzik).

Tempo 96 BPM: 1 ketukan = 0.625 s, 1 bar = 2.5 s. Setiap potongan jatuh pada ketukan,
jadi gambar dan muzik bergerak serentak.
"""
BPM = 96
BEAT = 60 / BPM            # 0.625 s
FPS = 48                   # 2x 24 fps sumber: gerakan kamera lebih licin, isi lukisan tidak bergegar
W, H = 1920, 1080
DUR = 40 * BEAT            # 25.0 s
XF = 0.5                   # panjang lebur silang (s)

def b(n):                  # ketukan -> saat
    return n * BEAT

# Titik potong (saat)
CUT_AB, CUT_BC, CUT_CD = b(6), b(10), b(16)     # 3.75, 6.25, 10.0
DROP = b(24)                                     # 15.0  kejutan: kilat + tumbukan zum + muzik "drop"
CUT_EG = b(28)                                   # 17.5  matahari terbenam
SHUTTER = b(34)                                  # 21.25 kejutan: rana kamera -> polaroid
COUNT = [b(31), b(32), b(33)]                    # 3 · 2 · 1

# Babak terpilih (julat sumber yang bersih, tanpa lebur silang asal)
# vis = julat kelihatan dalam output; src = julat dalam video asal
# kb  = Ken Burns: (zum_mula, zum_akhir, (cx0, cy0), (cx1, cy1)) dalam koordinat ternormal sumber
CLIPS = [
    dict(id='A', src=(0.30, 3.95), vis=(0.0, CUT_AB + XF / 2),
         kb=(1.14, 1.03, (0.50, 0.40), (0.48, 0.44)), grade='day'),
    dict(id='B', src=(5.90, 8.10), vis=(CUT_AB - XF / 2, CUT_BC + XF / 2),
         kb=(1.04, 1.16, (0.50, 0.48), (0.58, 0.40)), grade='day'),
    dict(id='C', src=(8.95, 12.95), vis=(CUT_BC - XF / 2, CUT_CD + XF / 2),
         kb=(1.05, 1.13, (0.50, 0.56), (0.44, 0.60)), grade='day'),
    # Babak D: zum kejutan ke Mama menyuap adik + gerak perlahan (speed ramp)
    dict(id='D', src=(14.00, 17.85), vis=(CUT_CD - XF / 2, DROP),
         kb=(1.05, 1.09, (0.50, 0.50), (0.50, 0.50)), grade='day',
         punch=dict(t_in=(10.0, 10.65), t_out=(12.45, 13.25), z=1.55, c=(0.76, 0.42)),
         slow=dict(t=(10.3, 12.5), k=0.35)),
    # Babak E: potong keras pada DROP, tumbukan zum + kilat + aberasi warna
    dict(id='E', src=(18.75, 21.30), vis=(DROP, CUT_EG + XF / 2),
         kb=(1.05, 1.10, (0.50, 0.50), (0.52, 0.52)), grade='day',
         impact=dict(t=DROP, z=1.38, dur=0.7),
         ramp=dict(t=(DROP, DROP + 0.8), k0=0.45, k1=1.15)),
    dict(id='G', src=(26.00, 29.98), vis=(CUT_EG - XF / 2, SHUTTER),
         kb=(1.02, 1.10, (0.50, 0.44), (0.50, 0.42)), grade='sunset'),
]

# Kapsyen gaya tipografi kinetik (ikut rujukan pengguna): huruf muncul satu demi satu, tiga lapis:
#   it  = serif italic putih kecil   big/bigc = huruf sempit gergasi merah/krim   sans = sans tebal putih
#   itr = serif italic merah besar
# 'lines' disusun menegak dari titik 'at' (bucu atas, kiri/kanan); 'items' diletak bebas (x, y atas).
GROUPS = [
    dict(t=(0.9, 3.55), at=(80, 585), align='l', lines=[('hari ini', 'it'), ('CUTI', 'big'), ('keluarga', 'sans')]),
    dict(t=(4.0, 6.05), at=(1850, 560), align='r', lines=[('layang-layang', 'it'), ('TERBANG', 'bigc'), ('tinggi', 'itr')]),
    dict(t=(6.55, 9.75), at=(80, 575), align='l', lines=[('kita bina', 'it'), ('ISTANA', 'big'), ('pasir', 'sans')]),
    dict(t=(10.7, 14.6), at=(80, 610), align='l', lines=[('suap sikit,', 'it'), ('SAYANG', 'big')]),
    dict(t=(15.0, 17.3), glitch=True, items=[('jom', 'it', (70, 505), 'l'), ('KEJAR', 'big', (60, 575), 'l'),
                                             ('OMBAK!', 'big', (1865, 575), 'r')]),
    dict(t=(17.85, 19.3), at=(1865, 160), align='r', lines=[('semua...', 'it'), ('SENYUM!', 'bigcs')]),
]
OUTRO_TITLE = 'Hari Pantai Kita'
OUTRO_SUB = ('kenangan', 'PALING MANIS')
HEARTS = [b(18) + 0.0, b(18) + 0.3125, b(18) + 0.625]   # pop pada 1/8 ketukan selepas zum masuk
FADE_IN = (0.0, 0.9)
FADE_OUT = (24.1, DUR)
