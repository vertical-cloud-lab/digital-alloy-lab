"""Static slides for the scan controller video (issue 551): one 1920 x 1080 PNG a scene, in $SCV_SCRATCH/slides.

Each scene's `visual` in scenes.py picks a drawing here:
- `hero`: renders.py's perspective render of the routed board (or the scene's first asset), under the headline.
- `plot`, `image`: the scene's first asset that exists. A simulation plot loses its own title band (the slide's
  headline and tag replace it, so a long plot title can't run off the frame) and is scaled to fill the frame below
  the headline; a gray placeholder panel stands in if none exists yet (draft only).
- `role`, `domains`, `failsafe`: diagrams drawn here.
- `board:<mode>`: renders.py's top render of the routed board, cropped to a block by board coordinates, with the
  rest of the board dimmed, a box around each part the narration names (positions from the KiCad file, board.py),
  and a locator of the whole board on the left. `board:edge`, `board:domains` and `board:TP` show the whole board.
- `bullets`, `cost`: a few short lines or a row of big numbers.
- `clip:<name>`: a still for a scene that clips.py turns into a clip (its first frame), so compose.py has a fallback.

No text is under 24 pt, and none runs off the frame (look.save enforces both). In the final build (no --draft), a
missing asset is an error.

    /tmp/venv312/bin/python slides.py [--draft] [scene ids...]
"""
from __future__ import annotations

import glob
import json
import sys
from pathlib import Path

import matplotlib.patches as mp
import matplotlib.patheffects as pe
import numpy as np
from PIL import Image

import board as B
import look as L
import scenes as S

SLIDES = L.SCR / "slides"
RENDERS = L.SCR / "kc" / "renders.json"
DRAFT = "--draft" in sys.argv
WHITE_EDGE = [pe.Stroke(linewidth=5.5, foreground="white"), pe.Normal()]


class MissingAsset(RuntimeError):
    pass


def find(scene) -> Path | None:
    """The scene's first asset that exists (globs are tried in order; within a glob, names sort)."""
    for pat in scene.get("assets", []):
        hits = sorted(h for h in glob.glob(str(L.SC / pat)) if Path(h).is_file())
        if hits:
            return Path(hits[0])
    return None


def fit_array(fig, img, rect):
    """Draw an image array into rect (figure fraction: left, bottom, width, height), keeping its aspect, never
    enlarging it past its own pixels."""
    ih, iw = img.shape[:2]
    l, b, w, h = rect
    s = min(w * 1920 / iw, h * 1080 / ih, 1.0)
    ww, hh = iw * s / 1920, ih * s / 1080
    ax = fig.add_axes((l + (w - ww) / 2, b + (h - hh) / 2, ww, hh))
    ax.imshow(img, interpolation="lanczos" if s < 1 else "nearest")
    L.off(ax)
    return ax


def fit_image(fig, path: Path, rect=(0.04, 0.10, 0.92, 0.74)):
    return fit_array(fig, np.asarray(Image.open(path).convert("RGB")), rect)


def placeholder(fig, scene, rect=(0.04, 0.10, 0.92, 0.74), what=None):
    if not DRAFT:
        raise MissingAsset(f"{scene['id']}: no asset among {scene.get('assets')}")
    ax = fig.add_axes(rect)
    L.off(ax)
    ax.add_patch(mp.FancyBboxPatch((0.01, 0.01), 0.98, 0.98, boxstyle="round,pad=0,rounding_size=0.03",
                                   fc=L.WASH, ec=L.AXIS, lw=1.5, transform=ax.transAxes))
    ax.text(0.5, 0.56, "Draft: picture pending", fontsize=L.BODY, color=L.INK2, ha="center", va="center",
            weight="semibold", transform=ax.transAxes)
    ax.text(0.5, 0.42, what or (scene.get("assets") or ["(drawn)"])[0], fontsize=L.SMALL, color=L.INK2,
            ha="center", va="center", transform=ax.transAxes)
    return ax


# ---------------------------------------------------------------- plots and images
def plot_body(path: Path) -> np.ndarray:
    """A simulation plot without its own title band: the lines of text at the top that start at the title's left
    margin (title, wrapped title, subtitle lines), stopping at the first line that starts elsewhere (a panel title or
    a legend), at a gap of 30 px or more, or at anything taller than a line of text. Trimmed to its content."""
    img = np.asarray(Image.open(path).convert("RGB"))
    dark = img.mean(axis=2) < 200
    rows = dark.any(axis=1)
    runs, i = [], 0
    while i < min(len(rows), 400) and len(runs) < 8:
        if rows[i]:
            j = i
            while j < len(rows) and rows[j]:
                j += 1
            runs.append((i, j, np.where(dark[i:j].any(axis=0))[0].min()))
            i = j
        else:
            i += 1
    cut = 0
    if runs and runs[0][1] - runs[0][0] < 90:
        cut = runs[0][1]
        for (a0, a1, _), (b0, b1, bc) in zip(runs, runs[1:]):
            if b0 - a1 >= 30 or b1 - b0 >= 70 or abs(bc - runs[0][2]) > 15:
                break
            cut = b1
        cut += 6
    body = img[cut:]
    ink = (body.mean(axis=2) < 245)
    ys, xs = np.where(ink)
    if len(ys) == 0:
        return body
    return body[max(0, ys.min() - 8): ys.max() + 9, max(0, xs.min() - 8): xs.max() + 9]


def s_plot(scene):
    fig = L.new(scene["title"], scene.get("tag"))
    p = find(scene)
    if p is None:
        placeholder(fig, scene)
    else:
        fit_array(fig, plot_body(p), rect=(0.012, 0.085, 0.976, 0.785))
    return fig


def s_image(scene):
    """An image under the headline; `captions` [(x as a fraction of the image's width, text)] go under it."""
    fig = L.new(scene["title"], scene.get("tag"))
    p = find(scene)
    caps = scene.get("captions") or []
    if p is None:
        placeholder(fig, scene)
    else:
        img = np.asarray(Image.open(p).convert("RGB"))
        if scene.get("crop"):                       # (x0, y0, x1, y1), fractions of the image
            x0, y0, x1, y1 = scene["crop"]
            h, w = img.shape[:2]
            img = img[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
        ax = fit_array(fig, img, rect=(0.02, 0.22 if caps else 0.09, 0.96, 0.64 if caps else 0.77))
        for x, t in caps:
            ax.text(x, -0.03, t, transform=ax.transAxes, ha="center", va="top", fontsize=L.BODY, color=L.INK,
                    weight="semibold", linespacing=1.2)
    return fig


def s_hero(scene):
    fig = L.new(None, scene.get("tag"))
    hero = L.SCR / "kc" / "hero_trim.png"
    p = hero if hero.exists() else find(scene)
    if p is None:
        if not DRAFT:
            raise MissingAsset(scene["id"])
        ax = fig.add_axes((0.08, 0.12, 0.84, 0.64))
        draw_board(ax, B.load(), mode="all")
    else:
        img = np.asarray(Image.open(p).convert("RGBA")).astype(float) / 255
        rgb = img[..., :3] * img[..., 3:] + (1 - img[..., 3:])         # on white
        fit_array(fig, rgb, rect=(0.02, 0.085, 0.96, 0.70))
    fig.text(0.042, 0.915, scene["title"], fontsize=48, weight="semibold", color=L.INK, va="center", ha="left")
    fig.text(0.042, 0.835, scene.get("subtitle", ""), fontsize=L.BODY, color=L.INK2, va="center", ha="left")
    return fig


# ---------------------------------------------------------------- drawn diagrams
def box(ax, x, y, w, h, text, fc="white", ec=L.INK2, fs=L.SMALL, weight="normal", color=L.INK, lw=2.0, z=2):
    ax.add_patch(mp.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.12", fc=fc, ec=ec, lw=lw,
                                   zorder=z))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, weight=weight, color=color,
            zorder=z + 1, linespacing=1.2)


def arrow(ax, a, b, color=L.INK2, lw=2.5, ls="-"):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, mutation_scale=22,
                                                    shrinkA=0, shrinkB=0, ls=ls), zorder=1)


def s_role(scene):
    fig = L.new(scene["title"], scene.get("tag"))
    ax = fig.add_axes((0.03, 0.09, 0.94, 0.76))
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 8)
    L.off(ax)
    d = L.DOMAIN
    box(ax, 0.2, 3.4, 2.4, 1.5, "Pi 5\nftctl", fc=L.WASH, fs=L.BODY)
    box(ax, 4.0, 2.9, 4.6, 2.5, "Scan controller\nboard (Pico 2)", fc=d["LOGIC"]["fill"], ec=d["LOGIC"]["edge"],
        weight="semibold", lw=3, fs=L.BODY)
    box(ax, 11.6, 5.9, 4.2, 1.6, "hurrySCAN 25\nscan head", fc=d["HEAD"]["fill"], ec=d["HEAD"]["edge"], fs=L.BODY)
    box(ax, 11.6, 3.35, 4.2, 1.6, "Laser\nIPG YLR-400", fc=d["LASER"]["fill"], ec=d["LASER"]["edge"], fs=L.BODY)
    box(ax, 11.6, 0.4, 4.2, 1.6, "Cabinet\n24 V, status", fc=d["FIELD"]["fill"], ec=d["FIELD"]["edge"], fs=L.BODY)
    arrow(ax, (2.6, 4.15), (4.0, 4.15))
    ax.text(3.3, 4.55, "USB", ha="center", va="center", fontsize=L.SMALL, color=L.INK2)
    arrow(ax, (8.6, 5.0), (11.6, 6.7))
    ax.text(9.6, 6.35, "XY2-100", ha="center", va="center", fontsize=L.SMALL, color=L.INK2)
    arrow(ax, (8.6, 4.15), (11.6, 4.15))
    ax.text(10.1, 4.55, "gate, 0-10 V", ha="center", va="center", fontsize=L.SMALL, color=L.INK2)
    arrow(ax, (11.6, 1.2), (8.6, 3.0))
    ax.text(10.75, 2.35, "status", ha="center", va="center", fontsize=L.SMALL, color=L.INK2)
    ax.annotate("", xy=(15.3, 3.35), xytext=(15.3, 2.0),
                arrowprops=dict(arrowstyle="-|>", color=L.INK, lw=3.5, mutation_scale=24))
    ax.text(15.05, 2.7, "interlocks", ha="right", va="center", fontsize=L.SMALL, color=L.INK, weight="semibold")
    ax.text(0.3, 1.0, "Safety chain: hardware only,\nnever through this board", ha="left", va="center",
            fontsize=L.SMALL, color=L.INK, weight="semibold", bbox=dict(boxstyle="round,pad=0.35", fc="white",
                                                                          ec=L.INK, lw=1.5))
    return fig


def s_domains(scene):
    fig = L.new(scene["title"], scene.get("tag"))
    ax = fig.add_axes((0.03, 0.08, 0.94, 0.77))
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 8)
    L.off(ax)
    d = L.DOMAIN

    def dom(x, y, w, h, key, sub):
        c = d[key]
        ax.add_patch(mp.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.15", fc=c["fill"],
                                       ec=c["edge"], lw=3))
        ax.text(x + 0.25, y + h - 0.45, c["label"], fontsize=L.BODY + 4, weight="semibold", color=L.INK,
                va="center")
        ax.text(x + 0.25, y + h - 1.0, sub, fontsize=L.SMALL, color=L.INK2, va="top", linespacing=1.3)

    dom(0.2, 5.1, 7.6, 2.75, "LOGIC", "Pico 2, watchdogs, gate\npermit, 24 V in, 5 V buck")
    dom(0.2, 0.2, 5.0, 3.2, "HEAD", "RS-422 drivers,\nDB-25")
    dom(5.6, 0.2, 5.0, 3.2, "LASER", "DAC, op-amp,\ngate driver")
    dom(11.0, 0.2, 4.8, 3.2, "FIELD", "4 status\ninputs")
    kw = dict(fs=L.SMALL, fc="white", ec=L.INK, lw=1.8, z=4)
    box(ax, 0.9, 3.55, 3.6, 1.45, "isolators\n+ DC-DC", **kw)
    box(ax, 6.0, 3.55, 4.2, 1.45, "optos, isolator\n+ DC-DC", **kw)
    box(ax, 11.6, 3.55, 3.6, 1.45, "4 optos\nto logic", **kw)
    ax.text(11.9, 6.5, "No copper\ncrosses a gap", fontsize=L.BODY + 2, weight="semibold", color=L.INK,
            ha="center", va="center")
    return fig


def s_failsafe(scene):
    fig = L.new(scene["title"], scene.get("tag"))
    ax = fig.add_axes((0.02, 0.09, 0.96, 0.76))
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 8)
    L.off(ax)
    lg, ls = L.DOMAIN["LOGIC"], L.DOMAIN["LASER"]
    lit = dict(fc="#fff4cc", ec=L.INK, weight="semibold")
    # arm: two watchdogs, AND, the arm opto, the clamp
    box(ax, 0.1, 6.0, 2.7, 1.4, "Frames\n(SYNC)", fc=lg["fill"], ec=lg["edge"])
    box(ax, 0.1, 4.1, 2.7, 1.4, "Firmware\nheartbeat", fc=lg["fill"], ec=lg["edge"])
    box(ax, 3.3, 6.0, 2.7, 1.4, "Watchdog\n30 µs", fc=lg["fill"], ec=lg["edge"])
    box(ax, 3.3, 4.1, 2.7, 1.4, "Watchdog\n5 ms", fc=lg["fill"], ec=lg["edge"])
    box(ax, 6.6, 4.95, 1.5, 1.2, "AND", fc="white", ec=L.INK, weight="semibold")
    box(ax, 11.6, 4.85, 2.1, 1.4, "Arm opto\nlit", **lit)
    box(ax, 14.1, 4.85, 1.85, 1.4, "0-10 V\nlive", fc=ls["fill"], ec=ls["edge"])
    arrow(ax, (2.8, 6.7), (3.3, 6.7))
    arrow(ax, (2.8, 4.8), (3.3, 4.8))
    arrow(ax, (6.0, 6.7), (6.6, 5.85))
    arrow(ax, (6.0, 4.8), (6.6, 5.25))
    arrow(ax, (8.1, 5.55), (11.6, 5.55))
    ax.text(9.0, 5.85, "ARM", ha="center", va="bottom", fontsize=L.SMALL, color=L.INK, weight="semibold")
    arrow(ax, (13.7, 5.55), (14.1, 5.55))
    # gate: request AND arm, then the permits, then the gate opto and the driver
    box(ax, 0.1, 1.5, 2.7, 1.4, "Gate\nrequest", fc=lg["fill"], ec=lg["edge"])
    box(ax, 6.6, 1.6, 1.5, 1.2, "AND", fc="white", ec=L.INK, weight="semibold")
    box(ax, 8.6, 1.5, 2.5, 1.4, "Gate\npermit", fc=lg["fill"], ec=lg["edge"])
    box(ax, 11.6, 1.5, 2.1, 1.4, "Gate opto\nlit", **lit)
    box(ax, 14.1, 1.5, 1.85, 1.4, "Gate\n12 V", fc=ls["fill"], ec=ls["edge"])
    arrow(ax, (2.8, 2.2), (6.6, 2.2))
    arrow(ax, (7.35, 4.95), (7.35, 2.8))
    arrow(ax, (8.1, 2.2), (8.6, 2.2))
    arrow(ax, (11.1, 2.2), (11.6, 2.2))
    arrow(ax, (13.7, 2.2), (14.1, 2.2))
    ax.plot([11.35, 11.35], [1.0, 7.7], color=L.INK2, lw=1.8, ls=(0, (4, 4)))
    ax.text(11.2, 7.65, "logic", fontsize=L.SMALL, color=L.INK2, ha="right", va="top")
    ax.text(11.5, 7.65, "laser", fontsize=L.SMALL, color=L.INK2, ha="left", va="top")
    ax.text(8.0, 0.45, "Dark LED: gate low, output clamped to 0 V", fontsize=L.BODY, weight="semibold",
            color=L.INK, ha="center", va="center")
    return fig


# ---------------------------------------------------------------- the board
_RENDER: dict = {}


def render(side="top"):
    """renders.py's render of the routed board as (RGBA array, extent in board mm: left, right, bottom, top), or
    None if it isn't there."""
    if side in _RENDER:
        return _RENDER[side]
    try:
        m = json.loads(RENDERS.read_text())[side]
        img = np.asarray(Image.open(m["png"]).convert("RGBA"))
    except (OSError, KeyError, ValueError):
        return None
    ox0, oy0, ox1, oy1 = B.load()["outline"]
    px0, py0, px1, py1 = m["px"]
    sx, sy = (px1 - px0) / (ox1 - ox0), (py1 - py0) / (oy1 - oy0)
    h, w = img.shape[:2]
    _RENDER[side] = (img, (ox0 - px0 / sx, ox0 + (w - px0) / sx, oy0 + (h - py0) / sy, oy0 - py0 / sy))
    return _RENDER[side]


def panel(fig, win, area):
    """An axes in board mm (y down, as in KiCad) showing the window win = (x0, y0, x1, y1), as big as fits in area
    (figure fraction) at equal scale."""
    x0, y0, x1, y1 = win
    a = (x1 - x0) / (y1 - y0)
    l, b, w, h = area
    wp, hp = w * 1920, h * 1080
    ww, hh = (wp, wp / a) if a > wp / hp else (hp * a, hp)
    ax = fig.add_axes((l + (wp - ww) / 2 / 1920, b + (hp - hh) / 2 / 1080, ww / 1920, hh / 1080))
    ax.set_xlim(x0, x1)
    ax.set_ylim(y1, y0)
    ax.set_aspect("equal", adjustable="box")
    L.off(ax)
    return ax


def show_board(ax, focus=None):
    """The top render, with everything outside focus (board mm) dimmed."""
    r = render("top")
    if r is None:
        draw_board(ax, B.load(), mode="all", view=(ax.get_xlim()[0], ax.get_ylim()[1], ax.get_xlim()[1],
                                                     ax.get_ylim()[0]))
        return
    img, ext = r
    ax.imshow(img, extent=ext, interpolation="lanczos", zorder=1)
    if focus is not None:
        x0, x1 = ax.get_xlim()
        y1, y0 = ax.get_ylim()
        fx0, fy0, fx1, fy1 = focus
        dim = dict(fc="white", ec="none", alpha=0.72, zorder=2)
        for rx0, ry0, rx1, ry1 in ((x0, y0, x1, fy0), (x0, fy1, x1, y1), (x0, fy0, fx0, fy1), (fx1, fy0, x1, fy1)):
            ax.add_patch(mp.Rectangle((rx0, ry0), rx1 - rx0, ry1 - ry0, **dim))
        ax.add_patch(mp.Rectangle((fx0, fy0), fx1 - fx0, fy1 - fy0, fc="none", ec=L.INK2, lw=1.5, ls=(0, (5, 4)),
                                  zorder=3))


def callout(ax, b, refs, text, at, ha="center", pad=0.8, point=None):
    """A box around the named parts (their pads, from the KiCad file) and a label at `at` (board mm) on a white
    plate, joined by a leader to the nearest point of the box (or to `point`, for a spot that isn't a part)."""
    if refs:
        fps = B.refs(b, refs)
        assert fps, f"no footprints {refs}"
        x0, y0, x1, y1 = B.bbox(fps, pad)
        for ec, lw, z in (("white", 5.0, 5), (L.INK, 2.2, 6)):
            ax.add_patch(mp.FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=0.6",
                                           fc="none", ec=ec, lw=lw, zorder=z))
        tx, ty = at
        target = point or (min(max(tx, x0), x1), min(max(ty, y0), y1))
    else:
        target = point
    ax.annotate(text, xy=target, xytext=at, fontsize=L.SMALL, weight="semibold", color=L.INK, ha=ha, va="center",
                bbox=dict(boxstyle="round,pad=0.28,rounding_size=0.3", fc="white", ec=L.INK, lw=1.4),
                arrowprops=dict(arrowstyle="-", color=L.INK, lw=2.0, shrinkA=0, shrinkB=0, path_effects=WHITE_EDGE),
                zorder=8, annotation_clip=False)


# The layout scenes: the view (board mm), the block shown undimmed, the domain the locator shows, and the callouts
# (parts, label, label position in board mm, alignment). Labels sit in the dimmed margins, so they never hide the
# block; their positions were checked against the render.
BLOCKS = {
    "HEAD": dict(win=(-44, 28, 80, 108), focus=(0, 43, 72.5, 104.5), dom="HEAD", calls=[
        ("U31 U32", "2 isolators", (-3, 49), "right"),
        ("U30", "3.3 V regulator", (-3, 61), "right"),
        ("U33 U34 U35 U36 U37 U38", "6 × SP3485", (-3, 72), "right"),
        ("D20 D21 D22 D23 D24 D25", "surge diodes", (-3, 83), "right"),
        ("J2", "DB-25 to the head", (-3, 95), "right"),
        ("PS1", "isolated 5 V module", (52, 35), "center"),
    ]),
    "LASER": dict(win=(36, 24, 166, 108), focus=(74, 43, 114, 104.5), dom="LASER", calls=[
        ("U21", "arm opto", (71, 50), "right"),
        ("U24 U25", "DAC + reference", (71, 64), "right"),
        ("Q1", "clamp MOSFET", (71, 73.6), "right"),
        ("U27", "gate driver", (71, 82), "right"),
        ("U23", "SPI isolator", (88, 37.5), "center"),
        ("U20", "gate opto", (109, 30), "center"),
        ("PS2", "isolated 12 V", (118, 47), "left"),
        ("U22", "5 V regulator", (118, 60), "left"),
        ("U26", "op-amp, gain 4", (118, 73), "left"),
        ("J3", "to the laser", (118, 95), "left"),
    ]),
    "FIELD": dict(win=(92, 26, 190, 108), focus=(115, 43, 142, 104.5), dom="FIELD", calls=[
        ("U41 U42 U43 U44", "4 optocouplers", (146, 46), "left"),
        ("D41 D42 D43", "3 input LEDs", (146, 60), "left"),
        ("J4", "status inputs", (146, 95), "left"),
    ]),
    "LOGIC": dict(win=(38, -16, 174, 47), focus=(56, 1, 166, 28.5), dom="LOGIC", calls=[
        ("U10", "frame watchdog", (60, -8), "center"),
        ("U11 U13", "AND gates", (96, -8), "center"),
        ("A1", "Pico 2", (139, -8), "center"),
        ("U12", "firmware watchdog", (66, 39), "center"),
        (None, "USB to the Pi", (150, 39), "center", (163.5, 15.5)),
    ]),
    "PERMIT": dict(win=(22, 8, 124, 61), focus=(30, 24, 106.5, 46), dom="LOGIC", calls=[
        ("U50", "P1: O₂ + valve", (58, 17), "center"),
        ("U51", "P2: host", (80, 11), "center"),
        ("U52", "P3: dwell timer", (104, 17), "center"),
        ("SW2", "RESET", (50, 53), "center"),
        ("U56", "latch", (76, 54), "center"),
        ("U57", "final AND", (102, 53), "center"),
    ]),
    "POWER": dict(win=(98, 24, 208, 108), focus=(133, 30, 166, 104.5), dom="LOGIC", calls=[
        ("J1", "24 V in", (169, 100), "left"),
        ("F1", "1 A fuse", (169, 90), "left"),
        ("D1", "reverse diode", (169, 80), "left"),
        ("D2", "surge diode", (169, 70), "left"),
        ("U1", "100 V buck", (169, 47), "left"),
    ]),
}


def locator(fig, b, focus, dom):
    ax = fig.add_axes((0.02, 0.36, 0.25, 0.42))
    draw_board(ax, b, mode=dom, box_region=focus)
    ax.text(0.5, -0.02, "where on the board", transform=ax.transAxes, fontsize=L.SMALL, color=L.INK2,
            ha="center", va="top")
    return ax


def s_board(scene):
    mode = scene["visual"].split(":", 1)[1]
    b = B.load()
    if b["plan"] and not DRAFT:
        raise MissingAsset(f"{scene['id']}: no KiCad board yet")
    if render("top") is None and not DRAFT:
        raise MissingAsset(f"{scene['id']}: no render (run renders.py)")
    fig = L.new(scene["title"], scene.get("tag"))
    if mode in BLOCKS:
        blk = BLOCKS[mode]
        locator(fig, b, blk["focus"], blk["dom"])
        ax = panel(fig, blk["win"], (0.29, 0.09, 0.70, 0.76))
        show_board(ax, blk["focus"])
        for c in blk["calls"]:
            callout(ax, b, c[0], c[1], c[2], ha=c[3], point=c[4] if len(c) > 4 else None)
        return fig
    win = {"edge": (-62, -8, 232, 116), "domains": (-6, -6, 172, 119), "TP": (-6, -4, 172, 119)}[mode]
    ax = panel(fig, win, (0.02, 0.085, 0.96, 0.755))
    show_board(ax)
    if mode == "edge":
        for refs, text, at, ha in (("J2", "DB-25\nto the head", (-6, 92), "right"), ("J3", "laser", (103, 108), "right"),
                                   ("J4", "status inputs", (113, 108), "left"), ("J1", "24 V in", (169, 90), "left")):
            callout(ax, b, refs, text, at, ha=ha)
        callout(ax, b, None, "USB to the Pi", (169, 15.5), ha="left", point=(164, 15.5))
    elif mode == "domains":
        for z in b["zones"]:
            dom = B.DOMAIN_NET.get(z["net"])
            if dom is None or "In1.Cu" not in z["layers"]:
                continue
            c = L.DOMAIN[dom]
            ax.add_patch(mp.Polygon(z["pts"], closed=True, fc=c["fill"], ec=c["edge"], lw=2.5, alpha=0.55,
                                    zorder=3))
        for dom, (x, y) in dict(LOGIC=(40, 24), HEAD=(16, 64), LASER=(94, 66), FIELD=(128.5, 76)).items():
            c = L.DOMAIN[dom]
            ax.text(x, y, c["label"], fontsize=L.BODY, weight="semibold", ha="center", va="center", color=L.INK,
                    zorder=9, bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=c["edge"], lw=2))
        callout(ax, b, None, "3.5 mm gaps, all 4 layers", (73, 112), point=(73, 96))
    elif mode == "TP":
        tps = [f for f in b["footprints"] if f["ref"].startswith("TP")]
        leds = [f for f in b["footprints"] if "LED" in (f.get("value") or "")]
        for f in tps:
            cx, cy = (f["bbox"][0] + f["bbox"][2]) / 2, (f["bbox"][1] + f["bbox"][3]) / 2
            for ec, lw, z in (("white", 6, 5), (L.BLUE, 3.2, 6)):
                ax.add_patch(mp.Circle((cx, cy), 2.6, fc="none", ec=ec, lw=lw, zorder=z))
        for f in leds:
            cx, cy = (f["bbox"][0] + f["bbox"][2]) / 2, (f["bbox"][1] + f["bbox"][3]) / 2
            for ec, lw, z in (("white", 6, 5), (L.ORANGE, 3.2, 6)):
                ax.add_patch(mp.Rectangle((cx - 2.6, cy - 2.6), 5.2, 5.2, fc="none", ec=ec, lw=lw, zorder=z))
        ax.add_patch(mp.Circle((40, 111), 2.6, fc="none", ec=L.BLUE, lw=3.2, zorder=6))
        ax.text(45, 111, f"{len(tps)} test points", fontsize=L.SMALL, weight="semibold", va="center", zorder=7)
        ax.add_patch(mp.Rectangle((97.4, 108.4), 5.2, 5.2, fc="none", ec=L.ORANGE, lw=3.2, zorder=6))
        ax.text(107, 111, f"{len(leds)} LEDs", fontsize=L.SMALL, weight="semibold", va="center", zorder=7)
    return fig


def draw_board(ax, b, mode="all", view=None, box_region=None):
    """The board drawn from its KiCad file: outline, the four domains' ground zones (layer 2), every pad; the domain
    `mode` in full color and the others faded; box_region outlined (board mm)."""
    x0, y0, x1, y1 = b["outline"]
    vx0, vy0, vx1, vy1 = view or (x0, y0, x1, y1)
    pad = 0.04 * (vx1 - vx0)
    ax.set_xlim(vx0 - pad, vx1 + pad)
    ax.set_ylim(vy1 + pad, vy0 - pad)
    ax.set_aspect("equal")
    L.off(ax)
    ax.add_patch(mp.Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#f7f7f2", ec=L.INK2, lw=1.5, zorder=0))
    focus = mode if mode in L.DOMAIN else None
    for z in b["zones"]:
        dom = B.DOMAIN_NET.get(z["net"])
        if dom is None or "In1.Cu" not in z["layers"]:
            continue
        c = L.DOMAIN[dom]
        faded = focus is not None and dom != focus
        ax.add_patch(mp.Polygon(z["pts"], closed=True, fc=c["fill"], ec=c["edge"], lw=1.2,
                                alpha=0.35 if faded else 0.95, zorder=1))
    for f in b["footprints"]:
        for p in f["pads"]:
            ax.add_patch(mp.Rectangle((p["x"] - p["w"] / 2, p["y"] - p["h"] / 2), p["w"], p["h"],
                                      fc="#b8a25a" if f["side"] == "F.Cu" else "#9aa7b4", ec="none", zorder=2,
                                      alpha=0.85))
    ax.add_patch(mp.Rectangle((x0, y0), x1 - x0, y1 - y0, fc="none", ec=L.INK, lw=2.0, zorder=5))
    if box_region is not None:
        rx0, ry0, rx1, ry1 = box_region
        for ec, lw, z in (("white", 6.0, 8), (L.INK, 3.0, 9)):
            ax.add_patch(mp.Rectangle((rx0, ry0), rx1 - rx0, ry1 - ry0, fc="none", ec=ec, lw=lw, zorder=z))


# ---------------------------------------------------------------- text slides
def s_bullets(scene):
    fig = L.new(scene["title"], scene.get("tag"))
    y = 0.72
    for t in scene.get("bullets", []):
        fig.text(0.07, y, "•", fontsize=L.BODY + 6, color=L.INK, va="center")
        fig.text(0.10, y, t, fontsize=L.BODY + 2, color=L.INK, va="center")
        y -= 0.135
    return fig


def s_cost(scene):
    fig = L.new(scene["title"], scene.get("tag"))
    nums = scene.get("numbers", [])
    n = max(len(nums), 1)
    for i, row in enumerate(nums):
        lab, val = row[0], row[1]
        note = row[2] if len(row) > 2 else None
        x = 0.05 + i * (0.94 / n)
        fig.text(x, 0.66, val, fontsize=54, weight="semibold", color=L.INK, va="center")
        fig.text(x, 0.53, lab, fontsize=L.BODY, color=L.INK, va="center")
        if note:
            fig.text(x, 0.47, note, fontsize=L.SMALL, color=L.INK2, va="center")
    for j, t in enumerate(scene.get("notes", [])):
        fig.text(0.05, 0.32 - 0.065 * j, t, fontsize=L.SMALL, color=L.INK2, va="center")
    return fig


def draw(scene):
    v = scene["visual"]
    if v.startswith("board:"):
        return s_board(scene)
    if v.startswith("clip:"):
        return s_image(scene)
    return {"hero": s_hero, "role": s_role, "domains": s_domains, "failsafe": s_failsafe, "plot": s_plot,
            "image": s_image, "bullets": s_bullets, "cost": s_cost}[v](scene)


def main(ids):
    SLIDES.mkdir(parents=True, exist_ok=True)
    todo = [s for s in S.SCENES if not ids or s["id"] in ids]
    missing = []
    for s in todo:
        try:
            L.save(draw(s), SLIDES / f"{s['id']}.png")
            print("  slide", s["id"], flush=True)
        except MissingAsset as e:
            missing.append(str(e))
    if missing:
        raise SystemExit("missing assets (use --draft for placeholders):\n  " + "\n  ".join(missing))


if __name__ == "__main__":
    main([a for a in sys.argv[1:] if not a.startswith("--")])
