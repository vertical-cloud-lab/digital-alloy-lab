#!/usr/bin/env python3
"""Draw the bench map for CHECKLIST.md from the routed board (issue 551).

The board prints only reference designators: no test-point names, no "RESET", no pin numbers. These two figures put
the names the checklist uses next to the real pads, at their real positions, read from
../kicad/scan-controller.kicad_pcb:

    board_map.png       the whole board, connector edge at the bottom (hold it that way)
    board_map_zoom.png  the gate logic block and the Pico's lower row, with pin numbers

usage: python3 board_map.py          (needs matplotlib)
"""
import math
import pathlib
import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt                                    # noqa: E402
from matplotlib.patches import Circle, Polygon                     # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
PCB = HERE.parent / "kicad" / "scan-controller.kicad_pcb"


# ------------------------------------------------------------------------------------------------ the board file
def sexp(text):
    tokens = re.findall(r'\(|\)|"(?:\\.|[^"\\])*"|[^\s()]+', text)
    stack = [[]]
    for t in tokens:
        if t == "(":
            stack.append([])
        elif t == ")":
            node = stack.pop()
            stack[-1].append(node)
        else:
            stack[-1].append(t[1:-1] if t.startswith('"') else t)
    return stack[0][0]


def find(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]


def board():
    root = sexp(PCB.read_text())
    parts = {}
    for fp in find(root, "footprint"):
        at = find(fp, "at")[0]
        x, y = float(at[1]), float(at[2])
        rot = float(at[3]) if len(at) > 3 else 0.0
        ref = next(p[2] for p in find(fp, "property") if p[1] == "Reference")
        a = math.radians(rot)
        pads = []
        for pd in find(fp, "pad"):
            pat = find(pd, "at")[0]
            px, py = float(pat[1]), float(pat[2])
            prot = float(pat[3]) if len(pat) > 3 else 0.0
            size = find(pd, "size")[0]
            pads.append(dict(num=pd[1], shape=pd[3], w=float(size[1]), h=float(size[2]), rot=prot,
                             x=x + px * math.cos(a) + py * math.sin(a), y=y - px * math.sin(a) + py * math.cos(a)))
        parts[ref] = dict(x=x, y=y, rot=rot, pads=pads, layer=find(fp, "layer")[0][1])
    edges = []
    for g in find(root, "gr_line") + find(root, "gr_arc"):
        if find(g, "layer")[0][1] != "Edge.Cuts":
            continue
        pts = [find(g, k)[0] for k in ("start", "mid", "end") if find(g, k)]
        edges.append([(float(p[1]), float(p[2])) for p in pts])
    return parts, edges


def pad(parts, ref, num):
    for p in parts[ref]["pads"]:
        if p["num"] == str(num):
            return p["x"], p["y"]
    raise KeyError((ref, num))


# ------------------------------------------------------------------------------------------------------ drawing
COPPER, HILITE, EDGE = "#c9c3b5", "#3b6fb6", "#222222"
TPCOL, LEDCOL, PARTCOL, WARN = "#b03a2e", "#1e8449", "#3b6fb6", "#b9770e"


def draw_pads(ax, parts, hilite=()):
    for ref, part in parts.items():
        if part["layer"] != "F.Cu":
            continue
        col = HILITE if ref in hilite else COPPER
        for p in part["pads"]:
            if p["shape"] == "circle" or (p["shape"] == "oval" and abs(p["w"] - p["h"]) < 1e-6):
                ax.add_patch(Circle((p["x"], p["y"]), p["w"] / 2, color=col, lw=0))
                continue
            a = math.radians(p["rot"])
            corners = []
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                lx, ly = sx * p["w"] / 2, sy * p["h"] / 2
                corners.append((p["x"] + lx * math.cos(a) + ly * math.sin(a), p["y"] - lx * math.sin(a) + ly * math.cos(a)))
            ax.add_patch(Polygon(corners, closed=True, color=col, lw=0))


def outlines(ax, parts):
    """The two things people look for by shape: the RESET button and the Pico module."""
    sw = parts["SW2"]
    ax.add_patch(plt.Rectangle((sw["x"] - 2.55, sw["y"] - 2.55), 5.1, 5.1, fill=False, ec=WARN, lw=1.4))
    ax.add_patch(Circle((sw["x"], sw["y"]), 1.5, fill=False, ec=WARN, lw=1.2))
    a1 = parts["A1"]
    ax.add_patch(plt.Rectangle((a1["x"] - 25.5, a1["y"] - 10.5), 51, 21, fill=False, ec=PARTCOL, lw=1.0))


def draw_edges(ax, edges):
    for e in edges:
        ax.plot([p[0] for p in e], [p[1] for p in e], color=EDGE, lw=1.6)


def label(ax, xy, text, dxy, color, size=9, weight="normal"):
    x, y = xy
    ax.annotate(text, xy=(x, y), xytext=(x + dxy[0], y + dxy[1]), fontsize=size, color=color, weight=weight,
                ha="center", va="center", arrowprops=dict(arrowstyle="-", color=color, lw=0.8, shrinkA=0, shrinkB=1.5),
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec=color, lw=0.6))


def setup(ax, xlim, ylim):
    ax.set_xlim(*xlim)
    ax.set_ylim(ylim[1], ylim[0])                              # KiCad's y points down: connector edge at the bottom
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)


# --------------------------------------------------------------------------------------------- figure 1: board
def whole_board(parts, edges):
    fig, ax = plt.subplots(figsize=(17, 11))
    draw_pads(ax, parts, hilite=("U10", "U12", "U13", "U20", "U27", "U41", "U42", "U50", "U51", "U52", "U55",
                                 "U56", "U57"))
    draw_edges(ax, edges)
    outlines(ax, parts)
    setup(ax, (-14, 182), (-10, 123))

    tps = {  # test point: label, label offset (mm)
        "TP3": ("TP3 GND", (7, 6)), "TP2": ("TP2 5V", (-11, 5)), "TP18": ("TP18 3.3V", (5, -8)),
        "TP11": ("TP11 SYNC", (-14, -4)), "TP14": ("TP14 WD_HB", (-14, 0)), "TP16": ("TP16 GATE_REQ", (12, -9)),
        "TP15": ("TP15 ARM", (-3, -10)), "TP19": ("TP19 GATE (logic)", (17, 2)),
        "TP20": ("TP20 PERMIT", (14, -1)), "TP22": ("TP22 HOST", (-30, 11)),
        "TP30": ("TP30 3.3V HEAD", (-8, 9)), "TP31": ("TP31 0V HEAD", (-5, 12)),
        "TP40": ("TP40 12V LASER", (-16, -1.5)), "TP41": ("TP41 5V LASER", (-16, 4)),
        "TP44": ("TP44 GATE OUT", (-16, 6)), "TP43": ("TP43: not the gate", (12, -8)),
        "TP45": ("TP45 0V LASER", (4, 21)),
    }
    for ref, (text, d) in tps.items():
        label(ax, pad(parts, ref, 1), text, d, TPCOL, size=8.5, weight="bold" if ref in ("TP44", "TP45") else "normal")

    leds = {
        "D4": ("D4 PWR", (0, -8)), "D5": ("D5 GATE (red)", (13, 6)), "D6": ("D6 ARMED (yellow)", (-8, -9)),
        "D7": ("D7 HEAD PWR (dim)", (-16, 2)), "D8": ("D8 LASER PWR", (12, 5)),
        "D9": ("D9 GATE_L (red)", (-17, 2)), "D60": ("D60 O2+VALVE (dim)", (-32, -9)),
        "D61": ("D61 HOST (dim)", (-28, 12)), "D62": ("D62 PERMIT", (12, -3.5)),
        "D41": ("D41-D43: J4-1..3 have 24 V", (-7, 12)),
    }
    for ref, (text, d) in leds.items():
        p = parts[ref]
        label(ax, (p["x"], p["y"]), text, d, LEDCOL, size=8.5)

    other = {
        "SW2": ("SW2 = RESET button", (-32, 3)), "J9": ("J9: never clip a probe here", (-33, -12)),
        "JP2": ("JP2: no cap", (16, -13.25)), "JP1": ("JP1: no cap", (12, 9)),
    }
    for ref, (text, d) in other.items():
        p = parts[ref]
        label(ax, (p["x"], p["y"]), text, d, WARN, size=8.5, weight="bold" if ref in ("SW2", "J9") else "normal")

    # connectors, pin by pin, in rows below the board edge
    for ref, num, text, x, y, bold in (("J3", 1, "J3-1 GATE+", 88, 107, True), ("J3", 2, "J3-2 GATE-", 99, 113, True),
                                       ("J4", 1, "J4-1 S1", 119, 107, False), ("J4", 2, "J4-2 S2", 124, 113, False),
                                       ("J4", 3, "J4-3 S3", 130, 107, False),
                                       ("J4", 4, "J4-4 beat, 3.3 V ONLY", 133, 119, True),
                                       ("J4", 5, "J4-5 0V", 140, 113, False),
                                       ("J1", 1, "J1-1 +24V", 149, 107, True), ("J1", 2, "J1-2 0V", 160, 113, True)):
        x0, y0 = pad(parts, ref, num)
        label(ax, (x0, y0), text, (x - x0, y - y0), EDGE, size=8.5, weight="bold" if bold else "normal")
    ax.text(25, 108, "J2 (DB-25 to the scan head): unplugged", ha="center", fontsize=8.5)

    # the Pico: pin numbering and the pins the checklist names
    for num, d in ((1, (6, -6)), (20, (-5, -6)), (21, (-4, -4)), (40, (6, 6))):
        label(ax, pad(parts, "A1", num), "pin %d" % num, d, PARTCOL, size=8)
    ax.text(139.2, 15.6, "Pico 2 (A1). BOOTSEL: the white button\non the Pico, near its USB end", ha="center",
            va="center", fontsize=8.5, color=PARTCOL)
    label(ax, pad(parts, "A1", 30), "pin 30 RUN", (3, 9), WARN, size=8.5, weight="bold")
    ax.text(172, 15.5, "USB\n→", ha="center", va="center", fontsize=9, color=PARTCOL)

    # the inspected chips (names only; the zoom figure has their pins)
    for ref, d in (("U20", (-8, -2)), ("U27", (-9, -4)), ("U41", (-4, 10)), ("U42", (4, 10))):
        p = parts[ref]
        label(ax, (p["x"], p["y"]), ref, d, PARTCOL, size=8.5)
    ax.add_patch(plt.Rectangle((52.5, 6.5), 50, 36.5, fill=False, ec=PARTCOL, lw=1.0, ls="--"))
    ax.text(0, -5, "Dashed box: the gate logic block, enlarged in board_map_zoom.png", ha="left", va="center", fontsize=8.5,
            color=PARTCOL)

    ax.set_title("FT-1 scan controller rev A: where things are (top side; connector edge toward you).  "
                 "Red = test points, green = LEDs, blue = chips to inspect", fontsize=11)
    fig.tight_layout()
    fig.savefig(HERE / "board_map.png", dpi=110)
    plt.close(fig)


# ---------------------------------------------------------------------------------------------- figure 2: zoom
def zoom(parts, edges):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(17, 8.6), gridspec_kw=dict(width_ratios=[1.45, 1]))
    chips = ("U10", "U11", "U12", "U13", "U50", "U51", "U52", "U53", "U54", "U55", "U56", "U57")
    for ax in (a1, a2):
        draw_pads(ax, parts, hilite=chips + ("C60", "C61", "C71", "R60", "R61", "R67", "R51", "R52", "R53"))
        draw_edges(ax, edges)
        outlines(ax, parts)

    # (a) the gate logic block
    setup(a1, (53, 108), (7, 45))
    for ref in chips:
        part = parts[ref]
        n = len(part["pads"])
        for p in part["pads"]:
            dx = -0.85 if p["x"] < part["x"] else 0.85
            a1.text(p["x"] + dx, p["y"], p["num"], fontsize=7.5, ha="center", va="center", color=PARTCOL)
        a1.text(part["x"], part["y"] - (2.3 if n == 8 else 2.2), ref, fontsize=10, ha="center", va="center",
                weight="bold", color=PARTCOL)
    for ref, d in (("C60", (0, 2.4)), ("C61", (0, 2.4)), ("C71", (0, 2.2)), ("R60", (0, -1.7)),
                   ("R61", (0.1, 1.9)), ("R67", (-2.6, 0))):
        p = parts[ref]
        a1.text(p["x"] + d[0], p["y"] + d[1], ref, fontsize=9, ha="center", va="center", color=PARTCOL)
    for ref, text, d in (("TP11", "TP11", (-2.6, 0)), ("TP14", "TP14", (-2.6, 0)), ("TP15", "TP15 ARM", (-1, 2.6)),
                         ("TP16", "TP16 GATE_REQ", (4.6, -1.6)), ("TP17", "TP17", (3.0, 1.3)),
                         ("TP18", "TP18 +3.3 V", (4.0, -1.5)), ("TP19", "TP19 gate", (3.8, 1.8)),
                         ("TP20", "TP20 PERMIT", (4.8, -1.4)), ("TP21", "TP21", (2.7, -1.2)),
                         ("TP22", "TP22", (-2.7, 0.8))):
        label(a1, pad(parts, ref, 1), text, d, TPCOL, size=8.5)
    for ref, text, d in (("D5", "D5 GATE", (4.5, 1.6)), ("D6", "D6 ARMED", (-4.5, -1.2)),
                         ("D60", "D60", (-1.0, -2.0)), ("D61", "D61", (-3.0, 0.6)), ("D62", "D62 PERMIT", (4.8, 1.4))):
        p = parts[ref]
        label(a1, (p["x"], p["y"]), text, d, LEDCOL, size=8.5)
    for ref, text, d in (("SW2", "SW2 RESET", (0, -3.6)), ("J9", "J9: no probes", (-0.5, 4.3)),
                         ("JP2", "JP2: open", (-1.0, -2.4))):
        p = parts[ref]
        label(a1, (p["x"], p["y"]), text, d, WARN, size=8.5, weight="bold" if ref == "SW2" else "normal")
    a1.set_title("Gate logic block. Pin 1 of every chip here is at its top left (small printed triangle);\n"
                 "pins run down the left side and back up the right side", fontsize=10.5)

    # (b) the Pico's lower row and R51-R53, for sections A and B
    setup(a2, (126, 158), (19, 33))
    for num in range(26, 35):
        x, y = pad(parts, "A1", num)
        a2.text(x, y - 2.6, str(num), fontsize=9, ha="center", va="center", color=PARTCOL, weight="bold")
    names = {28: "GND", 29: "IN1", 30: "RUN", 31: "IN2", 32: "IN3", 33: "GND", 26: "", 27: "", 34: "IN4"}
    for num, name in names.items():
        if name:
            x, y = pad(parts, "A1", num)
            a2.text(x, y - 4.0, name, fontsize=8, ha="center", va="center", color=PARTCOL)
    for ref in ("R51", "R52", "R53"):
        p = parts[ref]
        a2.text(p["x"], p["y"] + 1.7, ref, fontsize=9.5, ha="center", va="center", color=PARTCOL, weight="bold")
    for ref, d in (("R51", (0.0, 2.7)), ("R52", (0.0, 2.7)), ("R53", (0.0, 2.9))):
        x, y = pad(parts, ref, 2)
        label(a2, (x, y), "%s end 2" % ref, (d[0] + 2.5, d[1]), PARTCOL, size=8)
    label(a2, pad(parts, "TP3", 1), "TP3 GND", (-3.5, -2.2), TPCOL, size=8.5)
    label(a2, pad(parts, "TP1", 1), "TP1 +24 V", (0, -2.4), TPCOL, size=8.5)
    a2.text(142, 32.2, "Pico 2 lower row (pins 21-40), seen from above. USB to the right →", ha="center",
            fontsize=9, color=PARTCOL)
    a2.set_title("Pico pins 28-32 and R51-R53\n(sections A and B; step 11 uses pin 30, RUN)", fontsize=10.5)

    fig.tight_layout()
    fig.savefig(HERE / "board_map_zoom.png", dpi=110)
    plt.close(fig)


if __name__ == "__main__":
    p, e = board()
    whole_board(p, e)
    zoom(p, e)
    print("wrote board_map.png and board_map_zoom.png")
