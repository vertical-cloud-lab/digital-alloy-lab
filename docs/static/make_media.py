#!/usr/bin/env python3
"""Rebuild the project page's videos and images from their pinned sources.

Every clip and figure on docs/index.html comes from one of two places:
  * a file in a public vertical-cloud-lab repo, fetched at a pinned commit (GitHub API), or
  * a public video on YouTube (the lab channel, or the MRS Fall 2026 talk).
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
    ("wrist_run3", "robot-arms", "c0c0a16", "docs/media/mrs-2026/piper_wrist_cameras_run3.mp4"),
    ("mount_steps", "robot-arms", "c0c0a16", "piper-camera-mount/renders/assembly_steps.gif"),
    ("cell_photo", "robot-arms", "c0c0a16", "docs/media/mrs-2026/enclosure_cameras.jpg"),
    ("auger_swap_cf", "robot-arms", "2678913", "end-effectors/auger-swap/renders/alt_a_cf.gif"),
    ("swap_twin_frames", "robot-arms", "2600668", "PiPER Sandbox Scripts/Digital Twin/docs/swap_augers_frames.jpg"),
    ("tags_printer", "robot-arms", "2600668", "PiPER Sandbox Scripts/AprilTags/printer_apriltags.jpg"),
    ("tags_cubes", "robot-arms", "2600668", "PiPER Sandbox Scripts/AprilTags/Tag Cubes/docs/cell_mpzy.jpg"),
    ("wf1_layout", "robot-arms", "f80fd0b", "PiPER Sandbox Scripts/Powder-Doser Workflow 1/layout.png"),
    ("wf1_tags_seen", "robot-arms", "f80fd0b", "PiPER Sandbox Scripts/Powder-Doser Workflow 1/test1-20261201/tags_seen.jpg"),
    ("pour_viz", "byu-vcl", "b0f6560", "atomizer-training/viz3d/out/06_pour.gif"),
    # The four auger-swap strategies generated in robot-arms #42 (renders, 640x416 at 7.14 fps)
    ("swap_s1", "robot-arms", "2678913", "end-effectors/auger-swap/renders/s1.gif"),
    ("swap_s2", "robot-arms", "2678913", "end-effectors/auger-swap/renders/s2.gif"),
    ("swap_alt_a", "robot-arms", "2678913", "end-effectors/auger-swap/renders/alt_a.gif"),
    ("swap_alt_b", "robot-arms", "2678913", "end-effectors/auger-swap/renders/alt_b.gif"),
    # Tape-pick test 1: where the joint angles say the roll is, against where the camera saw it (robot-arms #20)
    ("test1_figure", "robot-arms", "e258e11", "docs/issue-19/test1-2026-10-16-shelf-to-start/test1_figure.png"),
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

# Images attached to public issue comments: key -> URL
URLS = {
    # robot-arms #54 (30 Oct 2026): the printed wrist-camera mount on the PiPER's gripper
    "mount_photo1": "https://github.com/user-attachments/assets/a309f8c8-d12f-4dd6-93f4-4aff0d2936f7",
    "mount_photo2": "https://github.com/user-attachments/assets/a1048a4d-bd7c-40b3-8aed-3c7e022eb68f",
    # Building the PiPER cell: robot-arms #2 (1 and 7 Oct) and #38 (22 Oct)
    "build_1001": "https://github.com/user-attachments/assets/ad3559a1-3f4f-4b6a-89a3-3cf8b85465f6",
    "build_1007": "https://github.com/user-attachments/assets/378476cd-fea9-4703-8adc-b68a9e2c99ba",
    "build_1022a": "https://github.com/user-attachments/assets/4fe6e404-f497-485a-8710-42a965d30652",
    "build_1022b": "https://github.com/user-attachments/assets/1013d981-4ba4-4010-84b8-bb7a93ce35c9",
}

# Files fetched by blob SHA, where the file name itself shouldn't be published (it names a lab device):
# key -> (repo, blob sha). build_1030: the cell camera's still from robot-arms e1e21dd, docs/issue-24/camera-check-2026-10-30/
BLOBS = {"build_1030": ("robot-arms", "29a5c47586b2242a46a2937f50dba3ff3df1700f")}

# Public YouTube videos (video track only, H.264): key -> video id. Portrait phone clips use FMT_PORTRAIT.
FMT = "bv*[height<=720][vcodec^=avc1]"
FMT_PORTRAIT = "bv*[width<=1080][vcodec^=avc1]"
PORTRAIT = {"atomize_bronze", "lathe_cups"}
YT = {
    "tape_pick": "M5MEyZLKfgI",    # PiPER camera-guided tape pick, test 2 run 4, 2026-10-16 (lab channel)
    "teleop_first": "E3Q9NqakqIE",  # Teleoperation between SO-101 Leader and PiPER, 2026-11-13 (lab channel)
    "talk": "eUNQRj4TdqA",          # Fall MRS 2026 talk (posters for the click-to-play embeds only)
    "atomize_bronze": "A9JGApq1X-A",  # 10 Nov 2026 atomizer run, 630 bronze, phone through the viewport (lab channel)
    "lathe_cups": "z6rwmQW_3Vg",      # Atomizer charge prep (26 Sep 2026): turning aluminum cups on the lathe (lab channel)
}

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
    for key, url in URLS.items():
        out = SRC / (key + ".png")
        if not out.exists():
            sh("curl", "-sSfL", "-o", out, url)
    for key, (repo, sha) in BLOBS.items():
        out = SRC / (key + ".jpg")
        if not out.exists():
            with open(out, "wb") as f:
                sh("gh", "api", f"repos/vertical-cloud-lab/{repo}/git/blobs/{sha}", "-H", "Accept: application/vnd.github.raw", stdout=f)
    for key, vid in YT.items():
        if list(SRC.glob(key + ".*")):
            continue
        args = ["yt-dlp", "--no-warnings", "--no-progress", "--js-runtimes", "node",
                "--remote-components", "ejs:github", "-f", FMT_PORTRAIT if key in PORTRAIT else FMT,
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
    # Real arm beside its MuJoCo twin replaying the run's 50 Hz joint log, plus the simulated wrist views.
    x264(src("wrist_run3"), VID / "twin_vs_real.mp4", "scale=1280:-2:flags=lanczos", crf=25)
    poster(VID / "twin_vs_real.mp4", IMG / "twin_vs_real.jpg", 10)
    # Camera-guided tape pick: real time is 92 s at 14 fps; shown 3x.
    x264(src("tape_pick"), VID / "tape_pick.mp4", "setpts=PTS/3,scale=-2:720:flags=lanczos", crf=26)
    poster(VID / "tape_pick.mp4", IMG / "tape_pick.jpg", 11)
    # Teleoperation, first session (13 Nov 2026): 60-100 s, cropped to the leader, the laptop and the cell.
    x264(src("teleop_first"), VID / "teleop.mp4", "crop=1040:600:240:120,setpts=PTS/1.5,scale=-2:600:flags=lanczos",
         extra_in=("-ss", "60", "-t", "40"), crf=26)
    poster(VID / "teleop.mp4", IMG / "teleop.jpg", 8)
    # Auger swap with the finger fixture (render, custom fingers, tilt-lock slider), 7.14 fps GIF.
    x264(src("auger_swap_cf"), VID / "auger_swap.mp4", "scale=960:-2:flags=lanczos", crf=24, fps=15)
    poster(VID / "auger_swap.mp4", IMG / "auger_swap.jpg", 19)
    # Generative prototyping of the wrist-camera mount: the assembly steps (render).
    x264(src("mount_steps"), VID / "camera_mount_assembly.mp4", "scale=760:-2:flags=lanczos", crf=24, fps=15)
    poster(VID / "camera_mount_assembly.mp4", IMG / "camera_mount_assembly.jpg", 40)
    # Making powder, real time: the atomizer's plate through the chamber window, and a charge cup on the lathe.
    # The phone clips are portrait; scale to 1080 wide first so the crops hold whichever size was fetched.
    x264(src("atomize_bronze"), VID / "atomize.mp4", "scale=1080:-2,crop=1080:1080:0:285,scale=640:640:flags=lanczos",
         extra_in=("-ss", "36", "-t", "16"), crf=27)
    poster(VID / "atomize.mp4", IMG / "atomize.jpg", 6)
    x264(src("lathe_cups"), VID / "lathe_cups.mp4", "scale=1080:-2,crop=1080:1080:0:160,scale=640:640:flags=lanczos",
         extra_in=("-ss", "59", "-t", "12"), crf=27)
    poster(VID / "lathe_cups.mp4", IMG / "lathe_cups.jpg", 4)
    # The pour, step by step, from the atomizer training animation (a render, 800x450 at 10 fps; kept at 10 fps).
    x264(src("pour_viz"), VID / "pour_viz.mp4", "scale=800:-2", crf=24, fps=10)
    poster(VID / "pour_viz.mp4", IMG / "pour_viz.jpg", 20.5)
    # Stills
    jpg(src("swap_twin_frames"), IMG / "auger_swap_twin.jpg", width=1920)
    jpg(src("cell_photo"), IMG / "robot_cell.jpg", width=1600)
    jpg(src("route_network"), IMG / "route_network.jpg", width=2200, quality=90)
    # The partial-evaluation policy (pKGFN) buying one stage at a time: the last 22 s of the GIF, at its own 5 fps.
    x264(src("bofn_timelapse"), VID / "bofn_timelapse.mp4", "scale=800:-2:flags=lanczos", extra_in=("-ss", "66", "-t", "22"),
         crf=24, fps=5)
    poster(VID / "bofn_timelapse.mp4", IMG / "bofn_timelapse.jpg", 21)
    jpg(src("tensile_curves"), IMG / "tensile.jpg", width=1080, quality=90)
    sem_still()
    psd_figure()
    jpg(src("test1_figure"), IMG / "arm_accuracy.jpg", width=1375, quality=88)
    mount_photos()
    swap_strategies()
    cell_build()
    # The desktop LPBF printer (#266): a section render, the CFD before and after, and one DEM spreading pass (10 fps GIF)
    jpg(src("lpbf_section"), IMG / "lpbf_section.jpg", width=1400, quality=86)
    cfd_pair()
    x264(src("dem_spread"), VID / "lpbf_dem.mp4", "scale=900:-2:flags=lanczos,pad=900:164:0:2:color=white", crf=24, fps=10)
    poster(VID / "lpbf_dem.mp4", IMG / "lpbf_dem.jpg", 4.5)
    for name, t in TALK_POSTERS.items():
        poster(src("talk"), IMG / f"{name}.jpg", t)
    apriltag_figure()


# Teaser: four real clips, 1280x720, joined with short crossfades. (key, start s, real-time s, speed, layout, label)
TEASER = [
    ("atomize_bronze", 38, 7, 1, "square", "Atomizing 630 bronze in the rePOWDER, 10 Nov 2026 (real time)"),
    ("wrist_run3", 8, 7, 1, "full", "The real arm and its digital twin, driven by the same joint log (real time)"),
    ("teleop_first", 70, 9, 1.5, "teleop", "Teleoperation: an SO-101 leader arm drives the PiPER (1.5x)"),
    ("tape_pick", 24, 21, 3, "tape", "Camera-guided pick of a roll of tape (3x)"),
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


def teaser():
    """docs/static/videos/teaser.mp4: real footage only, so it opens on the action."""
    tmp = SRC / "teaser"
    tmp.mkdir(exist_ok=True)
    layouts = {
        # portrait phone clip: the viewport as a centred square over a blurred copy of itself
        "square": "split[a][b];[a]scale=1280:-2,crop=1280:720,gblur=sigma=30,eq=brightness=-0.12[bg];"
                  "[b]scale=1080:-2,crop=1080:1080:0:285,scale=720:720:flags=lanczos[fg];[bg][fg]overlay=280:0",
        "full": "scale=1280:720:flags=lanczos",
        "teleop": "crop=1040:585:240:128,scale=1280:720:flags=lanczos",
        # the tape-pick video's own captions sit above y=95 and below y=675, so crop them off
        "tape": "crop=916:580:0:95,scale=-2:720:flags=lanczos,pad=1280:720:(ow-iw)/2:0:color=0x111111",
    }
    parts = []
    for i, (key, ss, dur, speed, lay, text) in enumerate(TEASER):
        png = tmp / f"label{i}.png"
        label_png(text, png)
        out = tmp / f"seg{i}.mp4"
        fc = (f"[0:v]setpts=(PTS-STARTPTS)/{speed},fps=30,{layouts[lay]},setsar=1[v];"
              f"[v][1:v]overlay=0:0,format=yuv420p[o]")
        sh("ffmpeg", "-v", "error", "-y", "-ss", ss, "-t", dur, "-i", src(key), "-loop", "1", "-i", png,
           "-filter_complex", fc, "-map", "[o]", "-t", round(dur / speed, 3), "-an",
           "-c:v", "libx264", "-preset", "slow", "-crf", 18, out)
        parts.append((out, dur / speed))
    # chain the crossfades
    ins, chain, t, prev = [], [], 0.0, "[0:v]"
    for i, (pth, d) in enumerate(parts):
        ins += ["-i", pth]
    for i in range(1, len(parts)):
        t += parts[i - 1][1] - XFADE
        lab = f"[x{i}]"
        chain.append(f"{prev}[{i}:v]xfade=transition=fade:duration={XFADE}:offset={t:.3f}{lab}")
        prev = lab
    sh("ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(chain) + f";{prev}format=yuv420p[o]",
       "-map", "[o]", "-an", "-c:v", "libx264", "-preset", "slow", "-crf", 24, "-movflags", "+faststart",
       VID / "teaser.mp4")
    poster(VID / "teaser.mp4", IMG / "teaser.jpg", 3)


def mount_photos():
    """The two #54 photos of the printed mount on the gripper, side by side at one height."""
    from PIL import Image
    ims = [Image.open(src(k)).convert("RGB") for k in ("mount_photo1", "mount_photo2")]
    h, gap = 900, 12
    ims = [im.resize((round(im.width * h / im.height), h), Image.LANCZOS) for im in ims]
    out = Image.new("RGB", (sum(im.width for im in ims) + gap, h), "white")
    out.paste(ims[0], (0, 0))
    out.paste(ims[1], (ims[0].width + gap, 0))
    out.save(IMG / "mount_photos.jpg", quality=84, optimize=True, progressive=True)
    print("  -> mount_photos.jpg", out.size)


def swap_strategies():
    """2x2 grid of the four generated swap strategies (each GIF carries its own title), cut at the shortest (20.5 s)."""
    keys = ["swap_s1", "swap_s2", "swap_alt_a", "swap_alt_b"]
    ins = []
    for k in keys:
        ins += ["-i", src(k)]
    fc = ";".join(f"[{i}:v]fps=15,scale=640:416,setsar=1[g{i}]" for i in range(4))
    fc += ";[g0][g1][g2][g3]xstack=inputs=4:layout=0_0|644_0|0_420|644_420:fill=white:shortest=1,format=yuv420p[o]"
    sh("ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", "[o]", "-t", "20.5", "-an",
       "-c:v", "libx264", "-preset", "slow", "-crf", 26, "-movflags", "+faststart", VID / "swap_strategies.mp4")
    poster(VID / "swap_strategies.mp4", IMG / "swap_strategies.jpg", 9)


CELL_BUILD = [
    ("build_1001", "1 Oct: the plan, a shelf sketched in yellow over the table"),
    ("build_1007", "7 Oct: the shelf, built"),
    ("build_1022a", "22 Oct: the PVC frame"),
    ("build_1022b", "22 Oct: the first canvas wall"),
    ("build_1030", "30 Oct: walls up, seen by the cell's front camera"),
]


def cell_build(hold=2.6, fade=0.6):
    """The PiPER cell going up, from dated photos (no video of the build exists): 1280x720 slides, crossfaded."""
    from PIL import Image, ImageFilter, ImageEnhance, ImageOps
    tmp = SRC / "cell_build"
    tmp.mkdir(exist_ok=True)
    clips = []
    for i, (key, text) in enumerate(CELL_BUILD):
        im = ImageOps.exif_transpose(Image.open(src(key))).convert("RGB")
        bg = im.copy()
        sc = max(1280 / bg.width, 720 / bg.height)
        bg = bg.resize((round(bg.width * sc), round(bg.height * sc)), Image.LANCZOS)
        bg = bg.crop(((bg.width - 1280) // 2, (bg.height - 720) // 2, (bg.width - 1280) // 2 + 1280, (bg.height - 720) // 2 + 720))
        bg = ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(30))).enhance(0.8)
        sc = min(1280 / im.width, 720 / im.height)
        fg = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
        bg.paste(fg, ((1280 - fg.width) // 2, (720 - fg.height) // 2))
        frame = tmp / f"slide{i}.png"
        bg.save(frame)
        label = tmp / f"label{i}.png"
        label_png(text, label)
        out = tmp / f"slide{i}.mp4"
        sh("ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", frame, "-loop", "1", "-i", label, "-filter_complex",
           "[0:v][1:v]overlay=0:0,fps=30,format=yuv420p[o]", "-map", "[o]", "-t", hold, "-c:v", "libx264",
           "-preset", "slow", "-crf", 18, out)
        clips.append(out)
    ins, chain, t, prev = [], [], 0.0, "[0:v]"
    for c in clips:
        ins += ["-i", c]
    for i in range(1, len(clips)):
        t += hold - fade
        chain.append(f"{prev}[{i}:v]xfade=transition=fade:duration={fade}:offset={t:.3f}[x{i}]")
        prev = f"[x{i}]"
    sh("ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(chain) + f";{prev}format=yuv420p[o]",
       "-map", "[o]", "-an", "-c:v", "libx264", "-preset", "slow", "-crf", 26, "-movflags", "+faststart",
       VID / "cell_build.mp4")
    poster(VID / "cell_build.mp4", IMG / "cell_build.jpg", 0.5)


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


def apriltag_figure():
    """Four panels: tags found on a real frame, tags on the printer, tag cubes in the twin, the workflow layout."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
    panels = [("a", "wf1_tags_seen"), ("b", "tags_printer"), ("c", "tags_cubes"), ("d", "wf1_layout")]
    W, H, G = 960, 640, 16
    out = Image.new("RGB", (2 * W + G, 2 * H + G), "white")
    for i, (lab, key) in enumerate(panels):
        im = Image.open(src(key)).convert("RGB")
        s = min(W / im.width, H / im.height)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        x0 = (i % 2) * (W + G) + (W - im.width) // 2
        y0 = (i // 2) * (H + G) + (H - im.height) // 2
        out.paste(im, (x0, y0))
        d = ImageDraw.Draw(out)
        bx, by = (i % 2) * (W + G) + 10, (i // 2) * (H + G) + 10
        d.rounded_rectangle([bx, by, bx + 48, by + 48], 8, fill=(255, 255, 255), outline=(54, 54, 54), width=2)
        d.text((bx + 13, by + 4), lab, fill=(54, 54, 54), font=font)
    out.save(IMG / "apriltags.jpg", quality=86, optimize=True, progressive=True)
    print("  -> apriltags.jpg", out.size)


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
