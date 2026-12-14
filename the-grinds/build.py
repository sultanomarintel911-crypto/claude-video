#!/usr/bin/env python3
"""Reel The Grinds — "best coffee & best view" (9:16, 1080x1920, 30 fps).

Langkah:
  1. (sekali) stabilize klip mentah dengan vidstab -> bahan/c1..c6.mp4   (lihat README)
  2. python3 mix.py bahan/c4.mp4      -> out/mix.wav  (lagu lo-fi asli + ombak)
  3. python3 build.py                 -> out/the_grinds_reel.mp4

Gaya: potongan terus tepat pada rentak 90 BPM, zum perlahan setiap babak,
grading filem Eterna lembut (tak oren) + grain, tipografi serif berjarak,
kad penutup dengan logo The Grinds.
"""
import json
import math
import os
import shutil
import subprocess
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

D = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(D, "timeline.json")))
LUT = os.path.join(D, "assets", "eterna_kaya.cube")  # pekat & vibrant, tak oren
LOGO = os.path.join(D, "assets", "logo_grinds.png")
OUT = os.path.join(D, "out", "the_grinds_reel.mp4")
W, H, FPS = 1080, 1920, TL["fps"]
B = 60 / TL["bpm"]
TOTAL = TL["beats_total"] * B

SERIF = "/usr/share/fonts/truetype/freefont/FreeSerif.ttf"
SERIF_I = "/usr/share/fonts/truetype/freefont/FreeSerifItalic.ttf"
SANS_B = "/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf"
SANS = "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf"


def run(cmd):
    subprocess.run(cmd, check=True)


KOPI = os.path.join(D, "assets", "kopi.cube")


def grade_chain(sh):
    """LUT filem (+ LUT kopi pada shot kopi) + bloom highlight halus + vignette + grain."""
    kopi = sh.get("look") == "kopi"
    lut = [f"lut3d='{LUT}':interp=tetrahedral"]
    if kopi:
        lut.append(f"lut3d='{KOPI}':interp=tetrahedral")
    return lut + [
            "format=gbrp,split[g0][g1];[g1]curves=all='0/0 0.72/0 1/0.55',gblur=sigma=28[gb];"
            "[g0][gb]blend=all_mode=screen:all_opacity=0.22",
            f"vignette=angle=PI/{8 if kopi else 5.5}:mode=forward",
            "noise=c0s=6:c0f=t+u"]


def render_shot(i, sh, dst, nframes):
    dur = nframes / FPS
    z = sh.get("zoom", 0.03)
    # zum perlahan (push-in) sepanjang babak
    push = (f"scale=w='trunc({W}*(1+{z}*t/{dur:.4f})/2)*2':h=-2:eval=frame:flags=bicubic,"
            f"crop={W}:{H}")
    src = os.path.join(D, "bahan", sh["src"])
    if sh["src"].lower().endswith((".jpg", ".jpeg", ".png")):
        vf = [f"scale={W}:{H}:force_original_aspect_ratio=increase", f"crop={W}:{H}", "setsar=1",
              f"fps={FPS}", push]
        inp = ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.4f}", "-i", src]
    else:
        sp = sh.get("speed", 1.0)
        vf = [f"setpts=PTS/{sp}", f"scale={W}:{H}:force_original_aspect_ratio=increase",
              f"crop={W}:{H}", "setsar=1", f"fps={FPS}", push]
        inp = ["-ss", f"{sh['in']:.3f}", "-t", f"{dur * sp + 0.2:.4f}", "-i", src]
    vf += grade_chain(sh)
    if sh.get("endcard"):
        vf += ["gblur=sigma=26", "eq=brightness=-0.10:saturation=0.85"]
    vf += ["format=yuv420p"]
    run(["ffmpeg", "-v", "error", "-y", *inp, "-vf", ",".join(vf), "-an",
         "-frames:v", str(nframes), "-c:v", "libx264", "-preset", "medium",
         "-crf", "14", dst])


# ---------------------------------------------------------------- tipografi
def ease(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def env(t, t0, t1, fi=0.6, fo=0.5):
    """Kelegapan: naik dalam fi saat, turun dalam fo saat sebelum t1."""
    if t < t0 or t > t1:
        return 0.0
    return min(ease((t - t0) / fi), ease((t1 - t) / fo))


class Tulis:
    def __init__(self):
        self.cache = {}

    def f(self, path, size):
        k = (path, size)
        if k not in self.cache:
            self.cache[k] = ImageFont.truetype(path, size)
        return self.cache[k]


T = Tulis()


def spaced(draw_img, text, font, cx, y, track, alpha, fill=(255, 255, 255), stagger=None, t=0.0):
    """Teks huruf berjarak, ditengahkan; `stagger` = (t0, jeda) untuk huruf muncul satu-satu."""
    d = ImageDraw.Draw(draw_img)
    ch = list(text)
    ws = [d.textlength(c, font=font) for c in ch]
    total = sum(ws) + track * (len(ch) - 1)
    x = cx - total / 2
    for k, (c, w) in enumerate(zip(ch, ws)):
        a = alpha
        dy = 0
        if stagger:
            p = ease((t - stagger[0] - k * stagger[1]) / 0.5)
            a *= p
            dy = (1 - p) * 18
        if a > 0.003 and c != " ":
            d.text((x, y + dy), c, font=font, fill=fill + (int(255 * a),))
        x += w + track


def centred(img, text, font, cx, y, alpha, fill=(255, 255, 255)):
    d = ImageDraw.Draw(img)
    w = d.textlength(text, font=font)
    d.text((cx - w / 2, y), text, font=font, fill=fill + (int(255 * alpha),))


def with_shadow(layer, strength=0.45, blur=14):
    a = layer.split()[3].filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * strength))
    out = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    out.paste((0, 0, 0, 255), (0, 0), a)
    out.alpha_composite(layer)
    return out


def sheared_text(text, font, fill, shear=0.18):
    """Sans tebal condong (gaya papan tanda kedai)."""
    tmp = Image.new("RGBA", (1, 1))
    d = ImageDraw.Draw(tmp)
    l, t, r, b = d.textbbox((0, 0), text, font=font)
    w, h = r - l + 40, b - t + 20
    im = Image.new("RGBA", (int(w + h * shear) + 10, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10 - l + h * shear, 10 - t), text, font=font, fill=fill)
    return im.transform(im.size, Image.AFFINE, (1, shear, -h * shear, 0, 1, 0), Image.BICUBIC)


LOGO_IMG = Image.open(LOGO).convert("RGBA")
TX = TL["text"]
def extrude(face, depth=12):
    """Tajuk 3D: salinan gelap bertindan ke bawah-kanan di belakang muka teks."""
    out = Image.new("RGBA", (face.width + depth, face.height + depth), (0, 0, 0, 0))
    a = face.split()[3]
    for k in range(depth, 0, -1):
        c = int(60 + 90 * (1 - k / depth))
        layer = Image.new("RGBA", face.size, (c, int(c * 0.8), int(c * 0.35), 255))
        layer.putalpha(a)
        out.alpha_composite(layer, (k, k))
    out.alpha_composite(face, (0, 0))
    return out


END_TITLE = extrude(sheared_text(TX["end"]["title"], ImageFont.truetype(SANS_B, 118), (255, 255, 255, 255)))
from logo3d import Coin  # noqa: E402
COIN = Coin(LOGO)


_g = (np.clip(1 - np.linspace(0, 1, int(H * 0.46)), 0, 1) ** 1.6 * 255).astype(np.uint8)
SCRIM = np.zeros((H, W, 4), np.uint8)
SCRIM[: len(_g), :, 3] = _g[:, None]
SCRIM = Image.fromarray(SCRIM, "RGBA")  # gradien gelap di atas supaya teks terbaca atas langit


def overlay_frame(t):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cx = W / 2
    sa = max(env(t, TX[k]["beats"][0] * B - 0.2, TX[k]["beats"][1] * B + 0.2, 0.6, 0.6)
             for k in ("intro", "view", "coffee", "cafe"))
    if sa > 0:
        L = Image.blend(L, SCRIM, 0.42 * sa)

    global TXT
    TXT = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # intro: tajuk berjarak + subtajuk italik (gaya rujukan)
    it = TX["intro"]
    t0, t1 = it["beats"][0] * B, it["beats"][1] * B
    a = env(t, t0, t1, 0.4, 0.7)
    if a > 0:
        spaced(TXT, it["title"], T.f(SERIF, 88), cx, H * 0.15, 22, a, stagger=(t0, 0.05), t=t)
        sa = a * ease((t - t0 - 0.7) / 0.6)
        centred(TXT, it["sub"], T.f(SERIF_I, 46), cx, H * 0.15 + 128, sa)

    # kapsyen "the best view." / "the best coffee."
    for key in ("view", "coffee", "cafe"):
        c = TX[key]
        t0, t1 = c["beats"][0] * B, c["beats"][1] * B
        a = env(t, t0, t1, 0.5, 0.45)
        if a > 0 and key == "view":
            # tag lokasi: "Dungun," besar italik, TERENGGANU kecil berjarak di bawah
            p = ease((t - t0) / 0.7)
            centred(TXT, c["word"], T.f(SERIF_I, 150), cx, H * 0.11 + (1 - p) * 24, a * p)
            q = ease((t - t0 - 0.35) / 0.6)
            spaced(TXT, c["kicker"], T.f(SERIF, 42), cx, H * 0.11 + 200, 18, a * q)
        elif a > 0:
            spaced(TXT, c["kicker"], T.f(SERIF, 42), cx, H * 0.14, 18, a)
            p = ease((t - t0 - 0.15) / 0.7)
            centred(TXT, c["word"], T.f(SERIF_I, 150), cx, H * 0.14 + 50 + (1 - p) * 24, a * p)

    txt = with_shadow(Image.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 0)), TXT), 0.6, 12)
    L.alpha_composite(txt)

    # kad penutup: logo membesar + nama kedai
    e = TX["end"]
    t0, t1 = e["beats"][0] * B, e["beats"][1] * B
    if t >= t0:
        a = ease((t - t0) / 0.25) * (1 - ease((t - (t1 - 0.6)) / 0.6))
        coin = Image.fromarray(COIN.render(t - t0, a), "RGBA")  # logo syiling 3D berpusing masuk
        L.alpha_composite(coin, (int(cx - coin.width / 2), int(H * 0.38 - coin.height / 2)))
        q = ease((t - t0 - 0.7) / 0.7) * a
        if q > 0:
            tt = END_TITLE.copy()
            tt.putalpha(tt.split()[3].point(lambda v: int(v * q)))
            L.alpha_composite(with_shadow_small(tt), (int(cx - tt.width / 2), int(H * 0.38 + 380 + (1 - q) * 20)))
            sub = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            spaced(sub, e["sub"], T.f(SANS, 40), cx, H * 0.38 + 540, 14,
                   ease((t - t0 - 1.0) / 0.6) * a, fill=(250, 200, 70))
            L.alpha_composite(with_shadow(sub, 0.5, 10))
    return L


def with_shadow_small(im):
    pad = 30
    big = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    big.alpha_composite(im, (pad, pad))
    return with_shadow(big, 0.5, 12)


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    mu = TL.get("music")
    if mu:
        mix, ss = os.path.join(D, "bahan", mu["file"]), mu["start"]
    else:
        mix, ss = os.path.join(D, "out", "mix.wav"), 0.0
    if not os.path.exists(mix):
        raise SystemExit("Muzik tiada: " + mix)
    tmp = tempfile.mkdtemp(prefix="grinds_")
    try:
        parts = []
        b0 = 0
        for i, sh in enumerate(TL["shots"]):
            p = os.path.join(tmp, f"s{i:02d}.mp4")
            # sempadan bingkai dari masa beat kumulatif (tiada hanyutan)
            nfr = round((b0 + sh["beats"]) * B * FPS) - round(b0 * B * FPS)
            b0 += sh["beats"]
            print(f"babak {i + 1}/{len(TL['shots'])}: {sh['src']} ({nfr} bingkai)")
            render_shot(i, sh, p, nfr)
            parts.append(p)
        lst = os.path.join(tmp, "l.txt")
        open(lst, "w").writelines(f"file '{p}'\n" for p in parts)
        base = os.path.join(tmp, "base.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base])

        nf = round(TOTAL * FPS)
        print("lapisan teks:", nf, "bingkai")
        fo = TOTAL - 0.7
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", base,
               "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
               "-ss", f"{ss:.3f}", "-i", mix,
               "-filter_complex",
               f"[0:v][1:v]overlay=0:0:format=auto,fade=out:st={fo:.3f}:d=0.7,format=yuv420p[v];"
               f"[2:a]atrim=0:{TOTAL:.3f},asetpts=PTS-STARTPTS,afade=in:st=0:d=0.08,"
               f"afade=out:st={TOTAL - 1.6:.3f}:d=1.6,aformat=channel_layouts=stereo[a]",
               "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "17",
               "-profile:v", "high", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart",
               "-frames:v", str(nf), OUT]
        pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        blank = None
        for n in range(nf):
            fr = overlay_frame(n / FPS)
            pr.stdin.write(fr.tobytes())
        pr.stdin.close()
        if pr.wait() != 0:
            raise SystemExit("ffmpeg gagal")
        print("Siap:", OUT, f"({TOTAL:.1f}s)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
