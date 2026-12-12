#!/usr/bin/env python3
"""Video v4 (#363): chapter 0 (Day 0: the orders go out) and chapter 9 (milestones, and what the fast track cost).

Cards drawn from the mock schedule (../../orders/out: gantt.png, boxes.csv, stages.csv), the procedure's own counts
(procedure.yaml, out/check.json) and, for chapter 9, the last frame of chapter 8 (the finished FT-1V) behind the
tables. Money is rounded to the nearest $500, as everywhere in v4.

  python cards4.py render 0 9          # -> $FT_VIDEO/ch/ch0.mp4, ch9.mp4
  python cards4.py stills 0 5 20 40    # stills at those times
"""
import csv
import datetime as dt
import json
import os
import subprocess
import sys

import yaml
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FT = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.environ.get("FT_VIDEO", "/tmp/ft-video4")
FPS, W, H = 30, 1920, 1080
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
_F = {}


def font(sz, bold=False):
    k = (sz, bold)
    if k not in _F:
        _F[k] = ImageFont.truetype(BOLD if bold else FONT, sz)
    return _F[k]


def wrap(d, text, f, width):
    out, line = [], ""
    for w in text.split():
        t = (line + " " + w).strip()
        if d.textlength(t, font=f) <= width:
            line = t
        else:
            if line:
                out.append(line)
            line = w
    if line:
        out.append(line)
    return out


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def money(x):
    r = int(round(x / 500.0) * 500)
    return f"${r:,}"


def day(s):
    return dt.date.fromisoformat(s)


def dtxt(d):
    return d.strftime("%a %b %-d, %Y")


BG = (24, 28, 34)
INK = (236, 240, 244)
DIM = (150, 160, 172)
GOLD = (241, 196, 15)
BLUE = (150, 200, 255)


def para(d, xy, text, f, width, fill, gap=8):
    x, y = xy
    for ln in wrap(d, text, f, width):
        d.text((x, y), ln, font=f, fill=fill)
        y += f.size + gap
    return y


def fade(im, a):
    if a >= 1:
        return im
    return Image.blend(Image.new("RGB", im.size, BG), im, max(a, 0.0))


# ------------------------------------------------------------------------------------------------ data
def boxes():
    rows = list(csv.DictReader(open(os.path.join(FT, "orders", "out", "boxes.csv"))))
    for r in rows:
        r["arr"] = day(r["arrival_date"])
    return rows


def stages():
    return list(csv.DictReader(open(os.path.join(FT, "orders", "out", "stages.csv"))))


def steps_count():
    y = yaml.safe_load(open(os.path.join(HERE, "procedure.yaml")))
    st = y["steps"] if isinstance(y, dict) else y
    by = {}
    for s in st:
        by[s["stage"]] = by.get(s["stage"], 0) + 1
    return len(st), by


# ------------------------------------------------------------------------------------------------ chapter 0
def ch0_beats():
    return [("title", 9.0), ("gantt", 20.0), ("boxes", 22.0), ("chapters", 12.0)]


def ch0_frame(t, cache):
    beats = ch0_beats()
    t0 = 0.0
    for name, dur in beats:
        if t < t0 + dur or name == beats[-1][0]:
            u = t - t0
            break
        t0 += dur
    a = min(ease(u / 0.8), ease((dur - u) / 0.6)) if name != "chapters" else ease(u / 0.8)
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    if name == "title":
        n, by = cache["steps"]
        d.text((140, 170), "Desktop LPBF fast track · version 4", font=font(30), fill=DIM)
        y = para(d, (140, 230), "The full assembly, step by step: from the boxes to the first coupons", font(58, True),
                 W - 280, INK, 14)
        y += 30
        lines = [
            "Every part comes out of its box and is set on the bench before it goes in. The frame is built from bare "
            "extrusion. Every screw, T-nut, washer and nut goes in with its tool: the first of each kind in full, "
            "the rest faster.",
            "Each module is built on the assembly table, exploded first, one part at a time. Every part is named on "
            "screen: what it is, who makes it and why it sits where it does.",
            f"The order is generated from procedure.yaml ({n:,} steps) and checked before rendering: no part goes in "
            "before what it needs, what holds it up, or a part that would block the tool.",
        ]
        for ln in lines:
            y = para(d, (140, y), ln, font(28), W - 280, (210, 216, 222), 10) + 18
        d.text((140, H - 110), "Supersedes version 3 (youtu.be/FVzxie8CCY8)", font=font(24), fill=DIM)
    elif name == "gantt":
        d.text((80, 50), "Day 0: Mon Dec 14, 2026: the orders go out", font=font(44, True), fill=INK)
        para(d, (80, 112), "A mock schedule: every order goes out on one day and each box arrives on its vendor's lead "
                           "time (orders/out/schedule.md). Mid case shown; the late case is in brackets in the panel.",
             font(24), W - 160, (210, 216, 222))
        g = cache["gantt"]
        gw, gh = g.size
        s = min((W - 160) / gw, (H - 330) / gh)
        gi = g.resize((int(gw * s), int(gh * s)), Image.LANCZOS)
        im.paste(gi, ((W - gi.size[0]) // 2, 200))
        d = ImageDraw.Draw(im)
        para(d, (80, H - 110), "OSH Cut's flat set (Spanish Fork, ~15 min from campus) is picked up on its ship day, "
                               "with no transit: 2, 3 or 4 business days at Priority Rush, Expedited or Standard. The "
                               "video collects it on Wed Dec 16 (Priority Rush).", font(22), W - 160, GOLD)
    elif name == "boxes":
        rows = cache["boxes"]
        d.text((80, 50), "What arrives, and when: 44 boxes and one pickup", font=font(44, True), fill=INK)
        d.text((80, 112), "Cost is each quote's range, rounded to $500; Total adds up their middles. Shop time at BYU is extra.", font=font(24),
               fill=(210, 216, 222))
        cols = [(80, "Arrives"), (330, "Vendor"), (760, "Lines"), (1200, "For"), (1500, "Cost"), (1700, "Total")]
        y0 = 170
        for x, h in cols:
            d.text((x, y0), h, font=font(22, True), fill=DIM)
        d.line((80, y0 + 34, W - 80, y0 + 34), fill=(60, 68, 78), width=2)
        # scroll the list
        rh = 34
        vis = (H - y0 - 100) // rh
        n = len(rows)
        scroll = max(0.0, min(1.0, (u - 3.0) / (dur - 6.0))) * max(n - vis, 0)
        tot = 0.0
        tots = []
        for r in rows:
            if "OSH" not in r["vendor"]:           # OSH Cut's flat set isn't in the mock orders' totals
                tot += (float(r["cost_low"]) + float(r["cost_high"])) / 2
            tots.append(tot)
        k0 = int(scroll)
        off = (scroll - k0) * rh
        clip = Image.new("RGB", (W - 160, vis * rh), BG)
        cd = ImageDraw.Draw(clip)
        for i in range(k0, min(k0 + vis + 2, n)):
            r = rows[i]
            yy = (i - k0) * rh - off
            fill = GOLD if "OSH" in r["vendor"] else INK
            vals = [dtxt(r["arr"]), r["vendor"][:34], r["ids"][:36], r["stages"][:20],
                    r.get("cost", ""), "separate" if "OSH" in r["vendor"] else money(tots[i])]
            for (x, _), v in zip(cols, vals):
                cd.text((x - 80, yy), v, font=font(21), fill=fill)
        im.paste(clip, (80, y0 + 44))
        d = ImageDraw.Draw(im)
        d.text((80, H - 60), f"Everything bought, S1 to FT-1V: {cache['total']} in the mock orders; OSH Cut's flat set is "
                             "extra (about $2,500 at Priority Rush)", font=font(24, True), fill=GOLD)
    else:
        d.text((140, 90), "Chapters", font=font(48, True), fill=INK)
        y = 180
        for ln in cache["chapters"]:
            d.text((140, y), ln, font=font(30), fill=(220, 226, 232))
            y += 52
        d.text((140, H - 120), "Length isn't the point: each chapter is one build stage, in the order it is built.",
               font=font(24), fill=DIM)
    return fade(im, a)


# ------------------------------------------------------------------------------------------------ chapter 9
def ch9_beats():
    return [("milestones", 24.0), ("open", 22.0), ("end", 10.0)]


def ch9_frame(t, cache):
    beats = ch9_beats()
    t0 = 0.0
    for name, dur in beats:
        if t < t0 + dur or name == beats[-1][0]:
            u = t - t0
            break
        t0 += dur
    a = min(ease(u / 0.8), ease((dur - u) / 0.6)) if name != "end" else ease(u / 0.8)
    bg = cache.get("last")
    if bg is not None:
        im = Image.blend(bg, Image.new("RGB", (W, H), BG), 0.78)
    else:
        im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    if name == "milestones":
        d.text((80, 60), "Milestones, and what was bought by each", font=font(46, True), fill=INK)
        d.text((80, 124), "Mid case, with the late case in brackets (orders/out/stages.csv). Purchases only; BYU shop "
                          "time is extra.", font=font(24), fill=(210, 216, 222))
        cols = [(80, "Stage"), (300, "Milestone"), (1000, "Date (late case)"), (1450, "Bought through it")]
        y = 200
        for x, h in cols:
            d.text((x, y), h, font=font(24, True), fill=DIM)
        d.line((80, y + 38, W - 80, y + 38), fill=(60, 68, 78), width=2)
        y += 56
        for r in cache["stages"]:
            md, ml = day(r["milestone_date"]), day(r["milestone_late"])
            vals = [r["stage"], r["milestone"].replace("FULL POWER INTO THE DUMP", "full power into the dump")
                    .replace("FIRST TRACKS", "first tracks").replace("FIRST COUPONS", "first coupons")
                    .replace("FIRST BARS", "first bars"),
                    f"{md.strftime('%b %-d')} ({ml.strftime('%b %-d')})", r["bought_through_stage"]]
            for (x, _), v in zip(cols, vals):
                d.text((x, y), v, font=font(26, x == 80), fill=INK)
            y += 64
        d.text((80, y + 30), f"Everything bought, S1 to FT-1V: {cache['total']}, plus OSH Cut's flat set (~$2,500)",
               font=font(30, True), fill=GOLD)
        d.text((80, y + 80), "From the first order (Dec 14) to FT-1V's first coupons: 7.5 weeks, mid case.",
               font=font(26), fill=(210, 216, 222))
    elif name == "open":
        d.text((80, 60), "What this video still leaves open", font=font(46, True), fill=INK)
        y = 150
        for ln in cache["open"]:
            y = para(d, (110, y), "• " + ln, font(26), W - 240, (220, 226, 232), 9) + 16
    else:
        d.text((140, 330), "Desktop LPBF fast track · version 4", font=font(54, True), fill=INK)
        y = para(d, (140, 420), "Procedure, check, animation and close-ups: desktop-lpbf/fast-track/video/v4 on "
                                "github.com/vertical-cloud-lab/digital-alloy-lab (PR 416).", font(30), W - 280,
                 (210, 216, 222), 10)
        para(d, (140, y + 20), "Models and schedule: desktop-lpbf/fast-track (cad, orders, process, control).", font(26),
             W - 280, DIM)
    return fade(im, a)


# ------------------------------------------------------------------------------------------------ CLI
def cache_for(n):
    c = {}
    rows = boxes()
    total_lo = sum(float(r["cost_low"]) for r in rows)
    total_hi = sum(float(r["cost_high"]) for r in rows)
    st = stages()
    c["total"] = st[-1]["bought_through_stage"]
    if n == 0:
        c["steps"] = steps_count()
        c["gantt"] = Image.open(os.path.join(FT, "orders", "out", "gantt.png")).convert("RGB")
        osh = dict(arr=day("2026-12-16"), vendor="OSH Cut, Spanish Fork (pickup)", ids="MK flat set", stages="S1, Priority Rush",
                   cost="$2,500", cost_low="2286", cost_high="2286")
        rows = sorted(rows + [osh], key=lambda r: r["arr"])
        c["boxes"] = rows
        c["chapters"] = ["0  Day 0: the orders go out", "1  S1: the boxes arrive and are unpacked",
                         "2  S1: the frame, from bare extrusion", "3  S1: the laser, the cabinet and the optics",
                         "4  S2: the box closed around the beam",
                         "5  FT-0: the cassette, the gas and the first tracks",
                         "6  FT-1: the piston, the recoater and the first coupons", "7  FT-1T3: the three-bar plate",
                         "8  FT-1V: the same cassette in a vacuum cube", "9  Milestones, and what the fast track cost"]
    else:
        c["stages"] = st
        last = os.path.join(OUT, "stills", "ch8-last.png")
        c["last"] = Image.open(last).convert("RGB").resize((W, H)) if os.path.exists(last) else None
        ck = json.load(open(os.path.join(HERE, "out", "check.json")))
        c["open"] = [
            "19 screws whose hex-key axis is blocked by a part already in place (15 of them FT-1V's KF U-clamp "
            "screws, behind the centering rings): accepted with reasons in out/access_known.md, to be checked on "
            "the real parts.",
            "24 parts with nothing within 1 mm in the model: each is flagged on screen as an open item (what holds "
            "it up isn't drawn yet).",
            "The hopper fix (PR 418, #413) isn't merged: the assembly chapters show the current Ø40 hopper; the "
            "close-ups show the dose as the fix runs it.",
            "The dose, spot and melt-pool numbers are estimates (DEM, optics and melt-pool models) until the bench "
            "calibration and the first cut tracks.",
            "Fasteners are drawn from the model's own solids, not vendor CAD: the vendor STEP files may not be "
            "rendered or published.",
        ]
    return c


def frames(n):
    beats = ch0_beats() if n == 0 else ch9_beats()
    return int(round(sum(b[1] for b in beats) * FPS))


def render(n):
    c = cache_for(n)
    out = os.path.join(OUT, "ch", f"ch{n}.mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
           str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    fn = ch0_frame if n == 0 else ch9_frame
    for f in range(frames(n)):
        pr.stdin.write(fn(f / FPS, c).tobytes())
    pr.stdin.close()
    pr.wait()
    print(f"ch{n}: {frames(n) / FPS:.1f} s -> {out}", flush=True)


def main():
    a = sys.argv[1:]
    if a[0] == "render":
        for n in a[1:]:
            render(int(n))
    elif a[0] == "stills":
        n = int(a[1])
        c = cache_for(n)
        fn = ch0_frame if n == 0 else ch9_frame
        os.makedirs(os.path.join(OUT, "stills"), exist_ok=True)
        for t in a[2:]:
            p = os.path.join(OUT, "stills", f"cards-ch{n}-{float(t):05.1f}.png")
            fn(float(t), c).save(p)
            print(p)


if __name__ == "__main__":
    main()
