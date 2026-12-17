#!/usr/bin/env python3
"""Chapter 2's G-code animator: one MP4 per mill setup, from the posted programs in `fab/gcode/`.

A top view of the setup (program X to the right, Y up), drawn onto a persistent canvas:

- the stock: the setup's box from `fab/out/cam.json` (`stock_box_setup`), its top face and outline;
- cuts (G1, G2, G3 and the feed legs of G81/G83), swept at the tool's diameter and colored by depth below the
  stock's top on one blue ramp (dark = shallow, light = deep), clipped to the stock;
- rapids (G0 and the rapid legs of the canned cycles), dashed gray;
- the tool, an orange ring of its diameter;
- a depth gauge (the same ramp, with the tool's tip on it), the operation, the tool, and the program clock.

The clock is machine time from the program's own feeds, with rapids at 25.4 m/min and nothing for tool changes,
which is how `fab/out/cam.json` recounts its programs; the clip shows it as `model`. Arcs are cut into 2-degree
chords. G83 pecks retract to R and come back down to the last depth at rapid.

    /tmp/venv/bin/python gcode_anim.py --list            # chapter 2's setups, with cycle times
    /tmp/venv/bin/python gcode_anim.py MK-22b_A          # render one (or more)
    /tmp/venv/bin/python gcode_anim.py --all             # every setup chapter 2 shows

MP4s go to /tmp/es/ch2/ (1300 x 880, 30 fps, libx264 CRF 23, yuv420p); each render takes a heavy slot from es.py.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
FAB = ROOT / "desktop-lpbf/fast-track/fab"
OUT = Path("/tmp/es/ch2")
ES_DIR = Path("/home/runner/work/digital-alloy-lab/digital-alloy-lab/desktop-lpbf/fast-track/video/every-step")

W, H, FPS = 1300, 880, 30
RAPID_MM_MIN = 25400.0          # cam.json's recount: rapids at 25.4 m/min
INTRO_S, HOLD_S = 1.0, 1.8      # the empty stock before, the finished cut after
MIN_LAPSE = 0.5                 # never slower than half speed

# colors: the page's dark theme; one blue ramp for depth (dataviz reference palette, steps 600 -> 100)
BG, FG, DIM = "#0d1117", "#e6edf3", "#8b949e"
STOCK_FILL, STOCK_EDGE = "#1f2a37", "#c9d1d9"
RAPID, TOOL, MODEL, AMBER = "#8b949e", "#e76624", "#58a6ff", "#d29922"
RAMP = ["#1757ac", "#1b64be", "#2370cd", "#257de0", "#338ced", "#519ced", "#6aabf1", "#84b9f3", "#9dc8f7",
        "#b6d5f8", "#cce3fd"]
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# plot and sidebar geometry
PLOT = (24, 118, 960, 812)      # x0, y0, x1, y1
SIDE_X = 990

# the setups chapter 2 shows, in the shop queue's order (shop/out/queue.md, PR 466): the DM-1 and VF-4 pieces
# run these programs; the ST-25Y pieces' programs are the fab plan's mill setups, shown as the fallback.
CH2_PIECES = {
    "MK-09c": "DM-1", "MK-09g": "DM-1", "MK-22b": "DM-1",
    "MK-02a": "fallback", "MK-02b": "fallback", "MK-10a": "fallback", "MK-10c": "VF-4",
    "MK-06a": "fallback", "MK-04": "fallback", "MK-05": "fallback", "MK-07": "fallback",
    "MK-03": "DM-1", "MK-15c": "DM-1",
}


def hex2rgb(h: str):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


RAMP_RGB = [hex2rgb(c) for c in RAMP]


def ramp(t: float):
    t = min(max(t, 0.0), 1.0) * (len(RAMP_RGB) - 1)
    i = min(int(t), len(RAMP_RGB) - 2)
    f = t - i
    a, b = RAMP_RGB[i], RAMP_RGB[i + 1]
    return tuple(int(round(a[k] + (b[k] - a[k]) * f)) for k in range(3))


# --------------------------------------------------------------------------------------------- parsing
WORD = re.compile(r"([A-Z])\s*([-+]?\d*\.?\d+)")


def parse(path: Path, tools: dict) -> dict:
    """Moves of a program: dicts with kind ('rapid'|'feed'), a, b (xyz), feed, tool, op, t (s)."""
    moves = []
    pos = [None, None, None]
    mode, feed, tool, op, rpm = 0, 0.0, None, "", 0
    scale = 1.0
    retract98, init_z = True, None
    ops = []

    def emit(kind, b, f=None):
        nonlocal pos
        a = tuple(pos)
        b = tuple(b)
        if None in a:                       # position not known yet: just take the target
            pos = list(b)
            return
        dist = math.dist(a, b)
        if dist < 1e-9:
            return
        if kind == "rapid":
            t = dist / RAPID_MM_MIN * 60.0
        else:
            t = dist / max(f or feed, 1e-6) * 60.0
        moves.append({"kind": kind, "a": a, "b": b, "t": t, "tool": tool, "op": op, "rpm": rpm,
                      "feed": (f or feed) if kind == "feed" else None})
        pos = list(b)

    for raw in path.read_text().splitlines():
        line = raw.strip()
        m = re.match(r"\(begin operation:\s*(.*)\)", line)
        if m:
            lab = m.group(1).strip()
            if not re.match(r"TC\d+_Job", lab):
                op = lab
                ops.append(lab)
            continue
        line = re.sub(r"\(.*?\)", "", line).strip()
        if not line or line.startswith("%"):
            continue
        words = WORD.findall(line.upper())
        gs = [float(v) for k, v in words if k == "G"]
        vals = {k: float(v) for k, v in words if k != "G"}
        for g in gs:
            if g == 20:
                scale = 25.4
            elif g == 21:
                scale = 1.0
            elif g == 98:
                retract98 = True
            elif g == 99:
                retract98 = False
            elif g == 80:
                mode = 0 if mode in (81, 83, 73) else mode
            elif g in (0, 1, 2, 3, 81, 83, 73):
                mode = int(g)
        if "M" in vals and int(vals["M"]) == 6 and "T" in vals:
            tool = int(vals["T"])
        elif "T" in vals and "M" not in vals:
            tool = int(vals["T"])
        if "S" in vals:
            rpm = int(vals["S"])
        if "F" in vals:
            feed = vals["F"] * scale
        has_xyz = any(k in vals for k in "XYZ")
        if not has_xyz:
            continue
        tgt = [vals.get("X", None), vals.get("Y", None), vals.get("Z", None)]
        tgt = [(v * scale if v is not None else pos[i]) for i, v in enumerate(tgt)]
        if mode in (81, 83, 73):
            # canned drill cycle at (X, Y): rapid to XY at the current level, down to R, feed to Z (pecks of Q)
            r = vals.get("R", 0.0) * scale
            zb = vals.get("Z", 0.0) * scale
            q = vals.get("Q", 0.0) * scale
            if pos[2] is not None:
                init_z = pos[2]
            start_z = pos[2] if pos[2] is not None else r
            emit("rapid", (tgt[0], tgt[1], start_z))
            emit("rapid", (tgt[0], tgt[1], r))
            if mode == 81 or q <= 0:
                emit("feed", (tgt[0], tgt[1], zb))
            else:
                depth = r
                while depth > zb + 1e-9:
                    nxt = max(depth - q, zb)
                    if depth < r - 1e-9:
                        emit("rapid", (tgt[0], tgt[1], depth))
                    emit("feed", (tgt[0], tgt[1], nxt))
                    depth = nxt
                    if depth > zb + 1e-9:
                        emit("rapid", (tgt[0], tgt[1], r))
            emit("rapid", (tgt[0], tgt[1], (init_z if (retract98 and init_z is not None) else r)))
            continue
        if mode == 0:
            emit("rapid", tgt)
        elif mode == 1:
            emit("feed", tgt)
        elif mode in (2, 3):
            if None in pos:
                pos = list(tgt)
                continue
            i_, j_ = vals.get("I", 0.0) * scale, vals.get("J", 0.0) * scale
            cx, cy = pos[0] + i_, pos[1] + j_
            r0 = math.hypot(pos[0] - cx, pos[1] - cy)
            a0 = math.atan2(pos[1] - cy, pos[0] - cx)
            a1 = math.atan2(tgt[1] - cy, tgt[0] - cx)
            if mode == 2:           # clockwise
                sweep = a1 - a0
                while sweep >= -1e-9:
                    sweep -= 2 * math.pi
            else:
                sweep = a1 - a0
                while sweep <= 1e-9:
                    sweep += 2 * math.pi
            n = max(2, int(abs(sweep) / math.radians(2)) + 1)
            z0 = pos[2]
            for k in range(1, n + 1):
                f = k / n
                ang = a0 + sweep * f
                emit("feed", (cx + r0 * math.cos(ang), cy + r0 * math.sin(ang), z0 + (tgt[2] - z0) * f))
    total = sum(m["t"] for m in moves)
    return {"moves": moves, "total_s": total, "ops": ops}


# --------------------------------------------------------------------------------------------- data
def load_cam():
    cam = json.loads((FAB / "out/cam.json").read_text())
    return cam, {s["setup"]: s for s in cam["setups"]}


def load_pieces():
    p = json.loads((FAB / "out/pieces.json").read_text())
    return {q["pid"]: q for q in p["pieces"]}


def ch2_setups(cam_setups: dict) -> list[str]:
    out = []
    for pid in CH2_PIECES:
        out += sorted(s for s, v in cam_setups.items() if v["pid"] == pid)
    return out


def timing(total_s: float) -> dict:
    """Clip length and time-lapse factor for a program of total_s seconds."""
    tmin = total_s / 60.0
    motion = min(max(6.5 + 2.2 * math.sqrt(tmin), 6.5), 21.0)
    lapse = total_s / motion
    if lapse < MIN_LAPSE:
        lapse = MIN_LAPSE
        motion = total_s / lapse
    clip = INTRO_S + motion + HOLD_S
    clip = max(clip, 8.0)
    hold = clip - INTRO_S - motion
    frames = int(round(clip * FPS))
    return {"motion_s": motion, "lapse": lapse, "clip_s": frames / FPS, "frames": frames, "hold_s": hold}


def summary(setup: str, cam_setups=None, tools=None) -> dict:
    """Cycle time and clip timing for a setup, without rendering (build_storyboard.py uses this)."""
    if cam_setups is None:
        cam, cam_setups = load_cam()
        tools = cam["tools"]
    s = cam_setups[setup]
    prog = parse(ROOT / "desktop-lpbf/fast-track/fab" / s["gcode"], tools)
    tm = timing(prog["total_s"])
    return {"setup": setup, "pid": s["pid"], "cycle_min": prog["total_s"] / 60.0,
            "cam_total_min": s.get("total_min"), "freecad_min": s.get("freecad_cycle_min"),
            "tool_changes": s.get("tool_changes"), "ops": len(s["ops"]), "repeat": s.get("repeat", 1),
            "moves": len(prog["moves"]), **tm, "path": str(OUT / f"{setup}.mp4")}


# --------------------------------------------------------------------------------------------- drawing
_FC = {}


def font(size, bold=False):
    from PIL import ImageFont
    k = (size, bold)
    if k not in _FC:
        _FC[k] = ImageFont.truetype(FONTB if bold else FONT, size)
    return _FC[k]


def ellipsize(d, s, f, w):
    if d.textlength(s, font=f) <= w:
        return s
    while s and d.textlength(s + "…", font=f) > w:
        s = s[:-1]
    return s.rstrip(" ,;:") + "…"


def wrap(d, s, f, w, n):
    words, lines, cur = s.split(), [], ""
    for x in words:
        t = (cur + " " + x).strip()
        if d.textlength(t, font=f) <= w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = x
    if cur:
        lines.append(cur)
    if len(lines) > n:
        lines = lines[:n]
        lines[-1] = ellipsize(d, lines[-1] + " …", f, w)
    return lines


def fmt_t(s: float, short=False) -> str:
    if short:
        return f"{s:.1f} s"
    s = max(0, int(round(s)))
    return f"{s // 60}:{s % 60:02d}" if s < 3600 else f"{s // 3600}:{(s % 3600) // 60:02d}:{s % 60:02d}"


def tool_text(tools: dict, t) -> str:
    if t is None:
        return ""
    v = tools.get(f"T{t}", {})
    name = v.get("name", "")
    name = re.sub(r"\s*\((?![\d.]+ mm\))[^)]*\)", "", name)      # keep "(12.7 mm)", drop the notes
    name = re.sub(r",\s*\d+ mm stick-out", "", name)
    return name


def dashed(d, a, b, fill, width=2, dash=10, gap=8):
    x0, y0 = a
    x1, y1 = b
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 1:
        return
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    s = 0.0
    while s < L:
        e = min(s + dash, L)
        d.line((x0 + ux * s, y0 + uy * s, x0 + ux * e, y0 + uy * e), fill=fill, width=width)
        s = e + gap


def render(setup: str, badge: str = "", machine: str = "", out_dir: Path = OUT) -> dict:
    from PIL import Image, ImageDraw
    cam, cam_setups = load_cam()
    tools = cam["tools"]
    pieces = load_pieces()
    s = cam_setups[setup]
    prog = parse(FAB / s["gcode"].replace("gcode/", "gcode/", 1), tools) if False else \
        parse(ROOT / "desktop-lpbf/fast-track/fab" / s["gcode"], tools)
    moves = prog["moves"]
    tm = timing(prog["total_s"])
    x0s, y0s, z0s, dxs, dys, dzs = s["stock_box_setup"]
    ztop, zbot = z0s + dzs, z0s

    # view: the stock and every cut (with the tool's radius), plus a margin
    xs, ys = [x0s, x0s + dxs], [y0s, y0s + dys]
    for m in moves:                                         # the tool's center on every cut (cuts are clipped
        if m["kind"] == "feed":                             # to the stock, so their sweep needs no room)
            for p in (m["a"], m["b"]):
                xs.append(p[0])
                ys.append(p[1])
    bx0, bx1, by0, by1 = min(xs), max(xs), min(ys), max(ys)
    padx, pady = (bx1 - bx0) * 0.04 + 1, (by1 - by0) * 0.04 + 1
    bx0, bx1, by0, by1 = bx0 - padx, bx1 + padx, by0 - pady, by1 + pady
    px0, py0, px1, py1 = PLOT
    k = min((px1 - px0) / (bx1 - bx0), (py1 - py0) / (by1 - by0))
    cxp, cyp = (px0 + px1) / 2, (py0 + py1) / 2
    cxm, cym = (bx0 + bx1) / 2, (by0 + by1) / 2

    def P(x, y):
        return (cxp + (x - cxm) * k, cyp - (y - cym) * k)

    sx0, sy0 = P(x0s, y0s + dys)
    sx1, sy1 = P(x0s + dxs, y0s)
    stock_rect = (int(round(sx0)), int(round(sy0)), int(round(sx1)), int(round(sy1)))

    cuts = Image.new("RGB", (W, H), STOCK_FILL)          # what the tool has swept, colored by depth
    cd = ImageDraw.Draw(cuts)
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rectangle(stock_rect, fill=255)
    rap = Image.new("RGBA", (W, H), (0, 0, 0, 0))          # rapids
    rd = ImageDraw.Draw(rap)
    rapid_rgba = hex2rgb(RAPID) + (235,)

    base = Image.new("RGB", (W, H), BG)                    # static parts of every frame
    bd = ImageDraw.Draw(base)
    pz = pieces.get(s["pid"], {})
    face = s["label"].split(":")[0].strip()
    nset = len([v for v in cam_setups.values() if v["pid"] == s["pid"]])
    letter = setup.split("_")[-1]
    title = f"{s['pid']}  ·  setup {letter} of {nset}  ·  {face}"
    if s.get("repeat", 1) > 1:
        title += f"  ·  run ×{s['repeat']}"
    bw = 0
    if badge:
        fb = font(28, True)
        tw = bd.textlength(badge, font=fb)
        bw = tw + 24 + 20
        bd.rounded_rectangle((1276 - tw - 24, 12, 1276, 56), radius=8, outline=AMBER, width=2)
        bd.text((1276 - tw - 12, 17), badge, font=fb, fill=AMBER)
    bd.text((24, 14), ellipsize(bd, title, font(34, True), 1252 - bw), font=font(34, True), fill=FG)

    # depth gauge geometry
    zmax = max([m["b"][2] for m in moves] + [ztop + 5])
    zmin = min([m["b"][2] for m in moves] + [zbot])
    gx0, gx1, gy0, gy1 = SIDE_X + 6, SIDE_X + 46, 300, 610

    def GZ(z):
        return gy0 + (zmax - z) / max(zmax - zmin, 1e-6) * (gy1 - gy0)

    gt, gb = GZ(ztop), GZ(zbot)
    for yy in range(int(gt), int(gb) + 1):
        t = (yy - gt) / max(gb - gt, 1)
        bd.line((gx0, yy, gx1, yy), fill=ramp(t))
    bd.rectangle((gx0, gy0, gx1, gy1), outline=DIM, width=1)
    bd.text((gx1 + 14, gt - 16), "top", font=font(26), fill=FG)
    bd.text((gx1 + 14, gb - 16), f"−{dzs:.1f} mm", font=font(26), fill=FG)
    bd.text((SIDE_X, 252), "depth", font=font(28, True), fill=DIM)
    # rapid legend
    dashed(bd, (SIDE_X + 6, 652), (SIDE_X + 76, 652), RAPID, width=3)
    bd.text((SIDE_X + 88, 636), "rapid", font=font(28), fill=FG)
    bd.line((SIDE_X + 6, 694, SIDE_X + 76, 694), fill=ramp(0.7), width=12)
    bd.text((SIDE_X + 88, 678), "cut", font=font(28), fill=FG)
    bd.text((SIDE_X, 726), "stock, mm", font=font(28, True), fill=DIM)
    bd.text((SIDE_X, 762), f"{dxs:.1f} × {dys:.1f} × {dzs:.1f}", font=font(26), fill=FG)

    # timeline: frame i -> machine time
    starts = []
    acc = 0.0
    for m in moves:
        starts.append(acc)
        acc += m["t"]
    total = acc
    nI = int(round(INTRO_S * FPS))
    nM = int(round(tm["motion_s"] * FPS))
    frames = tm["frames"]

    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{setup}.mp4"
    part = out.with_suffix(".part.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                           "-pix_fmt", "yuv420p", "-threads", "2", "-movflags", "+faststart", str(part)],
                          stdin=subprocess.PIPE)

    def draw_move(m, frac=1.0):
        a = m["a"]
        b = m["b"] if frac >= 1.0 else tuple(a[i] + (m["b"][i] - a[i]) * frac for i in range(3))
        pa, pb = P(a[0], a[1]), P(b[0], b[1])
        if m["kind"] == "rapid":
            if math.dist(pa, pb) > 2:
                dashed(rd, pa, pb, rapid_rgba, width=2)
            return
        dpt = (ztop - min(a[2], b[2])) / max(dzs, 1e-6)
        col = ramp(dpt)
        r = tools.get(f"T{m['tool']}", {}).get("d", 6.0) / 2 * k
        r = max(r, 1.5)
        if math.dist(pa, pb) > 0.5:
            cd.line((pa, pb), fill=col, width=max(int(round(2 * r)), 2))
        cd.ellipse((pb[0] - r, pb[1] - r, pb[0] + r, pb[1] + r), fill=col)
        if frac >= 1.0:
            cd.ellipse((pa[0] - r, pa[1] - r, pa[0] + r, pa[1] + r), fill=col)

    done = 0
    cur = moves[0] if moves else None
    for fi in range(frames):
        if fi < nI:
            tnow = 0.0
        elif fi < nI + nM:
            tnow = (fi - nI + 1) / nM * total
        else:
            tnow = total
        while done < len(moves) and starts[done] + moves[done]["t"] <= tnow + 1e-9:
            if starts[done] + moves[done]["t"] > 0:
                draw_move(moves[done])
            done += 1
        tip = None
        if done < len(moves) and tnow > starts[done]:
            m = moves[done]
            frac = (tnow - starts[done]) / max(m["t"], 1e-9)
            draw_move(m, frac)
            tip = tuple(m["a"][i] + (m["b"][i] - m["a"][i]) * frac for i in range(3))
            cur = m
        elif done > 0:
            cur = moves[done - 1]
            tip = cur["b"]
        elif moves:
            tip = moves[0]["a"]
        img = base.copy()
        img.paste(cuts, (0, 0), mask)
        d = ImageDraw.Draw(img)
        d.rectangle(stock_rect, outline=STOCK_EDGE, width=2)
        img.paste(rap, (0, 0), rap)
        d = ImageDraw.Draw(img)
        if cur is not None and tip is not None:
            r = max(tools.get(f"T{cur['tool']}", {}).get("d", 6.0) / 2 * k, 7)
            p = P(tip[0], tip[1])
            d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), outline=TOOL, width=4)
            d.line((p[0] - 9, p[1], p[0] + 9, p[1]), fill=TOOL, width=2)
            d.line((p[0], p[1] - 9, p[0], p[1] + 9), fill=TOOL, width=2)
            # operation and tool
            d.text((24, 62), ellipsize(d, cur["op"] or "", font(28), 1250), font=font(28), fill=FG)
            d.text((SIDE_X, 118), f"T{cur['tool']}", font=font(30, True), fill=TOOL)
            ys_ = 156
            for ln in wrap(d, tool_text(tools, cur["tool"]), font(26), 1280 - SIDE_X, 2):
                d.text((SIDE_X, ys_), ln, font=font(26), fill=FG)
                ys_ += 31
            if cur.get("rpm"):
                d.text((SIDE_X + 120, 120), f"{cur['rpm']} rpm", font=font(26), fill=FG)
            # tool tip on the gauge
            zy = GZ(tip[2])
            d.polygon([(gx0 - 16, zy - 9), (gx0 - 2, zy), (gx0 - 16, zy + 9)], fill=TOOL)
            d.line((gx0, zy, gx1, zy), fill=TOOL, width=3)
        # clock
        f28, f28b = font(28), font(28, True)
        sh = total < 60
        txt = f"machine time {fmt_t(tnow, sh)} of {fmt_t(total, sh)}"
        d.text((24, 832), txt, font=f28, fill=FG)
        d.text((24 + d.textlength(txt + "  ", font=f28), 832), "model", font=f28b, fill=MODEL)
        lap = tm["lapse"]
        lt = f"time-lapse ×{lap:.0f}" if lap >= 1.5 else (f"time-lapse ×{lap:.1f}" if lap >= 1 else
                                                            f"slow motion ×{lap:.1f}")
        d.text((1276 - d.textlength(lt, font=f28), 832), lt, font=f28, fill=AMBER)
        ff.stdin.write(img.tobytes())
    ff.stdin.close()
    ff.wait()
    if ff.returncode != 0:
        raise SystemExit(f"ffmpeg failed for {setup}")
    part.replace(out)
    info = summary(setup)
    info.update({"badge": badge, "machine": machine, "mb": round(out.stat().st_size / 1e6, 2)})
    return info


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("setups", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()
    cam, cs = load_cam()
    todo = ch2_setups(cs) if (a.all or a.list) else a.setups
    if a.list:
        for st in todo:
            sm = summary(st, cs, cam["tools"])
            print(f"{st:10s} recount {sm['cycle_min']:6.2f} min (cam.json {sm['cam_total_min']:6.2f})  "
                  f"clip {sm['clip_s']:5.1f} s  ×{sm['lapse']:6.1f}  moves {sm['moves']}")
        return
    sys.path.insert(0, str(ES_DIR))
    from es import heavy_slot
    man_p = Path(a.out) / "anim.json"
    man = json.loads(man_p.read_text()) if man_p.exists() else {}
    for st in todo:
        pid = cs[st]["pid"]
        mach = CH2_PIECES.get(pid, "")
        badge = "FALLBACK" if mach == "fallback" else ""
        with heavy_slot(f"ch2 gcode {st}"):
            info = render(st, badge=badge, machine=mach, out_dir=Path(a.out))
        man[st] = info
        man_p.write_text(json.dumps(man, indent=1))
        print(f"{st}: {info['clip_s']:.1f} s, ×{info['lapse']:.1f}, {info['mb']} MB", flush=True)


if __name__ == "__main__":
    main()
