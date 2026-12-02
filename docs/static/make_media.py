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
    ("mount_print", "robot-arms", "c0c0a16", "piper-camera-mount/renders/h2d_plate_build.gif"),
    ("cell_photo", "robot-arms", "c0c0a16", "docs/media/mrs-2026/enclosure_cameras.jpg"),
    ("auger_swap_cf", "robot-arms", "2678913", "end-effectors/auger-swap/renders/alt_a_cf.gif"),
    ("swap_twin_frames", "robot-arms", "2600668", "PiPER Sandbox Scripts/Digital Twin/docs/swap_augers_frames.jpg"),
    ("tags_printer", "robot-arms", "2600668", "PiPER Sandbox Scripts/AprilTags/printer_apriltags.jpg"),
    ("tags_plan", "robot-arms", "2600668", "PiPER Sandbox Scripts/AprilTags/apriltag_locations_augers.jpg"),
    ("tags_cubes", "robot-arms", "2600668", "PiPER Sandbox Scripts/AprilTags/Tag Cubes/docs/cell_mpzy.jpg"),
    ("wf1_layout", "robot-arms", "f80fd0b", "PiPER Sandbox Scripts/Powder-Doser Workflow 1/layout.png"),
    ("wf1_tags_seen", "robot-arms", "f80fd0b", "PiPER Sandbox Scripts/Powder-Doser Workflow 1/test1-20261201/tags_seen.jpg"),
]

# Public YouTube videos (video track only, <= 720p H.264): key -> video id
YT = {
    "tape_pick": "M5MEyZLKfgI",    # PiPER camera-guided tape pick, test 2 run 4, 2026-10-16 (lab channel)
    "teleop_first": "E3Q9NqakqIE",  # Teleoperation between SO-101 Leader and PiPER, 2026-11-13 (lab channel)
    "talk": "eUNQRj4TdqA",          # Fall MRS 2026 talk (posters for the click-to-play embeds only)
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
    for key, vid in YT.items():
        if list(SRC.glob(key + ".*")):
            continue
        args = ["yt-dlp", "--no-warnings", "--no-progress", "--js-runtimes", "node",
                "--remote-components", "ejs:github", "-f", "bv*[height<=720][vcodec^=avc1]",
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
    # Generative prototyping of the wrist-camera mount: assembly steps, then the H2D plate build.
    x264(src("mount_steps"), VID / "camera_mount_assembly.mp4", "scale=760:-2:flags=lanczos", crf=24, fps=15)
    poster(VID / "camera_mount_assembly.mp4", IMG / "camera_mount_assembly.jpg", 40)
    # Stills
    jpg(src("swap_twin_frames"), IMG / "auger_swap_twin.jpg", width=1920)
    jpg(src("cell_photo"), IMG / "robot_cell.jpg", width=1600)
    for name, t in TALK_POSTERS.items():
        poster(src("talk"), IMG / f"{name}.jpg", t)
    apriltag_figure()


def apriltag_figure():
    """Four panels: tags found on a real frame, the tag plan, tag cubes in the twin, the workflow layout."""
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
    ap.add_argument("cmd", choices=["fetch", "build", "all"])
    ap.add_argument("--proxy", help="proxy for YouTube, e.g. socks5://127.0.0.1:1080")
    a = ap.parse_args()
    if a.cmd in ("fetch", "all"):
        fetch(a.proxy)
    if a.cmd in ("build", "all"):
        build()
