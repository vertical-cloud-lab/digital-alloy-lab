#!/usr/bin/env python3
"""Rebuild the project page's clips and images from their pinned sources.

Every clip and figure in docs/static/ comes from a file in a public vertical-cloud-lab repo at a
pinned commit, or from a video on YouTube. SOURCES.md says where each one came from and what was
done to it; this script does the same as code.

    python make_media.py fetch [--proxy socks5://127.0.0.1:1080]   # sources into /tmp/dal-page-src
    python make_media.py build                                    # videos/ and images/ next to this file
    python make_media.py all   [--proxy ...]

YouTube refuses datacenter IPs, so in CI pass --proxy with an SSH SOCKS tunnel through a lab Pi.
Needs gh, yt-dlp, ffmpeg (with libvidstab and libfreetype), Pillow and PyMuPDF.

Assets reused unchanged from PR #315 (route_network, tensile, powder_sem, powder_psd, lpbf_section,
lpbf_cfd, lathe_cups, pour_viz, lpbf_dem, talk_title, talk_vertical_lab) are built by that PR's own
docs/static/make_media.py at eb953b0, and talk_remote_dose (the talk at 935 s) by the same file at
7395a6b; see SOURCES.md.
"""
import argparse
import math
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = Path("/tmp/dal-page-src")
VID, IMG = HERE / "videos", HERE / "images"
FONT_B = "/usr/share/fonts/truetype/lato/Lato-Bold.ttf"
FONT_M = "/usr/share/fonts/truetype/lato/Lato-Medium.ttf"

# Files in public lab repos at pinned commits: key -> (repo, commit, path)
GH = {
    "bofn_explain": ("digital-alloy-lab", "712d7ea", "benchmarks/bofn-paper/explain/synthetic_network.gif"),
    "bofn_partial": ("digital-alloy-lab", "712d7ea", "benchmarks/bofn-paper/dag/bofn_dag_partial_evaluation.gif"),
    "bofn_timelapse": ("digital-alloy-lab", "712d7ea", "benchmarks/bofn-paper/dag/bofn_dag_timelapse.mp4"),
    "fig_speedup": ("digital-alloy-lab", "0719d0b", "adv-mater-article/figures/figS-bofn-speedup.png"),
    "clocked": ("digital-alloy-lab", "6e618cc", "benchmarks/bofn-clocked/clocked_claim_vs_days.png"),
    # the same results redrawn with the panels stacked, for phones, by #315 (the other page for #313)
    "clocked_tall": ("digital-alloy-lab", "7395a6b", "docs/static/images/bench_clocked_tall.png"),
    "onr_pdf": ("digital-alloy-lab", "b553306", "near-term-submissions/onr-yip/onr-yip-technical-proposal-cu-ded.pdf"),
    "cu_prelim": ("digital-alloy-lab", "b553306", "near-term-submissions/onr-yip/figures-cu-ded/cu_prelim.png"),
    "cu_space": ("digital-alloy-lab", "b553306", "near-term-submissions/onr-yip/figures-cu-ded/cu_search_space_periodic.png"),
}
PT = "figures/dag-thumbnails/periodic-table/periodic_table_slide_"
SLIDES = ["0_registered_elements_nir", "1_alsi10mg", "2_scalmalloy", "3_al_hs1", "4_7a77", "5_search_space"]
for s in SLIDES:
    GH["slide_" + s] = ("digital-alloy-lab", "8584cf5", PT + s + ".png")

# Videos on YouTube (video track only): key -> id
YT = {"oct27": "2brsz-90seg", "nov05": "EG-Gd858JFg", "nov10": "A9JGApq1X-A", "firstrun": "58wJ_Khwgyk",
      "lpbf_v4": "X_4BOucR8GU"}

# YouTube thumbnails used as posters for click-to-play embeds: file -> (id, thumbnail name)
THUMBS = {
    "yt_mst2026": ("YmvaeqOQAU4", "maxresdefault"), "yt_mrs2025": ("6uJP2CKMbEM", "maxres3"),
    "yt_campaign2y": ("Ty6njW-GF74", "maxres3"),
    "yt_stitch1": ("LpjXVa_TMXg", "maxresdefault"), "yt_stitch2": ("Nz2Y1O3ekfg", "maxresdefault"),
    "yt_vlm_nov": ("b3kamYpyCpo", "maxresdefault"), "yt_atom_auto": ("60cEq9odW8s", "maxresdefault"),
}
# Posters cropped so that no one's face is in them: file -> (left, top, right, bottom) in the thumbnail
CROPS = {"yt_stitch1": (0, 80, 640, 440)}


def run(*cmd, **kw):
    print("+", " ".join(str(c) for c in cmd)[:200], flush=True)
    return subprocess.run([str(c) for c in cmd], check=True, **kw)


def fetch(proxy=None):
    SRC.mkdir(parents=True, exist_ok=True)
    for key, (repo, ref, path) in GH.items():
        out = SRC / (key + Path(path).suffix)
        if not out.exists():
            with open(out, "wb") as f:
                run("gh", "api", f"repos/vertical-cloud-lab/{repo}/contents/{path}?ref={ref}",
                    "-H", "Accept: application/vnd.github.raw", stdout=f)
    for key, vid in YT.items():
        if not list(SRC.glob(key + ".*")):
            cmd = ["yt-dlp", "-f", "bv*[ext=mp4]/bv*", "-o", str(SRC / (key + ".%(ext)s")), f"https://youtu.be/{vid}"]
            run(*(cmd[:1] + (["--proxy", proxy] if proxy else []) + cmd[1:]))
    for name, (vid, thumb) in THUMBS.items():
        out = SRC / (name + ".jpg")
        if not out.exists():
            run("curl", "-sfL", "-o", out, f"https://i.ytimg.com/vi/{vid}/{thumb}.jpg")


def src(key):
    return next(SRC.glob(key + ".*"))


def h264(inp, out, vf, *pre, crf=26):
    run("ffmpeg", "-v", "error", "-y", *pre, "-i", inp, "-vf", vf, "-an", "-c:v", "libx264", "-crf", crf,
        "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out)


def poster(clip, t, out):
    run("ffmpeg", "-v", "error", "-y", "-ss", t, "-i", clip, "-frames:v", "1", "-q:v", "3", out)


def sem_pan(sem, out):
    """A 15 s sub-pixel pan and slow zoom over the SEM image, for the teaser's third panel."""
    from PIL import Image, ImageFilter
    im = Image.open(sem).convert("RGB")
    W, H, N = 420, 720, 450
    sw, sh = im.size
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", str(out)],
                          stdin=subprocess.PIPE)
    for i in range(N):
        e = 0.5 - 0.5 * math.cos(math.pi * i / (N - 1))
        vh = sh / (1.0 + 0.12 * e)
        vw = vh * W / H
        x0, y0, a = (sw - vw) * (0.08 + 0.84 * e), (sh - vh) * 0.5, vw / W
        ff.stdin.write(im.transform((W, H), Image.AFFINE, (a, 0, x0, 0, a, y0), resample=Image.BICUBIC).tobytes())
    ff.stdin.close()
    ff.wait()


def teaser():
    """Three real panels side by side: melt (27 Oct, 10x), atomize (10 Nov), powder (SEM pan)."""
    from PIL import Image
    t = SRC / "teaser"
    t.mkdir(exist_ok=True)
    run("ffmpeg", "-v", "error", "-y", "-ss", "140", "-t", "150", "-i", src("oct27"), "-an", "-c:v", "libx264",
        "-crf", "16", "-preset", "veryfast", t / "melt_raw.mp4")
    run("ffmpeg", "-v", "error", "-y", "-i", t / "melt_raw.mp4", "-vf",
        f"vidstabdetect=shakiness=6:accuracy=15:result={t / 'melt.trf'}", "-f", "null", "-")
    panel = "scale=420:747:flags=lanczos,crop=420:720:0:13"
    h264(t / "melt_raw.mp4", t / "melt.mp4",
         f"vidstabtransform=input={t / 'melt.trf'}:smoothing=60:zoom=4,setpts=PTS/10,fps=30,{panel}", crf=14)
    h264(src("nov10"), t / "atom.mp4", f"fps=30,{panel}", "-ss", "32", "-t", "15", crf=14)
    sem_pan(IMG / "powder_sem.jpg", t / "sem.mp4")
    g = Image.new("RGBA", (420, 720), (0, 0, 0, 0))
    px = g.load()
    for y in range(490, 720):
        for x in range(420):
            px[x, y] = (0, 0, 0, int(170 * ((y - 490) / 230) ** 1.4))
    g.save(t / "grad.png")

    def lab(a, b):
        return (f"drawtext=fontfile={FONT_B}:text='{a}':fontcolor=white:fontsize=38:x=24:y=h-92,"
                f"drawtext=fontfile={FONT_M}:text='{b}':fontcolor=white@0.88:fontsize=21:x=25:y=h-44")
    fc = (f"[3:v]format=rgba,split=3[g1][g2][g3];"
          f"[0:v][g1]overlay=shortest=1,{lab('Melt', '27 Oct · 630 bronze · 10× speed')}[a];"
          f"[1:v][g2]overlay=shortest=1,{lab('Atomize', '10 Nov · real time')}[b];"
          f"[2:v][g3]overlay=shortest=1,{lab('Powder', '27 Oct lot · electron microscope')}[c];"
          "color=c=0x111111:s=10x720:r=30:d=15[s1];color=c=0x111111:s=10x720:r=30:d=15[s2];"
          "[a][s1][b][s2][c]hstack=inputs=5,fps=30,format=yuv420p,"
          "fade=t=in:st=0:d=0.6,fade=t=out:st=14.4:d=0.6[v]")
    run("ffmpeg", "-v", "error", "-y", "-i", t / "melt.mp4", "-i", t / "atom.mp4", "-i", t / "sem.mp4",
        "-loop", "1", "-i", t / "grad.png", "-filter_complex", fc, "-map", "[v]", "-t", "15", "-an",
        "-c:v", "libx264", "-crf", "25", "-preset", "slow", "-profile:v", "high", "-movflags", "+faststart",
        VID / "teaser.mp4")
    poster(VID / "teaser.mp4", 7.5, IMG / "teaser.jpg")


def run_clips():
    """Three 8 s portrait clips from the runs, cropped to 3:4, real time, with 0.4 s fades."""
    for name, key, start, y in [("run_heat", "oct27", 24, 60), ("run_melt", "nov05", 2478, 160),
                                ("run_pour", "oct27", 497, 60)]:
        h264(src(key), VID / f"{name}.mp4",
             f"fps=30,scale=360:640:flags=lanczos,crop=360:480:0:{y},fade=t=in:st=0:d=0.4,fade=t=out:st=7.6:d=0.4",
             "-ss", start, "-t", "8")
        poster(VID / f"{name}.mp4", 3, IMG / f"{name}.jpg")


def bofn():
    h264(src("bofn_explain"), VID / "bofn_explain.mp4", "scale=1280:-2:flags=lanczos,fps=10", crf=22)
    h264(src("bofn_partial"), VID / "bofn_partial.mp4", "scale=1280:-2:flags=lanczos,fps=10", crf=22)
    h264(src("bofn_timelapse"), VID / "bofn_timelapse_full.mp4", "scale=960:-2:flags=lanczos", crf=28)
    poster(VID / "bofn_explain.mp4", 31, IMG / "bofn_explain.jpg")
    poster(VID / "bofn_partial.mp4", 0.5, IMG / "bofn_partial.jpg")
    poster(VID / "bofn_timelapse_full.mp4", 171, IMG / "bofn_timelapse_full.jpg")


def lpbf_cad():
    """14 s of highlights from the printer's CAD build animation, version 4: what arrives and the chamber
    (16 to 34 s at 3.6x), the process module (100 to 142 s at 7x) and the finished printer (150 to 170 s
    at 5x), with 0.5 s cross-fades. Each part is cropped to 16:9 between the video's chapter title and
    its captions; the first keeps the left edge, where the parts' labels are."""
    seg = ("[0:v]trim={0}:{1},setpts=(PTS-STARTPTS)/{2},scale=1280:720,crop=1066:600:{3}:46,"
           "scale=960:540,fps=30,format=yuv420p[{4}]")
    fc = ";".join([seg.format(16, 34, 3.6, 0, "a"), seg.format(100, 142, 7, 107, "b"),
                   seg.format(150, 170, 5, 107, "c"),
                   "[a][b]xfade=transition=fade:duration=0.5:offset=4.5[ab]",
                   "[ab][c]xfade=transition=fade:duration=0.5:offset=10,"
                   "fade=t=in:st=0:d=0.4,fade=t=out:st=13.6:d=0.4[v]"])
    run("ffmpeg", "-v", "error", "-y", "-i", src("lpbf_v4"), "-filter_complex", fc, "-map", "[v]", "-an",
        "-c:v", "libx264", "-crf", 27, "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        VID / "lpbf_cad.mp4")
    poster(VID / "lpbf_cad.mp4", 12.4, IMG / "lpbf_cad.jpg")


def stills():
    from PIL import Image, ImageFilter
    im = Image.open(src("fig_speedup")).convert("RGB")
    im = im.resize((1400, round(im.height * 1400 / im.width)), Image.LANCZOS)
    im.quantize(colors=96, method=Image.MEDIANCUT).save(IMG / "bofn_speedup.png", optimize=True)
    Image.open(src("clocked")).convert("RGB").quantize(colors=128, method=Image.MEDIANCUT).save(
        IMG / "clocked.png", optimize=True)
    Image.open(src("clocked_tall")).convert("RGB").quantize(colors=128, method=Image.MEDIANCUT).save(
        IMG / "clocked_tall.png", optimize=True)
    im = Image.open(src("cu_prelim")).convert("RGB")
    im.resize((1300, round(im.height * 1300 / im.width)), Image.LANCZOS).save(IMG / "cu_prelim.jpg", quality=88)
    im = Image.open(src("cu_space")).convert("RGB")
    im = im.resize((1300, round(im.height * 1300 / im.width)), Image.LANCZOS)
    im.quantize(colors=128, method=Image.MEDIANCUT).save(IMG / "cu_search_space.png", optimize=True)
    # Fig. 1 of the ONR YIP proposal: from the line above the figure to its caption, at 4x
    import pymupdf
    page = next(pg for pg in pymupdf.open(src("onr_pdf")) if pg.search_for("each result updates the models"))
    r = page.rect
    top = page.search_for("composition: Ni, Al, Fe, Mn")[0].y0 - 6
    cap = page.search_for("The workflow as linked models")[0].y0 - 4
    pix = page.get_pixmap(matrix=pymupdf.Matrix(4, 4), clip=pymupdf.Rect(r.x0 + 60, top, r.x1 - 60, cap))
    pix.save(SRC / "onr_fig1.png")
    Image.open(SRC / "onr_fig1.png").convert("RGB").save(IMG / "onr_workflow.jpg", quality=86, optimize=True)
    # The six periodic-table slides, three across
    ims = [Image.open(src("slide_" + s)).convert("RGB") for s in SLIDES]
    tw = (1600 - 24) // 3
    tiles = [i.resize((tw, round(i.height * tw / i.width)), Image.LANCZOS) for i in ims]
    th = max(t.height for t in tiles)
    sheet = Image.new("RGB", (1600, 2 * th + 12), "white")
    for k, t in enumerate(tiles):
        sheet.paste(t, ((k % 3) * (tw + 12), (k // 3) * (th + 12) + (th - t.height) // 2))
    sheet.save(IMG / "ptable_slides.jpg", quality=84, optimize=True)
    for name in THUMBS:
        im = Image.open(SRC / (name + ".jpg")).convert("RGB")
        if name in CROPS:  # the open cabinet and induction coil, without the person beside it
            im = im.crop(CROPS[name]).resize((1280, 720), Image.LANCZOS).filter(
                ImageFilter.UnsharpMask(radius=1.2, percent=50, threshold=2))
            im.save(IMG / (name + ".jpg"), quality=85)
            continue
        im.resize((1280, round(im.height * 1280 / im.width)), Image.LANCZOS).save(IMG / (name + ".jpg"),
                                                                                  quality=82, optimize=True)
    # The first run's poster: the furnace, its control panel and the HMI at 1:00:50, with the
    # phone in the corner cropped out (the video's own thumbnails are all close-ups of a person).
    fr = SRC / "firstrun_3650.png"
    run("ffmpeg", "-v", "error", "-y", "-ss", "3650", "-i", src("firstrun"), "-frames:v", "1", fr)
    im = Image.open(fr).convert("RGB")
    x0 = round(im.width * 122 / 640)
    w = im.width - x0
    im = im.crop((x0, 0, im.width, round(w * 9 / 16))).resize((1280, 720), Image.LANCZOS)
    im.filter(ImageFilter.UnsharpMask(radius=1.8, percent=70, threshold=2)).save(
        IMG / "yt_firstrun.jpg", quality=84, optimize=True, progressive=True)


def build():
    VID.mkdir(exist_ok=True)
    IMG.mkdir(exist_ok=True)
    bofn()
    stills()
    run_clips()
    lpbf_cad()
    teaser()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["fetch", "build", "all"])
    ap.add_argument("--proxy")
    a = ap.parse_args()
    if a.step in ("fetch", "all"):
        fetch(a.proxy)
    if a.step in ("build", "all"):
        build()
    sys.exit(0)
