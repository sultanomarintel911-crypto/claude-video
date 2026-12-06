"""Video hari jadi "Untuk Isteriku Sayang": potret 1080x1920, 30 fps, gaya filem 35 mm.
Langkah: python3 muzik.py && python3 render.py   (perlukan ffmpeg, numpy, Pillow; bahan dalam media/)
  python3 render.py --still 12.0      -> out/still_12.0.jpg  (semak satu bingkai)
"""
import os, sys, math, subprocess, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from multiprocessing import Process

HERE = os.path.dirname(os.path.abspath(__file__))
M = os.path.join(HERE, 'media'); OUT = os.path.join(HERE, 'out'); FD = os.path.join(HERE, 'fonts')
W, H, FPS = 1080, 1920, 30
PX, PY, PW, PH = 80, 60, 920, 1800          # kawasan gambar di dalam bingkai filem
DUR = 197.0
XF = 1.4                                    # tempoh lebur silang
CREAM = (247, 238, 222)

def ease(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)

def ease_io(x):
    x = min(1.0, max(0.0, x)); return 0.5 - 0.5 * math.cos(math.pi * x)

def font(name, size, var=None):
    f = ImageFont.truetype(os.path.join(FD, name), size)
    if var:
        f.set_variation_by_axes([{'Light': 300, 'Regular': 400, 'Medium': 500, 'SemiBold': 600, 'Bold': 700}[var]])
    return f

# ------------------------------------------------------------------ garis masa
# 1 bar muzik = 3 s (80 BPM). Babak 2 bar = 6 s; babak 4 bar = 12 s (dua rangkap).
# Item foto: (nama, fokus x, fokus y, zum awal, zum akhir, anjakan x, anjakan y)
def P(n, fx=0.5, fy=0.5, z0=1.0, z1=1.07, dx=0.0, dy=0.0, fit=False):
    return dict(src=n, f=(fx, fy), z=(z0, z1), d=(dx, dy), fit=fit)
def F(n, z0=1.0, z1=1.05):            # foto melintang dipapar penuh lebar (kumpulan/pasangan)
    return P(n, z0=z0, z1=z1, fit=True)
B, T = 'bottom', 'top'
S = [
 dict(k='leader', a=0.0, b=3.0),
 dict(k='photo', a=3.0, b=9.0, it=P('p_topi', 0.40, 0.42, 1.00, 1.10, 0, 0.02), kbt=(3.0, 15.7), blur=True, title=True),
 dict(k='photo', a=9.0, b=15.0, it=P('p_topi', 0.40, 0.42, 1.00, 1.10, 0, 0.02), kbt=(3.0, 15.7),
      v=[(['Ada senyuman yang tidak pernah', 'jemu kutatap —', 'senyuman yang membuat', 'hariku terasa lengkap.'], B)]),
 dict(k='multi', a=15.0, b=27.0, its=[P('p_dekat', 0.5, 0.45, 1.0, 1.08), P('p_pipi', 0.52, 0.5), P('p_tingkap', 0.67, 0.5, dx=-0.02),
                                     P('p_kafe', 0.55, 0.5)],
      v=[(['Di sebalik kaca matamu', 'ada teduh', 'yang tidak pernah pudar.'], B),
         (['Setiap tutur katamu', 'menjadi penawar', 'segala resah di dadaku.'], B)]),
 dict(k='video', a=27.0, b=33.0, src='v_dagu', ss=0.3, v=[(['Dalam diammu ada damai', 'yang menjadi rumah', 'bagi hatiku.'], B)]),
 dict(k='multi', a=33.0, b=45.0, its=[F('c_kafe'), F('c_hujan'), F('c_pantai1')],
      v=[(['Sejak engkau menjadi milikku,', 'dunia terasa lebih perlahan', 'dan lebih indah.'], B),
         (['You are my calm,', 'my home,', 'my forever.'], B)]),
 dict(k='multi', a=45.0, b=57.0, cap='HOSPITAL SULTAN HAJI AHMAD SHAH · TEMERLOH',
      its=[P('p_bayi', 0.5, 0.55, 1.10, 1.02, 0, -0.02), P('p_sofa', 0.50, 0.5, dx=0.07)],
      v=[(['Di wad bersalin itu,', 'engkau bertarung', 'antara sakit dan sabar —'], B),
         (['demi menghadiahkan kami', 'cahaya mata', 'yang paling berharga.'], B)]),
 dict(k='multi', a=57.0, b=69.0, its=[P('p_minum', 0.5, 0.5), P('p_seaside', 0.45, 0.55), P('p_peluk', 0.45, 0.45), P('p_laluan', 0.58, 0.5)],
      v=[(['Engkau ibu yang penyayang;', 'dakapanmu tempat', 'anak-anak kita berteduh.'], B),
         (['Dari tangisan hingga tawa,', 'sabarmu tidak pernah', 'mengenal lelah.'], B)]),
 dict(k='multi', a=69.0, b=81.0, its=[P('p_tidur', 0.46, 0.55, 1.02, 1.10), P('a_rapor', 0.5, 0.45, 1.0, 1.06), F('a_pasti'),
                                     P('r_pizza', 0.5, 0.66, 1.15, 1.22)],
      v=[(['Letihmu jarang kauceritakan,', 'namun kasihmu', 'sentiasa kami rasakan.'], T),
         (['Engkau guru pertama mereka —', 'dari alif, ba, ta', 'hingga pentas Alam Ria PASTI.'], T)]),
 dict(k='printv', a=81.0, b=87.0, src='v_lambai', ss=3.8, v=[(['Setiap tawa di rumah kita', 'bermula daripada', 'hatimu yang lembut.'], B)]),
 dict(k='multi', a=87.0, b=99.0, cap='MASJID KRISTAL · KUALA TERENGGANU', its=[F('m_kristal1'), F('m_kristal2')],
      v=[(['Di hadapan Masjid Kristal,', 'aku memanjat syukur', 'kerana Allah mengirimkan engkau'], B),
         (['menjadi teman hidupku —', 'di dunia,', 'dan insya-Allah, di syurga.'], B)]),
 dict(k='multi', a=99.0, b=117.0, its=[P('p_kopi', 0.46, 0.40, 1.04, 1.12), F('r_merah'), F('r_restoran'), F('r_seafood'), F('r_anak'),
                                      P('r_candid', 0.55, 0.80, 1.35, 1.42)],
      v=[(['Segelas kopi, hari yang biasa —', 'namun bersamamu,', 'semuanya menjadi bermakna.'], B),
         (['Sepinggan nasi, segelas teh ais,', 'dan gelak anak-anak', 'di meja makan kita.'], B),
         (['The simplest days with you', 'are the ones', 'I treasure most.'], B)]),
 dict(k='multi', a=117.0, b=132.0, its=[P('p_pantai', 0.60, 0.5), P('p_telefon', 0.46, 0.5), P('p_jalan', 0.52, 0.45, 1.02, 1.10),
                                       P('p_kek', 0.45, 0.5), P('p_senja', 0.5, 0.5)],
      v=[(['Di pantai, di jalan, di mana jua —', 'langkahmu tetap', 'irama yang kucintai.'], B),
         (['Bersamamu, senja', 'bukan lagi penghujung hari,', 'tetapi permulaan rindu.'], B)]),
 dict(k='multi', a=132.0, b=144.0, its=[F('k_kereta1'), F('k_kereta2'), F('k_kafe')],
      v=[(['Dalam setiap perjalanan,', 'kereta kecil kita', 'sentiasa penuh dengan tawa.'], B),
         (['Wherever we go,', 'as long as we are together,', 'we are home.'], B)]),
 dict(k='stack', a=144.0, b=156.0, cards=['p_anggerik', 'p_rumah', 'p_adik', 'p_kawan'],
      v=[(['Bagai anggerik', 'yang mekar di halaman,', 'kasihmu menyuburkan', 'keluarga kita.'], B),
         (['Tawamu menghangatkan', 'setiap ruang', 'yang kausinggahi.'], B)]),
 dict(k='print', a=156.0, b=162.0, card='p_raya', v=[(['Bersama, kita membina', 'sebuah rumah', 'yang bernama keluarga.'], B)]),
 dict(k='multi', a=162.0, b=174.0, its=[F('c_peluk'), F('c_pantai2')],
      v=[(['Saat hujan turun', 'dan jalan terasa sukar,', 'engkau tetap di sisiku.'], B),
         (['Terima kasih, sayang,', 'kerana sentiasa ada —', 'dalam susah dan senang.'], B)]),
 dict(k='video', a=174.0, b=180.0, src='v_swafoto', ss=10.6,
      v=[(['Dan akulah insan', 'yang paling bertuah', 'kerana dapat melangkah', 'di sisimu.'], B)]),
 dict(k='finale', a=180.0, b=DUR, card='p_keluarga'),
]
SLIDE = 0.9; GAP = 36
SLIDES = []      # (masa mula, jarak) untuk gelongsor filem dalam babak 'multi'
for _s in S:
    if _s['k'] == 'multi':
        _n = len(_s['its']); _sg = (_s['b'] - _s['a']) / _n
        for _j in range(1, _n): SLIDES.append((_s['a'] + _j * _sg - SLIDE / 2, PH + GAP))

def span(i):
    s = S[i]
    a = s['a'] - (XF / 2 if i > 0 else 0)
    b = s['b'] + (XF / 2 if i < len(S) - 1 else 0)
    return a, b

def weight_in(i, t):
    if i == 0: return 1.0
    return ease((t - (S[i]['a'] - XF / 2)) / XF)

# ------------------------------------------------------------------ penyediaan bahan
def extract_videos():
    os.makedirs(OUT, exist_ok=True)
    jobs = []
    n = int((6.0 + XF) * FPS) + 4
    for s in S:
        if s['k'] == 'video':
            if s['src'] == 'v_dagu':   # 1080x1920 selepas putaran; zum sedikit, condong ke atas (kurangkan meja)
                vf = 'scale=1094:1944,crop=920:1800:87:30'
            else:                      # 720x1280
                vf = 'scale=1013:1800,crop=920:1800:46:0'
            jobs.append((s['src'], s['ss'], vf, f"{s['src']}.rgb"))
        if s['k'] == 'printv':
            jobs.append((s['src'], s['ss'], 'scale=836:470', f"{s['src']}.rgb"))
            jobs.append((s['src'], s['ss'], 'scale=-2:450,crop=230:450,gblur=sigma=9', f"{s['src']}_bg.rgb"))
    for src, ss, vf, name in jobs:
        dst = os.path.join(OUT, name)
        if os.path.exists(dst): continue
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-i', os.path.join(M, src + '.mp4'),
                        '-frames:v', str(n), '-an', '-vf', f'fps={FPS},{vf},format=rgb24', '-f', 'rawvideo', dst], check=True)

def load_raw(name, w, h):
    a = np.fromfile(os.path.join(OUT, name), np.uint8)
    return a.reshape(-1, h, w, 3)

class Assets:
    def __init__(self):
        self.img = {}
        self.cards = {}
        im = self.get('p_topi')
        self.img['p_topi_blur'] = im.resize((im.width // 4, im.height // 4), Image.BILINEAR) \
            .filter(ImageFilter.GaussianBlur(9)).resize(im.size, Image.BILINEAR)
        self.vid = {'v_dagu': load_raw('v_dagu.rgb', PW, PH), 'v_swafoto': load_raw('v_swafoto.rgb', PW, PH),
                    'v_lambai': load_raw('v_lambai.rgb', 836, 470), 'v_lambai_bg': load_raw('v_lambai_bg.rgb', 230, 450)}
        self.fonts = dict(
            verse=font('CormorantGaramond-Italic.ttf', 62, 'Medium'),
            small=font('CormorantGaramond-Italic.ttf', 50, 'Medium'),
            caps=font('CormorantGaramond.ttf', 34, 'SemiBold'),
            cap=font('CormorantGaramond.ttf', 27, 'SemiBold'),
            untuk=font('CormorantGaramond-Italic.ttf', 58, 'Regular'),
            script=font('GreatVibes-Regular.ttf', 132),
            fin1=font('GreatVibes-Regular.ttf', 108),
            script2=font('GreatVibes-Regular.ttf', 96),
            script3=font('GreatVibes-Regular.ttf', 74),
            num=font('CormorantGaramond.ttf', 440, 'SemiBold'),
            edge=font('CormorantGaramond.ttf', 19, 'Bold'),
        )
        self.text_cache = {}
        self.build_static()

    def get(self, n):
        if n not in self.img:
            self.img[n] = Image.open(os.path.join(M, n + '.jpg')).convert('RGB')
        return self.img[n]

    def fitsrc(self, n):
        k = n + '#fit'
        if k not in self.img:
            im = self.get(n); self.img[k] = im.resize((1100, round(1100 * im.height / im.width)), Image.LANCZOS)
        return self.img[k]

    def card(self, n):
        """(gambar kad 836 px lebar, latar kabur kecil) untuk cetakan foto."""
        if n not in self.cards:
            im = self.get(n)
            h = im.height; w = int(h * PW / PH); x0 = (im.width - w) // 2
            bg = im.crop((x0, 0, x0 + w, h)).resize((230, 450), Image.BILINEAR).filter(ImageFilter.GaussianBlur(9))
            ci = im.resize((836, round(836 * im.height / im.width)), Image.LANCZOS)
            self.cards[n] = (ci, bg)
        return self.cards[n]

    def line(self, key, txt, fnt, track=0):
        ck = (key, txt)
        if ck in self.text_cache: return self.text_cache[ck]
        f = self.fonts[fnt]
        if track:
            ws = [f.getlength(c) + track for c in txt]; tw = int(sum(ws) - track)
        else:
            tw = int(f.getlength(txt))
        asc, desc = f.getmetrics()
        pad = 40
        im = Image.new('RGBA', (tw + 2 * pad, asc + desc + 2 * pad), (0, 0, 0, 0))
        sh = Image.new('L', im.size, 0); d = ImageDraw.Draw(sh)
        def draw(dr, fill, off=(0, 0)):
            if track:
                x = pad
                for c, wc in zip(txt, ws):
                    dr.text((x + off[0], pad + off[1]), c, font=f, fill=fill); x += wc
            else:
                dr.text((pad + off[0], pad + off[1]), txt, font=f, fill=fill)
        draw(d, 255, (0, 3))
        sh = sh.filter(ImageFilter.GaussianBlur(7))
        base = Image.new('RGBA', im.size, (12, 8, 4, 0)); base.putalpha(sh.point(lambda v: int(v * 0.62)))
        tx = Image.new('RGBA', im.size, (0, 0, 0, 0)); draw(ImageDraw.Draw(tx), CREAM + (255,))
        base = Image.alpha_composite(base, tx)
        a = np.asarray(base).astype(np.float32) / 255
        res = (a[..., :3], a[..., 3:4])
        self.text_cache[ck] = res
        return res

    def build_static(self):
        # jalur sprocket (boleh digulung): lubang setiap 96 px, cetakan tepi setiap 960 px
        self.pitch = 96; tile = 1920
        st = Image.new('RGB', (80, tile * 2), (16, 13, 10))
        d = ImageDraw.Draw(st)
        for y in range(0, tile * 2, self.pitch):
            d.rounded_rectangle((24, y + 26, 56, y + 72), radius=7, fill=(206, 194, 170))
        self.strip_tile = tile
        self.strip_L = np.asarray(st).copy(); self.strip_R = np.asarray(st).copy()
        # cetakan tepi pada jalur kanan dan kiri (berputar 90°)
        for side, arr in (('L', self.strip_L), ('R', self.strip_R)):
            img = Image.fromarray(arr); dd = ImageDraw.Draw(img)
            for k, y in enumerate(range(0, tile * 2, 640)):
                txt = (f'ISTERIKU SAYANG   ◆   06 · 12 · 2026   ◆   {12 + (k % 3)}' if side == 'R'
                       else f'▸ {23 + (k % 3)}A        KASIH  ·  35')
                tl = Image.new('RGBA', (600, 26), (0, 0, 0, 0))
                ImageDraw.Draw(tl).text((0, 0), txt, font=self.fonts['edge'], fill=(214, 140, 64, 190))
                tl = tl.rotate(90 if side == 'R' else -90, expand=True)
                img.paste(tl, ((60 if side == 'L' else -2), y + 20), tl)
            arr[:] = np.asarray(img)
        # topeng sudut membulat kawasan gambar
        mk = Image.new('L', (PW, PH), 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, PW - 1, PH - 1), radius=24, fill=255)
        self.pmask = (np.asarray(mk.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255)[..., None]
        # vignet
        yy, xx = np.mgrid[0:PH, 0:PW].astype(np.float32)
        r = np.sqrt(((xx - PW / 2) / (PW / 2)) ** 2 * 0.9 + ((yy - PH * 0.47) / (PH / 2)) ** 2)
        self.vig = (1 - 0.42 * np.clip(r, 0, 1.4) ** 2.4)[..., None].astype(np.float32)
        # kecerunan untuk teks
        y = np.arange(PH, dtype=np.float32) / PH
        self.grad_bottom = np.clip((y - 0.50) / 0.42, 0, 1) ** 1.6
        self.grad_top = np.clip((0.45 - y) / 0.40, 0, 1) ** 1.6
        self.grad_bottom = self.grad_bottom[:, None, None]; self.grad_top = self.grad_top[:, None, None]
        # butiran filem
        rg = np.random.default_rng(3)
        self.grain = []
        for i in range(10):
            g = rg.standard_normal((H // 2, W // 2)).astype(np.float32)
            gi = Image.fromarray(np.clip(g * 40 + 128, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
            self.grain.append(((np.asarray(gi).astype(np.float32) - 128) / 40)[PY:PY + PH, PX:PX + PW, None])
        # gred warna (LUT)
        x = np.linspace(0, 1, 256)
        s = x + 0.10 * np.sin(2 * np.pi * x) * (-0.25)     # lengkung S lembut
        s = 0.045 + 0.915 * s
        self.lut = np.stack([np.clip(s * 1.035 + 0.012, 0, 1), np.clip(s * 1.0, 0, 1), np.clip(s * 0.90 + 0.03, 0, 1)], 1).astype(np.float32)
        # calar: peristiwa rawak
        self.scratches = []
        t = 1.0
        while t < DUR:
            d0 = rg.uniform(0.25, 1.1)
            self.scratches.append((t, t + d0, rg.uniform(0.08, 0.92), rg.uniform(-0.02, 0.02), rg.uniform(0.05, 0.16)))
            t += d0 + rg.uniform(2.0, 6.0)

A = None

# ------------------------------------------------------------------ lapisan gambar
def kb_crop(im, kb, t, w_out=PW, h_out=PH):
    p = ease_io((t - kb['t'][0]) / (kb['t'][1] - kb['t'][0]))
    z = kb['z'][0] + (kb['z'][1] - kb['z'][0]) * p
    asp = w_out / h_out
    if im.width / im.height > asp: bh = im.height; bw = bh * asp
    else: bw = im.width; bh = bw / asp
    cw, ch = bw / z, bh / z
    cx = kb['f'][0] * im.width + kb['d'][0] * im.width * p
    cy = kb['f'][1] * im.height + kb['d'][1] * im.height * p
    cx = min(max(cx, cw / 2), im.width - cw / 2); cy = min(max(cy, ch / 2), im.height - ch / 2)
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    return im.transform((w_out, h_out), Image.EXTENT, box, Image.BILINEAR)

def to_f(im):
    return np.asarray(im).astype(np.float32) * (1 / 255)

def print_layer(bg_small, card_img, t, a, b, cy0=640, dim=0.50):
    p = (t - a) / (b - a)
    z = 1.04 + 0.06 * p
    bw, bh = int(PW * z), int(PH * z)
    bg = bg_small.resize((bw, bh), Image.BILINEAR).crop(((bw - PW) // 2, (bh - PH) // 2, (bw - PW) // 2 + PW, (bh - PH) // 2 + PH))
    arr = to_f(bg) * dim
    base = Image.fromarray((arr * 255).astype(np.uint8))
    # kad cetakan bersempadan krim
    cw, ch = card_img.width + 44, card_img.height + 44
    card = Image.new('RGBA', (cw, ch), (240, 233, 220, 255)); card.paste(card_img, (22, 22))
    ang = -2.2 + 2.6 * ease_io(p)
    sc = 0.965 + 0.05 * ease_io(p)
    card = card.resize((int(cw * sc), int(ch * sc)), Image.BILINEAR).rotate(ang, Image.BICUBIC, expand=True)
    shadow = Image.new('L', (card.width + 80, card.height + 80), 0)
    shadow.paste(card.getchannel('A'), (40, 40)); shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    cx, cy = PW // 2, cy0 - int(16 * p)
    base.paste((0, 0, 0), (cx - shadow.width // 2, cy - shadow.height // 2 + 22), shadow.point(lambda v: int(v * 0.6)))
    base.paste(card, (cx - card.width // 2, cy - card.height // 2), card)
    return to_f(base)

def leader_layer(t):
    im = Image.new('RGB', (PW, PH), (78, 69, 57))
    d = ImageDraw.Draw(im)
    n = 3 - int(min(2.999, t))
    fr = t - int(t)
    cx, cy = PW // 2, PH // 2
    R0 = 400
    d.pieslice((cx - 900, cy - 900, cx + 900, cy + 900), -90, -90 + 360 * fr, fill=(104, 93, 78))
    for r, w in ((R0, 6), (R0 - 60, 4)):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(222, 212, 192), width=w)
    d.line((cx, 60, cx, PH - 60), fill=(222, 212, 192), width=3)
    d.line((60, cy, PW - 60, cy), fill=(222, 212, 192), width=3)
    f = A.fonts['num']; tx = str(n)
    bb = d.textbbox((0, 0), tx, font=f)
    d.text((cx - (bb[0] + bb[2]) / 2, cy - (bb[1] + bb[3]) / 2), tx, font=f, fill=(28, 24, 20))
    arr = to_f(im)
    if t < 0.5: arr *= ease(t / 0.5)
    return arr

def text_block(arr, s, t, lines, fkey, pos, t0, gap=None, reveal=1.7, t_out=None, lead=78, y_override=None, track=0):
    """Baris muncul satu demi satu dengan sapuan lembut kiri->kanan (seperti dakwat), naik sedikit."""
    hs = [A.line(fkey, ln, fkey, track) for ln in lines]
    n = len(lines)
    if gap is None: gap = 1.15 if n <= 3 else 0.95
    if y_override is not None:
        ys = y_override
    elif pos == 'top':
        ys = [150 + i * lead for i in range(n)]
    else:
        ys = [PH - 170 - (n - 1 - i) * lead - 70 for i in range(n)]
    fo = 1.0
    if t_out is not None:
        fo = 1 - ease((t - t_out) / 0.8)
    env_total = 0
    for i, ((rgb, al), y) in enumerate(zip(hs, ys)):
        pr = (t - (t0 + i * gap)) / reveal
        if pr <= 0 or fo <= 0: continue
        env_total = max(env_total, min(1, pr * 1.5))
        p = ease_io(pr)
        h, w = al.shape[:2]
        soft = 0.45
        xn = np.linspace(0, 1, w, dtype=np.float32)[None, :, None]
        ramp = np.clip((p * (1 + soft) - xn) / soft, 0, 1)
        a = al * ramp * fo
        x0 = (PW - w) // 2; y0 = int(y - 40 + 12 * (1 - p))
        ya, yb = max(0, y0), min(PH, y0 + h); xa, xb = max(0, x0), min(PW, x0 + w)
        sub = arr[ya:yb, xa:xb]
        aa = a[ya - y0:yb - y0, xa - x0:xb - x0]; cc = rgb[ya - y0:yb - y0, xa - x0:xb - x0]
        arr[ya:yb, xa:xb] = sub * (1 - aa) + cc * aa
    return env_total * fo

def photo_item(it, t, t0, t1, blur=False):
    if it.get('fit'):
        return fit_item(it, t, t0, t1)
    im = A.img[it['src'] + '_blur'] if blur else A.get(it['src'])
    kb = dict(f=it['f'], z=it['z'], d=it['d'], t=(t0, t1))
    return grade(to_f(kb_crop(im, kb, t)))

FIT_CY = 800
def fit_item(it, t, t0, t1):
    """Foto melintang penuh lebar di atas latar kabur dirinya sendiri, tepi atas/bawah dilembutkan."""
    p = ease_io((t - t0) / (t1 - t0))
    ci, bg = A.card(it['src'])
    zb = 1.06 + 0.04 * p
    bw, bh = int(PW * zb), int(PH * zb)
    arr = to_f(bg.resize((bw, bh), Image.BILINEAR).crop(((bw - PW) // 2, (bh - PH) // 2, (bw - PW) // 2 + PW, (bh - PH) // 2 + PH))) * 0.45
    src = A.fitsrc(it['src'])
    z = it['z'][0] + (it['z'][1] - it['z'][0]) * p
    w = int(PW * z); h = int(w * src.height / src.width)
    fg = to_f(src.resize((w, h), Image.BILINEAR).crop(((w - PW) // 2, 0, (w - PW) // 2 + PW, h)))
    hh = fg.shape[0]; y0 = FIT_CY - hh // 2
    m = np.ones((hh, 1, 1), np.float32); fe = 40
    m[:fe, 0, 0] = np.linspace(0, 1, fe); m[-fe:, 0, 0] = np.linspace(1, 0, fe)
    ya, yb = max(0, y0), min(PH, y0 + hh)
    arr[ya:yb] = arr[ya:yb] * (1 - m[ya - y0:yb - y0]) + fg[ya - y0:yb - y0] * m[ya - y0:yb - y0]
    return grade(arr)

def multi_layer(s, t, a, b):
    """Beberapa foto dalam satu babak: filem 'berjalan' satu bingkai ke atas antara foto."""
    its = s['its']; n = len(its); sg = (s['b'] - s['a']) / n
    def rng(j):
        return (s['a'] + j * sg - (0.8 if j else 0.8), s['a'] + (j + 1) * sg + 0.8)
    for j in range(1, n):
        ts = s['a'] + j * sg - SLIDE / 2
        if ts <= t < ts + SLIDE:
            p = ease_io((t - ts) / SLIDE)
            d = PH + GAP; off = int(round(p * d))
            out = np.empty((PH, PW, 3), np.float32); out[:] = np.array([16, 13, 10], np.float32) / 255
            A0 = photo_item(its[j - 1], t, *rng(j - 1)); A1 = photo_item(its[j], t, *rng(j))
            if off < PH: out[:PH - off] = A0[off:]
            y1 = d - off
            if y1 < PH: out[max(0, y1):] = A1[:PH - max(0, y1)]
            return out
    j = sum(1 for k in range(1, n) if t >= s['a'] + k * sg + SLIDE / 2)
    return photo_item(its[j], t, *rng(j))

def stack_layer(s, t, a, b):
    """Cetakan foto bertindih: setiap kad baharu meluncur dari bawah dan mendarat di atas kad sebelumnya."""
    cards = s['cards']; n = len(cards); sg = (s['b'] - s['a']) / n
    angs = [-2.6, 2.4, -1.4, 3.0, -2.0]; offs = [(-10, 0), (14, -16), (-16, 10), (10, -6), (0, 0)]
    # latar: kabur kad teratas (lebur silang ketika kad baharu tiba)
    def bg_of(j):
        bg = A.card(cards[j])[1]; z = 1.06 + 0.05 * (t - a) / (b - a)
        bw, bh = int(PW * z), int(PH * z)
        return to_f(bg.resize((bw, bh), Image.BILINEAR).crop(((bw - PW) // 2, (bh - PH) // 2, (bw - PW) // 2 + PW, (bh - PH) // 2 + PH)))
    top = max([j for j in range(n) if t >= s['a'] + j * sg - 0.2] + [0])
    arr = bg_of(top)
    if top > 0:
        w = ease((t - (s['a'] + top * sg - 0.2)) / 1.0)
        if w < 1: arr = bg_of(top - 1) * (1 - w) + arr * w
    base = Image.fromarray((arr * 0.48 * 255).astype(np.uint8))
    drift = -int(14 * (t - a) / (b - a))
    for j in range(top + 1):
        ci = A.card(cards[j])[0]
        p = 1.0 if j == 0 else ease_out((t - (s['a'] + j * sg - 0.2)) / 1.2)
        ang = angs[j] + (1 - p) * 9
        cw, ch = ci.width + 44, ci.height + 44
        card = Image.new('RGBA', (cw, ch), (240, 233, 220, 255)); card.paste(ci, (22, 22))
        card = card.resize((int(cw * 0.94), int(ch * 0.94)), Image.BILINEAR).rotate(ang, Image.BICUBIC, expand=True)
        shadow = Image.new('L', (card.width + 80, card.height + 80), 0)
        shadow.paste(card.getchannel('A'), (40, 40)); shadow = shadow.filter(ImageFilter.GaussianBlur(16))
        cx = PW // 2 + offs[j][0]; cy = 640 + offs[j][1] + drift + int((1 - p) * 1500)
        base.paste((0, 0, 0), (cx - shadow.width // 2, cy - shadow.height // 2 + 20), shadow.point(lambda v: int(v * 0.55)))
        base.paste(card, (cx - card.width // 2, cy - card.height // 2), card)
    return to_f(base)

def ease_out(x):
    x = min(1.0, max(0.0, x)); return 1 - (1 - x) ** 3

def scene_layer(i, t):
    s = S[i]; k = s['k']; a, b = span(i)
    if k == 'leader':
        return leader_layer(t)
    if k == 'photo':
        arr = photo_item(s['it'], t, *s['kbt'], blur=s.get('blur', False))
    elif k == 'multi':
        arr = multi_layer(s, t, a, b)
    elif k == 'video':
        fr = A.vid[s['src']]; idx = min(len(fr) - 1, max(0, int((t - a) * FPS)))
        arr = grade(fr[idx].astype(np.float32) * (1 / 255))
    elif k == 'printv':
        idx = min(len(A.vid['v_lambai']) - 1, max(0, int((t - a) * FPS)))
        arr = grade(print_layer(Image.fromarray(A.vid['v_lambai_bg'][idx]), Image.fromarray(A.vid['v_lambai'][idx]), t, a, b))
    elif k == 'print':
        ci, bg = A.card(s['card']); arr = grade(print_layer(bg, ci, t, a, b))
    elif k == 'stack':
        arr = grade(stack_layer(s, t, a, b))
    elif k == 'finale':
        ci, bg = A.card(s['card']); arr = grade(print_layer(bg, ci, t, a, b, cy0=560, dim=0.42))
    if s.get('title'):
        arr *= 0.62
        text_block(arr, s, t, ['untuk'], 'untuk', None, 3.7, reveal=1.4, t_out=7.9, y_override=[700], track=6)
        text_block(arr, s, t, ['Isteriku Sayang'], 'script', None, 4.3, reveal=2.4, t_out=7.9, y_override=[790])
        text_block(arr, s, t, ['6  DISEMBER  2026'], 'caps', None, 5.6, reveal=1.6, t_out=7.9, y_override=[1010], track=4)
    elif k == 'finale':
        fin(arr, t, s['a'])
    if 'cap' in s:   # kapsyen lokasi gaya filem
        text_block(arr, s, t, [s['cap']], 'cap', None, s['a'] + 0.3, reveal=1.6, t_out=s['b'] - 1.2, y_override=[110], track=3)
    if k in ('leader', 'finale') or s.get('title'):
        pass
    elif 'v' in s:
        nv = len(s['v']); dv = (s['b'] - s['a']) / nv
        for vi, (lines, pos) in enumerate(s['v']):
            wa, wb = s['a'] + vi * dv, s['a'] + (vi + 1) * dv
            if not (wa - 0.5 <= t < wb + 0.2): continue
            g = A.grad_top if pos == 'top' else A.grad_bottom
            tin = ease((t - (wa + 0.2)) / 1.2) * (1 - ease((t - (wb - 0.9)) / 0.8))
            arr *= 1 - 0.66 * g * tin
            text_block(arr, s, t, lines, 'verse', pos, wa + 0.6, t_out=wb - 0.9)
    return arr

def fin(arr, t, a0):
    tin = ease((t - (a0 + 0.6)) / 2.0)
    arr *= 1 - 0.55 * A.grad_bottom * tin
    to = a0 + 12.4
    text_block(arr, None, t, ['Selamat Hari Jadi'], 'fin1', None, a0 + 1.0, reveal=2.4, t_out=to, y_override=[1000])
    text_block(arr, None, t, ['Isteriku Sayang'], 'script2', None, a0 + 2.3, reveal=2.4, t_out=to, y_override=[1120])
    text_block(arr, None, t, ['Semoga Allah melimpahkan kesihatan,', 'kebahagiaan dan keberkatan', 'dalam setiap langkahmu.'],
               'small', None, a0 + 4.8, gap=1.2, reveal=1.8, t_out=to, y_override=[1330, 1392, 1454])
    text_block(arr, None, t, ['Dengan kasih yang tidak bertepi,'], 'small', None, a0 + 8.6, reveal=1.8, t_out=to, y_override=[1560])
    text_block(arr, None, t, ['suamimu'], 'script3', None, a0 + 9.8, reveal=1.8, t_out=to, y_override=[1630])

def grade(arr):
    # kurangkan ketepuan sedikit, kemudian LUT hangat
    l = arr[..., :1] * 0.30 + arr[..., 1:2] * 0.59 + arr[..., 2:3] * 0.11
    arr = l + (arr - l) * 0.86
    idx = np.clip(arr * 255, 0, 255).astype(np.uint8)
    return np.stack([A.lut[idx[..., c], c] for c in range(3)], -1)

# ------------------------------------------------------------------ cahaya bocor
BOUNDS = [s['a'] for s in S[1:]]
def leak(t, rng_seed=11):
    h, w = PH // 20, PW // 20
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    amp = 0.10 + sum(0.42 * math.exp(-((t - bt) / 0.65) ** 2) for bt in BOUNDS)
    amp += sum(0.22 * math.exp(-((t - (st + SLIDE / 2)) / 0.5) ** 2) for st, _ in SLIDES)
    amp += 0.35 * math.exp(-((t - (DUR - 2.8)) / 1.0) ** 2)
    amp += 0.18 * ease((t - S[-1]['a']) / 3) * (1 - ease((t - (DUR - 4)) / 1.5))
    out = np.zeros((h, w, 3), np.float32)
    blobs = [((1.0, 0.50, 0.18), 0.05, 1.3, 0.0), ((1.0, 0.30, 0.22), 0.07, 0.9, 2.0), ((1.0, 0.78, 0.42), 0.04, 1.1, 4.1)]
    for j, (col, sp, rad, ph) in enumerate(blobs):
        cx = w * (0.5 + 0.62 * math.sin(t * sp * 2.3 + ph)) if j != 1 else w * (1.05 + 0.1 * math.sin(t * 0.3))
        cy = h * (0.5 + 0.55 * math.sin(t * sp * 1.7 + ph * 1.3))
        r = w * rad
        g = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r)))
        out += g[..., None] * np.array(col, np.float32) * (0.6 if j == 1 else 0.45)
    out = np.clip(out * amp, 0, 1)
    im = Image.fromarray((out * 255).astype(np.uint8)).resize((PW, PH), Image.BILINEAR)
    return to_f(im)

# ------------------------------------------------------------------ bingkai penuh
def frame(fi):
    t = fi / FPS
    pic = None
    for i, s in enumerate(S):
        a, b = span(i)
        if not (a <= t < b): continue
        lay = scene_layer(i, t)
        if pic is None: pic = lay
        else:
            w = weight_in(i, t); pic = pic * (1 - w) + lay * w
    if pic is None: pic = np.zeros((PH, PW, 3), np.float32)
    # pudar akhir gambar
    pic *= 1 - ease((t - (DUR - 4.0)) / 2.0)
    # cahaya bocor (skrin)
    lk = leak(t)
    pic = 1 - (1 - pic) * (1 - lk)
    # kerlipan + vignet + butiran
    fl = 1 + 0.012 * math.sin(t * 37.0) * math.sin(t * 11.3 + 1.0) + 0.006 * math.sin(t * 91.0)
    pic = pic * fl * A.vig
    l = pic.mean(2, keepdims=True)
    gstr = 0.034 + 0.03 * (1 - ease((t - 0.0) / 3.2))       # lebih kasar semasa kiraan
    pic = pic + A.grain[fi % len(A.grain)] * gstr * (0.35 + 2.4 * l * (1 - l))
    pic = np.clip(pic, 0, 1)
    # komposit ke bingkai filem
    can = np.empty((H, W, 3), np.float32); can[:] = np.array([16, 13, 10], np.float32) / 255
    off = int(t * 34 + sum(d * ease_io((t - st) / SLIDE) for st, d in SLIDES)) % A.strip_tile
    can[:, :80] = A.strip_L[off:off + H].astype(np.float32) / 255
    can[:, W - 80:] = A.strip_R[off:off + H].astype(np.float32) / 255
    reg = can[PY:PY + PH, PX:PX + PW]
    can[PY:PY + PH, PX:PX + PW] = reg * (1 - A.pmask) + pic * A.pmask
    # garis bingkai atas/bawah samar (bingkai bersebelahan)
    can[:PY - 14, 80:W - 80] = np.array([24, 19, 14], np.float32) / 255
    can[PY + PH + 14:, 80:W - 80] = np.array([24, 19, 14], np.float32) / 255
    # pudar keseluruhan di awal dan akhir
    gf = ease(t / 0.35) * (1 - ease((t - (DUR - 1.6)) / 1.2))
    can *= gf
    img = Image.fromarray((can * 255 + 0.5).astype(np.uint8))
    dust(img, fi, t)
    # goyangan get (gate weave)
    dx = 0.9 * math.sin(t * 2.1) + 0.5 * math.sin(t * 5.3 + 1.2)
    dy = 1.1 * math.sin(t * 1.7 + 0.4) + 0.4 * math.sin(t * 7.1)
    img = img.transform((W, H), Image.AFFINE, (1, 0, dx, 0, 1, dy), Image.BILINEAR)
    return img

def dust(img, fi, t):
    rg = np.random.default_rng(1000 + fi)
    d = ImageDraw.Draw(img, 'RGBA')
    nmax = 5 if t < 3 else 2
    if rg.random() < (0.6 if t < 3 else 0.22):
        for _ in range(rg.integers(1, nmax + 1)):
            x = PX + rg.uniform(0, PW); y = PY + rg.uniform(0, PH); r = rg.uniform(0.8, 2.6)
            c = (20, 16, 12, int(rg.uniform(90, 170))) if rg.random() < 0.7 else (250, 245, 230, 110)
            if rg.random() < 0.25:     # rambut halus
                pts = [(x + rg.uniform(-14, 14), y + rg.uniform(-14, 14)) for _ in range(4)]
                d.line([(x, y)] + pts, fill=c, width=1)
            else:
                d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    for (a, b, xn, drift, al) in A.scratches:
        if a <= t < b:
            x = PX + (xn + drift * (t - a)) * PW
            d.line((x, PY, x + rg.uniform(-1, 1), PY + PH), fill=(240, 232, 214, int(al * 255)), width=1)

# ------------------------------------------------------------------ pemaparan
def worker(k, n_workers, n_frames):
    global A
    A = Assets()
    seg = os.path.join(OUT, f'seg{k}.mp4')
    fr = list(range(k * n_frames // n_workers, (k + 1) * n_frames // n_workers))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p',
                          '-x264-params', 'keyint=60', seg], stdin=subprocess.PIPE)
    for j, fi in enumerate(fr):
        p.stdin.write(frame(fi).tobytes())
        if k == 0 and j % 60 == 0: print(f'  {j}/{len(fr)}', flush=True)
    p.stdin.close(); p.wait()

def main():
    extract_videos()
    global A
    if '--still' in sys.argv:
        A = Assets()
        for v in sys.argv[sys.argv.index('--still') + 1:]:
            t = float(v); frame(int(round(t * FPS))).save(os.path.join(OUT, f'still_{v}.jpg'), quality=92)
            print('out/still_' + v + '.jpg')
        return
    nf = int(DUR * FPS); nw = 4
    ps = [Process(target=worker, args=(k, nw, nf)) for k in range(nw)]
    [p.start() for p in ps]; [p.join() for p in ps]
    with open(os.path.join(OUT, 'segs.txt'), 'w') as f:
        for k in range(nw): f.write(f"file 'seg{k}.mp4'\n")
    final = os.path.join(HERE, 'hari-jadi-isteriku-sayang.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(OUT, 'segs.txt'),
                    '-i', os.path.join(OUT, 'muzik.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', final], check=True)
    print(final)

if __name__ == '__main__':
    main()
