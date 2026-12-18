"""Drawings of the piston and hopper board (issue 552): the block diagram (graphviz) and the schematic (schemdraw).

    python draw_phb.py              # img/phb-block.{dot,svg,png} and img/phb-schematic-*.{svg,png}

The block diagram needs graphviz's `dot` on the PATH (apt install graphviz); the .dot file is written either way.
The schematic needs schemdraw (as control/diagrams/draw.py).
"""
from __future__ import annotations

import pathlib
import re
import shutil
import subprocess

HERE = pathlib.Path(__file__).resolve().parent
IMG = HERE / "img"

LOGIC = "#dbeafe"      # the logic domain (the Pi's ground, through USB)
BARRIER = "#ede9fe"    # parts that cross the isolation barrier
F24 = "#fef3c7"        # 24 V control domain
F12 = "#dcfce7"        # 12 V domain (the vibrator)
F48 = "#ffe4e6"        # 48 V domain (the CL42T's feed)
BOUGHT = "#f3f4f6"     # bought parts outside the board
SAFETY = "#fee2e2"


def node(name, label, fill, shape="box", extra=""):
    lab = label.replace("\n", "<br/>")
    return f'  {name} [label=<{lab}>, shape={shape}, style="rounded,filled", fillcolor="{fill}"{extra}];\n'


def block_dot():
    d = ['digraph PHB {\n',
         '  graph [rankdir=LR, fontname="Helvetica", fontsize=22, nodesep=0.22, ranksep=0.7, splines=true, newrank=true, '
         'labelloc=t, label=<<b>Piston and hopper board</b> (issue 552). Blue: on the Pi\'s ground through USB. '
         'Purple: crosses the isolation barrier.<br/>Yellow, green, pink: the 24 V, 12 V and 48 V field domains. '
         'Gray: bought, off the board. Red: the safety chain, which has no wire to the board.>];\n',
         '  node [fontname="Helvetica", fontsize=14, margin="0.12,0.06"];\n',
         '  edge [fontname="Helvetica", fontsize=12, color="#374151"];\n']
    d.append(node("pi", "<b>Raspberry Pi 5</b>\nftctl supervisor\n(in the cabinet)", BOUGHT))
    d.append('  subgraph cluster_board { label=<<b>Piston and hopper board</b>: about 100 x 72 mm, 4 layers, '
             'on a UM 72 DIN carrier in the cabinet>; style="rounded,bold"; color="#1d4ed8"; penwidth=2;\n')
    d.append('  subgraph cluster_logic { label=<<b>Logic domain</b><br/>the Pi\'s ground, through USB>; '
             f'style="rounded,filled"; fillcolor="{LOGIC}"; color="#93c5fd";\n')
    d.append(node("pico", "<b>Pico 2</b> (RP2350), socketed\nPIO step generator, SSI reader,\n"
                  "ADC0-2 (zeroed before each stroke),\nUSB CDC to ftctl", "#bfdbfe"))
    d.append(node("wd", "<b>TPS3823-33</b>: 0.9-2.5 s watchdog\nWDI from GP22 (JP1, 1 k to ground),\nreset to RUN", "#bfdbfe"))
    d.append(node("am26", "<b>SN74ACT126</b>: 5 V, 24 mA\nPUL, DIR, ENA (GP10-12),\nhigh-Z until OUT_EN (GP15)",
                  "#bfdbfe"))
    d.append(node("ssi", "<b>SN74AHCT126</b>, <b>LVC2G17</b>\nSSI: CSn, CLK out at 5 V,\nDO in (GP2, GP3, GP14)", "#bfdbfe"))
    d.append(node("alm", "<b>LVC2G17</b>: ALM, BRK in\n(GP20, GP21), pull-ups", "#bfdbfe"))
    d.append('  }\n')
    d.append('  subgraph cluster_bar { label=<<b>Isolation barrier</b>>; style="rounded,filled"; '
             f'fillcolor="{BARRIER}"; color="#a78bfa";\n')
    d.append(node("dcdc", "<b>URB2405S-6WR3</b>\nisolated DC-DC, regulated,\n9-36 V to 5 V, 6 W", "#ddd6fe"))
    d.append(node("iso1212", "<b>2 x ISO1212</b>: 4 isolated\n24 V inputs (GP6-GP9)", "#ddd6fe"))
    d.append(node("iso7741", "<b>CA-IS3741</b> (as ISO7741): IN1, IN2,\nnSLEEP out, nFAULT back (GP16-GP19)", "#ddd6fe"))
    d.append(node("acs12", "<b>ACS724</b> Hall, +/-5 A (ADC0)\nthe vibrator's current", "#ddd6fe"))
    d.append(node("acs48", "<b>ACS724</b> Hall, +/-5 A (ADC1)\nthe CL42T's supply current:\nthe piston's stroke current", "#ddd6fe"))
    d.append(node("acsrc", "<b>ACS724</b> Hall, +/-5 A (ADC2)\nthe recoater's supply current:\nits stroke current", "#ddd6fe"))
    d.append('  }\n')
    d.append(f'  subgraph cluster_24 {{ label=<<b>24 V domain</b>>; style="rounded,filled"; fillcolor="{F24}"; color="#fbbf24";\n')
    d.append(node("in24", "F1 0.5 A, D1 reverse,\nD3 TVS 33 V; F4 PTC 0.2 A\nto the switches' supply", "#fde68a"))
    d.append('  }\n')
    d.append(f'  subgraph cluster_12 {{ label=<<b>12 V domain</b>>; style="rounded,filled"; fillcolor="{F12}"; color="#4ade80";\n')
    d.append(node("drv", "<b>DRV8876</b> H-bridge: drive,\nthen brake (both low-side on);\nF3 PTC 1.1 A, D4 TVS 15 V",
                  "#bbf7d0"))
    d.append(node("ldo", "<b>HT7533</b>: 3.3 V for\nthe isolator's far side", "#bbf7d0"))
    d.append('  }\n')
    d.append(f'  subgraph cluster_48 {{ label=<<b>48 V domain</b>>; style="rounded,filled"; fillcolor="{F48}"; color="#fb7185";\n')
    d.append(node("in48", "D5 TVS 58 V; F2 and F5 3 A:\n48 V passes through to the\nCL42T and the recoater", "#fecdd3"))
    d.append('  }\n')
    d.append('  }\n')
    d.append('  subgraph cluster_off { label=<<b>Bought, off the board</b>>; style="dashed"; color="#6b7280";\n')
    d.append(node("cl42", "<b>CL42T V4.1</b> closed-loop driver (A09)\nopto inputs PUL, DIR, ENA (S3 at 5 V);\nopto outputs ALM, BRK",
                  BOUGHT))
    d.append(node("motor", "<b>Closed-loop NEMA 17</b>, 1000-line\nencoder, on the SFU1204 screw", BOUGHT))
    d.append(node("as5311", "<b>AS5311</b> adapter board on the\n1 mm magnetic strip (A16), 5 V", BOUGHT))
    d.append(node("prox", "<b>Prox switches</b> (A12), M8, 24 V PNP:\nhome (NO); over-travel low and high (NC)", BOUGHT))
    d.append(node("vib", "<b>Hopper vibration motor</b>, 12 V 0.45 A\n(+ the M3s shutter's solenoid)", BOUGHT))
    d.append(node("sdr", "<b>SDR-240-24</b>: 24 V CTRL", BOUGHT))
    d.append(node("ddr", "<b>DDR-30G-12</b>: 12 V (C5)", BOUGHT))
    d.append(node("ps14", "<b>Zaber PS14S-48V37</b>: 48 V, 3.75 A", BOUGHT))
    d.append(node("rc", "<b>Recoater</b>: used Zaber X-LSM150A,\n48 V, no encoder", BOUGHT))
    d.append('  }\n')
    d.append('  subgraph cluster_safe { label=<<b>Safety chain: no wire to this board</b>>; style="dashed,filled"; '
             f'fillcolor="{SAFETY}"; color="#dc2626"; fontcolor="#991b1b";\n')
    d.append(node("chain", "G9SE-201, E-stop, lid, tube and key switches,\nbimetal switches, K1-K7, the CN708 limit,\n"
                  "the O<sub>2</sub> monitor's relay: bought, wired as before", "#fecaca"))
    d.append('  }\n')
    E = [  # declared left to right; dir=back where the signal or power flows right to left
        ("pi", "pico", "USB: moves, pulses,\nreadings, heartbeat", "dir=both"),
        ("pico", "wd", "", "dir=both, constraint=false"),
        ("pico", "am26", "", ""),
        ("pico", "ssi", "", "dir=both"),
        ("pico", "alm", "", "dir=back"),
        ("pico", "dcdc", "5 V", "dir=back"),
        ("pico", "iso1212", "", "dir=back"),
        ("pico", "iso7741", "", "dir=both"),
        ("pico", "acs12", "", "dir=back"),
        ("pico", "acs48", "", "dir=back"),
        ("pico", "acsrc", "", "dir=back"),
        ("dcdc", "in24", "", "dir=back"),
        ("iso7741", "drv", "", "dir=both"),
        ("iso7741", "ldo", "3.3 V", "dir=back"),
        ("acs12", "drv", "OUT1", "dir=back"),
        ("acs48", "in48", "", "dir=back"),
        ("acsrc", "in48", "", "dir=back"),
        ("in24", "sdr", "24 V", "dir=back"),
        ("in24", "prox", "+24 V, 0 V", ""),
        ("iso1212", "prox", "3 outputs", "dir=back"),
        ("drv", "ddr", "12 V", "dir=back"),
        ("acs12", "vib", "M+ through the Hall; M- from OUT2", ""),
        ("in48", "ps14", "48 V", "dir=back"),
        ("acs48", "cl42", "48 V through the Hall's primary", ""),
        ("acsrc", "rc", "48 V through the Hall's primary", ""),
        ("am26", "cl42", "PUL, DIR, ENA (single-ended, 0 V common)", ""),
        ("alm", "cl42", "ALM, BRK (opto outputs)", "dir=back"),
        ("ssi", "as5311", "SSI, shielded twisted pairs, about 2 m", "dir=both"),
        ("cl42", "motor", "motor and encoder (kit cables)", ""),
    ]
    for a, b, lab, ex in E:
        d.append(f'  {a} -> {b} [label="{lab}"{", " + ex if ex else ""}];\n')
    d.append('  { rank=same; cl42; as5311; prox; vib; sdr; ddr; ps14; rc; }\n')
    d.append('  chain -> pi [style=invis];\n')
    d.append('}\n')
    return "".join(d)


def block():
    IMG.mkdir(exist_ok=True)
    dot = block_dot()
    (IMG / "phb-block.dot").write_text(dot)
    if shutil.which("dot"):
        for fmt in ("svg", "png"):
            args = ["dot", f"-T{fmt}", str(IMG / "phb-block.dot"), "-o", str(IMG / f"phb-block.{fmt}")]
            if fmt == "png":
                args.insert(1, "-Gdpi=110")
            subprocess.run(args, check=True)
    else:
        print("graphviz's dot is not on the PATH: wrote img/phb-block.dot only")


SHEET_TITLES = {
    "1 power": "Sheet 1 of 3: power entry, the isolated 5 V and the 48 V pass-through with its Hall sensors",
    "2 logic": "Sheet 2 of 3: the logic domain (the Pico 2, its watchdog, the CL42T and AS5311 interfaces, the ADC inputs)",
    "3 field": "Sheet 3 of 3: across the barrier (the switches' isolated inputs, the vibrator's H-bridge and its Hall sensor)",
}


def schematic():
    """Draws img/phb-schematic-<n>.{svg,png} from phb_netlist.PARTS: each IC and connector with its pins, a net label
    at every pin (colored by domain), and the two-terminal parts in a grid with their nets at each end. A net-label
    schematic: parts with the same net label are connected."""
    import matplotlib
    import schemdraw
    import schemdraw.elements as elm

    matplotlib.rcParams["svg.hashsalt"] = "phb-schematic"  # fixed clip-path ids, so re-runs diff cleanly

    import phb_netlist as nl
    col = {nl.L: "#1d4ed8", nl.F24: "#b45309", nl.F12: "#15803d", nl.F48: "#be123c"}
    dname = {nl.L: "logic (the Pi's ground)", nl.F24: "24 V field", nl.F12: "12 V field", nl.F48: "48 V field"}
    CW = 0.115  # width of a character at fontsize 9, in drawing units (measured by eye)
    for sheet in sorted({p["sheet"] for p in nl.PARTS}):
        parts = [p for p in nl.PARTS if p["sheet"] == sheet]
        boxes = [p for p in parts if p["kind"] in ("ic", "conn")]
        twos = [p for p in parts if p["kind"] not in ("ic", "conn")]
        with schemdraw.Drawing(show=False) as d:
            d.config(fontsize=9, unit=2.0, lw=1.1)
            d += elm.Label().at((0, 3.2)).label(f"Piston and hopper board (issue 552), draft: {SHEET_TITLES[sheet]}",
                                                 halign="left", fontsize=14)
            lx = 0.0
            for dom in (nl.L, nl.F24, nl.F12, nl.F48):
                d += elm.Label().at((lx, 2.3)).label(f"\u25a0 {dname[dom]}", halign="left", color=col[dom], fontsize=11)
                lx += 0.105 * 11 / 9 * (len(dname[dom]) + 4) + 0.8
            d += elm.Label().at((0, 1.5)).label(
                "Net labels are connections: every pin with the same label is one net. NC: no connection. "
                "Pin names as in the datasheets; numbers where the package is fixed.", halign="left", fontsize=9,
                color="#4b5563")
            x, y, row_h, maxw = 0.0, -0.4, 0.0, 62.0
            for p in boxes:
                pins = p["pins"]
                # schemdraw stacks a side's pins from the bottom up: reverse the left side so pin 1 is at the top
                # left and the package's order runs down the left and back up the right, as on the part
                if p["kind"] == "conn":
                    left, right = [], pins[::-1]
                else:
                    h = (len(pins) + 1) // 2
                    left, right = pins[:h][::-1], pins[h:]
                lab = lambda q: max([len(n) for _, n, _, _ in q] or [0])
                netw = lambda q: max([len(nt) for _, _, nt, _ in q] or [0])
                w = max(2.2, 0.6 + CW * (lab(left) + lab(right)) + 0.6, CW * (len(p["value"]) + 2))
                lw, rw = (0.9 + CW * netw(left)) if left else 0.3, (0.9 + CW * netw(right)) if right else 0.3
                cellw = lw + w + rw + 1.2
                hgt = 0.6 * max(len(left), len(right)) + 0.6
                if x + cellw > maxw and x > 0:
                    x, y, row_h = 0.0, y - row_h - 1.6, 0.0
                ic_pins = []
                for i, (num, name, net, dom) in enumerate(left):
                    ic_pins.append(elm.IcPin(name=name, pin=num, side="left", anchorname=f"L{i}"))
                for i, (num, name, net, dom) in enumerate(right):
                    ic_pins.append(elm.IcPin(name=name, pin=num, side="right", anchorname=f"R{i}"))
                ic = elm.Ic(pins=ic_pins, w=w, pinspacing=0.6, leadlen=0.45, plblsize=8)
                ic.label(f"{p['ref']}  {p['value']}", loc="top", fontsize=9.5)
                top = y
                ic = ic.at((x + lw, top - hgt))
                d += ic
                for side, q in (("L", left), ("R", right)):
                    for i, (num, name, net, dom) in enumerate(q):
                        ax, ay = ic.absanchors[f"{side}{i}"]
                        sgn = -1 if side == "L" else 1
                        if net.startswith("NC_"):
                            d += elm.Label().at((ax + sgn * 0.15, ay)).label("NC", halign="right" if side == "L" else "left",
                                                                           color="#6b7280", fontsize=8)
                            continue
                        d += elm.Line().at((ax, ay)).to((ax + sgn * 0.3, ay)).color(col[dom])
                        d += elm.Label().at((ax + sgn * 0.38, ay)).label(net, halign="right" if side == "L" else "left",
                                                                        color=col[dom], fontsize=8.5)
                row_h = max(row_h, hgt + 1.2)
                x += cellw
            # two-terminal parts in a grid below
            y2 = y - row_h - 1.4
            colw, ncol = 10.0, 6
            for k, p in enumerate(twos):
                cx, cy = (k % ncol) * colw, y2 - (k // ncol) * 1.9
                (n1, a1, net1, d1), (n2, a2, net2, d2) = p["pins"]
                sx = cx + 3.6
                E = {"r": elm.Resistor, "c": elm.Capacitor, "d": elm.Diode, "tvs": elm.Zener, "led": elm.LED,
                     "f": elm.Fuse}[p["kind"]]
                d += E().at((sx, cy)).right().length(2.6).label(f"{p['ref']} {p['value']}", loc="top", fontsize=8)
                d += elm.Label().at((sx - 0.1, cy)).label(net1, halign="right", color=col[d1], fontsize=8.5)
                d += elm.Label().at((sx + 2.7, cy)).label(net2, halign="left", color=col[d2], fontsize=8.5)
            stem = "phb-schematic-" + sheet.split()[0]
            d.save(str(IMG / f"{stem}.svg"))
            d.save(str(IMG / f"{stem}.png"), dpi=110)
            # drop the timestamp so a re-run with no change leaves the SVG unchanged in git
            svg = IMG / f"{stem}.svg"
            svg.write_text(re.sub(r"\s*<dc:date>[^<]*</dc:date>", "", svg.read_text()))


if __name__ == "__main__":
    import sys as _sys
    _sys.path.insert(0, str(HERE))
    block()
    schematic()
