"""Chapter 4's stills: wiring and gas diagrams drawn at 1300 x 880 (1840 x 880 for full width), and crops of the
repo's CAD renders. Dark background, large type, per ../SPEC.md.

    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch4/make_assets.py

Every label is copied from a repo file: the gland positions from cad/ft_electrical.py (GLANDS), the rails from the
same file, the safety chain and the ladders from control/README.md §2.1 and control/io-list.csv, and the gas path
from cad/vendor/gas-vacuum/PID.md. The diagrams are schematic, not to scale (except the gland map).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
OUT = HERE / "assets"
IMG = ROOT / "desktop-lpbf/fast-track/img"

BG, BOX, EDGE, FG, DIM = "#0d1117", "#161b22", "#30363d", "#e6edf3", "#8b949e"
BLUE, GREEN, AMBER, RED = "#58a6ff", "#3fb950", "#d29922", "#f85149"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
_F: dict = {}


def font(size, bold=False):
    k = (size, bold)
    if k not in _F:
        _F[k] = ImageFont.truetype(FONTB if bold else FONT, size)
    return _F[k]


def canvas(w=1300, h=880):
    im = Image.new("RGB", (w, h), BG)
    return im, ImageDraw.Draw(im)


def text_c(d, xy, s, size=28, fill=FG, bold=False, anchor="mm"):
    d.multiline_text(xy, s, font=font(size, bold), fill=fill, anchor=anchor, align="center", spacing=4)


def box(d, x0, y0, x1, y1, s, size=28, edge=EDGE, fill=BOX, fg=FG, bold=False, width=3):
    d.rounded_rectangle((x0, y0, x1, y1), radius=10, fill=fill, outline=edge, width=width)
    text_c(d, ((x0 + x1) / 2, (y0 + y1) / 2), s, size, fg, bold)


def line(d, pts, fill=DIM, width=4):
    d.line(pts, fill=fill, width=width, joint="curve")


def arrow(d, p0, p1, fill=DIM, width=4, head=14):
    import math
    d.line((p0, p1), fill=fill, width=width)
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    a1, a2 = ang + 2.6, ang - 2.6
    d.polygon([p1, (p1[0] + head * math.cos(a1), p1[1] + head * math.sin(a1)),
               (p1[0] + head * math.cos(a2), p1[1] + head * math.sin(a2))], fill=fill)


def title(d, s, w=1300):
    text_c(d, (w / 2, 42), s, 34, FG, True)


# ------------------------------------------------------------------------------------------------ glands
def glands():
    src = (ROOT / "desktop-lpbf/fast-track/cad/ft_electrical.py").read_text()
    blk = src[src.index("GLANDS = {"):]
    blk = blk[:blk.index("\n}\n")]
    g = {m[0]: (float(m[1]), float(m[2]), m[3]) for m in
         re.findall(r'"(\w+)": \("bottom", \(([\d.]+), ([\d.]+)\), "(M\d+)"\)', blk)}
    assert len(g) == 11, g
    names = {"pm15": "±15 V to the head", "block": "well-block cable", "heater": "heater harness",
             "fan": "fan", "interlock": "laser interlock", "stack": "stack light", "station": "interlock station",
             "eth": "Ethernet to the PC", "mains": "mains cord", "tc_ch0": "TC ch0 (window ring)",
             "tc_ch1": "TC ch1 (beam tube)"}
    im, d = canvas()
    title(d, "Cabinet bottom: 11 glands (cad/ft_electrical.py, to scale)")
    W_MM, D_MM = 609.6, 203.2                       # 24 x 8 in. cabinet
    k = 1180 / W_MM
    x0, y0 = 60, 110
    d.rectangle((x0, y0, x0 + W_MM * k, y0 + D_MM * k), fill=BOX, outline=EDGE, width=4)
    text_c(d, (x0 + 8, y0 + D_MM * k + 26), "hinge side", 24, DIM, anchor="lm")
    text_c(d, (x0 + W_MM * k - 8, y0 - 18), "back wall along this edge", 24, DIM, anchor="rm")
    order = sorted(g, key=lambda n: (g[n][0], g[n][1]))
    dia = {"M16": 16.5, "M20": 20.5, "M25": 25.5}
    col = {"M16": BLUE, "M20": GREEN, "M25": AMBER}
    for i, n in enumerate(order, 1):
        u, w, t = g[n]
        cx, cy = x0 + u * k, y0 + w * k
        r = dia[t] * k / 2
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col[t], width=4)
        text_c(d, (cx, cy), str(i), 22, FG, True)
    # legend, two columns
    ly = y0 + D_MM * k + 70
    for i, n in enumerate(order, 1):
        u, w, t = g[n]
        cx = 60 if i <= 6 else 680
        cy = ly + ((i - 1) % 6) * 58
        d.ellipse((cx, cy - 18, cx + 36, cy + 18), outline=col[t], width=4)
        text_c(d, (cx + 18, cy), str(i), 20, FG, True)
        text_c(d, (cx + 52, cy), f"{t}  {names[n]}", 28, FG, anchor="lm")
    im.save(OUT / "glands.png")


# ------------------------------------------------------------------------------------------------ cabinet map
def cabinet_map():
    im, d = canvas()
    title(d, "Back panel, rails A to D (cad/ft_electrical.py; not to scale)")
    rails = [
        ("A", ["Q1\n20 A", "Q2\n6 A", "Q3\n6 A", "Q4\n10 A", "24 V\n10 A", "+15 V", "−15 V", "5 V\nPi"]),
        ("B", ["safety\nrelay", "K3", "K4", "8 out\nrelays", "8 logic\nmodules", "opto\n16 in", "Pi\nnode", "USB\nRS-485"]),
        ("C", ["K1", "K2", "SSR 1", "SSR 2", "48 field terminals"]),
        ("D", ["mains\nL, N", "PE × 4", "DC dist.\n16 blocks", "12 V\nconv."]),
    ]
    y = 100
    for r, (name, devs) in enumerate(rails):
        y0 = 110 + r * 185
        d.rectangle((40, y0 + 150, 1260, y0 + 172), fill="#21262d")          # duct below the rail
        text_c(d, (70, y0 + 70), name, 56, BLUE, True)
        x = 120
        widths = [1 if len(s) < 14 else 3 for s in devs]
        unit = (1250 - 120 - 10 * (len(devs) - 1)) / sum(widths)
        for s, wt in zip(devs, widths):
            w = unit * wt
            box(d, x, y0 + 10, x + w, y0 + 135, s, 26)
            x += w + 10
    text_c(d, (650, 860), "gray bands: slotted duct · heater supply hangs under rail C · door: 2 controllers + limit",
           24, DIM)
    im.save(OUT / "cabinet-map.png")


# ------------------------------------------------------------------------------------------------ safety chain
def safety_chain():
    im, d = canvas()
    title(d, "The safety chain (control README §2.1, io-list S-01..S-13)")
    devs = ["E-stop", "lid", "beam\ntube", "key", "75 °C\ntube", "75 °C\nwindow"]
    for ch, y in ((1, 150), (2, 330)):
        text_c(d, (40, y - 40), f"channel {ch}: one contact of each, in series", 26, DIM, anchor="lm")
        x = 40
        line(d, [(40, y + 45), (1010, y + 45)], DIM, 4)
        for s in devs:
            box(d, x, y, x + 140, y + 90, s, 26)
            x += 160
        text_c(d, (1000, y + 20), f"T{ch}1-T{ch}2", 24, AMBER, anchor="rm")
    box(d, 1030, 120, 1260, 440, "safety\nrelay\n\nG9SE-201", 30, BLUE, bold=True)
    box(d, 40, 480, 400, 560, "RESET, blue\nT31-T32, ≥ 250 ms", 26)
    arrow(d, (400, 520), (1030, 420), DIM)
    # outputs
    box(d, 560, 640, 1260, 730, "laser loop 1: 13-14 → pins 1-4\nlaser loop 2: 23-24 → pins 2-3", 26, RED)
    arrow(d, (1145, 440), (1145, 640), RED, 5)
    box(d, 40, 640, 520, 730, "X1 status → Pi pin 14\nand K3's coil", 26, GREEN)
    arrow(d, (1060, 440), (400, 640), GREEN, 4)
    box(d, 40, 770, 1260, 850, "K3 drops → its NC contact pulls the scan card's /STOP to ground", 26, EDGE)
    im.save(OUT / "safety-chain.png")


# ------------------------------------------------------------------------------------------------ ladders
def rung(d, y, items, colors=None, x0=60, x1=1240):
    line(d, [(x0, y), (x1, y)], DIM, 4)
    n = len(items)
    seg = (x1 - x0) / n
    for i, s in enumerate(items):
        cx = x0 + seg * (i + 0.5)
        w = min(seg - 24, 330)
        c = (colors or {}).get(i, EDGE)
        box(d, cx - w / 2, y - 42, cx + w / 2, y + 42, s, 24, c)


def heater_ladder():
    im, d = canvas()
    title(d, "Heaters: K1, K2 and the SSRs (control README §2.1, io-list T-)")
    text_c(d, (60, 110), "24 V heater supply (FT-0: 14.6 A; FT-1: 27 A)", 26, DIM, anchor="lm")
    rung(d, 200, ["fuse F1\n15 A ?", "K1 main", "K2 main", "SSR 1", "plate heaters\nT3: 4 × 50 W"], {0: RED})
    line(d, [(60, 200), (60, 330)], DIM, 4)
    line(d, [(680, 200), (680, 330)], DIM, 4)
    rung(d, 330, ["SSR 2", "well-block heaters\n4 × 50 W"], x0=680)
    text_c(d, (60, 440), "24 V control", 26, DIM, anchor="lm")
    rung(d, 520, ["E-stop\n3rd contact", "HEAT_EN relay\nPi pin 25", "K1 coil"], {2: BLUE})
    rung(d, 650, ["limit controller relay\n240 °C, latching", "K2 coil"], {1: BLUE})
    text_c(d, (650, 760), "zone controllers' pulse outputs drive SSR 1 and SSR 2", 26, DIM)
    text_c(d, (650, 820), "F1: drawn for FT-0's 2 + 2 heaters; T3's 8 heaters draw 16.7 A", 26, RED)
    im.save(OUT / "heater-ladder.png")


def gas_ladder():
    im, d = canvas()
    title(d, "Gas valves and K4 (control README §2.1, io-list G-)")
    text_c(d, (60, 110), "24 V control", 26, DIM, anchor="lm")
    rung(d, 190, ["room O2 monitor\nalarm relay (NC)\nopens ≤ 19.5 %", "K4 coil"], {1: BLUE})
    rung(d, 330, ["K4 contact", "ARGON relay\nPi pin 17", "G-01 main valve"], {0: BLUE, 2: GREEN})
    rung(d, 450, ["K4 contact", "ARGON_LOW relay\nPi pin 27", "G-02 low flow"], {0: BLUE, 2: GREEN})
    rung(d, 570, ["VENT relay\nPi pin 22", "G-03 vent\n(plate < 60 °C)"], {1: GREEN})
    rung(d, 690, ["TRACE relay\nPi pin 23", "G-04 trace cell\n(only < 1.5 % O2)"], {1: GREEN})
    text_c(d, (650, 810), "all valves normally closed: every relay off = argon off", 26, DIM)
    im.save(OUT / "gas-ladder.png")


# ------------------------------------------------------------------------------------------------ gas P&ID
def gas_pid():
    im, d = canvas(1840, 880)
    title(d, "The gas path, FT-1 (cad/vendor/gas-vacuum/PID.md; schematic)", 1840)
    top = [("2 cylinders\nsize 300", EDGE), ("header +\npigtails", EDGE), ("regulator\n30 psig", AMBER),
           ("hose\n12.5 ft", EDGE), ("flowmeter\n40-400 SCFH", EDGE), ("G-01 main", GREEN),
           ("tee", EDGE), ("left-wall\nbulkhead", EDGE)]
    x, y = 30, 130
    w, h, gapx = 190, 100, 38
    pos = []
    for s, c in top:
        box(d, x, y, x + w, y + h, s, 24, c)
        pos.append((x, y))
        x += w + gapx
    for i in range(len(pos) - 1):
        arrow(d, (pos[i][0] + w, y + h / 2), (pos[i + 1][0], y + h / 2), DIM, 4, 12)
    # low-flow branch under the main valve
    xm = pos[4][0] + w
    box(d, pos[5][0], 270, pos[5][0] + w, 370, "needle +\nG-02 low", 24, GREEN)
    line(d, [(xm + 10, y + h / 2), (xm + 10, 320), (pos[5][0], 320)], DIM, 4)
    line(d, [(pos[5][0] + w, 320), (pos[6][0] + w / 2, 320), (pos[6][0] + w / 2, y + h)], DIM, 4)
    box(d, pos[6][0], 400, pos[6][0] + w, 500, "G-03 vent\n+ breather", 24, GREEN)
    line(d, [(pos[6][0] + w / 2, 400), (pos[6][0] + w / 2, 330)], DIM, 4)
    text_c(d, (pos[5][0] + w / 2, 105), "move ahead of the meter (FLOW.md)", 22, AMBER)
    # box
    bx = pos[7][0]
    box(d, bx, 300, bx + w + 120, 560, "BOX\nnozzle → bed\n→ collector", 28, BLUE, bold=True)
    line(d, [(bx + w / 2, y + h), (bx + w / 2, 300)], DIM, 4)
    # exhaust row, right to left
    bot = [("right + back\nbulkheads", EDGE), ("3/4 in.\nunion tee", EDGE), ("check valve\n0.1 psi", EDGE),
           ("HEPA", EDGE), ("exhaust O2\nmonitor", GREEN), ("building\nexhaust: ch 5", RED)]
    x = bx
    y2 = 680
    prev = None
    for s, c in bot:
        box(d, x, y2, x + w, y2 + h, s, 24, c)
        if prev is not None:
            arrow(d, (prev, y2 + h / 2), (x + w, y2 + h / 2), DIM, 4, 12)
        prev = x
        x -= w + gapx
    arrow(d, (bx + w / 2, 560), (bx + w / 2, y2), DIM, 4, 12)
    # trace line from the check valve
    cvx = bx - 2 * (w + gapx)
    box(d, cvx - 60, 470, cvx + w - 60, 570, "G-04 trace\ncell valve", 24, GREEN)
    box(d, cvx - 60 - w - gapx, 470, cvx - 60 - gapx, 570, "trace O2\nanalyzer", 24, EDGE)
    line(d, [(cvx + w / 2, y2), (cvx + w / 2, 570)], AMBER, 4)
    arrow(d, (cvx - 60, 520), (cvx - 60 - gapx, 520), AMBER, 4, 12)
    text_c(d, (40, 560), "room O2 monitor → K4 cuts G-01, G-02", 24, BLUE, anchor="lm")
    text_c(d, (40, 610), "1/4 in. PTFE trace line from the check valve's tap", 24, AMBER, anchor="lm")
    im.save(OUT / "gas-pid.png")


# ------------------------------------------------------------------------------------------------ crops
def crop_half(src, dst, side="right", box_=None):
    im = Image.open(IMG / src).convert("RGB")
    w, h = im.size
    if box_:
        im = im.crop(box_)
    elif side == "right":
        im = im.crop((w // 2, 0, w, h))
    else:
        im = im.crop((0, 0, w // 2, h))
    im.save(OUT / dst, quality=88)


def crops():
    crop_half("electrical/station.png", "station.jpg", "right")
    crop_half("gas-vacuum/before-after-supply-ft-0.png", "supply-ft0.jpg", "right")
    crop_half("gas-vacuum/before-after-supply-ft-1.png", "supply-ft1.jpg", "right")
    crop_half("gas-vacuum/before-after-exhaust-ft-1.png", "exhaust-ft1.jpg", "right")
    crop_half("gas-vacuum/before-after-box-ft-1.png", "box-ft1.jpg", "right")
    crop_half("gas-vacuum/before-after-panel-ft-1.png", "panel-ft1.jpg", "right")
    crop_half("electrical/cabinet-panel.png", "panel.jpg", box_=(0, 120, 1200, 1148))


def main():
    OUT.mkdir(exist_ok=True)
    sys.path.insert(0, str(HERE.parent))
    try:
        from es import heavy_slot
    except Exception:                                       # es.py missing: these stills are light anyway
        from contextlib import nullcontext as heavy_slot
    with heavy_slot("ch4 stills"):
        glands()
        cabinet_map()
        safety_chain()
        heater_ladder()
        gas_ladder()
        gas_pid()
        crops()
    for p in sorted(OUT.iterdir()):
        print(p.name, Image.open(p).size, p.stat().st_size // 1024, "kB")


if __name__ == "__main__":
    main()
