#!/usr/bin/env python3
"""Edit vlog ringkas gaya "scenery reel" + color grading filem Eterna (tak oren).

Gaya (ikut video rujukan):
  - menegak 9:16 (1080x1920), potongan terus (hard cut) ~1.2 s setiap babak
  - tajuk serif huruf besar berjarak lebar di atas tengah + subtajuk italik kecil,
    muncul pada babak-babak awal kemudian pudar
  - grading: LUT eterna_lembut.cube + butiran filem (grain) halus
  - muzik latar (jika diberi) dengan fade masuk/keluar

Cara guna:
  1. Letak semua klip/gambar dalam vlog-filem/bahan/  (ikut susunan nama fail:
     01.mp4, 02.mp4, 03.jpg ... )
  2. python3 vlog-filem/edit.py --tajuk "ITALY" --subtajuk "Lake Como" --muzik lagu.mp3

Pilihan lain: --durasi 1.2 (saat setiap babak), --mula 0.5 (saat mula dalam setiap klip;
lalai = ambil bahagian tengah klip), --tanpa-grading, --out nama.mp4
"""
import argparse
import glob
import os
import shutil
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
LUT = os.path.join(ROOT, "eterna_lembut.cube")
W, H, FPS = 1080, 1920, 30
VID = (".mp4", ".mov", ".m4v", ".mkv", ".avi", ".webm", ".3gp")
IMG = (".jpg", ".jpeg", ".png", ".webp", ".heic")
F_TAJUK = "/usr/share/fonts/truetype/freefont/FreeSerif.ttf"
F_SUB = "/usr/share/fonts/truetype/freefont/FreeSerifItalic.ttf"


def run(cmd):
    subprocess.run(cmd, check=True)


def tempoh(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
        capture_output=True, text=True).stdout.strip()
    try:
        return float(out)
    except ValueError:
        return 0.0


def ada_audio(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
         "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip()
    return bool(out)


def buat_tajuk(tajuk, subtajuk, path):
    """PNG lutsinar 1080x1920: tajuk berjarak lebar + subtajuk italik, dengan bayang lembut."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f1 = ImageFont.truetype(F_TAJUK, 92)
    f2 = ImageFont.truetype(F_SUB, 40)
    jarak = 26  # jarak antara huruf
    huruf = list(tajuk.upper())
    lebar = [d.textlength(c, font=f1) for c in huruf]
    jumlah = sum(lebar) + jarak * (len(huruf) - 1)
    x = (W - jumlah) / 2
    y1 = int(H * 0.165)
    teks = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dt = ImageDraw.Draw(teks)
    for c, lw in zip(huruf, lebar):
        dt.text((x, y1), c, font=f1, fill=(255, 255, 255, 255))
        x += lw + jarak
    if subtajuk:
        sw = dt.textlength(subtajuk, font=f2)
        dt.text(((W - sw) / 2, y1 + 118), subtajuk, font=f2, fill=(255, 255, 255, 235))
    # bayang lembut supaya terbaca atas langit terang
    bayang = teks.split()[3].filter(ImageFilter.GaussianBlur(10)).point(lambda a: int(a * 0.35))
    img.paste((0, 0, 0, 255), (0, 0), bayang)
    img.alpha_composite(teks)
    img.save(path)


def potong(src, dst, durasi, mula, grading):
    """Satu babak: isi skrin 9:16, grading, grain, audio seragam."""
    vf = [f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos",
          f"crop={W}:{H}", f"fps={FPS}", "setsar=1"]
    adalah_img = src.lower().endswith(IMG)
    if adalah_img:  # gambar: zum perlahan supaya hidup
        n = int(durasi * FPS)
        vf = [f"scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase",
              f"crop={W * 2}:{H * 2}",
              f"zoompan=z='1+0.04*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
              f":d={n}:s={W}x{H}:fps={FPS}", "setsar=1"]
    if grading:
        vf += [f"lut3d='{LUT}':interp=tetrahedral", "noise=c0s=6:c0f=t+u"]
    vf += ["format=yuv420p"]

    cmd = ["ffmpeg", "-v", "error", "-y"]
    if adalah_img:
        cmd += ["-loop", "1", "-t", str(durasi), "-i", src]
    else:
        cmd += ["-ss", f"{mula:.3f}", "-t", str(durasi), "-i", src]
    audio_asal = (not adalah_img) and ada_audio(src)
    if not audio_asal:
        cmd += ["-f", "lavfi", "-t", str(durasi), "-i", "anullsrc=r=48000:cl=stereo"]
    cmd += ["-vf", ",".join(vf), "-map", "0:v:0", "-map", "0:a:0" if audio_asal else "1:a:0",
            "-af", "aresample=48000,aformat=channel_layouts=stereo",
            "-t", str(durasi), "-c:v", "libx264", "-preset", "medium", "-crf", "16",
            "-c:a", "aac", "-b:a", "192k", dst]
    run(cmd)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bahan", default=os.path.join(ROOT, "bahan"))
    ap.add_argument("--tajuk", default="")
    ap.add_argument("--subtajuk", default="")
    ap.add_argument("--muzik", default="")
    ap.add_argument("--durasi", type=float, default=1.2)
    ap.add_argument("--mula", type=float, default=None)
    ap.add_argument("--tajuk-saat", type=float, default=3.6, help="berapa lama tajuk kekal")
    ap.add_argument("--tanpa-grading", action="store_true")
    ap.add_argument("--out", default=os.path.join(ROOT, "vlog_filem.mp4"))
    a = ap.parse_args()

    fail = sorted(f for f in glob.glob(os.path.join(a.bahan, "*"))
                  if f.lower().endswith(VID + IMG))
    if not fail:
        raise SystemExit(f"Tiada klip dalam {a.bahan}")

    tmp = tempfile.mkdtemp(prefix="vlog_")
    try:
        senarai = []
        for i, f in enumerate(fail):
            dur = a.durasi
            mula = 0.0
            if f.lower().endswith(VID):
                t = tempoh(f)
                dur = min(dur, max(0.3, t - 0.05))
                mula = a.mula if a.mula is not None else max(0.0, (t - dur) / 2)
                mula = min(mula, max(0.0, t - dur - 0.05))
            out = os.path.join(tmp, f"s{i:03d}.mp4")
            print(f"[{i + 1}/{len(fail)}] {os.path.basename(f)}  {mula:.1f}s +{dur:.1f}s")
            potong(f, out, dur, mula, not a.tanpa_grading)
            senarai.append(out)

        lst = os.path.join(tmp, "senarai.txt")
        with open(lst, "w") as fh:
            fh.writelines(f"file '{p}'\n" for p in senarai)
        gabung = os.path.join(tmp, "gabung.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
             "-c", "copy", gabung])
        total = tempoh(gabung)

        cmd = ["ffmpeg", "-v", "error", "-y", "-i", gabung]
        fc, vlabel, n_in = [], "0:v", 1
        if a.tajuk:
            png = os.path.join(tmp, "tajuk.png")
            buat_tajuk(a.tajuk, a.subtajuk, png)
            cmd += ["-loop", "1", "-t", str(total), "-i", png]
            ts = min(a.tajuk_saat, total)
            fc.append(f"[{n_in}:v]format=rgba,fade=in:st=0.15:d=0.6:alpha=1,"
                      f"fade=out:st={max(0.0, ts - 0.6):.2f}:d=0.6:alpha=1[tj]")
            fc.append(f"[{vlabel}][tj]overlay=0:0:shortest=1,format=yuv420p[v]")
            vlabel, n_in = "v", n_in + 1
        alabel = "0:a"
        if a.muzik:
            cmd += ["-i", a.muzik]
            fc.append(f"[{n_in}:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,"
                      f"afade=in:st=0:d=0.4,afade=out:st={max(0.0, total - 1.2):.2f}:d=1.2[a]")
            alabel = "a"
        if fc:
            cmd += ["-filter_complex", ";".join(fc)]
        cmd += ["-map", f"[{vlabel}]" if vlabel == "v" else vlabel,
                "-map", f"[{alabel}]" if alabel == "a" else alabel,
                "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{total:.3f}",
                a.out]
        run(cmd)
        print("Siap:", a.out, f"({total:.1f}s)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
