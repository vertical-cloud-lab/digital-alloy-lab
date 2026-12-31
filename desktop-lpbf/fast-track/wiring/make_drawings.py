"""Flat drawings (DXF for the shop or SendCutSend, PNG to read) of FT-1's small wiring and gas parts (issue 488).

    /tmp/venv/bin/python desktop-lpbf/fast-track/wiring/make_drawings.py      # needs ezdxf and matplotlib

Writes wiring/drawings/<part>.dxf and .png, and drawings/README.md (an index with every hole table). Every part is a
flat plate or a cut length of angle, drawn in mm, seen from the face named in its title. Sources and labels: each
part's note says which numbers come from the FT-1 model (model), a maker's document (source) or this design's
judgment (estimate).

The parts:
- back panel holes (from out/holes-back-panel.csv, make_wiring.py) and the cabinet body's gland holes;
- the gas panel plate (re-plumbed: the main valve G-01 ahead of the flowmeter) and its valve brackets;
- the stack-light plate on the back-right gantry post;
- the lid switch's mounting holes in the box wall and its key bracket on the door;
- the beam-tube switch's bracket on the lens collar, the sliding keeper that carries its key, and the keeper's tabs;
- the 67L075 temperature switches' saddles on the beam tube and the window ring.
"""
from __future__ import annotations

import csv
import math
import textwrap
import pathlib

import ezdxf
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt                       # noqa: E402
from matplotlib.patches import Circle, Rectangle      # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "drawings"
OUT.mkdir(exist_ok=True)

DRAWINGS = []      # (name, title, material, qty, notes, holes rows, png path)


class Part:
    """A flat outline (list of closed polylines) with holes and slots; units mm; x right, y up, origin as stated."""

    def __init__(self, name, title, material, qty, origin, notes):
        self.name, self.title, self.material, self.qty, self.origin, self.notes = name, title, material, qty, \
            origin, notes
        self.outlines, self.holes, self.slots, self.lines, self.texts, self.rects = [], [], [], [], [], []

    def rect(self, x0, y0, x1, y1):
        self.outlines.append([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])

    def poly(self, pts):
        self.outlines.append(list(pts))

    def hole(self, hid, x, y, d, what, basis="estimate"):
        self.holes.append(dict(id=hid, x=round(x, 2), y=round(y, 2), d=d, what=what, basis=basis))

    def slot(self, hid, x0, y0, x1, y1, w, what, basis="estimate"):
        self.slots.append(dict(id=hid, x0=x0, y0=y0, x1=x1, y1=y1, w=w, what=what, basis=basis))

    def line(self, x0, y0, x1, y1, layer="BEND"):
        self.lines.append((x0, y0, x1, y1, layer))

    def ghost(self, x0, y0, x1, y1, label):
        """A dashed outline of a part mounted on this one (not cut)."""
        self.rects.append((x0, y0, x1, y1, label))

    def text(self, x, y, s, size=3.0):
        self.texts.append((x, y, s, size))

    # ---------------------------------------------------------------------------------------------------------------
    def save(self):
        doc = ezdxf.new("R2010", setup=True)
        doc.units = ezdxf.units.MM
        for lay, col in (("CUT", 7), ("HOLES", 1), ("BEND", 3), ("NOTES", 8), ("MOUNTED", 5)):
            doc.layers.add(lay, color=col)
        msp = doc.modelspace()
        for o in self.outlines:
            msp.add_lwpolyline(o, close=True, dxfattribs={"layer": "CUT"})
        for h in self.holes:
            msp.add_circle((h["x"], h["y"]), h["d"] / 2, dxfattribs={"layer": "HOLES"})
        for s in self.slots:
            _dxf_slot(msp, s)
        for x0, y0, x1, y1, lay in self.lines:
            msp.add_line((x0, y0), (x1, y1), dxfattribs={"layer": lay, "linetype": "DASHED"})
        for x0, y0, x1, y1, lab in self.rects:
            msp.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], close=True,
                               dxfattribs={"layer": "MOUNTED", "linetype": "DASHED"})
        for h in self.holes:
            msp.add_text(h["id"], height=2.5, dxfattribs={"layer": "NOTES"}).set_placement(
                (h["x"] + h["d"] / 2 + 1.0, h["y"] + 1.0))
        dxf = OUT / f"{self.name}.dxf"
        doc.saveas(dxf)
        self._png()
        DRAWINGS.append(self)
        return dxf

    def _png(self):
        xs = [p[0] for o in self.outlines for p in o]
        ys = [p[1] for o in self.outlines for p in o]
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        scale = 7.0 / max(w, h, 1.0)
        fig, ax = plt.subplots(figsize=(max(w * scale, 4.5) + 0.6, max(h * scale, 3.0) + 1.4), dpi=140)
        for o in self.outlines:
            ax.fill([p[0] for p in o], [p[1] for p in o], facecolor="#dde3e8", edgecolor="#1f2a33", lw=1.2)
        for x0, y0, x1, y1, lab in self.rects:
            ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ls="--", lw=0.8, ec="#4a6fa5"))
            ax.text((x0 + x1) / 2, (y0 + y1) / 2, lab, ha="center", va="center", fontsize=5.5, color="#4a6fa5")
        for hh in self.holes:
            ax.add_patch(Circle((hh["x"], hh["y"]), hh["d"] / 2, fill=True, fc="white", ec="#b03a2e", lw=0.9))
            ax.text(hh["x"] + hh["d"] / 2 + 0.8, hh["y"] + 0.8, hh["id"], fontsize=5.5, color="#b03a2e")
        for s in self.slots:
            ang = math.atan2(s["y1"] - s["y0"], s["x1"] - s["x0"])
            r = s["w"] / 2
            pts = [(s["x1"] + r * math.cos(ang + a), s["y1"] + r * math.sin(ang + a))
                   for a in [math.pi / 2 - k * math.pi / 12 for k in range(13)]]
            pts += [(s["x0"] + r * math.cos(ang + a), s["y0"] + r * math.sin(ang + a))
                    for a in [-math.pi / 2 - k * math.pi / 12 for k in range(13)]]
            ax.fill([q[0] for q in pts], [q[1] for q in pts], fc="white", ec="#b03a2e", lw=0.9)
            ax.text(max(s["x0"], s["x1"]) + r + 0.8, max(s["y0"], s["y1"]) + 0.8, s["id"], fontsize=5.5,
                    color="#b03a2e")
        for x0, y0, x1, y1, lay in self.lines:
            ax.plot([x0, x1], [y0, y1], ls="--", lw=0.8, color="#2e7d32")
        for x, y, s, size in self.texts:
            ax.text(x, y, s, fontsize=size * 1.6, color="#333333")
        ax.set_aspect("equal")
        ax.set_xlim(min(xs) - 0.06 * w - 5, max(xs) + 0.06 * w + 5)
        ax.set_ylim(min(ys) - 0.06 * h - 5, max(ys) + 0.06 * h + 5)
        head = f"{self.title}\n{self.material}, qty {self.qty}; {w:.1f} x {h:.1f} mm; origin: {self.origin}"
        width = max(60, int(fig.get_size_inches()[0] * 15))
        ax.set_title("\n".join(textwrap.fill(t, width) for t in head.split("\n")), fontsize=7.0)
        ax.tick_params(labelsize=6)
        ax.grid(True, lw=0.3, alpha=0.5)
        fig.tight_layout()
        fig.savefig(OUT / f"{self.name}.png")
        plt.close(fig)


def _dxf_slot(msp, s):
    x0, y0, x1, y1, r = s["x0"], s["y0"], s["x1"], s["y1"], s["w"] / 2
    ang = math.atan2(y1 - y0, x1 - x0)
    nx, ny = -math.sin(ang) * r, math.cos(ang) * r
    msp.add_line((x0 + nx, y0 + ny), (x1 + nx, y1 + ny), dxfattribs={"layer": "HOLES"})
    msp.add_line((x0 - nx, y0 - ny), (x1 - nx, y1 - ny), dxfattribs={"layer": "HOLES"})
    a = math.degrees(ang)
    msp.add_arc((x1, y1), r, a - 90, a + 90, dxfattribs={"layer": "HOLES"})
    msp.add_arc((x0, y0), r, a + 90, a + 270, dxfattribs={"layer": "HOLES"})


def read_csv(name):
    with open(HERE / "out" / name, newline="") as f:
        return list(csv.DictReader(f))


# =====================================================================================================================
# 1. The back panel's holes and the cabinet body's gland holes (positions from make_wiring.py's tables)
# =====================================================================================================================
def back_panel():
    import json
    pos = json.loads((HERE / "out" / "positions.json").read_text())
    _, _, pw, ph = pos["cab"]["panel"]
    p = Part("back-panel", "Control cabinet back panel (Saginaw SCE-24P24): drill and tap", "1/8 in. steel, "
             "as supplied", 1, "the panel's lower-left corner, component side", "positions: out/holes-back-panel.csv")
    p.rect(0, 0, pw, ph)
    for r in read_csv("holes-back-panel.csv"):
        d = {"M6": 5.0, "M4": 3.3, "M5": 4.2}.get(r["feature"][:2], 4.5)
        if r["feature"].startswith("Ø"):                  # a through hole: its diameter is in the feature
            d = float(r["feature"][1:].split()[0])
        p.hole(r["id"], float(r["x_mm"]), float(r["y_mm"]), d, f"{r['feature']}: {r['what']}", r["basis"])
    p.save()


def cabinet_body():
    rows = read_csv("holes-cabinet-body.csv")
    hole = {r["gland"]: r for r in rows}
    b = Part("cabinet-bottom", "Control cabinet bottom: gland holes (outside view)", "the cabinet's 16 ga steel", 1,
             "the bottom's corner at the hinge side and the back, x across (u), y out from the back (w)",
             "out/holes-cabinet-body.csv")
    b.rect(0, 0, 609.6, 203.2)
    for r in rows:
        if r["face"] == "bottom":
            b.hole(r["gland"], float(r["a_mm"]), float(r["b_mm"]), float(r["hole_mm"]),
                   f"{r['thread']} gland ({r['status']})", r["basis"])
    b.save()
    s = Part("cabinet-right-side", "Control cabinet right side (the +u wall): new gland holes (outside view)",
             "the cabinet's 16 ga steel", 1, "the side's corner at the bottom and the back, x out from the back (w), "
             "y up (v)", "out/holes-cabinet-body.csv")
    s.rect(0, 0, 203.2, 609.6)
    for r in rows:
        if r["face"] == "right side":
            s.hole(r["gland"], float(r["b_mm"]), float(r["a_mm"]), float(r["hole_mm"]), f"{r['thread']} gland "
                   f"({r['status']})", r["basis"])
    s.save()
    return hole


# =====================================================================================================================
# 2. The gas panel plate, re-plumbed, and its brackets
# =====================================================================================================================
PANEL_W, PANEL_H, PANEL_T = 380.0, 460.0, 6.35          # model (gv_model.gas_panel)
X_RMC = 40.0                                             # the RMC-104's axis from the plate's left edge (model)
Z_RMC_IN, Z_RMC_OUT = 65.4, 376.6                        # its back ports' centers from the plate's bottom (model)


def gas_panel():
    p = Part("gas-panel-plate", "Gas panel plate, front view (re-plumbed: G-01 and the flow cap ahead of the "
             "RMC-104)", "1/4 in. (6.35) 6061-T6 plate", 1, "the plate's lower-left corner, seen from the front",
             "see GAS.md section 1")
    p.rect(0, 0, PANEL_W, PANEL_H)
    # the RMC-104's two back ports (model) and its own mounting screws (pattern not read: drill on arrival)
    p.hole("P1", X_RMC, Z_RMC_IN, 30.0, "RMC-104 inlet port (1/2 NPT) and its bushing pass through", "model")
    p.hole("P2", X_RMC, Z_RMC_OUT, 30.0, "RMC-104 outlet port (1/2 NPT) and its fitting pass through", "model")
    p.ghost(X_RMC - 32.0, Z_RMC_IN - 30.0, X_RMC + 32.0, Z_RMC_OUT + 30.0, "RMC-104\n(face)")
    # the main needle valve's knob through the plate, beside the meter (panel nut)
    xn, zn = 105.0, 250.0
    p.hole("P3", xn, zn, 12.7, "main needle valve's bonnet nut (McMaster 7833K76, as the low-flow valve: 1/2 in. "
           "hole; check the nut on arrival)", "estimate")
    p.ghost(xn - 18.0, zn - 18.0, xn + 18.0, zn + 18.0, "main\nneedle")
    # the box pressure gauge (Magnehelic 2010 class) on the face: three surface-mount screws and a hole for its
    # back ports' tubing
    xg, zg = 290.0, 230.0
    for k, a in enumerate((90.0, 210.0, 330.0)):
        r = 104.8 / 2                                    # 4-1/8 in. bolt circle (Dwyer's surface mount: estimate)
        p.hole(f"G{k + 1}", xg + r * math.cos(math.radians(a)), zg + r * math.sin(math.radians(a)), 3.6,
               "box pressure gauge: #6-32 surface-mount screw (check Dwyer's drawing)", "estimate")
    p.hole("G4", xg, zg, 25.4, "the gauge's two 1/8 NPT back ports and their barbs pass through", "estimate")
    p.ghost(xg - 60.0, zg - 60.0, xg + 60.0, zg + 60.0, "box pressure gauge\n0-10 in. w.c.")
    # the room O2 monitor (OX-6) on its 4 x 4 box, top right (model: x 280, its bottom 310 up)
    xo, zo = 280.0, 365.0
    for k, (dx, dz) in enumerate(((-41.3, -41.3), (41.3, 41.3))):
        p.hole(f"O{k + 1}", xo + dx, zo + dz, 4.5, "OX-6's 4 x 4 box: M4 (or #8) through, nut behind", "estimate")
    p.ghost(xo - 52.0, zo - 52.0, xo + 52.0, zo + 52.0, "OX-6 (G-07)")
    # brackets behind the plate: M4 taps (the brackets' flanges); positions match gas_brackets()
    for hid, x, z in BRACKET_TAPS:
        p.hole(hid, x, z, 3.3, "M4 x 0.7 tap: a valve bracket's flange (M4 x 10 pan + washer)", "estimate")
    # the feet: two 2 x 2 x 1/4 in. angles, 40 wide, under the plate's back (model); two M5 taps each
    for k, x0 in enumerate((20.0, PANEL_W - 60.0)):
        for j, dx in enumerate((10.0, 30.0)):
            p.hole(f"F{2 * k + j + 1}", x0 + dx, 30.0, 4.2, "M5 x 0.8 tap: a foot (M5 x 12 flat head from the "
                   "foot's side, the foot's leg against the plate's back)", "model (feet) + estimate (screws)")
    # J2 (junction box) on the plate's back, lower right: two M4 taps
    for k, (x, z) in enumerate(((300.0, 75.0), (350.0, 75.0))):
        p.hole(f"J{k + 1}", x, z, 3.3, "J2's back: M4 x 0.7 tap (M4 x 10 pan)", "estimate")
    p.ghost(290.0, 50.0, 360.0, 105.0, "J2 (behind)")
    p.save()


# Brackets behind the plate (x from the left as seen from the FRONT, z from the bottom): id, x, z of each M4 tap.
BRACKET_TAPS = [
    # B1: the inlet adapter and the flow-cap orifice holder, low (the hose comes up from below)
    ("B1a", 215.0, 40.0), ("B1b", 249.0, 40.0),
    # B2: G-01 (8077K237), coil up, on a shelf
    ("B2a", 150.0, 120.0), ("B2b", 200.0, 120.0),
    # B3: G-02 (ASCO 8262G022) on the low-flow branch, on a shelf above G-01
    ("B3a", 150.0, 200.0), ("B3b", 200.0, 200.0),
    # B4: the low-flow needle valve (7833K76), vertical strap
    ("B4a", 175.0, 260.0), ("B4b", 175.0, 290.0),
    # B5: G-03 (vent, ASCO 8262G022) on the meter's outlet, vertical strap
    ("B5a", 120.0, 395.0), ("B5b", 120.0, 425.0),
]


def gas_brackets():
    # B2/B3: a shelf-and-flange angle, 3 mm 6061, cut from 1-1/2 x 1-1/2 x 1/8 in. angle: flange on the plate (two M4
    # clearance holes), shelf under the valve body (two holes for the valve's own mounting screws, read on arrival)
    for nm, title in (("B2", "G-01 (8077K237) shelf bracket"), ("B3", "G-02 (ASCO 8262G022) shelf bracket")):
        p = Part(f"gas-bracket-{nm}", f"Gas panel bracket {nm}: {title}, flat pattern (bend dashed)",
                 "1/8 in. (3.18) 5052-H32 sheet, bent 90 deg, inside radius 3", 1,
                 "the flange's lower-left corner; flange 0-35, bend at 35, shelf 35-80",
                 "or cut 70 wide from 1-1/2 x 1-1/2 x 1/8 in. 6061 angle (no bend)")
        p.rect(0, 0, 70.0, 80.0)
        p.line(0, 35.0, 70.0, 35.0)
        p.hole("a", 10.0, 17.5, 4.5, "M4 clearance to the plate's tap", "estimate")
        p.hole("b", 60.0, 17.5, 4.5, "M4 clearance to the plate's tap", "estimate")
        p.slot("s1", 20.0, 62.0, 50.0, 62.0, 4.5, "slot for the valve's base screws: drill to the valve's own "
               "pattern on arrival", "estimate")
        p.text(2.0, 72.0, "shelf (under the valve)")
        p.text(2.0, 5.0, "flange (on the plate)")
        p.save()
    for nm, title in (("B4", "low-flow needle valve strap"), ("B5", "G-03 strap")):
        p = Part(f"gas-bracket-{nm}", f"Gas panel bracket {nm}: {title}, flat pattern (bend dashed)",
                 "1/8 in. (3.18) 5052-H32 sheet, bent 90 deg", 1, "the flange's lower-left corner",
                 "a strap past the valve's bonnet, the valve held by its bonnet nut")
        p.rect(0, 0, 30.0, 90.0)
        p.line(0, 50.0, 30.0, 50.0)
        p.hole("a", 15.0, 10.0, 4.5, "M4 clearance", "estimate")
        p.hole("b", 15.0, 40.0, 4.5, "M4 clearance", "estimate")
        p.hole("c", 15.0, 72.0, 12.7, "the valve's bonnet or a 1/2 in. hole for its panel nut: check on arrival",
               "estimate")
        p.save()
    p = Part("gas-bracket-B1", "Gas panel bracket B1: inlet adapter and flow-cap holder, flat pattern",
             "1/8 in. (3.18) 5052-H32 sheet, bent 90 deg", 1, "the flange's lower-left corner",
             "holds the hose adapter's hex in a 7/8 in. (22.2) slot so the hose nut can be tightened against it")
    p.rect(0, 0, 50.0, 75.0)
    p.line(0, 35.0, 50.0, 35.0)
    p.hole("a", 8.0, 17.5, 4.5, "M4 clearance", "estimate")
    p.hole("b", 42.0, 17.5, 4.5, "M4 clearance", "estimate")
    p.hole("c", 25.0, 57.0, 14.5, "the adapter's thread passes; its hex bears on the plate", "estimate")
    p.save()


# =====================================================================================================================
# 3. The stack-light plate (on the back-right gantry post's top: 80/20 45-4545)
# =====================================================================================================================
def stack_plate():
    p = Part("stack-light-plate", "Stack-light plate: PATLITE LR4 on the back-right gantry post (80/20 45-4545)",
             "3 mm 6061-T6 (or 0.125 in. 5052)", 1, "the post's center (x toward the light, +x in the model)",
             "model: ft_electrical.stack()")
    p.rect(-15.0, -25.0, 70.0, 25.0)
    p.hole("A", 0.0, 0.0, 13.0, "M12 x 20 button head + washer into the post's core (80/20 45-4545's 10.00 bore, "
           "tapped M12 x 1.75, 25 deep)", "model (bore) + estimate (tap)")
    p.hole("B", 16.0, 0.0, 6.0, "Ø6 x 12 dowel pin, pressed: drops into the post's +x T-slot end (anti-rotation)",
           "estimate")
    for k, (dx, dy) in enumerate(((0.0, -15.0), (12.99, 7.5), (-12.99, 7.5))):
        p.hole(f"S{k + 1}", 45.0 + dx, dy, 3.4, "the tower's M3 stud: its own nut (3 supplied) and a washer under "
               "the plate", "source (PATLITE LR4: three M3 studs, 120 deg on Ø30)")
    p.hole("C", 45.0, 0.0, 13.0, "the tower's 1300 mm pigtail (PATLITE's wire hole is Ø12.5)", "source (PATLITE "
           "LR4)")
    p.save()


# =====================================================================================================================
# 4. The lid switch (D4NS-4CF on the box's latch-side wall) and its key bracket on the door
# =====================================================================================================================
D4NS = dict(top=41.0, holes=((-10.0, 0.0), (10.0, 0.0)), slot_pitch=15.0)     # source: Omron CSM1235 (ef_safety.py)


def lid_switch():
    p = Part("lid-switch-wall-holes", "Lid switch: holes in the box's front (latch-side) wall, outside view",
             "the box wall: 14 ga 304 (1.905)", 1, "the wall's top edge at the box's right end (x left along "
             "the wall, y down)", "model: ef_parts.box_interlock(); Omron D4NS datasheet (ef_safety.py)")
    p.rect(0, -110.0, 120.0, 0.0)
    xc, zd = 43.0, -56.0                                    # the switch's center 43 in from the right end; datum 56 down
    for k, (dx, _) in enumerate(D4NS["holes"]):
        p.hole(f"W{k + 1}", xc + dx, zd, 6.0, "M4 closed-end (sealed) rivet nut, 304, grip 0.5-3.0: the switch's "
               "figure-8 holes' lower lobes, 20 apart", "source (Omron) + estimate (rivet nut)")
    p.ghost(xc - 15.5, zd - 55.0, xc + 15.5, zd + 41.0, "D4NS-4CF\nhead up")
    p.save()
    k = Part("lid-switch-key-bracket", "Lid switch key bracket (D4DS-K1 on the door's top), flat pattern",
             "cut 30 wide from 1-1/2 x 1-1/2 x 1/8 in. 6061-T6 angle", 1,
             "the bend's outside corner; leg (key) to -y, foot (on the door) to +y", "model: ef_safety.key_bracket("
             "drop 23.3, reach 40.1); the key's slots: Omron D4DS-K1")
    k.rect(-15.0, -23.3, 15.0, 40.1)
    k.line(-15.0, 0.0, 15.0, 0.0)
    for j, dx in enumerate((-7.5, 7.5)):
        k.hole(f"K{j + 1}", dx, -13.0, 3.3, "M4 x 0.7 tap: the key's two slots (15 pitch), M4 x 6 pan + lock "
               "washer", "source (Omron D4DS-K1)")
        k.slot(f"D{j + 1}", dx, 20.0, dx, 30.0, 4.5, "M4 into a closed-end rivet nut in the door's top: slotted "
               "10 mm to set the key's stand-off (0.5-3 mm off the head)", "estimate")
    k.text(-14.0, -21.0, "leg: the key")
    k.text(-14.0, 35.0, "foot: on the door")
    k.save()


# =====================================================================================================================
# 5. The beam-tube switch: a bracket on the lens collar, a sliding keeper carrying the key, two tabs on the shells
# =====================================================================================================================
def beam_tube_switch():
    """Two D4NS-4CF, one per half-shell: each key rides on its own half and leaves its switch along +-x as the half
    slides out (the tube's center section splits in the y-z plane; ft_model MK-10). Both switches lie on their sides
    on one plate at the +y seam, hung from the lens collar; their NC contacts run in series, channel by channel."""
    b = Part("tube-switch-bracket", "Beam-tube switch bracket: two D4NS-4CF at the +y seam, hung from the lens "
             "collar; flat pattern (the foot bends 90 deg toward the tube)", "3 mm 5052-H32 sheet (or 6061-T6 "
             "plate and a bolted 1 x 1 x 1/8 in. angle for the foot)", 1,
             "the tube's axis (x along the model's x, y up = the model's z, from the collar's underside z 285)",
             "switch 1 (upper) head toward +x takes the +x half's key; switch 2 (lower) head toward -x takes the "
             "-x half's key; check the toggle clamps' places before cutting")
    b.rect(-70.0, -85.0, 70.0, 0.0)              # the plate: z 200-285 (y = z - 285)
    b.rect(-30.0, 0.0, 30.0, 36.0)               # the foot (flat): bends at y 0 toward the tube, under the collar
    b.line(-30.0, 0.0, 30.0, 0.0)
    for k, (xd, zc, sw) in enumerate(((-11.0, 262.0, 1), (11.0, 222.0, 2))):
        for j, dz in enumerate((-10.0, 10.0)):
            b.hole(f"S{sw}{'ab'[j]}", xd, zc - 285.0 + dz, 4.5, f"switch {sw}: M4 through its body's mounting hole, "
                   "spring washer, nyloc nut behind (Omron: M4 + spring washers, 0.5-0.7 N m)", "source (Omron "
                   "D4NS: holes 20 apart, 41 from the head's face) + estimate (layout)")
        lo, hi = (xd - 55.0, xd + 41.0) if sw == 1 else (xd - 41.0, xd + 55.0)     # body 55 past the datum (est.)
        b.ghost(lo, zc - 285.0 - 15.5, hi, zc - 285.0 + 15.5, f"D4NS {sw}: head to {'+x' if sw == 1 else '-x'}")
    for j, dx in enumerate((-15.0, 15.0)):
        b.hole(f"C{j + 1}", dx, 26.0, 4.5, "M4 into a new M4 tap in the lens collar's underside at r 58 (MK-10)",
               "estimate")
    b.save()
    k = Part("tube-switch-key-arm", "Beam-tube key arm (2: one per half-shell), flat pattern (bend dashed)",
             "3 mm 5052-H32 sheet, 20 wide, bent 90 deg", 2, "the base's lower-left corner",
             "base on the half-shell's outside near the +y seam (two M3 countersunk into M3 taps in the 3.5 mm "
             "wall, high-temperature epoxy under the base for the curve); arm out to the switch's head, the D4DS-K1 "
             "key on its end, blade pointing toward the seam")
    k.rect(0.0, 0.0, 20.0, 60.0)
    k.line(0.0, 20.0, 20.0, 20.0)
    k.hole("a", 10.0, 6.0, 3.4, "M3 countersunk, into the shell", "estimate")
    k.hole("b", 10.0, 14.0, 3.4, "M3 countersunk, into the shell", "estimate")
    for j, dx in enumerate((2.5, 17.5)):
        k.hole(f"K{j + 1}", dx, 52.0, 3.3, "M4 tap: the D4DS-K1 key (15 pitch), 2.4-2.8 N m with a spring washer",
               "source (Omron D4DS-K1, D4NS torque table)")
    k.save()


# =====================================================================================================================
# 6. Saddles for the four 67L075 (TO-220-style) temperature switches
# =====================================================================================================================
def ts_saddles():
    s = Part("ts-saddle-tube", "67L075 saddle for the beam tube (2 per half-shell set: one in each channel), "
             "flat face up", "6061-T6 block, 12 x 20 x 6, its back bored to the tube's Ø95 OD", 2,
             "the block's lower-left corner; the switch's tab lies on the flat face",
             "bond the saddle to the half-shell with high-temperature epoxy, or M3 x 8 into the wall; thermal "
             "compound under the switch's tab")
    s.rect(0.0, 0.0, 12.0, 20.0)
    s.hole("a", 6.0, 13.6, 2.5, "M3 x 0.5 tap, 5 deep: the switch's tab screw (M3 x 6 + lock washer, about 0.5 "
           "N m: check the 67L075 data sheet)", "estimate")
    s.save()
    w = Part("ts-window-ring", "67L075 on the window ring: two M3 taps in the ring's top face (MK-02)",
             "the window ring (6061)", 1, "the ring's center, seen from above (x toward +x, y toward +y)",
             "the switches lie flat on the ring's annulus outside the retaining flange; channel 1 at -x, "
             "channel 2 at +x")
    w.poly([(60.0 * math.cos(a), 60.0 * math.sin(a)) for a in [i * math.pi / 36 for i in range(72)]])
    for k, a in enumerate((180.0 + 30.0, -30.0)):
        r = 54.0
        w.hole(f"R{k + 1}", r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), 2.5, "M3 x 0.5 tap, 5 "
               "deep, between two window-stack screws", "estimate")
    w.save()


# =====================================================================================================================
# 7. The box relief (dead-weight pallet, GAS.md section 3) and the door's top: relief, vent and their holes
# =====================================================================================================================
def relief():
    b = Part("relief-body", "Box relief body, section through the axis (turned 6061-T6)", "6061-T6 round, Ø65", 1,
             "the axis at x 0; the flange's underside (on the gasket) at y 0; up = out of the box",
             "the spigot goes down through the door's Ø36.5 hole and takes an M36 x 1.5 thin nut (6061, 6 thick) "
             "inside; a 1.5 mm FKM flat gasket (Ø60 x Ø37) under the flange; 3 x M3 taps on a Ø52 circle hold the cap")
    # half-profile (r, y) mirrored: flange Ø60 x 5, raised land Ø32-34 x 2 on top, spigot M36 x 1.5 x 14 down, bore Ø32
    pr = [(16.0, -14.0), (18.0, -14.0), (18.0, 0.0), (30.0, 0.0), (30.0, 5.0), (17.0, 5.0), (17.0, 7.0),
          (16.0, 7.0)]
    b.poly(pr)
    b.poly([(-x, y) for x, y in pr])
    b.hole("M", 26.0, 2.5, 2.5, "M3 x 0.5 tap, 4 deep (x3 on Ø52, shown in section): the cap's screws", "estimate")
    b.hole("M'", -26.0, 2.5, 2.5, "the same (section)", "estimate")
    b.text(-15.0, -9.0, "bore Ø32 through")
    b.text(-15.0, 8.5, "land Ø32/Ø34, 2 high")
    b.text(19.0, -9.0, "M36 x 1.5")
    b.save()
    pl = Part("relief-pallet", "Box relief pallet, section through the axis (304)", "304 round Ø40 and Ø6 rod", 1,
              "the axis at x 0; the pallet's underside on the land at y 0", "the disc, stem and a 1.5 mm silicone disc (40A) "
              "bonded under it weigh about 130 g (R = 14.9 mbar bare; model); a brass slug (Ø20 x 12, bored 6.5, about "
              "28 g) and M6 washers on the stem's M6 top bring it to 161 g for R = 18.5 mbar (8.7 g a mbar); two jam "
              "nuts hold them")
    pl.poly([(-20.0, 0.0), (20.0, 0.0), (20.0, 12.0), (3.0, 12.0), (3.0, 45.0), (-3.0, 45.0), (-3.0, 12.0),
             (-20.0, 12.0)])
    pl.text(-19.0, 4.0, "Ø40 x 12 (120 g, 304)")
    pl.text(4.0, 30.0, "stem Ø6, M6 top 15")
    pl.save()
    c = Part("relief-cap", "Box relief cap and guide (flat top view; a cup Ø56 x 30, three side windows)",
             "6061 or 3D-printed PETG cup, 3 thick", 1, "the axis", "the stem rises through the guide hole (Ø6.5, "
             "a PTFE bush); the lift stops at 3 mm on the cap's underside; the windows send the discharge sideways")
    c.poly([(28.0 * math.cos(a), 28.0 * math.sin(a)) for a in [i * math.pi / 36 for i in range(72)]])
    c.hole("G", 0.0, 0.0, 10.0, "PTFE bush, Ø10 OD x Ø6.5 ID, pressed: the stem's guide", "estimate")
    for k, a in enumerate((90.0, 210.0, 330.0)):
        c.hole(f"S{k + 1}", 26.0 * math.cos(math.radians(a)), 26.0 * math.sin(math.radians(a)), 3.4,
               "M3 clearance to the body's taps", "estimate")
    c.save()
    d = Part("door-top", "Box door, top face: holes for the relief and the purge vent (seen from above)",
             "the Saginaw door, 0.075 in. 304", 1, "the door's front-left corner (front = the latch side); x along "
             "the box, y toward the hinge", "world (x, y) = (x - 231.2, y - 107.4): box centered at the deck's (-28, "
             "45); window ring and camera port from ft_model.py (check both against the CAD before cutting)")
    d.rect(0.0, 0.0, 406.4, 304.8)
    d.hole("R", 60.0, 254.8, 36.5, "box relief: M36 x 1.5 spigot (drawings/relief-body)", "estimate")
    d.hole("V", 346.4, 254.8, 14.6, "purge vent: 3/8 in. tube bulkhead union (Brennan's panel drill 14.6; check the "
           "Swagelok part's)", "source (Brennan) + estimate (place)")
    d.ghost(231.2 - 60.0, 97.4 - 60.0, 231.2 + 60.0, 97.4 + 60.0, "window ring Ø120\n(MK-02)")
    d.ghost(136.2 - 20.0, 57.4 - 20.0, 136.2 + 20.0, 57.4 + 20.0, "camera port")
    d.ghost(60.0 - 28.0, 254.8 - 28.0, 60.0 + 28.0, 254.8 + 28.0, "relief cap")
    d.save()


def index():
    L = ["<!-- generated by make_drawings.py -->", "# FT-1 wiring and gas: part drawings (issue 488)", "",
         "DXF (layers CUT, HOLES, BEND, MOUNTED, NOTES; mm) and a PNG of each. Labels: *model* = from the FT-1 "
         "model; *source* = a maker's document; *estimate* = this design's judgment, to check before cutting.", ""]
    for d in DRAWINGS:
        L += [f"## {d.title}", "", f"![{d.name}]({d.name}.png)", "",
              f"[`{d.name}.dxf`]({d.name}.dxf) · material: {d.material} · qty {d.qty} · origin: {d.origin}. "
              f"{d.notes}", ""]
        if d.holes or d.slots:
            L += ["| id | x | y | Ø or width | what | basis |", "|---|---:|---:|---:|---|---|"]
            for h in d.holes:
                L.append(f"| {h['id']} | {h['x']:.1f} | {h['y']:.1f} | {h['d']:g} | {h['what']} | {h['basis']} |")
            for s in d.slots:
                L.append(f"| {s['id']} (slot) | {s['x0']:.1f} to {s['x1']:.1f} | {s['y0']:.1f} to {s['y1']:.1f} | "
                         f"{s['w']:g} | {s['what']} | {s['basis']} |")
            L.append("")
    (OUT / "README.md").write_text("\n".join(L) + "\n")


def main():
    back_panel()
    cabinet_body()
    gas_panel()
    gas_brackets()
    stack_plate()
    lid_switch()
    beam_tube_switch()
    ts_saddles()
    relief()
    index()
    print(len(DRAWINGS), "drawings ->", OUT)


if __name__ == "__main__":
    main()
