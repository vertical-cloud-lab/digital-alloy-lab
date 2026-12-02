#!/usr/bin/env python3
"""Rebuild the project page's videos and images from their pinned sources.

Every clip and figure on docs/index.html comes from one of two places:
  * a file in a public vertical-cloud-lab repo, fetched at a pinned commit (GitHub API), or
  * a public video on YouTube (the lab's channel, or Sterling Baird's for the two talks).
SOURCES.md says where each output came from and what was done to it. This script does the
same thing as code, so the page can be rebuilt byte-for-byte from the list below.

    python make_media.py fetch [--proxy socks5://127.0.0.1:1080]   # sources into /tmp/dal-page-src
    python make_media.py build                                    # videos/ and images/ next to this file
    python make_media.py all   [--proxy ...]

YouTube refuses datacenter IPs, so from CI pass --proxy with an SSH SOCKS tunnel through a lab Pi
(`ssh -D 1080 -N <pi>`), as in powder-doser's docs/static/make_teaser.py. Needs gh, yt-dlp,
ffmpeg and Pillow.
"""
import argparse
import subprocess
import sys
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = Path("/tmp/dal-page-src")
VID = HERE / "videos"
IMG = HERE / "images"

# Files in public lab repos, pinned: (key, repo, commit, path)
GH = [
    ("pour_viz", "byu-vcl", "b0f6560", "atomizer-training/viz3d/out/06_pour.gif"),
    # The aluminum route as a network of experiments (#284), and as-built AlSi10Mg tensile curves (#288)
    ("route_network", "digital-alloy-lab", "a68b67d", "figures/al-lpbf-network/al-lpbf-network.png"),
    # Synthetic BOFN benchmark timelapse, second half (four policies, 22 s each, 5 fps) (#122)
    ("bofn_timelapse", "digital-alloy-lab", "712d7ea", "benchmarks/bofn-paper/dag/bofn_dag_timelapse_2.gif"),
    ("tensile_curves", "digital-alloy-lab", "9ae2c34", "preliminary-data/tensile-alsi10mg-utah/stress-strain.png"),
    # 630 bronze (C63000) lot k7m2q9, atomized 27 Oct 2026: SEM at 200x (1.150 um/px) and 5,937 segmented particles (#225)
    ("nab_sem", "digital-alloy-lab", "9ae2c34", "preliminary-data/sem-eds-atomized-powders/nab-c63000-k7m2q9/sem_200x.png"),
    ("nab_particles", "digital-alloy-lab", "9ae2c34", "preliminary-data/infographic/data/k7m2q9_particles.csv"),
    # The desktop LPBF printer designed in #266 (open PR, pinned at its head): a section render, OpenFOAM mid-planes of
    # the argon cross-flow as drawn (115 L/min) and as changed (200 + 40 L/min), and a LIGGGHTS DEM spreading pass
    ("lpbf_section", "digital-alloy-lab", "61c286c", "desktop-lpbf/cad/img/low/section.png"),
    ("cfd_drawn", "digital-alloy-lab", "61c286c", "desktop-lpbf/analysis/out/cfd/midplane_coarse_r6.png"),
    ("cfd_fixed", "digital-alloy-lab", "61c286c", "desktop-lpbf/analysis/out/cfd/midplane_fix200_r6.png"),
    ("dem_spread", "digital-alloy-lab", "61c286c", "desktop-lpbf/analysis/out/powder/dem_g100_v50_low.gif"),
]
# The clocked synthetic benchmark (#297, open; pinned at its head): E1's 140 campaign records (7 labs or policies x
# 2 CALPHAD cases x 10 seeds), for the figure of the claimed alloy's value against days
BENCH = ("digital-alloy-lab", "6e618cc", "benchmarks/bofn-clocked/results/e1")

# Public YouTube videos (video track only, H.264): key -> video id. Portrait phone clips use FMT_PORTRAIT.
FMT = "bv*[height<=720][vcodec^=avc1]"
FMT_PORTRAIT = "bv*[width<=1080][vcodec^=avc1]"
FMT_RUN = "bv*[width<=720][vcodec^=av01]/bv*[width<=720][vcodec^=avc1]"  # the long portrait run videos
FMT_1080 = "bv*[height<=1080][vcodec^=avc1]"
FORMATS = {"atomize_bronze": FMT_PORTRAIT, "lathe_cups": FMT_PORTRAIT, "run_1027": FMT_RUN, "run_1105": FMT_RUN,
           "lpbf_cad4": FMT_1080}
YT = {
    "talk": "eUNQRj4TdqA",          # Fall MRS 2026 talk (posters for the click-to-play embeds only)
    "atomize_bronze": "A9JGApq1X-A",  # 10 Nov 2026 atomizer run, 630 bronze, phone through the viewport (lab channel)
    "lathe_cups": "z6rwmQW_3Vg",      # Atomizer charge prep (26 Sep 2026): turning aluminum cups on the lathe (lab channel)
    # 27 Oct 2026 run, a phone at the furnace and atomizer ports. The video's title says Cu70/Ni30; the run log
    # (atomizer-runs/runs.csv) records 630 bronze (C63000) for 27 Oct, lot k7m2q9.
    "run_1027": "2brsz-90seg",
    "run_1105": "EG-Gd858JFg",      # 5 Nov 2026 bronze run, video 1 of the run (lab channel)
    "lpbf_cad4": "X_4BOucR8GU",     # Desktop LPBF machine: CAD animation of the build, version 4 (render, lab channel)
}
# Thumbnails of two embedded videos, kept as their click-to-play posters: key -> video id
THUMBS = {"mst_thumb": "YmvaeqOQAU4"}  # MS&T 2026 talk (Sterling Baird's channel)

# Poster stills for the talk embeds: output name -> seconds into the talk
TALK_POSTERS = {"talk_title": 2, "talk_remote_dose": 935, "talk_vertical_lab": 1815}


def sh(*args, **kw):
    print("+", " ".join(str(a) for a in args)[:220], flush=True)
    subprocess.run([str(a) for a in args], check=True, **kw)


def src(key):
    hits = sorted(SRC.glob(key + ".*"))
    if not hits:
        sys.exit(f"missing source {key}; run `fetch` first")
    return hits[0]


def fetch(proxy):
    SRC.mkdir(parents=True, exist_ok=True)
    for key, repo, sha, path in GH:
        out = SRC / (key + Path(path).suffix)
        if out.exists() and out.stat().st_size:
            continue
        url = f"repos/vertical-cloud-lab/{repo}/contents/{urllib.parse.quote(path)}?ref={sha}"
        with open(out, "wb") as f:
            sh("gh", "api", url, "-H", "Accept: application/vnd.github.raw", stdout=f)
    repo, sha, path = BENCH
    out_dir = SRC / "bench_e1"
    if not any(out_dir.glob("*.json")):
        out_dir.mkdir(parents=True, exist_ok=True)
        names = subprocess.run(["gh", "api", f"repos/vertical-cloud-lab/{repo}/contents/{path}?ref={sha}", "--jq",
                                ".[].name"], check=True, capture_output=True, text=True).stdout.split()
        for name in names:
            with open(out_dir / name, "wb") as f:
                sh("gh", "api", f"repos/vertical-cloud-lab/{repo}/contents/{path}/{name}?ref={sha}",
                   "-H", "Accept: application/vnd.github.raw", stdout=f)
    for key, vid in YT.items():
        if list(SRC.glob(key + ".*")):
            continue
        args = ["yt-dlp", "--no-warnings", "--no-progress", "--js-runtimes", "node",
                "--remote-components", "ejs:github", "-f", FORMATS.get(key, FMT),
                "-o", str(SRC / (key + ".%(ext)s")), f"https://www.youtube.com/watch?v={vid}"]
        if proxy:
            args[1:1] = ["--proxy", proxy]
        sh(*args)
    for key, vid in THUMBS.items():
        if list(SRC.glob(key + ".*")):
            continue
        args = ["yt-dlp", "--no-warnings", "--skip-download", "--write-thumbnail", "--convert-thumbnails", "jpg",
                "-o", str(SRC / (key + ".%(ext)s")), f"https://www.youtube.com/watch?v={vid}"]
        if proxy:
            args[1:1] = ["--proxy", proxy]
        sh(*args)


def x264(inp, out, vf, extra_in=(), crf=26, fps=30, preset="slow"):
    """Silent, web-friendly H.264 (yuv420p, faststart)."""
    out.parent.mkdir(parents=True, exist_ok=True)
    sh("ffmpeg", "-v", "error", "-y", *extra_in, "-i", inp, "-an", "-vf", f"{vf},fps={fps},format=yuv420p",
       "-c:v", "libx264", "-preset", preset, "-crf", crf, "-movflags", "+faststart", out)


def poster(video, out, t):
    sh("ffmpeg", "-v", "error", "-y", "-ss", t, "-i", video, "-frames:v", "1", "-q:v", "3", out)


def jpg(inp, out, width=1600, quality=85):
    from PIL import Image
    im = Image.open(inp).convert("RGB")
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, quality=quality, optimize=True, progressive=True)
    print("  ->", out.name, im.size)


def build():
    # The pour, step by step, from the atomizer training animation (a render, 800x450 at 10 fps; kept at 10 fps).
    x264(src("pour_viz"), VID / "pour_viz.mp4", "scale=800:-2", crf=24, fps=10)
    poster(VID / "pour_viz.mp4", IMG / "pour_viz.jpg", 20.5)
    # Stills
    jpg(src("route_network"), IMG / "route_network.jpg", width=2200, quality=90)
    # The partial-evaluation policy (pKGFN) buying one stage at a time: the last 22 s of the GIF, at its own 5 fps.
    x264(src("bofn_timelapse"), VID / "bofn_timelapse.mp4", "scale=800:-2:flags=lanczos", extra_in=("-ss", "66", "-t", "22"),
         crf=24, fps=5)
    poster(VID / "bofn_timelapse.mp4", IMG / "bofn_timelapse.jpg", 21)
    jpg(src("tensile_curves"), IMG / "tensile.jpg", width=1080, quality=90)
    sem_still()
    psd_figure()
    # The desktop LPBF printer (#266): a section render, the CFD before and after, and one DEM spreading pass (10 fps GIF)
    jpg(src("lpbf_section"), IMG / "lpbf_section.jpg", width=1400, quality=86)
    cfd_pair()
    x264(src("dem_spread"), VID / "lpbf_dem.mp4", "scale=900:-2:flags=lanczos,pad=900:164:0:2:color=white", crf=24, fps=10)
    poster(VID / "lpbf_dem.mp4", IMG / "lpbf_dem.jpg", 4.5)
    # The desktop LPBF printer in CAD, from stock and parts to a finished machine (render; 174 s at 18 fps), at 6x.
    x264(src("lpbf_cad4"), VID / "lpbf_build.mp4", "setpts=PTS/6,scale=1280:-2:flags=lanczos", crf=27)
    poster(VID / "lpbf_build.mp4", IMG / "lpbf_build.jpg", 27.6)
    # Posters for the click-to-play embeds: the MRS talk's frames, and the MS&T talk's own thumbnail
    for name, t in TALK_POSTERS.items():
        poster(src("talk"), IMG / f"{name}.jpg", t)
    jpg(src("mst_thumb"), IMG / "mst_talk.jpg", width=1280, quality=86)
    reel("runs", RUNS_REEL, poster_t=13)
    bench_figure()


def square(y0, w=720):
    """A portrait phone clip as a w x w square from y0, centred over a blurred, darkened copy of the frame."""
    return (f"split[a][b];[a]scale=1280:-2,crop=1280:720,gblur=sigma=30,eq=brightness=-0.12[bg];"
            f"[b]scale={w}:-2,crop={w}:{w}:0:{y0},scale=720:720:flags=lanczos[fg];[bg][fg]overlay=280:0")


# Reels of real footage, 1280x720, joined with short crossfades: (key, start s, source s, speed, layout, label)
TEASER = [
    ("run_1027", 498, 6, 1, square(280), "The stream meets the vibrating plate: bronze, 27 Oct 2026 (real time)"),
    ("atomize_bronze", 38, 6, 1, square(285, 1080), "Droplets fly off the plate, through the chamber window, 10 Nov 2026 (real time)"),
    ("run_1027", 240, 42, 7, square(540), "The charge melting in the crucible, 27 Oct 2026 (7x)"),
    ("lathe_cups", 59, 5.5, 1, square(160, 1080), "Turning a charge cup on the lathe, 26 Sep 2026 (real time)"),
]
RUN1105_Y_MELT, RUN1105_Y_STREAM = 520, 300  # where the ports sit in the 5 Nov video's 720x1280 frame
RUNS_REEL = [
    ("lathe_cups", 59, 6, 1, square(160, 1080), "26 Sep 2026: turning a charge cup from aluminum bar stock (real time)"),
    ("run_1027", 228, 56, 8, square(540), "27 Oct 2026: the bronze charge melting in the crucible (8x)"),
    ("run_1027", 569, 7, 1, square(220), "27 Oct 2026: the stream meets the vibrating plate (real time)"),
    ("run_1105", 2476, 30, 5, square(RUN1105_Y_MELT), "5 Nov 2026: the melt in the crucible, through the furnace port (5x)"),
    ("run_1105", 2612, 7, 1, square(RUN1105_Y_STREAM), "5 Nov 2026: atomizing, through the chamber port (real time)"),
    ("atomize_bronze", 38, 7, 1, square(285, 1080), "10 Nov 2026: droplets fly off the plate, through the chamber window (real time)"),
]
XFADE = 0.5


def label_png(text, out):
    """A caption box for the lower left of the teaser, as a transparent PNG."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
    im = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0 = d.textbbox((0, 0), text, font=font)[2:]
    d.rounded_rectangle([18, 720 - 18 - y0 - 20, 18 + x0 + 24, 720 - 18], 8, fill=(0, 0, 0, 165))
    d.text((30, 720 - 18 - y0 - 10), text, fill=(255, 255, 255, 255), font=font)
    im.save(out)


def reel(name, segs, poster_t=3):
    """docs/static/videos/<name>.mp4 from real footage only, each clip labelled in the lower left."""
    tmp = SRC / name
    tmp.mkdir(exist_ok=True)
    parts = []
    for i, (key, ss, dur, speed, layout, text) in enumerate(segs):
        png = tmp / f"label{i}.png"
        label_png(text, png)
        out = tmp / f"seg{i}.mp4"
        fc = (f"[0:v]setpts=(PTS-STARTPTS)/{speed},fps=30,{layout},setsar=1[v];"
              f"[v][1:v]overlay=0:0,format=yuv420p[o]")
        sh("ffmpeg", "-v", "error", "-y", "-ss", ss, "-t", dur, "-i", src(key), "-loop", "1", "-i", png,
           "-filter_complex", fc, "-map", "[o]", "-t", round(dur / speed, 3), "-an",
           "-c:v", "libx264", "-preset", "slow", "-crf", 18, out)
        parts.append((out, dur / speed))
    # chain the crossfades
    ins, chain, t, prev = [], [], 0.0, "[0:v]"
    for pth, _ in parts:
        ins += ["-i", pth]
    for i in range(1, len(parts)):
        t += parts[i - 1][1] - XFADE
        lab = f"[x{i}]"
        chain.append(f"{prev}[{i}:v]xfade=transition=fade:duration={XFADE}:offset={t:.3f}{lab}")
        prev = lab
    sh("ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(chain) + f";{prev}format=yuv420p[o]",
       "-map", "[o]", "-an", "-c:v", "libx264", "-preset", "slow", "-crf", 24, "-movflags", "+faststart",
       VID / f"{name}.mp4")
    poster(VID / f"{name}.mp4", IMG / f"{name}.jpg", poster_t)


def teaser():
    """The teaser: real footage only, so it opens on the action."""
    reel("teaser", TEASER, poster_t=3)


def cfd_pair():
    """The two #266 mid-plane CFD figures stacked, each under a short header in place of its title; the top one's x axis dropped."""
    from PIL import Image, ImageDraw, ImageFont
    top = Image.open(src("cfd_drawn")).convert("RGB").crop((0, 22, 1210, 618))
    bot = Image.open(src("cfd_fixed")).convert("RGB").crop((0, 22, 1210, 682))
    head, bg = 46, (252, 252, 252)
    out = Image.new("RGB", (1210, 2 * head + top.height + bot.height), bg)
    out.paste(top, (0, head))
    out.paste(bot, (0, 2 * head + top.height))
    d = ImageDraw.Draw(out)
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
    d.text((150, 12), "a. As drawn: 115 L/min", fill=(25, 25, 25), font=font)
    d.text((150, head + top.height + 12), "b. Changed: 200 + 40 L/min, screens and a slot under the lid", fill=(25, 25, 25), font=font)
    out.save(IMG / "lpbf_cfd.jpg", quality=86, optimize=True, progressive=True)
    print("  -> lpbf_cfd.jpg", out.size)


def sem_still():
    """The k7m2q9 SEM field at 1200 px wide, with a 200 um scale bar (source: 1.150 um/px, data bar removed)."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open(src("nab_sem")).convert("RGB")
    W = 1200
    um_per_px = 1.150 * im.width / W
    im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    bar = round(200 / um_per_px)
    x1, y1 = W - 36, im.height - 40
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
    d.rounded_rectangle([x1 - bar - 18, y1 - 50, x1 + 18, y1 + 22], 8, fill=(0, 0, 0))
    d.rectangle([x1 - bar, y1, x1, y1 + 8], fill=(255, 255, 255))
    tw = d.textlength("200 \u00b5m", font=font)
    d.text((x1 - bar / 2 - tw / 2, y1 - 42), "200 \u00b5m", fill=(255, 255, 255), font=font)
    im.save(IMG / "powder_sem.jpg", quality=84, optimize=True, progressive=True)
    print("  -> powder_sem.jpg", im.size)


def psd_figure():
    """Cumulative size distribution of the 5,937 particles, by count and by volume.

    Uses the per-particle weights from #225's analysis (edge-bias correction), so the D-values match the
    thread: D50 46.9 um by count and 103.7 um by volume, with 69.8 % of the volume between 50 and 200 um."""
    import csv
    import numpy as np
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    rows = list(csv.DictReader(open(src("nab_particles"))))
    d = np.array([float(r["ecd_um"]) for r in rows])
    w = np.array([float(r["weight"]) for r in rows])
    order = np.argsort(d)
    ds = d[order]

    def cum(wt):
        c = np.cumsum(wt[order])
        return 100 * c / c[-1]

    ink, ink2, grid, base = "#191919", "#666666", "#e8e8e8", "#bdbdbd"
    blue, orange = "#257de0", "#f47230"   # reference palette slots 1 and 2 (validated on white)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12})
    fig, ax = plt.subplots(figsize=(6.0, 4.08), dpi=200)
    ax.axvspan(50, 200, color="#f2f2f2", zorder=0, lw=0)
    cv, cn = cum(w * d ** 3), cum(w)
    share = float(np.interp(200, ds, cv) - np.interp(50, ds, cv))
    ax.plot(ds, cv, color=blue, lw=2, solid_capstyle="round", zorder=3)
    ax.plot(ds, cn, color=orange, lw=2, solid_capstyle="round", zorder=3)
    for c, col, name, dx, ha in [(cn, orange, "by count", -10, "right"), (cv, blue, "by volume", 10, "left")]:
        d50 = float(np.interp(50, c, ds))
        ax.plot([d50], [50], "o", ms=8, mfc=col, mec="white", mew=2, zorder=4)
        ax.annotate(f"{name}\nD50 = {d50:.0f} \u00b5m", (d50, 50), xytext=(dx, 0), textcoords="offset points",
                    color=ink, fontsize=11, va="center", ha=ha, zorder=5)
    ax.text(np.sqrt(50 * 200), 4, f"{share:.0f} % of the volume\nis 50 to 200 \u00b5m", ha="center", va="bottom",
            color=ink2, fontsize=10.5)
    ax.set_xscale("log")
    ax.set_xlim(10, 320)
    ax.set_xticks([10, 20, 50, 100, 200, 300])
    ax.set_xticklabels(["10", "20", "50", "100", "200", "300"])
    ax.minorticks_off()
    ax.set_ylim(0, 102)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_xlabel("Particle diameter (\u00b5m)", color=ink2)
    ax.set_ylabel("Smaller than this size (%)", color=ink2)
    ax.grid(axis="y", color=grid, lw=1)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(base)
    ax.tick_params(colors=ink2, length=0)
    ax.legend(handles=[Line2D([], [], color=orange, lw=2, label="by count"),
                       Line2D([], [], color=blue, lw=2, label="by volume")],
              loc="upper left", frameon=False, labelcolor=ink, fontsize=10.5, handlelength=1.6)
    fig.tight_layout(pad=0.6)
    fig.savefig(IMG / "powder_psd.png", facecolor="white")
    plt.close(fig)
    print("  -> powder_psd.png")


def bench_figure():
    """#297's clocked synthetic lab: the true value of each campaign's claimed alloy against days, mean of 10 seeds.

    The same curves as #297's clocked_claim_vs_days.png (plot.py and analyze.claim_at at 6e618cc), redrawn with
    type that stays legible at the page's width. Synthetic: the truth, the noise, the durations and the prices
    are all the benchmark's assumptions."""
    import json
    import numpy as np
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    runs = {}
    for f in sorted((SRC / "bench_e1").glob("*.json")):
        r = json.load(open(f))
        runs.setdefault((r["kappa"], r["fac"], r["pol"]), []).append(r)
    if len(runs) != 14 or any(len(v) != 10 for v in runs.values()):
        sys.exit("expected 14 configurations of 10 seeds in bench_e1; run `fetch` first")

    def claim(r, day):  # analyze.claim_at: the latest claim's true value, as a fraction of the optimum
        v = 0.0
        for t, _, val in r["score_hist"]:
            if t <= day + 1e-9:
                v = val
        return v / r["opt"]

    ink, ink2, grid, gray = "#191919", "#666666", "#e3e3e3", "#8a8a8a"
    series = [  # #297's order, labels and colors (reference palette slots 1 to 5, validated on white)
        ("conv_lots", "conv", "Conventional, bought powder", dict(color=gray, ls="-")),
        ("conv_atomizer", "conv", "Conventional, own atomizer", dict(color=gray, ls=(0, (4, 2.5)))),
        ("vertical", "tiered", "Automated, tiered screening", dict(color="#257de0")),
        ("vertical", "gpbo", "Automated, GP-BO", dict(color="#f47230")),
        ("vertical", "bofn", "Automated, BOFN", dict(color="#00b894")),
        ("vertical", "pkgfn", "Automated, pKGFN", dict(color="#f2a600")),
        ("vertical", "random", "Automated, random", dict(color="#ee7fac")),
    ]
    days = np.unique(np.concatenate([np.arange(0, 120, 0.5), np.arange(120, 1461, 2.0)]))
    curves = {}
    for kappa in (1.0, 0.0):
        for fac, pol, label, style in series:
            R = runs[(kappa, fac, pol)]
            keep = days <= R[0]["horizon"]  # automated campaigns end at one year
            mean = 100 * np.array([[claim(r, d) for d in days[keep]] for r in R]).mean(0)
            curves[(kappa, label)] = (np.maximum(days[keep], 1), mean)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12.5})
    # Wide for the page; tall, panels stacked, for phones (the page serves it through <picture> under 600 px)
    for name, size, grid_shape, ncol, rect in (("bench_clocked.png", (10.6, 5.0), (1, 2), 4, (0, 0.12, 1, 0.98)),
                                               ("bench_clocked_tall.png", (6.2, 10.4), (2, 1), 2, (0, 0.11, 1, 0.985))):
        fig, axes = plt.subplots(*grid_shape, figsize=size, dpi=180, sharey=True)
        for ax, kappa, title in zip(axes, (1.0, 0.0), ("CALPHAD's screen misses the inoculant",
                                                        "CALPHAD's screen is right")):
            for fac, pol, label, style in series:
                x, y = curves[(kappa, label)]
                ax.plot(x, y, lw=2, label=label, solid_capstyle="round", **style)
            for frac in (60, 80):
                ax.axhline(frac, color=ink2, lw=0.8, ls=":", zorder=0)
                ax.text(7.6, frac + 1.3, f"{frac} %", color=ink2, fontsize=11, ha="left")
            ax.axvline(31, color=ink2, lw=0.9, ls="--", zorder=0)
            ax.set_xscale("log")
            ax.set_xlim(7, 1460)
            ax.set_xticks([7, 30, 90, 365, 1460], ["7", "30", "90", "365\n(1 year)", "1460\n(4 years)"])
            ax.minorticks_off()
            ax.set_ylim(0, 100)
            ax.set_yticks([0, 20, 40, 60, 80, 100])
            ax.yaxis.set_tick_params(labelleft=True)
            ax.grid(True, color=grid, lw=0.7)
            ax.set_axisbelow(True)
            for side in ("top", "right", "left"):
                ax.spines[side].set_visible(False)
            ax.spines["bottom"].set_color("#bdbdbd")
            ax.tick_params(colors=ink2, length=0)
            ax.set_xlabel("Days from the start of the campaign (log scale)", color=ink2)
            ax.set_title(title, loc="left", color=ink, fontsize=13)
        ylabel = "True value of the claimed alloy\n(% of the optimum, mean of 10 seeds)"
        for ax in (axes if grid_shape == (2, 1) else axes[:1]):
            ax.set_ylabel(ylabel, color=ink2)
        h, l = axes[0].get_legend_handles_labels()
        h.append(Line2D([], [], color=ink2, lw=0.9, ls="--"))  # a claim needs a passed 30-day immersion
        l.append("Day 31, first possible claim")
        leg = fig.legend(h, l, loc="lower center", ncol=ncol, frameon=False, labelcolor=ink, fontsize=10.5,
                         handlelength=1.7, bbox_to_anchor=(0.5, 0.0), columnspacing=1.1)
        fig.suptitle("A synthetic benchmark, not lab results (#297)", x=0.012, ha="left", color=ink2, fontsize=11.5)
        fig.tight_layout(rect=rect, w_pad=3.0, h_pad=2.0)
        fig.canvas.draw()
        box = leg.get_window_extent()
        if box.x0 < 0 or box.x1 > fig.bbox.width:
            sys.exit(f"{name}: the legend is wider than the figure ({box.x0:.0f} to {box.x1:.0f} px)")
        fig.savefig(IMG / name, facecolor="white")
        plt.close(fig)
        print("  ->", name)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["fetch", "build", "teaser", "all"])
    ap.add_argument("--proxy", help="proxy for YouTube, e.g. socks5://127.0.0.1:1080")
    a = ap.parse_args()
    if a.cmd in ("fetch", "all"):
        fetch(a.proxy)
    if a.cmd in ("build", "all"):
        build()
    if a.cmd in ("teaser", "all"):
        teaser()
