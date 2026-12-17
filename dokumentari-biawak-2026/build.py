#!/usr/bin/env python3
"""Guardian of the Breakwater: short documentary build.

Usage: python3 build.py [--only s03,s05] [--resume] [--audio]  (--audio re-mixes sound only; --resume skips scenes already rendered)
Source clips and song are read from ../bahan/biawak (ignored by git).
Each scene is one encoded file; scenes are joined with the concat demuxer
and the music bed is added last with -c:v copy.
"""
import os, sys, subprocess, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "bahan", "biawak")
OUT = os.path.join(HERE, "out")
LAY = os.path.join(OUT, "layers")
FPS = 30
W, H = 1920, 1080
BAR = 138  # 2.39:1 letterbox, only with --bars
BARS = "--bars" in sys.argv
GOLD = (232, 176, 74)

F_SERIF = "/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf"
F_SERIF_I = "/usr/share/fonts/truetype/crosextra/Caladea-Italic.ttf"
F_SANS = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
F_SANS_R = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"

# ---------------------------------------------------------------- music map
# Song: 80.1 BPM, bar = 2.996 s. Beat drops at 24.102 s; outro phrase at 156.085 s.
BAR_S = 2.996
S0 = 15.114 - 2 * BAR_S  # song time at video 0: two bars of drone opener, then three bars before the drop
SPLICE_A = 48.089      # end of 8-bar phrase after the drop
SPLICE_B = 156.085     # start of outro phrase
XF = 0.40              # music crossfade, centred on the splice
OPEN = 2 * BAR_S       # drone opener length (5.992 s)
TOTAL = 50.0 + OPEN
VO_DELAY = 0.8 + OPEN  # narration starts 0.8 s after the opener

def v(song_t):  # song time (body) -> video time
    return song_t - S0

V_SPLICE = v(SPLICE_A)                      # 38.967
def vo(song_t):  # song time (outro) -> video time
    return V_SPLICE + (song_t - SPLICE_B)

# --------------------------------------------------------------- grade
# Documentary grade: teal shadows, warm mids, neutral highlights, lifted blacks.
GRADE = ("curves=master='0/0.03 0.15/0.17 0.5/0.53 0.85/0.88 1/1',"
         "eq=contrast=1.04:saturation=1.2:gamma=1.05,"
         "colorbalance=rs=-0.04:gs=0.0:bs=0.04:rm=0.035:gm=0.005:bm=-0.04:rh=0.01:gh=0.0:bh=-0.01:pl=1,"
         "vibrance=intensity=0.18:rbal=1:gbal=1:bbal=1.4,"
         "unsharp=5:5:0.5,vignette=angle=PI/9,noise=alls=4:allf=t")
LETTERBOX = (f"drawbox=x=0:y=0:w=iw:h={BAR}:color=black:t=fill,"
             f"drawbox=x=0:y=ih-{BAR}:w=iw:h={BAR}:color=black:t=fill")

# --------------------------------------------------------------- scenes
# Each shot: clip, src start, speed, zoom z0->z1, centre (cx,cy) 0->1 (eased).
# Times are video seconds; cuts sit on downbeats.
SCENES = [
    # Drone-style opener: start low in the beach shrubs, rise and pull back to the sea,
    # with a slight roll that levels out (crane + roll on a locked-off shot).
    dict(id="s00", t0=0.0, t1=OPEN,
         shots=[dict(clip="DSCF7018", src=1.0, speed=0.8, z=(1.60, 1.05), c=((0.40, 0.90), (0.52, 0.50)),
                     roll=-0.035)],
         fade_in=1.2,
         layers=[("loc", 2.2, 5.6)]),
    dict(id="s01", t0=OPEN, t1=v(24.102), intro=True,
         shots=[dict(clip="DSCF9469", src=8.0, speed=0.5, z=(1.00, 1.10), c=((0.50, 0.55), (0.50, 0.62))),
                dict(clip="DSCF9467", src=0.3, speed=1.0, z=(1.02, 1.10), c=((0.52, 0.45), (0.52, 0.45)))],
         xfade=(4.2, 0.6)),
    dict(id="s03", t0=v(24.102), t1=v(30.093),
         shots=[dict(clip="DSCF9469", src=10.2, speed=0.62, z=(1.06, 1.00), c=((0.5, 0.62), (0.5, 0.62)))],
         layers=[("title", 0.15, 5.65)]),
    dict(id="s04", t0=v(30.093), t1=v(36.084),
         shots=[dict(clip="DSCF9468", src=0.0, speed=1.0, z=(1.00, 1.22), c=((0.42, 0.42), (0.44, 0.42)))]),
    dict(id="s05", t0=v(36.084), t1=v(42.098),
         shots=[dict(clip="DSCF9470", src=0.0, speed=0.55, z=(1.10, 1.24), c=((0.55, 0.56), (0.52, 0.58)))],
         layers=[("species", 0.6, 5.3)]),
    dict(id="s06", t0=v(42.098), t1=v(45.093),
         shots=[dict(clip="DSCF9469", src=2.6, speed=1.0, z=(1.02, 1.08), c=((0.55, 0.62), (0.55, 0.62)))]),
    dict(id="s07", t0=v(45.093), t1=V_SPLICE,
         shots=[dict(clip="DSCF9467", src=14.0, speed=1.0, z=(1.04, 1.12), c=((0.50, 0.42), (0.52, 0.42)))]),
    dict(id="s08", t0=V_SPLICE, t1=vo(162.099),
         shots=[dict(clip="DSCF9468", src=8.0, speed=1.0, z=(1.18, 1.00), c=((0.45, 0.42), (0.45, 0.42)))],
         layers=[("gear", 0.8, 5.3)]),
    dict(id="s09", t0=vo(162.099), t1=TOTAL,
         shots=[dict(clip="DSCF9470", src=3.3, speed=0.9, z=(1.00, 1.08), c=((0.50, 0.55), (0.52, 0.55)))],
         layers=[("end", 6.4, 10.75)], fade_out=(8.6, 2.2)),
]

# --------------------------------------------------------------- text layers
def font(path, size):
    return ImageFont.truetype(path, size)

def spaced(draw, xy, text, fnt, fill, tracking=0, anchor_center=False):
    """Draw text with letter-spacing; returns width."""
    widths = [draw.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x, y = xy
    if anchor_center:
        x = x - total / 2
    for ch, w_ in zip(text, widths):
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += w_ + tracking
    return total

def with_shadow(fn, blur=6, alpha=150):
    """Render fn onto a text layer and a soft shadow layer, composite."""
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fn(ImageDraw.Draw(txt), (255, 255, 255, 255), GOLD + (255,))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fn(ImageDraw.Draw(sh), (0, 0, 0, alpha), (0, 0, 0, alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.alpha_composite(sh, (2, 3))
    out.alpha_composite(txt)
    return out

def gradient(kind, strength):
    g = Image.new("L", (W, H), 0)
    px = g.load()
    for y in range(H):
        for x in range(0, W, 4):
            if kind == "top":
                a = strength * math.exp(-((y - 300) / 165) ** 2)
            elif kind == "low":
                a = strength * min(max((y - 600) / 340, 0), 1) * min(max(1.45 - x / 1350, 0), 1)
            else:  # centre
                a = strength * math.exp(-((y - 540) / 210) ** 2)
            val = int(255 * a)
            for dx in range(4):
                px[x + dx, y] = val
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    img.putalpha(g)
    return img

def make_layers():
    os.makedirs(LAY, exist_ok=True)

    def lower_third(name, title, sub, sub_font, kicker=None):
        base = gradient("low", 0.50)
        top = 770 if kicker is None else 742
        def fn(d, white, gold):
            y = top
            if kicker:
                spaced(d, (148, y), kicker, font(F_SANS, 20), gold, tracking=5)
                y += 30
            spaced(d, (146, y), title, font(F_SERIF, 54), white, tracking=1)
            spaced(d, (149, y + 68), sub, sub_font, gold if kicker is None else white,
                   tracking=4 if sub.isupper() else 0)
        base.alpha_composite(with_shadow(fn))
        d = ImageDraw.Draw(base)
        d.rectangle([120, top + 2, 122, 905], fill=GOLD + (255,))
        base.save(os.path.join(LAY, name + ".png"))

    lower_third("loc", "Terengganu", "MALAYSIA", font(F_SANS, 22))
    lower_third("species", "Asian Water Monitor", "Varanus salvator", font(F_SERIF_I, 32))
    lower_third("gear", "FUJIFILM X-T3", "FUJINON XC50-230mm F4.5-6.7 OIS II", font(F_SANS_R, 26), kicker="SHOT ON")

    # Title, in the sea above the subject.
    t = gradient("top", 0.36)
    def fn(d, white, gold):
        spaced(d, (W / 2, 192), "A SHORT DOCUMENTARY", font(F_SANS, 22), white, tracking=9, anchor_center=True)
        spaced(d, (W / 2, 228), "GUARDIAN OF THE BREAKWATER", font(F_SERIF, 98), white, tracking=3, anchor_center=True)
        spaced(d, (W / 2, 380), "The Asian Water Monitor of Terengganu", font(F_SANS_R, 32), white, tracking=1, anchor_center=True)
    t.alpha_composite(with_shadow(fn))
    ImageDraw.Draw(t).rectangle([W / 2 - 80, 360, W / 2 + 80, 361], fill=GOLD + (255,))
    t.save(os.path.join(LAY, "title.png"))

    # End card, centred over the empty frame.
    e = gradient("centre", 0.42)
    def fn(d, white, gold):
        spaced(d, (W / 2, 458), "GUARDIAN OF THE BREAKWATER", font(F_SERIF, 72), white, tracking=3, anchor_center=True)
        spaced(d, (W / 2, 572), "TERENGGANU  ·  MALAYSIA", font(F_SANS, 22), gold, tracking=6, anchor_center=True)
    e.alpha_composite(with_shadow(fn))
    ImageDraw.Draw(e).rectangle([W / 2 - 60, 552, W / 2 + 60, 553], fill=GOLD + (255,))
    e.save(os.path.join(LAY, "end.png"))

# --------------------------------------------------------------- rendering
def run(cmd):
    r = subprocess.run(cmd)
    if r.returncode != 0:
        sys.exit(f"ffmpeg failed: {' '.join(cmd[:6])} ...")

def ease(p):  # cosine ease in-out as an ffmpeg expression of p
    return f"((1-cos(PI*({p})))/2)"

def shot_chain(i, s, nframes):
    """Input i -> graded-ready 1920x1080 30 fps stream of nframes frames."""
    p = f"(on/{max(nframes - 1, 1)})"
    e = ease(p)
    z0, z1 = s["z"]
    (cx0, cy0), (cx1, cy1) = s["c"]
    z = f"{z0}+({z1 - z0})*{e}"
    cx = f"({cx0}+({cx1 - cx0})*{e})"
    cy = f"({cy0}+({cy1 - cy0})*{e})"
    motion = ("minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1"
              if s["speed"] < 1 else "fps=30")
    return (f"[{i}:v]setpts=(PTS-STARTPTS)/{s['speed']},{motion},"
            f"tpad=stop_mode=clone:stop_duration=12,"
            f"scale=3840:2160:flags=lanczos,"
            + (f"rotate=a='{s['roll']}*(1-{ease(f'min(t/{nframes / FPS:.3f},1)')})':fillcolor=black," if s.get("roll") else "")
            + f"zoompan=z='{z}':x='max(0,min(iw-iw/zoom,{cx}*iw-iw/zoom/2))':"
            f"y='max(0,min(ih-ih/zoom,{cy}*ih-ih/zoom/2))':d=1:s={W}x{H}:fps={FPS},"
            f"trim=end_frame={nframes},setpts=PTS-STARTPTS")

def fade_expr(a, b, f=0.7):
    return a, b, f

def render_scene(sc):
    f0, f1 = round(sc["t0"] * FPS), round(sc["t1"] * FPS)
    n = f1 - f0
    dur = n / FPS
    inputs, chains = [], []
    if sc.get("intro"):
        xo, xd = sc["xfade"]
        lens = [round((xo + xd) * FPS), n - round(xo * FPS)]
    else:
        lens = [n]
    for i, (s, ln) in enumerate(zip(sc["shots"], lens)):
        need = ln / FPS * s["speed"] + 0.6
        inputs += ["-ss", f"{s['src']}", "-t", f"{need:.3f}", "-i", os.path.join(SRC, s["clip"] + ".mp4")]
        chains.append(shot_chain(i, s, ln) + f"[v{i}]")
    g = ";".join(chains)
    if sc.get("intro"):
        xo, xd = sc["xfade"]
        g += f";[v0][v1]xfade=transition=fade:duration={xd}:offset={xo}[vx]"
        last = "vx"
    else:
        last = "v0"
    g += f";[{last}]{GRADE}"
    if sc.get("fade_in"):
        g += f",fade=t=in:st=0:d={sc['fade_in']}"
    if sc.get("fade_out"):
        st, d = sc["fade_out"]
        g += f",fade=t=out:st={st}:d={d}"
    g += "[g]"
    # text layers: loop one still, fade alpha in/out, slight rise on entry
    k = len(sc["shots"])
    cur = "g"
    for j, (name, a, b) in enumerate(sc.get("layers", [])):
        inputs += ["-i", os.path.join(LAY, name + ".png")]
        fi = 0.9 if name in ("title", "end") else 0.6
        g += (f";[{k + j}:v]format=rgba,loop=-1:1,setpts=N/{FPS}/TB,trim=duration={dur:.3f},"
              f"fade=t=in:st={a}:d={fi}:alpha=1,fade=t=out:st={b - 0.6:.3f}:d=0.6:alpha=1[l{j}]")
        rise = f"'if(lt(t,{a}),12,if(lt(t,{a + fi}),12*(1-{ease(f'(t-{a})/{fi}')}),0))'"
        g += f";[{cur}][l{j}]overlay=x=0:y={rise}:eval=frame[o{j}]"
        cur = f"o{j}"
    g += f";[{cur}]{LETTERBOX + ',' if BARS else ''}format=yuv420p[out]"
    tmp = os.path.join(OUT, f"{sc['id']}.tmp.mp4")
    dst = os.path.join(OUT, f"{sc['id']}.mp4")
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", g, "-map", "[out]",
         "-frames:v", str(n), "-r", str(FPS), "-c:v", "libx264", "-crf", "17", "-preset", "medium",
         "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
         "-movflags", "+faststart", tmp])
    os.replace(tmp, dst)
    print(f"{sc['id']}: {sc['t0']:.3f}-{sc['t1']:.3f} s, {n} frames")

def render_audio():
    song = os.path.join(SRC, "water_under_the_ice.mp3")
    h = XF / 2
    a_len = SPLICE_A + h - S0
    b_start = SPLICE_B - h
    b_len = TOTAL - V_SPLICE + h + 1.0
    g = (f"[0:a]atrim=start={S0}:duration={a_len:.3f},asetpts=PTS-STARTPTS[a];"
         f"[1:a]atrim=start={b_start}:duration={b_len:.3f},asetpts=PTS-STARTPTS[b];"
         f"[a][b]acrossfade=d={XF}:c1=qsin:c2=qsin,atrim=duration={TOTAL},"
         f"afade=t=in:st=0:d=1.5,afade=t=out:st={TOTAL - 3.5}:d=3.5,volume=0.95[m];"
         # (camera sound not used: it carried wind buffeting)
         # narration: clean up, then split into the mix and a key that ducks the music
         f"[2:a]aresample=48000,highpass=f=80,equalizer=f=220:t=q:w=1:g=1.5,"
         f"equalizer=f=3500:t=q:w=1.2:g=2,acompressor=threshold=0.1:ratio=3:attack=5:release=120:makeup=2,"
         f"adelay={int(VO_DELAY * 1000)}:all=1,apad,atrim=duration={TOTAL},"
         f"aformat=channel_layouts=stereo,asplit=2[vo][key];"
         f"[m]aresample=48000,volume=0.8[m48];"
         f"[m48][key]sidechaincompress=threshold=0.02:ratio=5:attack=30:release=450:makeup=1[md];"
         f"[md][vo]amix=inputs=2:normalize=0,"
         f"loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=0,aresample=48000[out]")
    dst = os.path.join(OUT, "audio.m4a")
    run(["ffmpeg", "-v", "error", "-y", "-i", song, "-i", song,
         "-i", os.path.join(SRC, "narration.wav"),
         "-filter_complex", g, "-map", "[out]", "-ar", "48000", "-c:a", "aac", "-b:a", "256k", dst + ".tmp.m4a"])
    os.replace(dst + ".tmp.m4a", dst)

def assemble():
    lst = os.path.join(OUT, "concat.txt")
    with open(lst, "w") as f:
        for sc in SCENES:
            f.write(f"file '{sc['id']}.mp4'\n")
    vid = os.path.join(OUT, "video_only.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid])
    final = os.path.join(HERE, "Guardian_of_the_Breakwater.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", os.path.join(OUT, "audio.m4a"),
         "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "copy", "-shortest",
         "-movflags", "+faststart", final + ".tmp.mp4"])
    os.replace(final + ".tmp.mp4", final)
    print("final:", final)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    only = None
    if "--only" in sys.argv:
        only = set(sys.argv[sys.argv.index("--only") + 1].split(","))
    if "--audio" in sys.argv:   # new sound only: re-mix and re-mux, video untouched
        render_audio(); assemble(); sys.exit()
    make_layers()
    for sc in SCENES:
        done = os.path.exists(os.path.join(OUT, sc["id"] + ".mp4"))
        if (only is None and not ("--resume" in sys.argv and done)) or (only and sc["id"] in only):
            render_scene(sc)
    if only is None:
        render_audio()
        assemble()
