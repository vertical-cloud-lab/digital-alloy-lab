"""Static slides for the scan controller video (issue 551): one 1920 x 1080 PNG a scene, in $SCV_SCRATCH/slides.

Each scene's `visual` in scenes.py picks a drawing here:
- `hero`, `image`, `plot`: the scene's first asset that exists (a render, an enclosure image, a simulation plot),
  fitted under the headline, with the scene's tag; a gray placeholder panel if none exists yet.
- `role`, `domains`, `failsafe`: diagrams drawn here.
- `board:<mode>`: the board drawn from its KiCad file (board.py): the four domains' layer-2 ground zones, every
  footprint's pads, and the parts each scene talks about, labeled; with a close-up render beside it if one exists.
- `bullets`, `cost`: a few short lines or three big numbers.
- `clip:<name>`: a still for a scene that clips.py turns into a clip (its first frame), so compose.py has a fallback.

No text is under 24 pt (look.save enforces it). In the final build (no --draft), a missing asset is an error.

    /tmp/venv312/bin/python slides.py [--draft] [scene ids...]
"""
from __future__ import annotations

import glob
import sys
from pathlib import Path

import matplotlib.patches as mp
import numpy as np
from matplotlib.image import imread

import board as B
import look as L
import scenes as S

SLIDES = L.SCR / "slides"
DRAFT = "--draft" in sys.argv


class MissingAsset(RuntimeError):
    pass


def find(scene) -> Path | None:
    """The scene's first asset that exists (globs are tried in order; within a glob, the last name sorts last)."""
    for pat in scene.get("assets", []):
        hits = sorted(glob.glob(str(L.SC / pat)))
        hits = [h for h in hits if Path(h).is_file()]
        if hits:
            return Path(hits[0])
    return None


def fit_image(fig, path: Path, rect=(0.04, 0.10, 0.92, 0.74)):
    """Draw an image into rect (figure fraction: left, bottom, width, height), keeping its aspect."""
    img = imread(str(path))
    ih, iw = img.shape[:2]
    l, b, w, h = rect
    fw, fh = w * L.W_IN, h * L.H_IN
    s = min(fw / iw, fh / ih)
    ww, hh = iw * s / L.W_IN, ih * s / L.H_IN
    ax = fig.add_axes((l + (w - ww) / 2, b + (h - hh) / 2, ww, hh))
    ax.imshow(img, interpolation="lanczos")
    L.off(ax)
    return ax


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


# ---------------------------------------------------------------- asset slides
def s_image(scene):
    fig = L.new(scene["title"], scene.get("tag"))
    p = find(scene)
    if p is None:
        placeholder(fig, scene)
    else:
        fit_image(fig, p)
    return fig


def s_hero(scene):
    p = find(scene)
    fig = L.new(None, scene.get("tag"))
    if p is None:
        if not DRAFT:
            raise MissingAsset(scene["id"])
        b = B.load()
        ax = fig.add_axes((0.08, 0.12, 0.84, 0.64))
        draw_board(ax, b, mode="all")
    else:
        fit_image(fig, p, rect=(0.0, 0.08, 1.0, 0.72))
    fig.text(0.042, 0.915, scene["title"], fontsize=48, weight="semibold", color=L.INK, va="center", ha="left")
    fig.text(0.042, 0.835, "Pico 2 · XY2-100 to the hurrySCAN 25 · laser gate · 0-10 V power", fontsize=L.BODY,
             color=L.INK2, va="center", ha="left")
    return fig


# ---------------------------------------------------------------- drawn diagrams
def box(ax, x, y, w, h, text, fc="white", ec=L.INK2, fs=L.BODY, weight="normal", color=L.INK, lw=2.0, z=2):
    ax.add_patch(mp.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.12", fc=fc, ec=ec, lw=lw,
                                   zorder=z))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, weight=weight, color=color,
            zorder=z + 1, linespacing=1.25)


def arrow(ax, a, b, color=L.INK2, lw=2.5, text=None, side="above", fs=L.SMALL, both=False, ls="-"):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="<|-|>" if both else "-|>", color=color, lw=lw,
                                                    mutation_scale=22, shrinkA=0, shrinkB=0, ls=ls), zorder=1)
    if text:
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        dy = 0.28 if side == "above" else -0.28
        ax.text(mx, my + dy, text, ha="center", va="center", fontsize=fs, color=L.INK2, zorder=3)


def s_role(scene):
    fig = L.new(scene["title"], scene.get("tag"))
    ax = fig.add_axes((0.03, 0.09, 0.94, 0.76))
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 8)
    L.off(ax)
    d = L.DOMAIN
    box(ax, 0.2, 3.4, 2.4, 1.5, "Pi 5\nftctl", fc=L.WASH)
    box(ax, 4.0, 2.9, 4.6, 2.5, "Scan controller\nboard (Pico 2)", fc=d["LOGIC"]["fill"], ec=d["LOGIC"]["edge"],
        weight="semibold", lw=3)
    box(ax, 11.6, 5.9, 4.2, 1.6, "hurrySCAN 25\nscan head", fc=d["HEAD"]["fill"], ec=d["HEAD"]["edge"])
    box(ax, 11.6, 3.35, 4.2, 1.6, "Laser\nIPG YLR-400", fc=d["LASER"]["fill"], ec=d["LASER"]["edge"])
    box(ax, 11.6, 0.4, 4.2, 1.6, "Cabinet\n24 V, status", fc=d["FIELD"]["fill"], ec=d["FIELD"]["edge"])
    arrow(ax, (2.6, 4.15), (4.0, 4.15))
    ax.text(3.3, 4.55, "USB", ha="center", va="center", fontsize=L.SMALL, color=L.INK2)
    arrow(ax, (8.6, 5.0), (11.6, 6.7))
    ax.text(9.6, 6.35, "XY2-100", ha="center", va="center", fontsize=L.SMALL, color=L.INK2, rotation=0)
    arrow(ax, (8.6, 4.15), (11.6, 4.15))
    ax.text(10.1, 4.55, "gate, 0-10 V", ha="center", va="center", fontsize=L.SMALL, color=L.INK2)
    arrow(ax, (11.6, 1.2), (8.6, 3.0))
    ax.text(10.75, 2.35, "status", ha="center", va="center", fontsize=L.SMALL, color=L.INK2)
    # the safety chain: cabinet to laser, around the board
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
        ax.text(x + 0.25, y + h - 1.15, sub, fontsize=L.SMALL, color=L.INK2, va="top", linespacing=1.3)

    dom(0.2, 5.1, 7.6, 2.75, "LOGIC", "Pico 2, watchdog,\n24 V in, 5 V buck")
    dom(0.2, 0.2, 5.0, 3.2, "HEAD", "RS-422 drivers,\nDB-25")
    dom(5.6, 0.2, 5.0, 3.2, "LASER", "DAC, op-amp,\ngate driver")
    dom(11.0, 0.2, 4.8, 3.2, "FIELD", "4 status\ninputs")
    # crossings, in the gaps
    kw = dict(fs=L.SMALL, fc="white", ec=L.INK, lw=1.8, z=4)
    box(ax, 0.9, 3.55, 3.6, 1.45, "isolators\n+ DC-DC", **kw)
    box(ax, 6.0, 3.55, 4.2, 1.45, "optos, isolator\n+ DC-DC", **kw)
    box(ax, 11.6, 3.55, 3.6, 1.45, "4 optos\nto logic", **kw)
    ax.text(11.9, 6.5, "No copper\ncrosses a gap", fontsize=L.BODY + 2, weight="semibold", color=L.INK,
            ha="center", va="center")
    return fig


def s_failsafe(scene):
    fig = L.new(scene["title"], scene.get("tag"))
    ax = fig.add_axes((0.03, 0.08, 0.94, 0.77))
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 8)
    L.off(ax)
    d = L.DOMAIN
    lg, ls = d["LOGIC"], d["LASER"]
    box(ax, 0.2, 5.4, 3.4, 1.6, "Stream\nheartbeat", fc=lg["fill"], ec=lg["edge"])
    box(ax, 4.4, 5.4, 3.2, 1.6, "One-shot\n0.5 ms", fc=lg["fill"], ec=lg["edge"])
    box(ax, 0.2, 2.4, 3.4, 1.6, "Gate\nrequest", fc=lg["fill"], ec=lg["edge"])
    box(ax, 4.9, 2.6, 2.2, 1.2, "AND", fc="white", ec=L.INK, weight="semibold")
    box(ax, 8.4, 2.4, 2.8, 1.6, "Opto LED\nlit", fc="#fff4cc", ec=L.INK, weight="semibold")
    box(ax, 8.4, 5.4, 2.8, 1.6, "Arm opto\nLED lit", fc="#fff4cc", ec=L.INK, weight="semibold")
    box(ax, 12.4, 2.4, 3.4, 1.6, "Gate out\n12 V", fc=ls["fill"], ec=ls["edge"])
    box(ax, 12.4, 5.4, 3.4, 1.6, "Clamp off:\n0-10 V live", fc=ls["fill"], ec=ls["edge"])
    arrow(ax, (3.6, 6.2), (4.4, 6.2))
    arrow(ax, (6.0, 5.4), (6.0, 3.8))
    arrow(ax, (3.6, 3.2), (4.9, 3.2))
    arrow(ax, (7.1, 3.2), (8.4, 3.2))
    arrow(ax, (7.6, 6.2), (8.4, 6.2))
    arrow(ax, (11.2, 3.2), (12.4, 3.2))
    arrow(ax, (11.2, 6.2), (12.4, 6.2))
    arrow(ax, (12.4 + 1.7, 5.4), (12.4 + 1.7, 4.0))
    ax.text(10.0, 1.3, "Dark LED: gate low, output clamped to 0 V", fontsize=L.BODY, weight="semibold",
            color=L.INK, ha="center", va="center")
    ax.plot([8.0, 8.0], [1.9, 7.6], color=L.INK2, lw=1.5, ls=(0, (4, 4)))
    ax.text(7.85, 7.55, "logic", fontsize=L.SMALL, color=L.INK2, ha="right", va="top")
    ax.text(8.15, 7.55, "laser", fontsize=L.SMALL, color=L.INK2, ha="left", va="top")
    return fig


# ---------------------------------------------------------------- the board
# what each layout scene points at: (label, regex on value/ref/footprint)
PARTS = {
    "HEAD": [("DB-25", r"J2|DB25|DSUB|DS1037"), ("SP3485 ×6", r"SP3485"), ("isolators", r"CA-IS37[24]1|ADuM1400|ISO7721"),
             ("surge diodes", r"P?SM712"), ("isolated 5 V", r"B0505")],
    "LASER": [("DAC", r"DAC8551|DAC80501"), ("op-amp", r"OPA197"), ("optos", r"6N137"),
              ("gate driver", r"UCC27517"), ("isolated 12 V", r"B0512"), ("terminal", r"J3")],
    "FIELD": [("optos ×4", r"EL357|LTV-357"), ("terminal", r"J4")],
    "LOGIC": [("Pico 2", r"Pico|RaspberryPi"), ("watchdog", r"1G123"), ("AND gate", r"1G08")],
    "POWER": [("24 V in", r"J1"), ("fuse", r"0466001|Fuse"), ("diode", r"SS210"), ("TVS 58 V", r"SMBJ58"),
              ("100 V buck", r"LM5164")],
    "edge": [("DB-25", r"J2|DS1037"), ("laser", r"J3"), ("status", r"J4"), ("24 V", r"J1"), ("USB", r"Pico|U3")],
}


def draw_board(ax, b, mode="all", labels=(), view=None, box_region=None):
    x0, y0, x1, y1 = b["outline"]
    vx0, vy0, vx1, vy1 = view or (x0, y0, x1, y1)
    pad = 0.06 * (vx1 - vx0)
    ax.set_xlim(vx0 - pad, vx1 + pad)
    ax.set_ylim(vy1 + 0.15 * (vx1 - vx0) * (1.0 if labels else 0.3), vy0 - pad)   # y down, as in KiCad; room for labels
    ax.set_aspect("equal")
    L.off(ax)
    ax.add_patch(mp.Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#f7f7f2", ec=L.INK2, lw=1.5, zorder=0))
    focus = mode if mode in L.DOMAIN else None
    for z in b["zones"]:
        dom = B.DOMAIN_NET.get(z["net"])
        if dom is None or not any(l in ("In1.Cu", "B.Cu", "F.Cu") for l in z["layers"]):
            continue
        if "In1.Cu" not in z["layers"] and any(zz["net"] == z["net"] and "In1.Cu" in zz["layers"] for zz in b["zones"]):
            continue
        c = L.DOMAIN[dom]
        faded = focus is not None and dom != focus and not (mode == "POWER" and dom == "LOGIC")
        ax.add_patch(mp.Polygon(z["pts"], closed=True, fc=c["fill"], ec=c["edge"], lw=1.2,
                                alpha=0.35 if faded else 0.9, zorder=1))
    for f in b["footprints"]:
        if f["pads"]:
            for p in f["pads"]:
                ax.add_patch(mp.Rectangle((p["x"] - p["w"] / 2, p["y"] - p["h"] / 2), p["w"], p["h"],
                                          fc="#b8a25a" if f["side"] == "F.Cu" else "#9aa7b4", ec="none", zorder=2,
                                          alpha=0.85))
        else:
            bx0, by0, bx1, by1 = f["bbox"]
            ax.add_patch(mp.Rectangle((bx0, by0), bx1 - bx0, by1 - by0, fc="#d9d4c4", ec=L.INK2, lw=1, zorder=2))
    ax.add_patch(mp.Rectangle((x0, y0), x1 - x0, y1 - y0, fc="none", ec=L.INK, lw=2.0, zorder=5))
    # labels: a box around the matched parts, and a label under the board with a leader; labels are spread across
    # the board's width in the order of their parts, on two staggered rows so neighbors don't collide
    found = []
    for lab, rx in labels:
        hits = B.match(b, rx)
        if hits:
            bx0 = min(h["bbox"][0] for h in hits) - 1.2
            by0 = min(h["bbox"][1] for h in hits) - 1.2
            bx1 = max(h["bbox"][2] for h in hits) + 1.2
            by1 = max(h["bbox"][3] for h in hits) + 1.2
            found.append((lab, (bx0, by0, bx1, by1)))
    found.sort(key=lambda t: (t[1][0] + t[1][2]) / 2)
    n = len(found)
    for i, (lab, (bx0, by0, bx1, by1)) in enumerate(found):
        ax.add_patch(mp.Rectangle((bx0, by0), bx1 - bx0, by1 - by0, fc="none", ec=L.INK, lw=2.2, zorder=6))
        lx = vx0 + (vx1 - vx0) * (i + 0.5) / n
        ly = vy1 + (vx1 - vx0) * (0.045 if i % 2 == 0 else 0.10)
        ax.annotate(lab, xy=((bx0 + bx1) / 2, min(by1, vy1)), xytext=(lx, ly), fontsize=L.SMALL, color=L.INK,
                    ha="center", va="center", weight="semibold",
                    arrowprops=dict(arrowstyle="-", color=L.INK, lw=1.4, shrinkA=4, shrinkB=0), zorder=7)
    if box_region is not None:
        rx0, ry0, rx1, ry1 = box_region
        ax.add_patch(mp.Rectangle((rx0, ry0), rx1 - rx0, ry1 - ry0, fc="none", ec=L.INK, lw=3.0, zorder=8))
    if b["plan"]:
        ax.text((vx0 + vx1) / 2, (vy0 + vy1) / 2, "plan: layout pending", fontsize=L.BODY, color=L.INK2, ha="center",
                va="center", zorder=8, bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="none", alpha=0.8))


def s_board(scene):
    mode = scene["visual"].split(":", 1)[1]
    b = B.load()
    if b["plan"] and not DRAFT:
        raise MissingAsset(f"{scene['id']}: no KiCad board yet")
    fig = L.new(scene["title"], scene.get("tag"))
    close = find(dict(assets=[a for a in scene.get("assets", []) if "top" not in a]))
    if mode == "domains":
        ax = fig.add_axes((0.04, 0.10, 0.92, 0.72))
        draw_board(ax, b, mode="domains")
        for dom, c in L.DOMAIN.items():
            zs = [z for z in b["zones"] if B.DOMAIN_NET.get(z["net"]) == dom]
            if not zs:
                continue
            pts = np.array(max(zs, key=lambda z: len(z["pts"]))["pts"])
            cx, cy = pts[:, 0].mean(), pts[:, 1].mean()
            ax.text(cx, cy, c["label"], fontsize=L.BODY, weight="semibold", ha="center", va="center", color=L.INK,
                    zorder=9, bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=c["edge"], lw=1.5))
        return fig
    labels = PARTS.get(mode, [])
    if mode == "TP":
        labels = [("test points", r"TP\d+"), ("LEDs", r"LED")]
    if mode in ("edge", "TP") or (close is None and region(b, mode) is None):
        ax = fig.add_axes((0.05, 0.10, 0.90, 0.72))
        draw_board(ax, b, mode=mode, labels=labels)
        return fig
    reg = region(b, mode)
    ax = fig.add_axes((0.03, 0.30, 0.36, 0.50))
    draw_board(ax, b, mode=mode, box_region=reg)
    if close is not None:
        fit_image(fig, close, rect=(0.42, 0.10, 0.56, 0.72))
    else:
        ax2 = fig.add_axes((0.42, 0.10, 0.56, 0.72))
        draw_board(ax2, b, mode=mode, labels=labels, view=reg)
    return fig


def region(b, mode):
    """The board area a layout scene zooms into: its domain's ground zones, or the power-entry parts, with a margin."""
    if mode in L.DOMAIN:
        zs = [z for z in b["zones"] if B.DOMAIN_NET.get(z["net"]) == mode and "In1.Cu" in z["layers"]]
        if not zs:
            return None
        pts = np.array([p for z in zs for p in z["pts"]])
        if mode == "LOGIC":         # the logic zone is the biggest: zoom on the Pico and the watchdog instead
            hits = B.match(b, r"Pico|RaspberryPi|1G123|1G08")
            if hits:
                pts = np.array([(h["bbox"][0], h["bbox"][1]) for h in hits] + [(h["bbox"][2], h["bbox"][3]) for h in hits])
        x0, y0 = pts.min(axis=0)
        x1, y1 = pts.max(axis=0)
    elif mode == "POWER":
        hits = [h for _, rx in PARTS["POWER"] for h in B.match(b, rx)]
        if not hits:
            return None
        x0 = min(h["bbox"][0] for h in hits)
        y0 = min(h["bbox"][1] for h in hits)
        x1 = max(h["bbox"][2] for h in hits)
        y1 = max(h["bbox"][3] for h in hits)
    else:
        return None
    m = 4.0
    ox0, oy0, ox1, oy1 = b["outline"]
    x0, y0, x1, y1 = max(ox0, x0 - m), max(oy0, y0 - m), min(ox1, x1 + m), min(oy1 + 4, y1 + m)
    # keep a 16:9-ish window so the zoomed panel fills its frame
    w, h = x1 - x0, y1 - y0
    if w / h < 1.4:
        cx = (x0 + x1) / 2
        w = 1.4 * h
        x0, x1 = cx - w / 2, cx + w / 2
    return (x0, y0, x1, y1)


# ---------------------------------------------------------------- text slides
def s_bullets(scene):
    fig = L.new(scene["title"], scene.get("tag"))
    y = 0.70
    for t in scene.get("bullets", []):
        fig.text(0.08, y, "•", fontsize=L.BODY + 6, color=L.INK, va="center")
        fig.text(0.11, y, t, fontsize=L.BODY + 4, color=L.INK, va="center")
        y -= 0.13
    return fig


def s_cost(scene):
    fig = L.new(scene["title"], scene.get("tag"))
    nums = scene.get("numbers", [])
    for i, (lab, val) in enumerate(nums):
        x = 0.08 + i * (0.86 / max(len(nums), 1))
        fig.text(x, 0.62, val, fontsize=72, weight="semibold", color=L.INK, va="center")
        fig.text(x, 0.47, lab, fontsize=L.BODY, color=L.INK2, va="center")
    return fig


def draw(scene):
    v = scene["visual"]
    if v.startswith("board:"):
        return s_board(scene)
    if v.startswith("clip:"):
        return s_image(scene)
    return {"hero": s_hero, "role": s_role, "domains": s_domains, "failsafe": s_failsafe, "plot": s_image,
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
