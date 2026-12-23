"""Chapter 4's stills, v2 (issue 476, 2026-12-18): wiring and gas, drawn at 1300 x 880 (1840 x 880 full width).

    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch4/make_assets.py

What it makes, and from what:
- the drawings of open PR 506 (wiring/drawings/*.png: the back panel, the cabinet's gland walls, the gas panel plate
  and its brackets, the door top, the box relief, the stack-light plate, the switch mounts), framed on the dark
  background with their titles;
- crops of open PR 500's ladder and power single-line (control/diagrams/), and of the base's piston and hopper board
  block diagram and schematic (control/custom-pcbs/img/);
- diagrams drawn here: the cabinet's rails as PR 506 changes them, the safety chain (PR 506's core maps), the argon
  line as PR 506's GAS.md §1 re-plumbs it, the module ID (PR 562's modules.py), the control layers (custom-control);
- charts from the numbers in the files: PR 506's gas-calc.json (orifice, relief window, purge split, decay test),
  PR 506's wire list, PR 500's F1 table, the base's argon options (analysis/out/argon/options.md).
Every label is read from those files. The diagrams are schematic, not to scale.
"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
OUT = HERE / "assets"
FT = ROOT / "desktop-lpbf/fast-track"
IMG = FT / "img"
sys.path.insert(0, str(HERE.parent))
import es  # noqa: E402

BG, BOX, EDGE, FG, DIM = "#0d1117", "#161b22", "#30363d", "#e6edf3", "#8b949e"
BLUE, GREEN, AMBER, RED, VIOLET = "#58a6ff", "#3fb950", "#d29922", "#f85149", "#c862c9"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
_F: dict = {}

W506 = "desktop-lpbf/fast-track/wiring"


def p506(rel):
    return es.pr_file(506, f"{W506}/{rel}")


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


def title(d, s, w=1300, y=40, size=34):
    text_c(d, (w / 2, y), s, size, FG, True)


def fitted(src: Image.Image, bw, bh):
    k = min(bw / src.width, bh / src.height)
    return src.resize((max(1, int(src.width * k)), max(1, int(src.height * k))), Image.LANCZOS)


# ------------------------------------------------------------------------------------------------ framing
def frame(srcs, dst, head, sub="", labels=None, w=1300, h=880, crop=None):
    """One or more drawings (white paper) side by side on the dark card, with a title and a source line."""
    im, d = canvas(w, h)
    title(d, head, w)
    if sub:
        text_c(d, (w / 2, h - 26), sub, 22, DIM)
    top, bot = 80, h - (56 if sub else 16)
    n = len(srcs)
    gap = 16
    cw = (w - 30 - gap * (n - 1)) / n
    lab_h = 36 if labels else 0
    x = 15
    for i, s in enumerate(srcs):
        src = Image.open(s).convert("RGB")
        if crop and crop[i]:
            src = src.crop(crop[i])
        f = fitted(src, cw, bot - top - lab_h)
        px = int(x + (cw - f.width) / 2)
        py = int(top + lab_h + (bot - top - lab_h - f.height) / 2)
        im.paste(f, (px, py))
        if labels:
            text_c(d, (x + cw / 2, top + 14), labels[i], 24, AMBER, True)
        x += cw + gap
    im.save(OUT / dst)


def drawings():
    dr = lambda n: p506(f"drawings/{n}.png")  # noqa: E731
    frame([dr("back-panel")], "d-back-panel.png", "Back panel: 43 holes, drill and tap (PR 506)",
          "wiring/drawings/back-panel (open PR 506): 22 rail screws, 16 duct screws, 4 supply mounts, PE stud")
    frame([dr("cabinet-bottom"), dr("cabinet-right-side")], "d-glands.png",
          "Gland holes: the bottom and the right side (PR 506)",
          "wiring/drawings/cabinet-bottom and cabinet-right-side (open PR 506)", labels=["bottom", "right side (new)"])
    frame([dr("gas-panel-plate")], "d-gas-panel.png", "The gas panel plate, re-plumbed (PR 506)",
          "wiring/drawings/gas-panel-plate (open PR 506): 1/4 in. 6061 plate, G-01 and the flow cap ahead of the meter")
    frame([dr(f"gas-bracket-B{i}") for i in range(1, 6)], "d-gas-brackets.png",
          "Five brackets for the gas panel (PR 506)", "wiring/drawings/gas-bracket-B1 to B5 (open PR 506)",
          labels=["B1 orifice", "B2 G-01", "B3 G-02", "B4 needle", "B5 G-03"])
    frame([dr("door-top")], "d-door-top.png", "The door's top: relief and purge vent (PR 506)",
          "wiring/drawings/door-top (open PR 506)")
    frame([dr("relief-body"), dr("relief-pallet"), dr("relief-cap")], "d-relief.png",
          "The box relief: body, pallet and cap (PR 506)", "wiring/drawings/relief-* (open PR 506)",
          labels=["body, 6061", "pallet, 304", "cap and guide"])
    frame([dr("stack-light-plate")], "d-stack-plate.png", "The stack-light plate on the gantry post (PR 506)",
          "wiring/drawings/stack-light-plate (open PR 506)")
    frame([dr("tube-switch-bracket"), dr("tube-switch-key-arm")], "d-tube-switch.png",
          "Beam-tube switches: bracket and key arm (PR 506)", "wiring/drawings/tube-switch-* (open PR 506)",
          labels=["bracket: two D4NS-4CF", "key arm, one per half-shell"])
    frame([dr("lid-switch-wall-holes"), dr("lid-switch-key-bracket")], "d-lid-switch.png",
          "Lid switch: wall holes and key bracket (PR 506)", "wiring/drawings/lid-switch-* (open PR 506)",
          labels=["box front wall", "key bracket on the door"])
    frame([dr("ts-window-ring"), dr("ts-saddle-tube")], "d-temp-switch.png",
          "75 °C switches: window ring and beam tube (PR 506)", "wiring/drawings/ts-* (open PR 506)",
          labels=["window ring: two M3 taps", "saddle on the beam tube"])


def crop_half(src, dst):
    """The right half (the "after") of one of the repo's before/after CAD renders."""
    im = Image.open(IMG / src).convert("RGB")
    im.crop((im.width // 2, 0, im.width, im.height)).save(OUT / dst, quality=88)


def crops():
    crop_half("gas-vacuum/before-after-supply-ft-1.png", "supply-ft1.jpg")
    crop_half("gas-vacuum/before-after-exhaust-ft-1.png", "exhaust-ft1.jpg")
    crop_half("gas-vacuum/before-after-panel-ft-1.png", "panel-ft1.jpg")
    lad = es.pr_file(500, "desktop-lpbf/fast-track/control/diagrams/interlock-ladder.png")
    frame([lad], "pr500-ladder-chain.png", "24 V ladder: the laser safety chain (PR 500)",
          "control/diagrams/interlock-ladder (open PR 500)", crop=[(0, 0, 2024, 1260)])
    frame([lad], "pr500-ladder-heat.png", "24 V ladder: heaters and gas (PR 500)",
          "control/diagrams/interlock-ladder (open PR 500)", crop=[(0, 1250, 2024, 2600)])
    psl = es.pr_file(500, "desktop-lpbf/fast-track/control/diagrams/power-single-line.png")
    frame([psl], "pr500-power.png", "FT-1's power: the room's circuits to every load (PR 500)",
          "control/diagrams/power-single-line (open PR 500)", w=1840, crop=[(0, 0, 1960, 1051)])
    phb = FT / "control/custom-pcbs/img/phb-block.png"
    frame([phb], "phb-block-left.png", "Piston and hopper board: the logic side",
          "control/custom-pcbs/img/phb-block (issue 552, PR 554 merged)", crop=[(0, 0, 2250, 1238)])
    frame([phb], "phb-block-right.png", "Piston and hopper board: the field side",
          "control/custom-pcbs/img/phb-block (issue 552, PR 554 merged)", crop=[(2050, 0, 4387, 1238)])
    sch = FT / "control/custom-pcbs/img/phb-schematic-2.png"
    frame([sch], "phb-sch-logic.png", "Piston and hopper board: the Pico 2 and its interfaces",
          "control/custom-pcbs/img/phb-schematic-2 (draft, no KiCad yet)", crop=[(0, 0, 1700, 900)])


# ------------------------------------------------------------------------------------------------ cabinet map
def cabinet_map():
    """Rails A to D as ft_electrical draws them, with PR 506's changes (README §2.2, §4.1-4.2)."""
    rd = p506("README.md").read_text()
    free = dict(re.findall(r"^\| ([ABCD]) \| ([\d.]+ mm|none) \|", rd, re.M))
    assert set(free) == set("ABCD"), free
    im, d = canvas()
    title(d, "Back panel, rails A to D (ft_electrical, as PR 506 changes it)")
    rails = [
        ("A", ["Q1\n15 A", "Q2\n6 A", "Q3\n6 A", "Q4\n10 A", "G1 24 V\ncontrol", "G2, G3\n±15 V", "G4 5 V\nPi",
               "U11\nRS-485"], {7: AMBER}),
        ("B", ["A1\nG9SE", "K3\nK4", "KA1-8\nrelays", "U1-8\nMOS", "U10 opto\n12 in", "A2\nPi node", "X5\nGPIO",
               "X4\n32 term."], {4: AMBER, 6: AMBER, 7: AMBER}),
        ("C", ["K1", "K2", "SSR 1", "SSR 2", "F1\n20 A", "X3 field terminals"], {4: RED}),
        ("D", ["X1 mains\nL, N", "PE", "X2 DC\ndistribution", "12 V\nconv."], {}),
    ]
    for r, (name, devs, col) in enumerate(rails):
        y0 = 100 + r * 180
        d.rectangle((40, y0 + 148, 1260, y0 + 166), fill="#21262d")
        text_c(d, (70, y0 + 62), name, 56, BLUE, True)
        text_c(d, (70, y0 + 120), f"{free[name]} free" if free[name] != "none" else "full", 18, DIM)
        x = 120
        widths = [1 if len(s) < 14 else 2.6 for s in devs]
        unit = (1250 - 120 - 10 * (len(devs) - 1)) / sum(widths)
        for i, (s, wt) in enumerate(zip(devs, widths)):
            w = unit * wt
            box(d, x, y0 + 10, x + w, y0 + 132, s, 24, col.get(i, EDGE))
            x += w + 10
    text_c(d, (650, 845), "amber: new or moved in PR 506 · red: F1, sized by PR 500 · G5 (heaters) hangs under rail C",
           22, DIM)
    im.save(OUT / "cabinet-map.png")


# ------------------------------------------------------------------------------------------------ safety chain
def safety_chain():
    cm = list(csv.DictReader(open(p506("out/core-maps.csv"))))
    assert any("TS-W1" in r["far_end"] for r in cm if r["cable"] == "J1")
    im, d = canvas()
    title(d, "The safety chain: two channels, one safety relay (PR 506's core maps)")
    devs = ["E-stop", "key", "lid", "tube\nswitch 1", "tube\nswitch 2", "75 °C\ntube", "75 °C\nwindow"]
    for ch, y in ((1, 140), (2, 320)):
        text_c(d, (40, y - 32), f"channel {ch}: one contact of each, in series", 24, DIM, anchor="lm")
        line(d, [(40, y + 45), (1000, y + 45)], DIM, 4)
        x = 40
        for s in devs:
            box(d, x, y, x + 122, y + 90, s, 22)
            x += 136
        text_c(d, (990, y - 32), f"T{ch}1-T{ch}2", 22, AMBER, anchor="rm")
    box(d, 1020, 110, 1260, 430, "A1\nsafety\nrelay\n\nG9SE-201", 30, BLUE, bold=True)
    box(d, 40, 480, 420, 560, "SAFETY RESET, blue\nT31-T32", 24)
    arrow(d, (420, 520), (1020, 420), DIM)
    box(d, 560, 620, 1260, 710, "laser loop 1: 13-14\nlaser loop 2: 23-24", 26, RED)
    arrow(d, (1140, 430), (1140, 620), RED, 5)
    box(d, 40, 620, 520, 710, "X1 status: SAFETY_OK to the Pi\nand IN3 on the scan controller", 22, GREEN)
    arrow(d, (1050, 430), (400, 620), GREEN, 4)
    box(d, 40, 750, 1260, 840, "J1 on the gantry carries both tube switches and the four 75 °C switches;\n"
        "PR 510 reserves an input per contact (ESTOP_OK, KEY_ON, the tube's NO) on X4:24-26", 22, AMBER)
    im.save(OUT / "safety-chain.png")


def gas_ladder():
    im, d = canvas()
    title(d, "Gas valves and K4: the room monitor closes the argon in hardware")

    def rung(y, items, colors=None, x0=60, x1=1240):
        line(d, [(x0, y), (x1, y)], DIM, 4)
        seg = (x1 - x0) / len(items)
        for i, s in enumerate(items):
            cx = x0 + seg * (i + 0.5)
            w = min(seg - 24, 330)
            box(d, cx - w / 2, y - 44, cx + w / 2, y + 44, s, 23, (colors or {}).get(i, EDGE))
    text_c(d, (60, 105), "24 V control", 26, DIM, anchor="lm")
    rung(190, ["room OX-6 alarm relay\n(NC, opens at 19.5 %)", "K4 coil"], {1: BLUE})
    rung(320, ["K4 NO", "ARGON relay\n(Pi)", "G-01 main valve (NC)"], {0: BLUE, 2: GREEN})
    rung(440, ["K4 NO", "ARGON_LOW relay\n(Pi)", "G-02 low flow (NC)"], {0: BLUE, 2: GREEN})
    rung(560, ["VENT relay (Pi)", "G-03 vent (NC)"], {1: GREEN})
    rung(680, ["TRACE_SAMPLE relay\n(only < 1.5 % O₂)", "G-04 trace cell (NC)"], {1: GREEN})
    text_c(d, (650, 800), "every valve normally closed: no power, no argon · cords: SJOOW 16/3, X3:19-22 (PR 506)",
           24, DIM)
    im.save(OUT / "gas-ladder.png")


# ------------------------------------------------------------------------------------------------ gas P&ID
def gas_pid():
    gc = json.load(open(p506("out/gas-calc.json")))
    o81 = next(r for r in gc["orifice"]["rows"] if r["size"] == 81)
    im, d = canvas(1840, 880)
    title(d, "The argon line, re-plumbed (PR 506 GAS.md §1; schematic)", 1840)
    top = [("cylinder\nsize 300", EDGE), ("regulator\n30 psig, locked", AMBER), ("40 psig\nline relief", RED),
           ("hose", EDGE), (f"flow cap\nNo. {o81['size']} orifice", AMBER), ("tee A", EDGE)]
    x, y, w, h, gx = 20, 110, 190, 96, 30
    pos = []
    for s, c in top:
        box(d, x, y, x + w, y + h, s, 22, c)
        pos.append(x)
        x += w + gx
    for i in range(len(pos) - 1):
        arrow(d, (pos[i] + w, y + h / 2), (pos[i + 1], y + h / 2), DIM, 4, 12)
    xa = pos[-1] + w
    # two branches out of tee A
    bx1 = xa + 50
    box(d, bx1, 60, bx1 + 190, 150, "G-01 main\n(NC)", 22, GREEN)
    box(d, bx1 + 230, 60, bx1 + 420, 150, f"main needle\nCv 0.42", 22, EDGE)
    box(d, bx1, 200, bx1 + 190, 290, "low-flow\nneedle", 22, EDGE)
    box(d, bx1 + 230, 200, bx1 + 420, 290, "G-02 dwell\n(NC)", 22, GREEN)
    line(d, [(xa, y + h / 2), (xa + 25, y + h / 2), (xa + 25, 105), (bx1, 105)], DIM, 4)
    line(d, [(xa + 25, y + h / 2), (xa + 25, 245), (bx1, 245)], DIM, 4)
    arrow(d, (bx1 + 190, 105), (bx1 + 230, 105), DIM, 4, 12)
    arrow(d, (bx1 + 190, 245), (bx1 + 230, 245), DIM, 4, 12)
    tb = bx1 + 470
    box(d, tb, 140, tb + 140, 220, "tee B", 22, EDGE)
    line(d, [(bx1 + 420, 105), (tb + 70, 105), (tb + 70, 140)], DIM, 4)
    line(d, [(bx1 + 420, 245), (tb + 70, 245), (tb + 70, 220)], DIM, 4)
    box(d, tb - 20, 320, tb + 160, 420, "RMC-104\nflowmeter", 22, EDGE)
    arrow(d, (tb + 70, 245), (tb + 70, 320), DIM, 4, 12)
    box(d, tb - 20, 470, tb + 160, 570, "tee 3:\nG-03 vent (NC)", 22, GREEN)
    arrow(d, (tb + 70, 420), (tb + 70, 470), DIM, 4, 12)
    box(d, tb - 20, 620, tb + 160, 700, "tee P", 22, EDGE)
    arrow(d, (tb + 70, 570), (tb + 70, 620), DIM, 4, 12)
    # the two paths into the box
    box(d, 980, 600, 1360, 700, "3/8 in. feed → left wall\n→ T3 slot nozzle (always open)", 22, BLUE)
    arrow(d, (tb - 20, 660), (1360, 660), DIM, 4, 12)
    box(d, 980, 750, 1360, 850, "purge ball valve (shut for a build)\n→ diffuser low on the left wall", 22, AMBER)
    line(d, [(tb + 70, 700), (tb + 70, 800)], DIM, 4)
    arrow(d, (tb + 70, 800), (1360, 800), DIM, 4, 12)
    # box and exhaust
    box(d, 20, 300, 900, 420, "box: nozzle → bed → collector → right and back bulkheads → 3/4 in. tee\n"
        "→ CB75 check valve → HEPA → building exhaust", 22, BLUE)
    box(d, 20, 470, 900, 590, "door top: the pallet relief (18.5 mbar) and the vent bulkhead + ball valve\n"
        "back wall: the tap to the Magnehelic box gauge on the panel\nthe trace O₂ analyzer samples the vent line",
        22, EDGE)
    box(d, 20, 640, 900, 740, "room O₂ monitor → K4 cuts G-01 and G-02\n"
        "the recirculation loop: later (analysis/argon)", 22, EDGE)
    im.save(OUT / "gas-pid.png")


# ------------------------------------------------------------------------------------------------ module ID
def module_id():
    src = es.pr_file(562, "desktop-lpbf/fast-track/control/ftctl/modules.py").read_text()
    pull = float(re.search(r"ID_PULLUP_OHM = ([\d_.]+)", src).group(1).replace("_", ""))
    vs = float(re.search(r"ID_SUPPLY_V = ([\d.]+)", src).group(1))
    tol = float(re.search(r"ID_TOLERANCE = ([\d.]+)", src).group(1))
    rs = {k: float(v.replace("_", "")) for k, v in re.findall(r'"(d40|d25|t3|v40)"[^\n]*?([\d_]+\.0)', src)}
    names = {"d40": "shallow Ø40", "d25": "Ø25 sleeve", "t3": "T3 flat bars", "v40": "tall Ø40"}
    plt, f = _fig()
    ax = f.add_axes([0.06, 0.2, 0.9, 0.62], facecolor=BG)
    cols = [BLUE, GREEN, AMBER, RED]
    for i, (k, r) in enumerate(sorted(rs.items(), key=lambda kv: kv[1])):
        v = vs * r / (r + pull)
        lo, hi = vs * r * (1 - tol) / (r * (1 - tol) + pull), vs * r * (1 + tol) / (r * (1 + tol) + pull)
        ax.axvspan(lo, hi, ymin=0, ymax=1, color=cols[i], alpha=0.25)
        ax.plot([v, v], [0, 0.8 - i * 0.17], color=cols[i], lw=4)
        ax.text(v, 0.83 - i * 0.17, f"{names[k]}: {r / 1000:g} kΩ → {v:.2f} V", color=FG, fontsize=20,
                ha="left" if v < 2 else "right")
    ax.plot([vs, vs], [0, 0.95], color=DIM, lw=3, ls="--")
    ax.text(vs - 0.03, 0.95, "open plug:\nno module", color=RED, fontsize=19, ha="right", va="top")
    ax.set_xlim(0, vs + 0.1)
    ax.set_ylim(0, 1)
    ax.set_yticks([])
    ax.set_xlabel("volts at the ID pin (MCC 128 channel 6)", fontsize=20, color=FG)
    ax.tick_params(axis="x", labelsize=18, colors=DIM)
    for s_ in ("top", "right", "left"):
        ax.spines[s_].set_visible(False)
    f.text(0.5, 0.92, f"Module ID: {vs:g} V through {pull / 1000:g} kΩ, the module's resistor to ground (PR 562)",
           ha="center", fontsize=23, color=FG, weight="bold")
    f.text(0.5, 0.05, f"shaded: ± {tol:.0%} of each resistor, which modules.py accepts as that module (model)",
           ha="center", fontsize=18, color=DIM)
    _save(plt, f, "module-id.png")


# ------------------------------------------------------------------------------------------------ control layers
def control_layers():
    im, d = canvas()
    title(d, "Flexibility at the top, limits at the bottom (custom-control §3)")
    rows = [("L4 orchestration", "asks for builds, files results", EDGE),
            ("L3 planner", "writes programs and proposals; touches no device", EDGE),
            ("L2 supervisor: ftctl", "limits file, envelope, field, dry run, provenance", BLUE),
            ("L1 executor: Pico 2 firmware", "card-unit limits, watchdog; refuses, never clamps", BLUE),
            ("L0 gate permit (on the board)", "O₂, host heartbeat, dwell timer; latched", GREEN),
            ("L0 G9SE chain", "E-stop, lid, tube, key, 75 °C: both laser loops", RED)]
    y = 90
    for i, (a, b, c) in enumerate(rows):
        inset = 20 + i * 18
        box(d, 60 + inset, y, 1240 - inset, y + 100, "", 26, c)
        text_c(d, (650, y + 34), a, 30, FG, True)
        text_c(d, (650, y + 72), b, 22, DIM)
        if i < len(rows) - 1:
            arrow(d, (650, y + 100), (650, y + 122), DIM, 3, 10)
        y += 122
    text_c(d, (650, 850), "no layer takes its limits from the one above it", 24, AMBER)
    im.save(OUT / "control-layers.png")


# ------------------------------------------------------------------------------------------------ v2.1 (2026-12-22)
# Three diagrams from the Dec 19 rubber-duck review (shop/rubber-duck-dec18.md) and its Jan 4 list (shop/out/jan4.csv)
# on PR 294's branch at es.BASE21. Every number comes from build_storyboard.py's v2.1 block, which reads those files;
# each label carries its tag's color: source green, model blue, estimate amber, gap red.
TAGCOL = {"source": GREEN, "model": BLUE, "estimate": AMBER, "gap": RED}


def _bs():
    sys.path.insert(0, str(HERE))
    import build_storyboard as bs  # noqa: E402  (module level only reads the sources; main() writes the storyboard)
    return bs


def tline(d, x, y, parts, size=24, anchor="lm"):
    """One line of text in pieces [(text, tag or None), ...], each piece in its tag's color."""
    f = font(size)
    if anchor == "mm":
        x -= sum(d.textlength(t, font=f) for t, _ in parts) / 2
    for t, tag in parts:
        d.text((x, y), t, font=f, fill=TAGCOL.get(tag, FG if tag is None else tag), anchor="lm")
        x += d.textlength(t, font=f)


def legend(d, y=862, w=1300):
    tline(d, w / 2, y, [("tags: ", DIM), ("source", "source"), ("  ·  ", DIM), ("model", "model"), ("  ·  ", DIM),
                        ("estimate", "estimate"), ("  ·  ", DIM), ("gap", "gap")], 20, "mm")


def v21_head_cables():
    bs = _bs()
    pin = dict(zip(("m15", "gnd", "p15"), bs.POWER_IN))
    im, d = canvas()
    title(d, "The head's two cables, as the review fixed them (review §8)", y=34, size=32)
    # --- the XY2-100 link
    box(d, 20, 80, 290, 300, "", 26, BLUE)
    text_c(d, (155, 135), "A30\nscan controller", 26, FG, True)
    tline(d, 155, 205, [("J2: DB-25 female", "source")], 22, "mm")
    tline(d, 155, 245, [("bought Dec 18", "source")], 22, "mm")
    box(d, 1010, 80, 1280, 300, "", 26, EDGE)
    text_c(d, (1145, 135), "hurrySCAN 25\nscan head", 26, FG, True)
    tline(d, 1145, 215, [("DIGITAL IN:", None)], 22, "mm")
    tline(d, 1145, 248, [("DB-25 female", "source")], 22, "mm")
    d.line(((290, 160), (1010, 160)), fill=AMBER, width=10)
    for x in (290, 1010):
        d.rectangle((x - 16 if x > 500 else x, 140, x + 16 if x < 500 else x, 180), fill=FG)
    tline(d, 650, 112, [("XY2-100 cable: DB-25 ", None), ("male to male", "source"), (", 10 ft", "source")], 24, "mm")
    tline(d, 650, 200, [("5 pairs 24 AWG, foil + braid (Belden 8105 class), metal hoods", "source")], 22, "mm")
    tline(d, 650, 240, [("pairs: " + bs.XY_PAIRS.replace(", ", "  "), "source")], 22, "mm")
    tline(d, 650, 276, [("CLOCK, SYNC, X, Y, STATUS; no ground pin", "source")], 22, "mm")
    # --- the head's power
    d.line(((20, 335), (1280, 335)), fill=EDGE, width=2)
    tline(d, 20, 362, [("±15 V: two HDR-150-15 in series on rail A, both from Q2 (one switch)", None)], 24)
    for lab, y in (("G2 HDR-150-15  +15 V", 392), ("G3 HDR-150-15  −15 V", 492)):
        box(d, 20, y, 330, y + 80, lab, 23, EDGE)
        cy = y + 40                                   # the reversed Schottky across the output
        d.line(((330, y + 15), (372, y + 15), (372, y + 65), (330, y + 65)), fill=AMBER, width=3)
        d.polygon([(360, cy + 10), (384, cy + 10), (372, cy - 10)], fill=AMBER)
        d.line(((358, cy - 10), (386, cy - 10)), fill=AMBER, width=3)
    d.line(((372, 472), (372, 492)), fill=AMBER, width=3)
    d.line(((400, 482), (1010, 482)), fill=AMBER, width=10)
    tline(d, 705, 450, [("12 × 20 AWG shielded (A3092012-1), 3 cores a rail", "source")], 21, "mm")
    tline(d, 705, 514, [(f"{bs.PWR_DROP[0]} V drop at {bs.PWR_DROP[1]} A, {bs.PWR_DROP[2]} m counting the return",
                         "model")], 21, "mm")
    tline(d, 705, 546, [("not 3 × 16 AWG: a 16 AWG core won't go into a D-sub cup", "estimate")], 20, "mm")
    tline(d, 20, 604, [("each output: a 15 A Schottky, reversed (15SQ045), ", None), ("about $1", "estimate")], 22)
    tline(d, 20, 636, [("pair: ", None), (f"{bs.HDR_115} A at 115 VAC", "source"), ("; 8.4 A at the 15.3 V set point",
                                                                                 "model")], 22)
    tline(d, 20, 668, [("the head's 6 A peak: ", None), (f"{bs.HDR_PEAK[0]} % of that, {bs.HDR_PEAK[1]} times margin",
                                                          "model")], 22)
    tline(d, 20, 700, [("midpoint X2:11 = the head's 0 V; its earth bond: ", None), ("not stated", "gap")], 22)
    box(d, 1010, 392, 1280, 652, "", 26, EDGE)
    text_c(d, (1145, 422), "POWER IN", 26, FG, True)
    tline(d, 1145, 460, [("DE-9 male", "source")], 22, "mm")
    tline(d, 1145, 502, [(f"−15 V: {pin['m15']}", "source")], 22, "mm")
    tline(d, 1145, 538, [(f"GND: {pin['gnd']}", "source")], 22, "mm")
    tline(d, 1145, 574, [(f"+15 V: {pin['p15']}", "source")], 22, "mm")
    tline(d, 1145, 616, [("DE-9 female + hood", None)], 20, "mm")
    # --- A30's plugs
    d.line(((20, 720), (1280, 720)), fill=EDGE, width=2)
    pl = {r["item"].split(": A30's ")[1].split(" ")[0]: r["item"].split(",")[1].strip().split(":")[0]
          for r in bs.J_A30P}
    tline(d, 20, 752, [("A30's mating plugs, on no list before the Jan 4 list:", None)], 24)
    tline(d, 20, 792, [(f"J1 {pl['J1']} (24 V in)  ·  J3 {pl['J3']} (gate, 0-10 V)  ·  J4 {pl['J4']} (status)",
                        "source")], 22)
    tline(d, 20, 826, [("two of each, $2-2.50 each", "estimate")], 22)
    legend(d)
    im.save(OUT / "v21-head-cables.png")


def v21_laser_panel():
    bs = _bs()
    a41b = next(r for r in bs.JAN4 if r["row"] == "A41b (new)")
    im, d = canvas()
    title(d, "The laser's rear panel: what plugs in (review §8)", y=34, size=32)
    box(d, 20, 80, 400, 820, "", 26, EDGE)
    text_c(d, (210, 112), "IPG YLR-400-SM-EOS", 24, FG, True)
    text_c(d, (210, 142), "rear panel: confirm on arrival", 20, DIM)
    rows = [("AC IN: IEC C14", 170),
            ("RS-232: DE-9", 300),
            ("ANALOG CONTROL: DA-15\nMODULATION: BNC", 430),
            ("INTERLOCK, RESET:\n2 × M12-type", 560),
            ("WATER IN, OUT", 690)]
    right = [
        [[("C13 cord, 15 A 250 V, 14 AWG SJT, 6 ft", "source")],
         [("L-com PPA00017-6FT, ", None), (f"${bs.CORD_USD}", "source"), ("; L6-20P, or L6-15P", None)],
         [("L6-15R on 15 A, or 20 A with a written OK: ", None), ("Facilities", "gap")]],
        [[("USB-RS232 set: FTDI adapter, extension,", None)],
         [("null modem, ", None), (f"${bs.RS232_RANGE}", "estimate"), (" · gender: ", None), ("unknown", "gap")],
         [("to the Pi 5: ftctl's ipg.py, ABN = guide beam on", None)]],
        [[("lead to A30's J3 (gate, 0-10 V)", None)],
         [("DA-15 male + hood, BNC cable, ", None), (f"${bs.DA15_RANGE}", "estimate")],
         [("not the RTC4-era DB-25 lines (dropped)", "source")]],
        [[("2 field-wireable mates, ", None), (f"${bs.M12_RANGE} each", "estimate")],
         [("coding and pin count: ", None), ("unknown", "gap")],
         [("never jumper the loops", RED)]],
        [[("A41b: 2 BSPP adapters to 3/8 in. hose", None)],
         [("thread read on arrival, ", None), (f"${float(a41b['price_each_usd']):.0f} each", "estimate")],
         [("loop R: chapter 5", DIM)]],
    ]
    for (lab, y), lines in zip(rows, right):
        box(d, 40, y, 380, y + 110, lab, 24, BLUE)
        arrow(d, (380, y + 55), (450, y + 55), DIM, 4, 12)
        for k, parts in enumerate(lines):
            tline(d, 465, y + 18 + k * 37, parts, 23)
    tline(d, 650, 846, [("read it all the working day after the laser lands, ", None), ("Dec 29 - Jan 5", "source"),
                        (": rear-panel photos", None)], 22, "mm")
    im.save(OUT / "v21-laser-panel.png")


def v21_cooling_string():
    bs = _bs()
    im, d = canvas()
    title(d, "The cooling string, and the dump's flow switch (review §5)", y=34, size=32)
    tline(d, 20, 86, [("WATER_OK: one 24 V loop on PR 506's ", None), ("water", AMBER),
                      (" cable, X3:38 to X3:17 (same cable, same terminal)", None)], 23)
    y0 = 120
    box(d, 20, y0, 150, y0 + 150, "X3:38\n+24 V", 26, EDGE)
    box(d, 185, y0, 545, y0 + 150, "", 26, BLUE)
    text_c(d, (365, y0 + 30), "chiller's alarm contact", 24, FG, True)
    tline(d, 365, y0 + 70, [("closed: running, no alarm", None)], 21, "mm")
    tline(d, 365, y0 + 104, [(f"NO + NC, < {bs.TEYU_CONTACT[0]} A, < {bs.TEYU_CONTACT[1]} V", "source")], 21, "mm")
    tline(d, 365, y0 + 134, [("opens with no power? ", None), ("ask Boss", "gap")], 21, "mm")
    box(d, 610, y0, 1025, y0 + 150, "", 26, BLUE)
    text_c(d, (817, y0 + 30), "Gems FS-380 168433, 0.5 gpm", 23, FG, True)
    tline(d, 817, y0 + 70, [("laser's line, after the head's tee", None)], 21, "mm")
    tline(d, 817, y0 + 104, [(f"closes {bs.FS_BAND[0]}-{bs.FS_BAND[1]}, opens {bs.FS_BAND[2]}-{bs.FS_BAND[3]} "
                              f"L/min", "model")], 21, "mm")
    tline(d, 817, y0 + 134, [(f"${bs.FS_USD}", "source"), (" (was: the head's return)", DIM)], 21, "mm")
    box(d, 1060, y0, 1280, y0 + 150, "X3:17\nWATER_OK\nCOOLING_FAULT", 23, GREEN)
    for xa, xb in ((150, 185), (545, 610), (1025, 1060)):
        arrow(d, (xa, y0 + 75), (xb, y0 + 75), FG, 4, 12)
    d.ellipse((569, y0 + 67, 585, y0 + 83), fill=FG)
    d.line(((577, y0 + 83), (577, 345)), fill=FG, width=4)
    box(d, 230, 345, 1070, 470, "", 26, AMBER)
    tline(d, 650, 372, [("booster's power relay: Digital Loggers IoT relay v2, ", None), (f"${bs.DLR_USD}", "source")],
          22, "mm")
    tline(d, 650, 406, [("its normally-off outlet runs the Procon's motor, ", None), (f"{bs.MOTOR_A} A", "source")],
          22, "mm")
    tline(d, 650, 440, [("low tank or pump fault: the booster stops (", None), (f"about {bs.DRY_MIN} min dry",
                                                                             "source"), (" allowed)", None)], 22, "mm")
    tline(d, 20, 505, [("laser's line: a rotameter reads ", None), ("≥ 3.5 L/min", "source"),
                       (" at the start checklist; the 0.5 gpm switch can't enforce it", None)], 22)
    # --- the dump on tap water
    d.line(((20, 540), (1280, 540)), fill=EDGE, width=2)
    tline(d, 20, 570, [("The beam dump: tap water to the drain, apart from the chiller", None)], 24)
    xs = [(20, 205, "faucet +\nvacuum\nbreaker"), (240, 425, "regulator\n20 psi"), (460, 700, ""),
          (735, 1020, ""), (1055, 1280, "sink\ndrain")]
    yb = 605
    for x0, x1, lab in xs:
        box(d, x0, yb, x1, yb + 130, lab, 22, EDGE if lab else BLUE)
    text_c(d, (580, yb + 30), "L11 flow switch", 22, FG, True)
    tline(d, 580, yb + 70, [(f"about {bs.L11_SET} L/min", "estimate")], 22, "mm")
    tline(d, 580, yb + 104, [(f"about ${float(bs.J_L11['price_each_usd']):.0f}", "estimate")], 21, "mm")
    text_c(d, (877, yb + 30), "Kentek ABD-2CNP", 22, FG, True)
    tline(d, 877, yb + 70, [(f"≥ {bs.KENTEK_LPM[0]} L/min", "source")], 22, "mm")
    tline(d, 877, yb + 104, [(f"above {bs.KENTEK_LPM[1]} W", "source")], 21, "mm")
    for xa, xb in ((205, 240), (425, 460), (700, 735), (1020, 1055)):
        arrow(d, (xa, yb + 65), (xb, yb + 65), FG, 4, 12)
    tline(d, 20, 768, [("L11 wires to a spare input of C3's 16-input board, which ftctl's S2 mode requires: ", None),
                       ("not written", "gap")], 22)
    tline(d, 20, 802, [("until then: read the dump's flow at each power step (a spinner, or a timed bucket at the drain)",
                        None)], 22)
    legend(d)
    im.save(OUT / "v21-cooling-string.png")


def v21_assets():
    with es.heavy_slot("ch4 v2.1 stills"):
        v21_head_cables()
        v21_laser_panel()
        v21_cooling_string()


# ------------------------------------------------------------------------------------------------ charts
def _fig(w=13.0, h=8.8):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": FG, "axes.labelcolor": FG,
                         "xtick.color": DIM, "ytick.color": FG, "axes.edgecolor": EDGE})
    return plt, plt.figure(figsize=(w, h), dpi=100, facecolor=BG)


def _save(plt, f, name):
    f.savefig(OUT / name, dpi=100, facecolor=BG)
    plt.close(f)


def _clean(ax, grid="y"):
    for s_ in ("top", "right"):
        ax.spines[s_].set_visible(False)
    ax.grid(axis=grid, color=EDGE, lw=1)
    ax.set_axisbelow(True)
    ax.tick_params(labelsize=18)


def chart_orifice():
    gc = json.load(open(p506("out/gas-calc.json")))
    rows = gc["orifice"]["rows"]
    t3 = gc["model"]["T3_box_Lpm"]
    plt, f = _fig()
    ax = f.add_axes([0.1, 0.14, 0.86, 0.66], facecolor=BG)
    ps = [30, 40, 55]
    cols = {79: DIM, 81: AMBER, 86: BLUE}
    for r in rows:
        ys = [r[f"box_Lpm_{p}psig"] for p in ps]
        ax.plot(ps, ys, "-o", color=cols.get(r["size"], DIM), lw=4 if r["size"] == 81 else 2.5, ms=10,
                label=f"No. {r['size']}, Ø{r['d_mm']} mm")
    r81 = next(r for r in rows if r["size"] == 81)
    for p in ps:
        v = r81[f"box_Lpm_{p}psig"]
        ax.annotate(f"{v:.0f}", (p, v), (p + 0.6, v - 9), fontsize=19, color=AMBER)
    ax.axhline(t3, color=GREEN, lw=2.5, ls="--")
    ax.text(31, t3 + 2, f"the T3's {t3:g} L/min", color=GREEN, fontsize=19)
    ax.axvspan(29, 31, color=AMBER, alpha=0.12)
    ax.text(30, 175, "set and\nlocked", ha="center", fontsize=17, color=AMBER, va="top")
    ax.text(40, 175, "line relief\nlifts", ha="center", fontsize=17, color=RED, va="top")
    ax.text(55, 175, "G-01's\n55 psi limit", ha="center", fontsize=17, color=DIM, va="top")
    ax.set_xlabel("regulator setting (psig)", fontsize=20)
    ax.set_ylabel("most flow into the box (L/min)", fontsize=20)
    ax.set_xticks(ps)
    ax.set_ylim(60, 180)
    _clean(ax)
    ax.legend(loc="lower right", fontsize=18, frameon=False)
    f.text(0.5, 0.9, "The flow cap: a choked orifice after the regulator (PR 506, gas_calc.py)", ha="center",
           fontsize=23, weight="bold")
    f.text(0.5, 0.03, "air flows from O'Keefe's chart (source), converted to argon in Provo (model)", ha="center",
           fontsize=17, color=DIM)
    _save(plt, f, "c-orifice.png")


def chart_relief():
    gc = json.load(open(p506("out/gas-calc.json")))
    ex = gc["relief"]["exhaust"]
    plt, f = _fig()
    ax = f.add_axes([0.33, 0.16, 0.63, 0.64], facecolor=BG)
    names = list(ex)
    for i, k in enumerate(names):
        e = ex[k]
        ax.barh(i, e["lasing"], color=BLUE, height=0.5)
        ax.barh(i, e["loaded"] - e["lasing"], left=e["lasing"], color=AMBER, height=0.5)
        ax.plot([e["relief_from"]] * 2, [i - 0.35, i + 0.35], color=FG, lw=3)
        ax.text(e["relief_from"] + 0.3, i + 0.3, f"relief ≥ {e['relief_from']:g}", fontsize=17, color=FG)
    ax.axvline(20, color=RED, lw=3)
    ax.text(20.2, len(names) - 0.4, "cap passes\nunder 20", color=RED, fontsize=17, va="top")
    ax.axvline(22, color=RED, lw=1.5, ls=":")
    ax.text(22.2, -0.45, "door lifts\nat 22", color=RED, fontsize=16)
    ax.set_yticks(range(len(names)))
    ax.set_yticklabels([n.replace(", ", ",\n") for n in names], fontsize=18)
    ax.set_xlabel("box pressure over the room (mbar)", fontsize=20)
    ax.set_xlim(0, 26)
    _clean(ax, "x")
    f.text(0.5, 0.9, "Where the box relief can sit: between the HEPA's load and the door (PR 506)", ha="center",
           fontsize=22, weight="bold")
    f.text(0.5, 0.03, "blue: lasing at 86 L/min · amber: a loaded HEPA · model, gas_calc.py", ha="center",
           fontsize=17, color=DIM)
    _save(plt, f, "c-relief.png")


def chart_decay():
    import numpy as np
    gc = json.load(open(p506("out/gas-calc.json")))
    rows = gc["decay"]["rows"]
    plt, f = _fig()
    ax = f.add_axes([0.1, 0.14, 0.86, 0.66], facecolor=BG)
    # p(t) for a leak ∝ √Δp, from 5.0 to 3.0 in. w.c. in t_53 seconds: √p falls linearly in time
    for r in rows:
        t53 = r["s_5_to_3_inwc"]
        k = (np.sqrt(5.0) - np.sqrt(3.0)) / t53
        t = np.linspace(0, 450, 300)
        p = np.clip(np.sqrt(5.0) - k * t, 0, None) ** 2
        lw, c = (4, AMBER) if abs(r["leak_Lpm_at_10mbar"] - 0.1) < 1e-9 else (2, DIM)
        ax.plot(t, p, color=c, lw=lw)
        ax.text(min(t53, 440), 3.0 if t53 < 440 else float(p[-1]), f" {r['leak_Lpm_at_10mbar']:g} L/min",
                fontsize=16, color=c, va="bottom")
    pass_s = next(r["s_5_to_3_inwc"] for r in rows if abs(r["leak_Lpm_at_10mbar"] - 0.1) < 1e-9)
    ax.axhline(3.0, color=EDGE, lw=1.5)
    ax.axvline(pass_s, color=GREEN, lw=2.5, ls="--")
    ax.text(pass_s + 6, 4.6, f"pass: at least {pass_s} s\nfrom 5.0 to 3.0 in. w.c.", fontsize=19, color=GREEN)
    ax.set_xlabel("seconds after G-02 shuts (exhaust plugged)", fontsize=20)
    ax.set_ylabel("box pressure (in. w.c.)", fontsize=20)
    ax.set_ylim(0, 5.3)
    _clean(ax)
    f.text(0.5, 0.9, "The pressure-decay test: one curve per leak at +10 mbar (PR 506)", ha="center",
           fontsize=23, weight="bold")
    f.text(0.5, 0.03, "model: 23.5 L of gas, leak flow ∝ √Δp; the commissioning run sets the final pass mark",
           ha="center", fontsize=17, color=DIM)
    _save(plt, f, "c-decay.png")


def chart_wires():
    wl = list(csv.DictReader(open(p506("out/wire-list.csv"))))
    from collections import defaultdict
    m = defaultdict(float)
    n = defaultdict(int)
    for r in wl:
        k = f"{r['size']} {r['color']}"
        try:
            m[k] += float(r["length_mm"]) / 1000
        except ValueError:
            continue
        n[k] += 1
    top = sorted(m.items(), key=lambda kv: -kv[1])[:10]
    plt, f = _fig()
    ax = f.add_axes([0.32, 0.12, 0.62, 0.7], facecolor=BG)
    ys = list(range(len(top)))[::-1]
    ax.barh(ys, [v for _, v in top], color=BLUE, height=0.6)
    for y, (k, v) in zip(ys, top):
        ax.text(v + 0.4, y, f"{v:.1f} m, {n[k]} wires", va="center", fontsize=17, color=FG)
    ax.set_yticks(ys)
    ax.set_yticklabels([k for k, _ in top], fontsize=18)
    ax.set_xlabel("meters in the wire list (model)", fontsize=19)
    ax.set_xlim(0, max(v for _, v in top) * 1.35)
    _clean(ax, "x")
    f.text(0.5, 0.9, f"The cabinet's wire list: {len(wl)} wires, cut from PSC stock (PR 506)", ha="center",
           fontsize=23, weight="bold")
    f.text(0.5, 0.03, "the ten biggest sizes and colors; lengths before the 20 % routing allowance", ha="center",
           fontsize=17, color=DIM)
    _save(plt, f, "c-wires.png")


def chart_f1():
    pw = es.pr_file(500, "desktop-lpbf/fast-track/install/power.md").read_text()
    rows = re.findall(r"^\| \**(\d+) A[^|]*\| \**([\d.]+)\** \| \**([\d.]+) A \((\d+) %\)", pw, re.M)
    assert rows, "PR 500 power.md F1 table"
    bus = float(re.search(r"24 V bus carries ([\d.]+) A", pw).group(1))
    plt, f = _fig()
    ax = f.add_axes([0.12, 0.14, 0.84, 0.66], facecolor=BG)
    xs = range(len(rows))
    for i, (size, ratio, cap, pct) in enumerate(rows):
        c = GREEN if int(pct) <= 100 else RED
        ax.bar(i, float(cap), color=EDGE, width=0.55)
        ax.text(i, float(cap) + 0.4, f"F{size} A carries {cap} A at 45 °C", ha="center", fontsize=18, color=FG)
        ax.text(i, bus / 2, f"load {int(pct)} %", ha="center", fontsize=20, color=c, weight="bold")
    ax.axhline(bus, color=AMBER, lw=3)
    ax.text(len(rows) - 0.6, bus + 0.3, f"heater bus warm-up {bus:g} A", color=AMBER, fontsize=18, ha="right")
    ax.set_xticks(list(xs))
    ax.set_xticklabels([f"{s} A F1" for s, *_ in rows], fontsize=19)
    ax.set_ylabel("amps", fontsize=20)
    ax.set_ylim(0, max(float(r[2]) for r in rows) * 1.25)
    _clean(ax)
    f.text(0.5, 0.9, "F1, the heater fuse: 15 A was too small for FT-1 (PR 500)", ha="center", fontsize=23,
           weight="bold")
    f.text(0.5, 0.03, "install/power.md (open PR 500): the breaker's 45 °C derating (source), the bus (source)",
           ha="center", fontsize=17, color=DIM)
    _save(plt, f, "c-f1.png")


def chart_argon():
    md = (FT / "analysis/out/argon/options.md").read_text()
    rows = []
    for ln in md.splitlines():
        m = re.match(r"\| ([A-Z]) \| ([^|]+) \| ([\d.]+)-([\d.]+) \| ([\d,]+)-([\d,]+) \|", ln)
        if m:
            rows.append((m.group(1), m.group(2).strip(), float(m.group(3)), float(m.group(4)),
                         int(m.group(5).replace(",", "")), int(m.group(6).replace(",", ""))))
    assert rows, "options.md"
    rows = rows[:6]
    plt, f = _fig()
    ax = f.add_axes([0.42, 0.14, 0.54, 0.66], facecolor=BG)
    ys = list(range(len(rows)))[::-1]
    for y, r in zip(ys, rows):
        c = AMBER if r[0] in "AB" else DIM
        ax.barh(y, r[3], color=c, height=0.55)
        ax.text(r[3] + 0.3, y, f"{r[2]:g}-{r[3]:g} std m³", va="center", fontsize=16, color=FG)
    ax.set_yticks(ys)
    ax.set_yticklabels([f"{r[0]}: {r[1][:34]}" for r in rows], fontsize=15)
    ax.set_xlabel("argon per T3 build (std m³; a size-300 cylinder holds 9.5)", fontsize=18)
    ax.axvline(9.5, color=RED, lw=2, ls="--")
    _clean(ax, "x")
    f.text(0.5, 0.9, "Argon per build: once-through now, the loop later (analysis/argon)", ha="center",
           fontsize=23, weight="bold")
    f.text(0.5, 0.03, "analysis/out/argon/options.md: hand calculations and estimates; amber: the now plan",
           ha="center", fontsize=17, color=DIM)
    _save(plt, f, "c-argon.png")


def main():
    OUT.mkdir(exist_ok=True)
    if sys.argv[1:] == ["v21"]:                     # only the v2.1 diagrams (fast; leaves v2's stills as they are)
        v21_assets()
        return
    for name in ("glands.png", "heater-ladder.png", "supply-ft0.jpg", "station.jpg", "box-ft1.jpg", "panel.jpg"):
        if (OUT / name).exists():                   # v1's stills that v2 no longer uses
            (OUT / name).unlink()
    with es.heavy_slot("ch4 stills"):
        drawings()
        crops()
        cabinet_map()
        safety_chain()
        gas_ladder()
        gas_pid()
        module_id()
        control_layers()
        chart_orifice()
        chart_relief()
        chart_decay()
        chart_wires()
        chart_f1()
        chart_argon()
    v21_assets()
    for p in sorted(OUT.iterdir()):
        print(p.name, Image.open(p).size, p.stat().st_size // 1024, "kB")


if __name__ == "__main__":
    main()
