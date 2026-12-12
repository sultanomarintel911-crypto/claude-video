#!/usr/bin/env python3
"""Render video sinematik "Hari Pantai Kita" -> out/video.mp4 (1920x1080, 48 fps, tanpa audio).

  python3 render.py                 # render penuh
  python3 render.py --still 2 11.5  # gambar pegun (PNG) untuk semakan, ke out/still_*.png

Langkah: pilih babak terbaik -> gred warna sinematik (teal & oren, kontras filem, halasi, matte)
-> Ken Burns + lebur silang ease-in-out -> kejutan (zum tumbukan, kilat, aberasi warna, hati, kiraan
undur, polaroid) -> kapsyen dalam jalur letterbox -> butiran filem + vignet.
"""
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from multiprocessing import Pool
import timeline as T

D = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(D, 'bahan', 'asal.mp4')
SW, SH, SFPS = 1280, 720, 24
W, H, FPS = T.W, T.H, T.FPS                      # ruang babak (landskap)
PORT = '--portrait' in sys.argv                  # versi 9:16 untuk TikTok
OW, OH = (T.PW, T.PH) if PORT else (W, H)        # saiz output
PS = OW / W                                      # skala babak -> panel (0.5625 dalam 9:16)
rng = np.random.default_rng(3)
MASKS = None                             # diisi dalam main() daripada out/masks.npy

# ── Easing ──
def clamp(x): return min(1.0, max(0.0, x))
def smoother(x): x = clamp(x); return x * x * x * (x * (6 * x - 15) + 10)
def sine_io(x): x = clamp(x); return 0.5 - 0.5 * math.cos(math.pi * x)
def cubic_io(x): x = clamp(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def out_cubic(x): x = clamp(x); return 1 - (1 - x) ** 3
def out_expo(x): x = clamp(x); return 1.0 if x >= 1 else 1 - 2 ** (-10 * x)
def out_back(x, s=1.9): x = clamp(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
def lerp(a, b, u): return a + (b - a) * u

# ── Fon ──
def font(name, size, axes=None):
    f = ImageFont.truetype(os.path.join(D, 'fonts', name + '.ttf'), size)
    if axes: f.set_variation_by_axes(axes)
    return f
HAND = lambda s: font('Caveat', s, [700])
SERIF = lambda s, w=500, opsz=72: font('Fraunces', s, [opsz, w, 50, 0])

# ── Sumber + gred warna ──
def load_frames():
    need = set()
    for c in T.CLIPS:
        need.update(range(int(c['src'][0] * SFPS) - 1, int(c['src'][1] * SFPS) + 2))
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                       capture_output=True, check=True).stdout
    allf = np.frombuffer(p, np.uint8).reshape(-1, SH, SW, 3)
    return {i: allf[i] for i in sorted(need) if 0 <= i < len(allf)}, len(allf)

LUMA = np.array([.2126, .7152, .0722], np.float32)
def grade(img, kind):
    x = img.astype(np.float32) / 255
    sat = .80 if kind == 'day' else .92
    L = x @ LUMA
    x = L[..., None] + (x - L[..., None]) * sat                      # turunkan ketepuan (lukisan asal terlalu "ranggi")
    x = np.clip(x, 0, 1)
    x = x + .32 * (x * x * (3 - 2 * x) - x)                           # lengkung-S filem
    L = x @ LUMA
    sh, hi = ((1 - L) ** 2)[..., None], (L ** 2)[..., None]
    if kind == 'day':
        x += sh * np.array([-.035, .012, .05], np.float32) + hi * np.array([.05, .016, -.045], np.float32)
    else:                                                              # matahari terbenam: lebih hangat & keemasan
        x += sh * np.array([-.01, -.005, .05], np.float32) + hi * np.array([.07, .025, -.05], np.float32)
        x *= np.array([1.03, 1.0, .95], np.float32)
    x = .03 + x * .945                                                 # hitam "matte", sorotan digulung
    # halasi / bloom: sorotan dikaburkan dan ditambah dengan rona oren
    hl = np.clip(L - .70, 0, 1) / .30
    small = Image.fromarray((hl * 255).astype(np.uint8)).resize((SW // 4, SH // 4), Image.BILINEAR)
    small = small.filter(ImageFilter.GaussianBlur(7)).resize((SW, SH), Image.BILINEAR)
    bloom = (np.asarray(small, np.float32) / 255)[..., None]
    x = x + bloom * np.array([.16, .09, .04], np.float32)
    return (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)

# ── Peta masa (speed ramp) ──
def build_timemap(c):
    t0, t1 = c['vis']; ts = np.linspace(t0, t1, 4001); s = np.ones_like(ts)
    if 'slow' in c:
        a, bb = c['slow']['t']; k = c['slow']['k']; e = .35
        w = np.array([smoother((t - a) / e) * (1 - smoother((t - (bb - e)) / e)) for t in ts])
        s = s - (1 - k) * w
    if 'ramp' in c:
        a, bb = c['ramp']['t']; k0, k1 = c['ramp']['k0'], c['ramp']['k1']
        s = np.array([lerp(k0, k1, cubic_io((t - a) / (bb - a))) for t in ts])
    F = np.concatenate([[0], np.cumsum((s[1:] + s[:-1]) / 2 * np.diff(ts))]); F /= F[-1]
    span = c['src'][1] - c['src'][0] - 1 / SFPS
    speed = s / np.trapezoid(s, ts) * span                          # saat sumber per saat output
    c['_tm'] = (ts, F, speed)
for c in T.CLIPS: build_timemap(c)

def src_time(c, t):
    ts, F, sp = c['_tm']
    return c['src'][0] + np.interp(t, ts, F) * (c['src'][1] - c['src'][0] - 1 / SFPS), float(np.interp(t, ts, sp))

# ── Kamera ──
def camera(c, t):
    u = (t - c['vis'][0]) / (c['vis'][1] - c['vis'][0])
    z0, z1, a, bb = c['kb']; e = sine_io(u)
    z = lerp(z0, z1, e); cx = lerp(a[0], bb[0], e); cy = lerp(a[1], bb[1], e)
    if 'punch' in c:
        p = c['punch']
        k = cubic_io((t - p['t_in'][0]) / (p['t_in'][1] - p['t_in'][0])) * (1 - cubic_io((t - p['t_out'][0]) / (p['t_out'][1] - p['t_out'][0])))
        z = lerp(z, p['z'], k); cx = lerp(cx, p['c'][0], k); cy = lerp(cy, p['c'][1], k)
    if 'impact' in c:
        im = c['impact']
        if t >= im['t']: z *= lerp(im['z'], 1.0, out_expo((t - im['t']) / im['dur']))
    return z, cx, cy

def view_rect(z, cx, cy):
    w, h = SW / z, SH / z
    x0 = min(max(cx * SW - w / 2, 0), SW - w); y0 = min(max(cy * SH - h / 2, 0), SH - h)
    return x0, y0, w, h

def render_clip(c, t, frames):
    st, sp = src_time(c, t)
    fi = st * SFPS; i0 = int(math.floor(fi)); a = fi - i0
    f0 = frames.get(i0) if i0 in frames else frames[min(frames, key=lambda k: abs(k - i0))]
    if sp < .9 and a > .02 and (i0 + 1) in frames:                   # gerak perlahan: adun bingkai, bukan ulang
        img = (f0.astype(np.float32) * (1 - a) + frames[i0 + 1].astype(np.float32) * a).astype(np.uint8)
    else:
        img = frames[i0 + 1] if (a > .5 and (i0 + 1) in frames) else f0
    x0, y0, w, h = view_rect(*camera(c, t))
    out = Image.fromarray(img).transform((W, H), Image.AFFINE, (w / W, 0, x0, 0, h / H, y0), resample=Image.BICUBIC)
    # topeng orang: ikut transformasi kamera yang sama (topeng disimpan 640x360)
    mi = i0 if (a <= .5 or sp < .9) else i0 + 1
    mk = MASKS[mi] if MASKS is not None and mi < len(MASKS) else np.zeros((360, 640), np.uint8)
    sx, sy = mk.shape[1] / SW, mk.shape[0] / SH
    m = Image.fromarray(mk).transform((W, H), Image.AFFINE, (w / W * sx, 0, x0 * sx, 0, h / H * sy, y0 * sy), resample=Image.BILINEAR)
    m = np.asarray(m, np.float32) / 255
    m = np.clip((m - .25) / .5, 0, 1)                                  # tepi lebih tegas tetapi masih lembut
    return np.asarray(out, np.float32), m[..., None]

# ── Lapisan grafik (dibina sekali) ──
def text_sprite(txt, f, fill=(255, 250, 242), shadow=.55, track=0, blur=4):
    asc, desc = f.getmetrics(); pad = 40
    widths = [f.getlength(ch) for ch in txt]
    tw = int(sum(widths) + track * (len(txt) - 1)); th = asc + desc
    im = Image.new('RGBA', (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    sh = Image.new('L', im.size, 0); d1 = ImageDraw.Draw(im); d2 = ImageDraw.Draw(sh)
    x = pad
    for ch, wch in zip(txt, widths):
        d1.text((x, pad), ch, font=f, fill=fill); d2.text((x, pad + 3), ch, font=f, fill=255); x += wch + track
    if shadow:
        shadow_im = Image.new('RGBA', im.size, (10, 6, 4, 0)); shadow_im.putalpha(sh.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * shadow)))
        im = Image.alpha_composite(shadow_im, im)
    return im

def heart_sprite(size=96, fill=(255, 120, 150), stroke=(255, 255, 255)):
    S = size * 4; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = []
    for k in range(200):
        a = 2 * math.pi * k / 200
        x = 16 * math.sin(a) ** 3; y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
        pts.append((S / 2 + x * S / 40, S / 2 - y * S / 40 - S * .02))
    d.polygon(pts, fill=stroke); inner = [(S / 2 + (px - S / 2) * .84, S / 2 + (py - S / 2) * .84 + S * .01) for px, py in pts]
    d.polygon(inner, fill=fill)
    d.ellipse([S * .30, S * .30, S * .40, S * .38], fill=(255, 220, 230))            # kilauan kecil
    im = im.resize((size, size), Image.LANCZOS)
    sh = Image.new('RGBA', im.size, (60, 0, 20, 0)); sh.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(5)).point(lambda v: v // 3))
    base = Image.new('RGBA', (size + 20, size + 20), (0, 0, 0, 0)); base.alpha_composite(sh, (10, 16)); base.alpha_composite(im, (10, 10))
    return base

def sparkle_sprite(size=48):
    S = size * 4; im = Image.new('L', (S, S), 0); d = ImageDraw.Draw(im); c = S / 2
    d.polygon([(c, 0), (c + S * .07, c - S * .07), (S, c), (c + S * .07, c + S * .07), (c, S), (c - S * .07, c + S * .07), (0, c), (c - S * .07, c - S * .07)], fill=255)
    glow = im.filter(ImageFilter.GaussianBlur(S * .08))
    a = Image.fromarray(np.maximum(np.asarray(im), (np.asarray(glow) * 1.2).clip(0, 255).astype(np.uint8))).resize((size, size), Image.LANCZOS)
    out = Image.new('RGBA', (size, size), (255, 232, 180, 0)); out.putalpha(a); return out

# ── Tipografi kinetik (gaya rujukan): huruf demi huruf, tiga lapis ──
RED, CREAM, WHITE = (214, 36, 52), (248, 238, 220), (255, 255, 255)
STYLE = {   # fon, warna, sela huruf (s), jarak ke baris seterusnya (px)
    'it':   (lambda: font('PlayfairItalic', 68, [700]), WHITE, .035, -4),
    'itr':  (lambda: font('PlayfairItalic', 108, [900]), RED, .045, 6),
    'big':  (lambda: font('Anton', 360), RED, .06, -30),
    'bigc': (lambda: font('Anton', 360), CREAM, .06, -30),
    'mega': (lambda: font('Anton', 450), RED, .07, -30),
    'bigcs': (lambda: font('Anton', 300), CREAM, .06, -26),
    'bigf': (lambda: font('Anton', 300), RED, .06, -26),   # gergasi tetapi DI DEPAN orang
    'sans': (lambda: font('Montserrat', 62, [800]), WHITE, .03, 6),
}
class KText:
    def __init__(self, txt, sty):
        sty, _, size = sty.partition('@')                               # 'big@260' = gaya big, saiz 260 px
        f = STYLE[sty][0]()
        if size: f = f.font_variant(size=int(size))
        self.fill = STYLE[sty][1]; self.stagger = STYLE[sty][2]; self.gap = STYLE[sty][3]
        self.sty = sty; self.behind = sty in ('big', 'bigc', 'bigcs', 'mega'); pad = 40; x0, y0, x1, y1 = f.getbbox(txt)
        im = Image.new('RGBA', (x1 + pad * 2, y1 + pad * 2), (0, 0, 0, 0)); sh = Image.new('L', im.size, 0)
        ImageDraw.Draw(im).text((pad, pad), txt, font=f, fill=self.fill)
        ImageDraw.Draw(sh).text((pad, pad + 4), txt, font=f, fill=255)
        shadow = Image.new('RGBA', im.size, (8, 4, 2, 0))
        shadow.putalpha(sh.filter(ImageFilter.GaussianBlur(7 if sty.startswith('big') else 5)).point(lambda v: int(v * .6)))
        self.img = np.asarray(Image.alpha_composite(shadow, im), np.float32)
        self.ink = (pad + x0, pad + y0, pad + x1, pad + y1)
        self.bounds = np.array([pad + f.getlength(txt[:i]) for i in range(len(txt) + 1)])
        self.cols = np.interp(np.arange(im.size[0]), self.bounds, np.arange(len(txt) + 1))
    def frame(self, u):
        """u = saat sejak mula; pulangkan sprite RGBA dengan huruf yang sudah muncul."""
        a = np.clip((u - self.cols * self.stagger) / .16, 0, 1); a = a * a * (3 - 2 * a)
        out = self.img.copy(); out[..., 3] *= a[None, :]
        return Image.fromarray(out.astype(np.uint8))

def layout_group(g):
    items = []
    if 'lines' in g:
        x, y = g['at']
        for txt, sty in g['lines']:
            k = KText(txt, sty); items.append((k, (x, y), g['align'])); y += k.ink[3] - k.ink[1] + k.gap
    else:
        for txt, sty, pos, al in g['items']: items.append((KText(txt, sty), pos, al))
    return items

def draw_group(canvas, g, items, t, layer):
    t0, t1 = g['t']
    if not (t0 <= t < t1): return
    out_k = sine_io((t - (t1 - .32)) / .32)
    for n, (k, (x, y), al) in enumerate(items):
        ti = t0 + n * T.BEAT / 2; u = t - ti
        if u <= 0 or (layer == 'behind') != k.behind: continue
        sp = k.frame(u); w, h = sp.size
        big = k.behind
        sc = lerp(1.07, 1.0, out_cubic(u / .55)) if big else 1.0
        dy = 18 * (1 - out_cubic(u / .5)) - 12 * out_k
        cx = {'l': x - k.ink[0], 'r': x - k.ink[2], 'c': x - (k.ink[0] + k.ink[2]) / 2}[al] + w / 2
        cy = y - k.ink[1] + h / 2 + dy
        al_ = 1 - out_k
        if g.get('glitch') and u < .35:                                   # pemisahan RGB semasa masuk
            off = 16 * (1 - out_cubic(u / .35)); arr = np.asarray(sp, np.float32)
            for col, sgn in (((255, 30, 60), 1), ((30, 220, 255), -1)):
                tint = arr.copy(); tint[..., :3] = col; tint[..., 3] *= .55
                paste(canvas, Image.fromarray(tint.astype(np.uint8)), cx + sgn * off, cy, al_, sc)
        paste(canvas, sp, cx, cy, al_, sc)

def build_assets(frames):
    A = {}
    A['groups'] = [layout_group(g) for g in (T.GROUPS_P if PORT else T.GROUPS)]
    A['count'] = {n: text_sprite(n, font('Anton', 330), fill=RED, shadow=.55, blur=10) for n in '321'}
    A['heart'] = heart_sprite(92); A['heart_s'] = heart_sprite(64, fill=(255, 150, 170))
    A['spark'] = sparkle_sprite(44)
    # Polaroid
    g = T.CLIPS[-1]; last = frames[max(k for k in frames if k <= int(g['src'][1] * SFPS))]
    photo = Image.fromarray(last).crop((150, 0, 150 + 960, 720)).resize((760, 570), Image.LANCZOS)
    cw, ch, bd, bot = 820, 730, 30, 130
    paper = (np.full((ch, cw, 3), (251, 248, 241), np.float32) + rng.normal(0, 2.2, (ch, cw, 1))).clip(0, 255).astype(np.uint8)
    card = Image.fromarray(paper).convert('RGBA'); card.paste(photo, (bd, bd))
    inner = Image.new('RGBA', (760, 570), (0, 0, 0, 0)); ImageDraw.Draw(inner).rectangle([0, 0, 759, 569], outline=(0, 0, 0, 40), width=2)
    card.alpha_composite(inner, (bd, bd))
    A['card'] = card; A['card_cap'] = text_sprite(T.OUTRO_TITLE, font('PlayfairItalic', 66, [700]), fill=(52, 38, 34), shadow=0)
    s1 = text_sprite(T.OUTRO_SUB[0] + ' ', font('PlayfairItalic', 50, [700]), fill=CREAM, shadow=.6)
    s2 = text_sprite(T.OUTRO_SUB[1], font('Anton', 64), fill=RED, shadow=.6, track=4)
    sub = Image.new('RGBA', (s1.size[0] + s2.size[0] - 70, max(s1.size[1], s2.size[1])), (0, 0, 0, 0))
    sub.alpha_composite(s1, (0, sub.size[1] - s1.size[1] - 6)); sub.alpha_composite(s2, (s1.size[0] - 70, sub.size[1] - s2.size[1]))
    A['sub'] = sub
    # Latar polaroid: bingkai terakhir dikaburkan, digelapkan & dihangatkan
    z, cx, cy = camera(g, g['vis'][1]); x0, y0, w, h = view_rect(z, cx, cy)
    if PORT:                                                            # isi skrin tegak: potong tengah, kaburkan
        cw_ = w * (OW / OH) / (16 / 9) ; x0 += (w - cw_) / 2; w = cw_
    bg = Image.fromarray(last).transform((OW, OH), Image.AFFINE, (w / OW, 0, x0, 0, h / OH, y0), resample=Image.BICUBIC)
    bg = np.asarray(bg.filter(ImageFilter.GaussianBlur(28)), np.float32) * .48 * np.array([1.05, .97, .9], np.float32)
    A['bg'] = bg
    A['spark_pos'] = [(rng.uniform(OW * .2, OW * .8), rng.uniform(OH * .06, OH * .92), rng.uniform(.6, 1.3), rng.uniform(0, 6.28)) for _ in range(40)]
    cy_, hw, hh = OUTRO['cy'], 410 * OUTRO['sc'] + 20, 365 * OUTRO['sc'] + 20
    A['spark_pos'] = [p for p in A['spark_pos'] if not (OW / 2 - hw < p[0] < OW / 2 + hw and cy_ - hh < p[1] < cy_ + hh)][:14]
    def vig(w_, h_):
        yy, xx = np.mgrid[0:h_, 0:w_].astype(np.float32)
        r = np.sqrt(((xx - w_ / 2) / (w_ / 2)) ** 2 + ((yy - h_ / 2) / (h_ / 2)) ** 2)
        return (1 - .32 * np.clip((r - .55) / .9, 0, 1) ** 1.6)[..., None].astype(np.float32)
    A['vig'] = vig(W, H); A['vig_out'] = vig(OW, OH)
    grains = []
    for _ in range(8):
        gsm = rng.normal(0, 1, (OH // 2, OW // 2)).astype(np.float32)
        gim = Image.fromarray(((gsm * 40) + 128).clip(0, 255).astype(np.uint8)).resize((OW, OH), Image.BICUBIC)
        grains.append(((np.asarray(gim, np.float32) - 128) / 40 * 4.2)[..., None])
    A['grain'] = grains
    return A

def paste(canvas, sprite, cx, cy, alpha=1.0, scale=1.0, rot=0.0):
    """Tampal sprite RGBA (berpusat pada cx, cy) dengan alfa/skala/putaran ke kanvas float32."""
    if alpha <= .003 or scale <= .01: return
    sp = sprite
    if scale != 1.0 or rot:
        w, h = sp.size; sw, sh = max(1, int(w * scale)), max(1, int(h * scale))
        sp = sp.resize((sw, sh), Image.BICUBIC)
        if rot: sp = sp.rotate(rot, resample=Image.BICUBIC, expand=True)
    w, h = sp.size; x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + w, canvas.shape[1]), min(y0 + h, canvas.shape[0])
    if xa >= xb or ya >= yb: return
    arr = np.asarray(sp, np.float32)[ya - y0:yb - y0, xa - x0:xb - x0]
    a = arr[..., 3:4] / 255 * alpha
    region = canvas[ya:yb, xa:xb]
    region[:] = region * (1 - a) + arr[..., :3] * a

def window(t, t0, t1, fin=.4, fout=.35):
    return sine_io((t - t0) / fin) * (1 - sine_io((t - (t1 - fout)) / fout))

# Susun atur penutup polaroid (landskap / tegak)
OUTRO = dict(sc=1.1, sc0=1.45, cy=850, sub_y=1440, sub_sc=1.15) if PORT else dict(sc=1.0, sc0=1.78, cy=492, sub_y=975, sub_sc=1.0)

def to_portrait(scene, mask):
    """Babak landskap -> kanvas 9:16: latar kabur (potongan tengah) + panel video penuh di tengah."""
    ph = round(H * PS)
    s8 = Image.fromarray(np.clip(scene, 0, 255).astype(np.uint8))
    cw = H * OW / OH; x0 = (W - cw) / 2                      # lebar potongan sumber yang mengisi 9:16
    bg = s8.crop((int(x0), 0, int(x0 + cw), H)).resize((54, 96), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2.2))
    bg = np.asarray(bg.resize((OW, OH), Image.BICUBIC), np.float32) * .5 * np.array([1.04, .98, .94], np.float32)
    panel = np.asarray(s8.resize((OW, ph), Image.LANCZOS), np.float32)
    y0 = T.PANEL_Y
    sh = np.clip(1 - np.abs(np.arange(OH) - (y0 + ph / 2))[:, None] / (ph / 2 + 60), 0, 1)   # bayang lembut sekitar panel
    bg *= (1 - .35 * np.clip((sh - 0) * 4, 0, 1))[..., None]
    bg[y0:y0 + ph] = panel
    m = np.zeros((OH, OW, 1), np.float32)
    m[y0:y0 + ph] = np.asarray(Image.fromarray((mask[..., 0] * 255).astype(np.uint8)).resize((OW, ph), Image.BILINEAR), np.float32)[..., None] / 255
    return bg, m

# ── Satu bingkai ──
def frame_at(t, frames, A):
    if t < T.SHUTTER:
        canvas = None; mask = None
        for c in T.CLIPS:
            v0, v1 = c['vis']
            if not (v0 <= t < v1 + 1e-9) and not (c is T.CLIPS[-1] and t >= v0): continue
            img, mk = render_clip(c, min(t, v1 - 1e-4), frames)
            hard_in = c['id'] in ('A', 'E')
            al = 1.0 if (hard_in or canvas is None) else smoother((t - v0) / T.XF)
            canvas = img if canvas is None else canvas * (1 - al) + img * al
            mask = mk if mask is None else mask * (1 - al) + mk * al
        # kejutan: kilat putih + aberasi warna pada DROP
        if T.DROP <= t < T.DROP + .4:
            k = int(round(16 * (1 - out_cubic((t - T.DROP) / .4))))
            if k:
                canvas[..., 0] = np.roll(canvas[..., 0], k, axis=1); canvas[..., 2] = np.roll(canvas[..., 2], -k, axis=1)
        if T.DROP - 1 / FPS <= t < T.DROP + .5:
            fl = 1 - out_cubic((t - T.DROP) / .5) if t >= T.DROP else .5
            canvas = canvas + (255 - canvas) * fl * .92
        canvas *= A['vig']
        if PORT: canvas, mask = to_portrait(canvas, mask)
        # teks besar DI BELAKANG orang: lukis teks, kemudian tampal semula orang ikut topeng
        GR = T.GROUPS_P if PORT else T.GROUPS
        if any(g['t'][0] <= t < g['t'][1] for g in GR):
            people = canvas.copy()
            for g, items in zip(GR, A['groups']): draw_group(canvas, g, items, t, 'behind')
            canvas = canvas * (1 - mask) + people * mask
            for g, items in zip(GR, A['groups']): draw_group(canvas, g, items, t, 'front')
        # hati semasa zum ke Mama & adik
        for i, (t0, (hx, hy), spr) in enumerate(zip(T.HEARTS, T.HEART_POS, ['heart', 'heart_s', 'heart_s'])):
            if t0 <= t < t0 + 2.3:
                u = t - t0
                sc = out_back(u / .38) * (1 - .25 * sine_io((u - 1.8) / .5))
                al = clamp(u / .08) * (1 - sine_io((u - 1.7) / .6))
                if PORT: hx, hy = hx * PS, hy * PS + T.PANEL_Y
                paste(canvas, A[spr], hx + 10 * math.sin(u * 3 + i), hy - 70 * sine_io(u / 2.3), al, sc * (.8 if PORT else 1), 8 * math.sin(u * 2.2 + i * 2))
        # kiraan undur 3 · 2 · 1
        for n, t0 in zip('321', T.COUNT):
            if t0 <= t < t0 + .62:
                u = t - t0
                px, py = T.COUNT_POS_P if PORT else (1600, 560)
                paste(canvas, A['count'][n], px, py, clamp(u / .07) * (1 - sine_io((u - .3) / .32)), lerp(1.45, 1.0, out_cubic(u / .3)) * (1.2 if PORT else 1))
        canvas *= smoother((t - T.FADE_IN[0]) / (T.FADE_IN[1] - T.FADE_IN[0]))   # pudar masuk dari hitam
        fl = sine_io((t - (T.SHUTTER - .06)) / .06)                    # rana: putih naik sebelum potong
        if fl > 0: canvas = canvas + (255 - canvas) * fl
    else:
        # Penutup polaroid
        u = t - T.SHUTTER
        canvas = A['bg'].copy()
        e = cubic_io((u - .04) / 1.15)
        O = OUTRO; base = O['sc']
        sc = lerp(O['sc0'], base, e) * lerp(1.0, 1.03, sine_io((u - 1.2) / 2.5))
        rot = lerp(0, -3.5, e); cy = lerp(OH / 2, O['cy'], e)
        card = A['card'].copy()
        rv = sine_io((u - (T.b(36) - T.SHUTTER) + .25) / 1.1)          # tulisan tangan didedahkan kiri->kanan
        if rv > 0:
            cap = A['card_cap']; cw = cap.size[0]
            m = np.clip((np.arange(cw) - (rv * (cw + 60) - 60)) / -60, 0, 1).astype(np.float32)
            a = (np.asarray(cap.getchannel('A'), np.float32) * m[None, :]).astype(np.uint8)
            cap2 = cap.copy(); cap2.putalpha(Image.fromarray(a))
            card.alpha_composite(cap2, (card.size[0] // 2 - cw // 2, 600 + 65 - cap.size[1] // 2))
        shadow = Image.new('RGBA', (card.size[0] + 120, card.size[1] + 120), (0, 0, 0, 0))
        ImageDraw.Draw(shadow).rectangle([60, 75, 60 + card.size[0], 75 + card.size[1]], fill=(0, 0, 0, 120))
        shadow = shadow.filter(ImageFilter.GaussianBlur(22)); shadow.alpha_composite(card, (60, 60))
        paste(canvas, shadow, OW / 2, cy + 8 * base, 1.0, sc * .985, rot)
        hu = u - (T.b(37.5) - T.SHUTTER)
        if hu > 0:
            paste(canvas, A['heart_s'], OW / 2 + 372 * base, cy + 337 * base, clamp(hu / .1), .8 * base * out_back(hu / .4), -12)
        su = u - (T.b(37) - T.SHUTTER)
        paste(canvas, A['sub'], OW / 2, O['sub_y'] + 12 * (1 - sine_io(su / .7)), .92 * sine_io(su / .7), O['sub_sc'])
        for i, (sx, sy, ss, ph) in enumerate(A['spark_pos']):
            su2 = u - .9 - i * .09
            if su2 > 0:
                tw = .5 + .5 * math.sin(su2 * 5 * ss + ph)
                paste(canvas, A['spark'], sx, sy - 10 * su2, sine_io(su2 / .5) * (.25 + .75 * tw), ss * (.6 + .4 * tw))
        canvas *= A['vig_out']
        fl = 1 - out_cubic(u / .55)
        if fl > 0: canvas = canvas + (255 - canvas) * fl
    # pudar ke hitam di hujung + butiran filem
    canvas = canvas * (1 - smoother((t - T.FADE_OUT[0]) / (T.FADE_OUT[1] - T.FADE_OUT[0])))
    canvas = canvas + A['grain'][int(t * 24) % len(A['grain'])]
    return np.clip(canvas, 0, 255).astype(np.uint8)

# ── Pemacu ──
G = {}
def _init():
    pass
def _work(i):
    return frame_at(i / FPS, G['frames'], G['A']).tobytes()

def main():
    frames, n = load_frames()
    print(f'sumber: {n} bingkai, {len(frames)} dipilih; gred warna...', flush=True)
    kind = {}
    for c in T.CLIPS:
        for i in range(int(c['src'][0] * SFPS) - 1, int(c['src'][1] * SFPS) + 2): kind[i] = c['grade']
    frames = {i: grade(f, kind.get(i, 'day')) for i, f in frames.items()}
    global MASKS
    mp = os.path.join(D, 'out', 'masks.npy')
    MASKS = np.load(mp) if os.path.exists(mp) else None
    if MASKS is None: print('AMARAN: tiada out/masks.npy (jalankan masks.py); teks tidak akan di belakang orang')
    G['frames'] = frames; G['A'] = build_assets(frames)
    if '--still' in sys.argv:
        for s in [a for a in sys.argv[sys.argv.index('--still') + 1:] if not a.startswith('--')]:
            Image.fromarray(frame_at(float(s), frames, G['A'])).save(os.path.join(D, 'out', f'still{"P" if PORT else ""}_{float(s):05.2f}.png'))
            print('still', s)
        return
    total = int(round(T.DUR * FPS))
    out = os.path.join(D, 'out', 'video_9x16.mp4' if PORT else 'video.mp4')
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-tune', 'film', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    with Pool(os.cpu_count()) as pool:
        for k, buf in enumerate(pool.imap(_work, range(total), chunksize=2)):
            ff.stdin.write(buf)
            if k % 96 == 0: print(f'{k}/{total}', flush=True)
    ff.stdin.close(); ff.wait()
    print('siap', out)

if __name__ == '__main__':
    main()
