#!/usr/bin/env python3
"""Video v4 (#363): the QA stills. A still every 2 s from 0:00 to 3:00 of the finished video and from the first 30 s
of each chapter, each labeled with its time and the step on screen (from out/timeline.json), in contact sheets
(out/qa/sheet-*.jpg) and a table (out/qa/stills.md) to check against PROCEDURE.md. The camera gate (PR 266's
video_qa.py) is run separately on the same file.

  python qa4.py $FT_VIDEO/v4.mp4
"""
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUTD = os.path.join(HERE, "out")
QA = os.path.join(OUTD, "qa")
TW, TH = 384, 216
COLS = 5
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def stamp(s):
    s = int(round(s))
    h, m, sec = s // 3600, (s % 3600) // 60, s % 60
    return f"{h}:{m:02d}:{sec:02d}" if h else f"{m}:{sec:02d}"


def grab(video, t, path):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", "-vf",
                    f"scale={TW * 2}:{TH * 2}", path], check=True)


def step_at(comp, tl, t):
    """(chapter, local time, the event on screen) at video time t."""
    t0 = 0.0
    for c in comp["chapters"]:
        L = c["frames"] / comp["fps"]
        if t < t0 + L:
            n, lt = c["chapter"], t - t0
            if str(n) not in tl:
                return n, lt, dict(id="", title="cards (cards4.py)")
            ev = tl.get(str(n), {}).get("ev", [])
            cur = None
            for e in ev:
                if e["t0"] <= lt:
                    cur = e
            plan = tl.get(str(n), {}).get("length_s")
            if plan and lt >= plan:
                return n, lt, dict(id="", title="close-up (closeup4.py)")
            return n, lt, cur
        t0 += L
    return None, 0, None


def sheet(items, path, title):
    rows = (len(items) + COLS - 1) // COLS
    W = COLS * TW
    im = Image.new("RGB", (W, 60 + rows * (TH + 44)), (24, 28, 34))
    d = ImageDraw.Draw(im)
    d.text((14, 14), title, font=ImageFont.truetype(BOLD, 26), fill=(236, 240, 244))
    f = ImageFont.truetype(FONT, 14)
    for i, (t, p, lab) in enumerate(items):
        x, y = (i % COLS) * TW, 60 + (i // COLS) * (TH + 44)
        th = Image.open(p).convert("RGB").resize((TW - 6, TH - 6))
        im.paste(th, (x + 3, y + 3))
        d.text((x + 6, y + TH + 2), f"{stamp(t)}  {lab[:44]}", font=f, fill=(220, 226, 232))
        d.text((x + 6, y + TH + 20), lab[44:92], font=f, fill=(160, 170, 180))
    im.save(path, quality=86)


def main(video):
    os.makedirs(QA, exist_ok=True)
    comp = json.load(open(os.path.join(OUTD, "compose.json")))
    tl = json.load(open(os.path.join(OUTD, "timeline.json")))
    sd = os.path.join(os.environ.get("FT_VIDEO", "/tmp/ft-video4"), "qa_stills")   # the sheets are committed
    os.makedirs(sd, exist_ok=True)
    groups = [("0:00-3:00", [2.0 * k for k in range(0, 91)])]
    t0 = 0.0
    for c in comp["chapters"]:
        groups.append((f"chapter {c['chapter']}: first 30 s", [t0 + 2.0 * k for k in range(0, 15)]))
        t0 += c["frames"] / comp["fps"]
    rows = ["| Sheet | Time | Chapter | Step on screen |", "|---|---|---|---|"]
    for gi, (name, ts) in enumerate(groups):
        items = []
        for t in ts:
            p = os.path.join(sd, f"t{t:07.1f}.jpg")
            if not os.path.exists(p):
                grab(video, t, p)
            n, lt, ev = step_at(comp, tl, t)
            lab = ""
            if ev:
                lab = f"{ev.get('id', '')} {ev.get('title', '')}".strip()
            items.append((t, p, f"ch{n} · {lab}"))
            rows.append(f"| sheet-{gi:02d} | {stamp(t)} | {n} | {lab} |")
        sheet(items, os.path.join(QA, f"sheet-{gi:02d}.jpg"), f"v4 QA stills: {name}")
        print(name, len(items), flush=True)
    open(os.path.join(QA, "stills.md"), "w").write("\n".join(rows) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
