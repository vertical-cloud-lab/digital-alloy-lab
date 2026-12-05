"""A walkthrough of the corrosion setup on the CubXL, as it stands on 2026-12-03, as a video.

Ben asked on #264 (2026-12-03): "make a video walking me through the entire setup". The two videos
before it (../build-animation/build-from-scratch.mp4, 9 Nov, and ../copper/cubxl-cu-spot.mp4, 28 Oct)
draw the deck as it was then: no deck keys, the shallower tray, the stir modules standing on the deck,
the 16.6 mm reference with a pin on top. This one draws the setup as the PR has it now, from the deck
down to one spot:

 1. The whole setup: every module on the stirrer deck, named, and the EZstat-Pro beside the CubXL.
 2. What one spot does (a card).
 3. The printed parts: the H2D plate, and the 13 pieces going back on with a 0.2 mm nozzle.
 4. A well lid.  5. The electrode cap, with the counterbored pins and the custom reference.
 6. The coupon tray: inserts, 12 pins, 4 keys, the bus; loading a station.
 7. The clip-in deck keys.  8. The under-deck stir modules.
 9. Setting up the deck, in order.  10. Wiring the EZstat-Pro (a card).
11. One spot, step by step, as copper/protocol.md section 4 runs it on the EZstat-Pro (no EIS).
12. The bench cell.  13. What's next (a card).

Geometry:
- The printed parts are this PR's STL files, in the deck frame they are drawn in (bom/cad, copper/cad).
- The deck plate has its pill slots on deck_keys.py's grid (X = 12.5 + 25 n, Y = 45 m, a best estimate),
  10 mm thick; each clip-in key is deck_keys.placed_key() in its pocket.
- The stir modules are byu-vcl#348's under-deck ones, at stirrers/deck_stir.py's places, drawn as
  render_deck_keys.py draws them: the collar and vial on the deck, the 49 x 44 mm frame and drive under it.
- The CubXL frame and head reuse copper/render_cubxl_cu.py (needs the capper's three STEP files,
  --capper-cad); the engine (keyframed objects, cards, tags) is ../build-animation/render_build.py.
- Heights are measured from the deck top. The 9-vial holder's vials stand 18 mm up in it, so a stirred
  vial's cap is 18 mm lower than theirs (deck_stir.py, VIAL_DROP).

    xvfb-run -a python render_walkthrough.py --capper-cad /tmp/byu-vcl-capper-cad --part 0/4   # one of 4
    python render_walkthrough.py --assemble
    xvfb-run -a python render_walkthrough.py --capper-cad /tmp/byu-vcl-capper-cad --only Spot --at 5,20
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
AC = HERE.parent
sys.path.insert(0, str(AC / "build-animation"))
sys.path.insert(0, str(AC / "copper"))
import parts_lib as PL  # noqa: E402
import render_build as RB  # noqa: E402  the engine: Obj, Shot, the 2D overlays
from render_build import (COL, FPS, H, INK, INK2, MUTED, ORANGE, PAPER, W, Card2D, Shot, chip, clock, ease,  # noqa: E402
                          font, lin, load, stl, wrap, T)

CU_CAD, BOM_CAD = AC / "copper" / "cad", AC / "bom" / "cad"
OUT = HERE / "walkthrough.mp4"
SEG = HERE / "_segments"
CACHE = Path(tempfile.gettempdir()) / "walkthrough-cache"
CAPPER_CAD = Path("/tmp/byu-vcl-capper-cad")
DATE = "3 Dec 2026"


def _module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


dk = _module("deck_keys", BOM_CAD / "deck_keys.py")
ds = _module("deck_stir", AC / "stirrers" / "deck_stir.py")
_RCC = {}


def rcc():
    """copper/render_cubxl_cu.py, loaded once, pointed at the capper's STEP files."""
    if "m" not in _RCC:
        m = _module("rcc", AC / "copper" / "render_cubxl_cu.py")
        m.CAD = CAPPER_CAD
        _RCC["m"] = m
    return _RCC["m"]


# ----------------------------------------------------------------------------------------- the look
RB.STATUS.update({
    "printed": ("PRINTED ON THE H2D", (21, 128, 61)),
    "reprint": ("REPRINTING: 0.2 MM NOZZLE", (194, 65, 12)),
    "arrived": ("ARRIVED", (37, 99, 235)),
    "ordered": ("ORDERED", (79, 70, 229)),
    "shipped": ("SHIPPED", (2, 132, 199)),
    "onhand": ("IN THE LAB", (107, 114, 128)),
    "todo": ("NOT ORDERED YET", (180, 83, 9)),
    "cut": ("CUT FROM STOCK", (14, 116, 144)),
    "partly": ("1 OF 4 BUILT", (180, 83, 9)),
    "step": ("HOW TO", (11, 11, 11)),
    "check": ("CHECK", (190, 18, 60)),
})


def topbar(d, chapter, n=None):
    d.rectangle([0, 0, W, 34], fill=(252, 252, 251, 235))
    ft = font(18, True)
    title = "The corrosion setup: a walkthrough"
    d.text((16, 7), title, font=ft, fill=INK)
    x = 16 + d.textlength(title, font=ft) + 12
    d.text((x, 10), ("·  " + chapter) if chapter else "", font=font(15), fill=INK2)
    d.text((W - 16, 10), f"PR #264 · {DATE} · not assembled yet", font=font(13), fill=INK2, anchor="ra")


RB.topbar = topbar  # render_build.overlay() looks the name up at call time

_CARD_X = W - 410  # render_build.side_card's x0
_card_bottom = [0.0]
_scratch = ImageDraw.Draw(Image.new("RGB", (8, 8)))
_tag_box0, _overlay0 = RB.tag_box, RB.overlay


def _card_h(title, lines):
    """render_build.side_card's height for this card, without drawing it."""
    ft, fl = RB.font(18, True), RB.font(14)
    nb = sum(len(RB.wrap(_scratch, ln.lstrip("!"), fl, 390 - 40)) + 1 for ln in lines)
    return 22 + 24 * len(RB.wrap(_scratch, title, ft, 390 - 28)) + 30 + 19 * nb


def _tag_box(d, xy, text, anchor_xy, small=False, alpha=1.0):
    x, y = xy
    tw = d.textlength(text, font=RB.font(13 if small else 15, True))
    if _card_bottom[0] and x + tw + 6 > _CARD_X - 8 and y - (13 if small else 15) - 5 < _card_bottom[0] + 8:
        x = _CARD_X - 8 - tw - 12
    _tag_box0(d, (x, y), text, anchor_xy, small, alpha)


def overlay(shot, pl, t, img):
    _card_bottom[0] = max([50 + _card_h(c[2], c[4]) for c in shot.cards if c[0] <= t <= c[1]], default=0.0)
    return _overlay0(shot, pl, t, img)


RB.tag_box, RB.overlay = _tag_box, overlay

_text0 = ImageDraw.ImageDraw.text


def _text(self, xy, text, fill=None, font=None, **kw):
    """ImageDraw.text that honours the fill's alpha. Pillow 13 draws text fully opaque whatever the alpha, on an
    RGB image with an RGBA draw, so card and tag text popped in ahead of its box and two cards overlapped for a
    frame at every change. Draw a mask instead, and paste the colour through it."""
    if isinstance(fill, tuple) and len(fill) == 4 and fill[3] < 255:
        if fill[3] <= 0:
            return
        x0, y0, x1, y1 = self.textbbox(xy, text, font=font, anchor=kw.get("anchor"))
        x0, y0 = int(x0) - 2, int(y0) - 2
        w, h = int(x1) - x0 + 4, int(y1) - y0 + 4
        mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mask).text((xy[0] - x0, xy[1] - y0), text, fill=fill[3], font=font, **kw)
        self._image.paste(fill[:3] if self._image.mode == "RGB" else fill[:3] + (255,), (x0, y0, x0 + w, y0 + h), mask)
        return
    return _text0(self, xy, text, fill=fill, font=font, **kw)


ImageDraw.ImageDraw.text = _text

_chip_alpha = [1.0]
_chip0, _side_card0 = RB.chip, RB.side_card


def _chip(d, x, y, status, size=12):
    """render_build.chip, fading with its card: the stock chip is always opaque, so it showed before its card
    did, and at a card change the old and new chips overlapped for a frame with no card behind them."""
    a = _chip_alpha[0]
    if a >= 0.999:
        return _chip0(d, x, y, status, size)
    text, col = RB.STATUS[status]
    f = RB.font(size, True)
    w = d.textlength(text, font=f) + 16
    d.rounded_rectangle([x, y, x + w, y + size + 10], radius=(size + 10) // 2, fill=col + (int(255 * a),))
    d.text((x + 8, y + 4), text, font=f, fill=(255, 255, 255, int(255 * a)))
    return w


def _side_card(d, title, status, lines, ident="", alpha=1.0, **kw):
    if alpha <= 0.02:
        return
    _chip_alpha[0] = alpha
    try:
        _side_card0(d, title, status, lines, ident, alpha, **kw)
    finally:
        _chip_alpha[0] = 1.0


RB.chip, RB.side_card = _chip, _side_card

C = dict(deck="#cfd8e1", part=COL["pla"], key="#eb6834", stir="#3b3f45", frame="#b9bdc2", collar="#2f3236",
         asw=COL["asw"], s01="#ece2b4", s10="#e2cf73", fe="#cfe0c8", acid="#f3e7c9", water=COL["water"])

# ----------------------------------------------------------------------------------------- deck numbers (mm, deck top z 0)
SX, SY, FACE = [185.0, 210.0, 235.0, 260.0], 240.0, 22.0      # stations, coupon face
LID_TOP, SEAT_C = 28.0, 28.0                                   # lid top; electrode cap's C origin when seated
CUPS = {"rinse 2": (30.0, 245.0), "rinse 1": (60.0, 245.0), "park": (90.0, 245.0)}
CUP_C = 45.0                                                   # C origin of the cap sitting on a cup
RACK1_AT, RACK2_AT = (276.582, 75.0), (251.582, 75.0)          # Ben's rack 1, and a second rack 1 one slot column left
TIP_TOP = 68.0
STIR = {k: v for k, v in ds.FOUR.items()}                      # A-D at x 75
STIR_LIQ = {"A": ("ASW (D1141)", C["asw"]), "B": ("ASW + 0.1 mg/L S", C["s01"]), "C": ("ASW + 10 mg/L S", C["s10"]),
            "D": ("spare: FeSO₄, non-sulfide nights", C["fe"])}
HOLDER_X, HOLDER_Y0 = 318.0, 35.0
HOLDER_VIALS = {"DI water": ((318.0, 35.0), C["water"]), "1 M HNO₃": ((318.0, 68.0), C["acid"])}
HOLDER_FLOOR = 18.0                                            # the holder's vials stand 18 mm up (deck_stir.VIAL_DROP)
VIAL_H, CAP_ABOVE = 57.0, 15.0                                 # VOA vial rim; the cap's top above it
TUBES = [(176.0 + 12.0 * k, y) for y in (36.0, 54.0) for k in range(8)]
TIP_WASTE = (387.5, 135.0)
PIP, CAM = (55.0, 11.0), (-40.0, 10.0)                         # tool offsets from the capper's axis
HANG, TIPLEN = 16.0, 35.0                                      # magnet face below the carriage; tip end below the nozzle
TRAVEL = 141.0                                                 # CubOS z 122 is about 19 mm above the deck top
PARK = (236.0, 25.0)
EZ_AT = (-265.0, 245.0, -56.0)                                 # beside the CubXL, on the bench
STATION_COLS = [("C71500 (70/30 Cu–Ni)", COL["cuni"]), ("C95800 (NAB)", COL["nab"]), ("C70600 (90/10 Cu–Ni)", COL["c706"]),
                ("PTFE blank", COL["ptfe"])]


# ----------------------------------------------------------------------------------------- geometry
def cached(name, make, tol=0.05):
    """A CadQuery solid, exported once to an STL in /tmp (atomically: four renders share the cache)."""
    CACHE.mkdir(exist_ok=True)
    f = CACHE / f"{name}.stl"
    if not f.exists():
        import cadquery as cq
        shp = make()
        wp = shp if isinstance(shp, cq.Workplane) else cq.Workplane().add(shp)
        tmp = CACHE / f"{name}.{os.getpid()}.stl"
        cq.exporters.export(wp, str(tmp), tolerance=tol, angularTolerance=0.2)
        os.replace(tmp, f)
    return load(f)


def deck_plate(x0=-80.0, y0=-55.0, x1=440.0, y1=385.0, name="deck_full"):
    """The deck plate, 10 mm thick, with its pill slots on deck_keys.py's grid."""
    def make():
        import cadquery as cq
        plate = cq.Workplane("XY").box(x1 - x0, y1 - y0, dk.DECK_T, centered=False).translate((x0, y0, -dk.DECK_T))
        pts = []
        for i in range(-10, 30):
            for j in range(-5, 15):
                x, y = dk.GRID_X0 + i * dk.PITCH_X, dk.GRID_Y0 + j * dk.PITCH_Y
                if x - dk.SLOT_W / 2 >= x0 + 6 and x + dk.SLOT_W / 2 <= x1 - 6 and y - dk.SLOT_L / 2 >= y0 + 6 and y + dk.SLOT_L / 2 <= y1 - 6:
                    pts.append((x, y))
        cut = cq.Workplane("XY").workplane(offset=-dk.DECK_T - 1).pushPoints(pts).slot2D(dk.SLOT_L, dk.SLOT_W, angle=90).extrude(dk.DECK_T + 2)
        return plate.cut(cut)
    return cached(name, make, 0.1)


def key_mesh(part, i):
    x, y, corner, z0 = dk.POCKETS[part][i]
    return cached(f"key_{part}_{i}", lambda: dk.placed_key(dk.KEY_PRESS, x, y, corner, z0), 0.03)


def keys_of(part):
    return [key_mesh(part, i) for i in range(len(dk.POCKETS[part]))]


def tip_mesh():
    return rcc().revolve([(0.0, 0.0), (0.45, 0.0), (2.6, 30.0), (2.9, 37.0), (3.3, 39.0), (0.0, 39.0)], 360, 0, res=24)


def vial_cap():
    """PANDA-BEAR's magnetic vial cap (STEP): top at local z 0.5, 18 mm deep."""
    return rcc().step_mesh("VialCap16mm", 1.5, 12)


def vial(prefix, x, y, z0, col, liq=36.0):
    vv = PL.voa_vial(liq)
    return [(f"{prefix}g", vv["glass"].translate((x, y, z0), inplace=False), COL["glass"], dict(opacity=0.33, specular=0.6)),
            (f"{prefix}l", vv["liquid"].translate((x, y, z0), inplace=False), col, dict(opacity=0.85)),
            (f"{prefix}c", vial_cap().translate((x, y, z0 + VIAL_H + CAP_ABOVE - 0.5), inplace=False), "#e3e1da", {})]


def stir_parts(nm, x, y):
    """byu-vcl#348's under-deck module: collar (two 12 mm bars over the slot columns and the ring) on the deck,
    the frame and the drive under it; two M3 x 12 clamp screws down through the collar into the frame's bosses."""
    bars = [PL.box(x + s * 12.5 - 6, y - 22, 0, x + s * 12.5 + 6, y + 22, 3.0) for s in (-1, 1)]
    ring = PL.revolve([(14.3, 0), (16.7, 0), (16.7, ds.COLLAR_TOP), (14.3, ds.COLLAR_TOP)], 64).translate((x, y, 0), inplace=False)
    frame = PL.box(x - 24.5, y - 22, -17.0, x + 24.5, y + 22, -dk.DECK_T)
    drive = PL.box(x - 22.5, y - 20, -dk.DECK_T - ds.DRIVE_BELOW, x + 22.5, y + 20, -17.0)
    fan = PL.cyl(19.0, -16.5, -14.0, x, y)
    screws = pv.merge([pv.merge([PL.cyl(2.75, 3.0, 6.0, x + sx * 12.5, y + sy * 15.0), PL.cyl(1.5, -16.0, 3.0, x + sx * 12.5, y + sy * 15.0)])
                       for sx, sy in ((-1, -1), (1, 1))])
    return {"collar": (pv.merge(bars + [ring]), C["collar"]), "frame": (frame, C["frame"]), "drive": (drive, C["stir"]),
            "fan": (fan, "#555a60"), "screws": (screws, "#9ea3a8")}


def flatted_coupon():
    return PL.flatted_disc()  # a 1 in bar slice with four flats 20 mm across: face z 0, back z -6


def custom_ref():
    """The custom leak-free reference (B19, ME order 13760): a 2.0 x 15.5 mm barrel with a bare silver-wire lead.
    Cap frame C: tip 3.0 mm below the skirt; the wire goes 1.8 mm up, bends into the -x groove and runs to the
    -x pin's hole, where the pin's wire-wrap joins it (build guide section 2, steps 5-6)."""
    frit = PL.cyl(1.0, -3.0, -2.0, res=32)
    barrel = PL.cyl(1.0, -2.0, 12.5, res=32)
    wire = PL.tube_path([(0, 0, 12.5), (0, 0, 14.0), (-0.6, 0, 14.42), (-10.4, 0, 14.42), (-11.0, 0, 14.2)], 0.15, 10)
    return frit, barrel, wire


ECAP_PARTS = [("body", "electrode_cap", COL["pla"]), ("disc", "steel_disc", COL["steel"]), ("carrier", "electrode_carrier", "#d8d4ca"),
              ("coil", "pt_coil", COL["pt"]), ("steel", "cap_hold_steel", COL["steel"])]


def ecap_meshes():
    out = [(k, load(CU_CAD / f"{s}.stl"), c) for k, s, c in ECAP_PARTS]
    frit, barrel, wire = custom_ref()
    out += [("frit", frit, "#f1ede2"), ("ref", barrel, COL["peek"]), ("agwire", wire, COL["silver"])]
    return out


def station_parts(i):
    """Coupon (or the PTFE blank), lid, pads and brass pins at station i, deck frame."""
    sx = SX[i]
    cpn = flatted_coupon() if i < 3 else load(CU_CAD / "ptfe_blank.stl")
    out = [(f"cpn{i}", cpn.translate((sx, SY, FACE), inplace=False), STATION_COLS[i][1], dict(specular=0.6 if i < 3 else 0.1)),
           (f"lid{i}", load(stl("well_lid_v2_006")).translate((sx, SY, FACE), inplace=False), COL["pla"], dict(specular=0.2)),
           (f"pads{i}", load(CU_CAD / "lid_pads.stl").translate((sx, SY, FACE), inplace=False), COL["copper"], dict(specular=0.8))]
    pins = pv.merge([PL.cyl(PL.DIMS["brass_rod"]["d"] / 2, 0, 6.0, sx + dx, SY + 15.0, res=20).translate((0, 0, FACE), inplace=False)
                     for dx in (-10.0, 10.0)])
    out.append((f"bpins{i}", pins, COL["brass"], dict(specular=0.8)))
    return out


def deck_groups():
    """Everything on the copper stirrer deck, in the order it goes on: group -> [(key, mesh, colour, kw)]."""
    g = {}
    stir = []
    for nm, (x, y) in STIR.items():
        for part, (m, col) in stir_parts(nm, x, y).items():
            stir.append((f"stir{nm}{part}", m, col, dict(specular=0.3)))
        stir += vial(f"sv{nm}", x, y, 0.0, STIR_LIQ[nm][1])
    g["stirrers"] = stir
    tray = [("tray", load(CU_CAD / "coupon_tray.stl"), C["part"], dict(specular=0.2))]
    tray += [(f"tkey{i}", m, C["key"], dict(specular=0.4)) for i, m in enumerate(keys_of("coupon_tray"))]
    for i in range(4):
        tray += station_parts(i)
    g["tray"] = tray
    cup = [("cupblock", load(BOM_CAD / "cup_block_3.stl"), C["part"], dict(specular=0.2))]
    cup += [(f"ckey{i}", m, C["key"], dict(specular=0.4)) for i, m in enumerate(keys_of("cup_block_3"))]
    cup += [("rinse2", PL.cyl(4.0, 8, 44, 30.0, 245.0), C["asw"], dict(opacity=0.8)),
            ("rinse1", PL.cyl(4.0, 8, 44, 60.0, 245.0), C["water"], dict(opacity=0.8))]
    g["cups"] = cup
    tube = PL.tube_05ml()
    tm = pv.merge([tube["body"], tube["lid"]])
    tr = [("tuberack", load(BOM_CAD / "tube_rack_2x8.stl"), C["part"], dict(specular=0.2))]
    tr += [(f"rkey{i}", m, C["key"], dict(specular=0.4)) for i, m in enumerate(keys_of("tube_rack_2x8"))]
    tr.append(("tubes", pv.merge([tm.translate((x, y, 2.0), inplace=False) for x, y in TUBES[1:]]), "#f3f3ef", dict(opacity=0.8, specular=0.4)))
    tr.append(("tube1", tm.translate((*TUBES[0], 2.0), inplace=False), "#f3f3ef", dict(opacity=0.8, specular=0.4)))
    g["tubes"] = tr
    tip = tip_mesh()
    base = rcc().base
    rack1 = list(base.rack_tips(base.TIP_RACK_1))
    racks = [("rack1", load(BOM_CAD / "tip_rack_1_20ul.stl").translate((*RACK1_AT, 0.0), inplace=False), "#d9d4c8", dict(specular=0.2)),
             ("rack2", load(BOM_CAD / "tip_rack_1_20ul.stl").translate((*RACK2_AT, 0.0), inplace=False), "#e6e2d8", dict(specular=0.2))]
    for k in range(3):  # the three tips the spot picks up, as separate objects
        racks.append((f"tip{k}", tip.translate((*rack1[k], TIP_TOP - 39.0), inplace=False), COL["tip"], dict(specular=0.3)))
    racks.append(("tips1", pv.merge([tip.translate((x, y, TIP_TOP - 39.0), inplace=False) for x, y in rack1[3:]]), COL["tip"], dict(specular=0.3)))
    racks.append(("tips2", pv.merge([tip.translate((x - 25.0, y, TIP_TOP - 39.0), inplace=False) for x, y in rack1]), COL["tip"], dict(specular=0.3)))
    g["racks"] = racks
    holder = rcc().step_mesh("9VialHolder20mL_TightFit", 4.0, 8).rotate_z(180, inplace=False).translate((HOLDER_X, HOLDER_Y0, 0), inplace=False)
    hv = [("holder", holder, "#c9c3b5", dict(smooth_shading=False, specular=0.2))]
    for nm, ((x, y), col) in HOLDER_VIALS.items():
        hv += vial("hw" if "DI" in nm else "ha", x, y, HOLDER_FLOOR, col)
    g["holder"] = hv
    g["tipwaste"] = [("tipwaste", load(BOM_CAD / "tip_waste_cup.stl"), C["part"], dict(specular=0.2)),
                     ("wkey", keys_of("tip_waste_cup")[0], C["key"], dict(specular=0.4))]
    ez = PL.ezstat_box()
    bel = PL.tube_path([(222.5, 279.0, 3.0), (222.5, 300.0, 5.0), (180.0, 330.0, 8.0), (-40.0, 350.0, 10.0), (-130.0, 330.0, 0.0),
                        (-200.0, 300.0, -30.0), (-240.0, 270.0, -40.0), (-255.0, 186.0, -30.0)], PL.DIMS["belden9534"]["od"] / 2, 16)
    jst = PL.jst_xh4()
    jm = pv.merge([jst["housing"]] + jst["pins"] + [jst["plug"]]).rotate_x(90, inplace=False).translate((222.5, 278.5, 3.0), inplace=False)
    g["ezstat"] = [("ez", ez["body"].translate(EZ_AT, inplace=False), "#2f4a6b", {}), ("ezf", ez["face"].rotate_z(0, inplace=False).translate(EZ_AT, inplace=False), "#1b2b3e", {}),
                   ("pc", PL.box(-320, 40, -56, -210, 120, -53), "#3a3d42", {}), ("pcs", PL.box(-318, 118, -53, -212, 121, 20), "#22252a", {}),
                   ("bel", bel, COL["cable"], dict(specular=0.2)), ("jst", jm, "#f2efe6", {})]
    return g


# ----------------------------------------------------------------------------------------- the CubXL scenes
class Shim:
    """Lets copper/render_cubxl_cu.py's Scene.build_frame() and build_head() add to a Shot."""

    def __init__(self, shot):
        self.shot, self.groups = shot, {}

    def add(self, key, mesh, group=None, **kw):
        col = kw.pop("color", "#cccccc")
        op = kw.pop("opacity", 1.0)
        self.shot.add(key, mesh, col, opacity=op, **kw)
        if group:
            self.groups.setdefault(group, []).append(key)


class CubXL(Shot):
    depth_peel = True

    def build_machine(self, head=(330.0, 278.0, TRAVEL)):
        r = rcc()
        sh = Shim(self)
        r.Scene.build_frame(sh)
        for k in ("deckplate", "slots", "wv"):
            self.objs[k].show = [1e9, 1e9]
        self.add("deck", deck_plate(), C["deck"], specular=0.25, smooth_shading=False)
        sh.tip_mesh, sh.vial_cap_mesh = tip_mesh(), vial_cap()
        r.Scene.build_head(sh)
        for k in ("head_tip", "head_tipliq", "carried_vcap"):
            self.objs[k].show = [1e9, 1e9]
        self.groups = sh.groups
        self.head_keys = [k for k in self.objs if k.startswith("head:")]
        self.head_path = [(0.0, np.array(head, float))]
        self.hooks.append(self.move_head)

    def add_group(self, grp, items, t0=0.0, drop=0.0):
        keys = []
        for key, mesh, col, kw in items:
            kw = dict(kw)
            op = kw.pop("opacity", 1.0)
            o = self.add(f"{grp}:{key}", mesh, col, opacity=op, **kw)
            if drop:
                o.show = [t0, 1e9]
                o.key(t0, (0, 0, drop)).key(t0 + 0.7, (0, 0, 0))
            keys.append(f"{grp}:{key}")
        return keys

    def head_at(self, t):
        hp = self.head_path
        if t <= hp[0][0]:
            return hp[0][1]
        for a, b in zip(hp, hp[1:]):
            if a[0] <= t <= b[0]:
                return a[1] + (b[1] - a[1]) * ease((t - a[0]) / max(b[0] - a[0], 1e-9))
        return hp[-1][1]

    def move_head(self, pl, t):
        hx, hy, hz = self.head_at(t)
        for k in self.head_keys:
            self.objs[k].actor.user_matrix = T(hx, hy, hz)
        for k in self.groups.get("gantry", []):
            self.objs[k].actor.user_matrix = T(0, hy, 0)
        for k in self.groups.get("xcar", []):
            self.objs[k].actor.user_matrix = T(hx, hy, 0)

    def glow(self, keys, t0, t1):
        for k in keys:
            if self.objs[k].opacity >= 1.0:   # leave glass and liquids their own colour
                self.objs[k].hl.append((t0, t1))


class Glance(CubXL):
    chapter = "1  the whole setup"
    dur = 27.0

    def build(self):
        self.build_machine()
        g = deck_groups()
        self.gk = {grp: self.add_group(grp, items) for grp, items in g.items()}
        ek = []
        for k, m, col in ecap_meshes():
            self.add(f"ecap:{k}", m.translate((*CUPS["park"], CUP_C), inplace=False), col, specular=0.4)
            ek.append(f"ecap:{k}")
        self.gk["tray"] += ek
        tour = [  # (t0, group(s), title, status, lines, camera (focal, dist, az, el))
            (2.6, ["tray"], "Coupon tray (P06) with four stations", "printed",
             ["S1–S3 hold the alloy pieces, S4 a PTFE blank for the night's blanks. A lid seals one spot on each piece.",
              "Back middle of the deck, x 170–275, y 220–275, on four clip-in keys."], ((222, 248, 20), 330, -100, 38)),
            (5.2, ["cups"], "Cup block (P08): rinse 2, rinse 1, park", "printed",
             ["Rinse 2 holds ASW, rinse 1 DI water. The electrode cap waits on the park cup (drawn on it here).", "Four keys."],
             ((60, 245, 30), 300, -100, 40)),
            (7.8, ["stirrers"], "Four under-deck stir modules, A–D at x 75", "partly",
             ["The stocks: A ASW, B ASW + 0.1 mg/L S, C ASW + 10 mg/L S, D a spare. Each drive hangs under the deck; the vial stands in a collar on it."],
             ((75, 90, 20), 380, -120, 35)),
            (10.4, ["racks", "holder"], "Two 20 µL tip racks, and the 9-position holder", "onhand",
             ["Tip rack 2 is a second rack 1, one slot column left of Ben's. The holder at x 318 keeps only DI water (y 35) and 1 M HNO₃ (y 68)."],
             ((300, 120, 30), 380, -110, 38)),
            (13.0, ["tubes"], "Tube rack (P10): sixteen 0.5 mL tubes", "printed",
             ["One tube per well for ICP-MS, plus the blanks. Front of the deck, x 170–266. Two keys."], ((218, 45, 20), 260, -100, 42)),
            (15.6, ["tipwaste"], "Tip waste cup (P09)", "printed", ["At (387.5, 135), centred on its one key."], ((387, 135, 20), 220, -110, 40)),
        ]
        for t0, grps, title, status, lines, cam in tour:
            keys = [k for gname in grps for k in self.gk[gname]]
            self.glow(keys, t0 + 0.4, t0 + 2.4)
            self.card(t0 + 0.2, t0 + 2.6, title, status, lines)
            self.cam(t0 + 0.9, *cam)
            self.cam(t0 + 2.2, *cam)
        t = 18.2
        self.card(t, t + 3.6, "The head: capper, P20 pipette, camera", "onhand",
                  ["The capper's electromagnet lifts the vial caps and the electrode cap. The P20 sits 55 mm right and 11 mm back of it, the camera 40 mm left.",
                   "One rigid head: when one tool goes down, they all do."])
        self.glow([k for k in self.head_keys], t + 0.3, t + 3.4)
        self.cam(t + 0.9, (330, 278, 100), 520, -125, 22)
        self.cam(t + 3.0, (330, 278, 100), 520, -105, 24)
        t = 21.8
        self.card(t, self.dur, "The EZstat-Pro and its PC, beside the CubXL", "onhand",
                  ["Dr. Porter's, on loan. The tray's bus leaves at its back edge on a JST plug and 3 ft of shielded cable.",
                   "The PC runs it; you reach it through the CubXL Pi by Remote Desktop."])
        self.glow(self.gk["ezstat"], t + 0.3, self.dur - 0.4)
        self.cam(0.0, (180, 150, 20), 1250, -118, 36)
        self.cam(2.2, (180, 150, 20), 900, -100, 42)
        self.cam(t + 1.0, (-60, 220, -20), 760, -135, 30)
        self.cam(self.dur, (60, 200, 0), 1000, -120, 36)
        self.cap(0.0, 2.6, "The copper corrosion screen on the CubXL, deck as of 1 Dec: stirrer deck, clip-in keys, four-key tray and cup block")
        self.cap(2.6, 18.2, "What each part on the deck is for. The keys (orange) are under every printed part")
        self.cap(18.2, self.dur, "The machine and the instrument it drives")


class SetUp(CubXL):
    chapter = "9  setting up the deck"
    dur = 38.0

    def build(self):
        self.build_machine()
        g = deck_groups()
        order = [  # (group, title, status, lines)
            ("racks", "Tip racks 1 and 2", "onhand", ["Ben's rack 1 stays where it is: A1 at (291.3, 89). Put a second rack 1 one slot column left, A1 at (266.3, 89).",
                                                      "Take off the two vials at x 137: the capper rides over that column."]),
            ("stirrers", "Stirrers A–D, under the deck at x 75", "partly",
             ["From the front: A at y 22.5, then B, C, D at 67.5, 112.5, 157.5. Check first that the deck has the front slot row (y 0) for A.",
              "Each stock about 15 mL, capped, with a 15 × 6 mm bar."]),
            ("holder", "9-position holder at x 318", "onhand", ["DI water at y 35, 1 M trace-metal HNO₃ at y 68. Leave the rest empty: drawing from y 101 back would put the capper on tip rack 2."]),
            ("cups", "Cup block on its four keys", "printed", ["Cups at (30, 245) rinse 2 (ASW), (60, 245) rinse 1 (DI), (90, 245) park.",
                                                             "!Thin double-sided tape under it too (0.15 mm or less), until bench test 1 shows the keys hold it."]),
            ("tray", "Coupon tray on its four keys", "printed", ["x 170–275, y 220–275. Taped down as well, for the same reason: lifting the cap pulls 1.0–1.7 N on it.",
                                                                "Load S1–S3 with pieces, S4 with the PTFE blank."]),
            ("tubes", "Tube rack, tubes open", "printed", ["x 170–266, y 28–62. Open every lid fully, hanging over the rack's edge: front row forward, back row back."]),
            ("tipwaste", "Tip waste cup", "printed", ["At (387.5, 135), on its key."]),
            ("ezstat", "Cable to the EZstat-Pro", "onhand", ["JST-XH plug at the tray's back edge (x 222.5), then the shielded cable, clear of the gantry."]),
        ]
        t = 1.6
        self.gk = {}
        for grp, title, status, lines in order:
            self.gk[grp] = self.add_group(grp, g[grp], t0=t, drop=60.0 if grp not in ("stirrers", "ezstat") else 0.0)
            if grp in ("stirrers", "ezstat"):
                for k in self.gk[grp]:
                    o = self.objs[k]
                    o.show = [t, 1e9]
                    below = "drive" in k or "frame" in k or "fan" in k or "screws" in k
                    o.key(t, (0, 0, -45.0 if below else 60.0)).key(t + 0.8, (0, 0, 0))
            self.card(t + 0.1, t + 3.0, title, status, lines)
            t += 3.0
        for k, m, col in ecap_meshes():
            o = self.add(f"ecap:{k}", m.translate((*CUPS["park"], CUP_C), inplace=False), col, specular=0.4, show=(13.6, 1e9))
            o.key(13.6, (0, 0, 50)).key(14.3, (0, 0, 0))
        t_after = t
        self.card(t_after, self.dur, "Then teach it", "step",
                  ["Teach every position, and two slot centres for the grid (X = 12.5 + 25n, Y = 45m is a best estimate).",
                   "Jog the capper's decap height onto the cap's disc, to ±0.15 mm.",
                   "Jog a tipped pipette slowly over a capped stirred vial at travel height: 34 mm expected. Then the staging move can go.",
                   "Write the CubOS deck file and run validate_setup."])
        self.cam(0.0, (180, 150, 20), 1000, -110, 44)
        self.cam(4.6, (120, 100, 10), 620, -115, 40)
        self.cam(7.6, (200, 100, 10), 700, -105, 42)
        self.cam(13.6, (150, 230, 15), 520, -100, 40)
        self.cam(19.6, (230, 120, 15), 600, -95, 42)
        self.cam(t_after, (190, 150, 10), 900, -112, 42)
        self.cam(self.dur, (190, 150, 10), 880, -80, 44)
        self.cap(0.0, t_after, "In the order of stirrers/BUILD.md §6. Press the keys into each part first, then push the part down until its keys clip under the deck")
        self.cap(t_after, self.dur, "Positions are proposals in Ben's 2026-10-02 deck frame: re-jog every one, and record them in build-log.md")


# ----------------------------------------------------------------------------------------- one spot
class Spot(CubXL):
    chapter = "11  one spot, step by step"

    def build(self):
        self.build_machine()
        g = deck_groups()
        self.gk = {grp: self.add_group(grp, items) for grp, items in g.items()}
        for k in ("ezstat:ez", "ezstat:ezf", "ezstat:pc", "ezstat:pcs"):
            self.objs[k].show = [1e9, 1e9]
        self.ecap = []
        for k, m, col in ecap_meshes():
            self.ecap.append(self.add(f"ecap:{k}", m, col, specular=0.4))
        self.vcapA = self.objs["stirrers:svAc"]
        self.vcap_acid = self.objs["holder:hac"]
        self.add("ptip", tip_mesh(), COL["tip"], specular=0.3, show=(1e9, 1e9))
        self.add("droptip", tip_mesh(), COL["tip"], specular=0.3, show=(1e9, 1e9))
        self.add("well", PL.cyl(3.9, 0.0, 1.0), C["asw"], opacity=0.9, show=(1e9, 1e9))
        self.add("tubeliq", PL.cyl(3.0, 0.0, 1.0), C["asw"], opacity=0.95, show=(1e9, 1e9))
        self.plan()
        self.hooks.append(self.state)
        self.draw2d.append(self.panel)

    # --- the script
    def go(self, x=None, y=None, z=None, dur=0.7):
        p = self.head_path[-1][1].copy()
        for i, v in enumerate((x, y, z)):
            if v is not None:
                p[i] = v
        self.t += dur
        self.head_path.append((self.t, p))

    def travel(self, x, y, dur=1.0):
        if self.head_path[-1][1][2] < TRAVEL - 0.1:
            self.go(z=TRAVEL, dur=0.45)
        self.go(x, y, TRAVEL, dur)

    def ev(self, name, arg=None):
        self.events.append((self.t, name, arg))

    def step(self, n, text, tool="same"):
        self.steps.append((self.t, n, text))
        if tool != "same":
            self.use(tool)

    def use(self, tool):
        self.tools_at.append((self.t, tool))

    def plan(self):
        self.t, self.events, self.steps, self.tools_at = 0.4, [], [], [(0.0, None)]
        self.head_path = [(0.0, np.array((*PARK, TRAVEL))), (0.4, np.array((*PARK, TRAVEL)))]
        rack1 = list(rcc().base.rack_tips(rcc().base.TIP_RACK_1))
        A = STIR["A"]
        capA_top = VIAL_H + CAP_ABOVE
        acid = HOLDER_VIALS["1 M HNO₃"][0]
        acid_top = HOLDER_FLOOR + VIAL_H + CAP_ABOVE
        s1 = (SX[0], SY)
        tube = TUBES[0]
        pick_z = TIP_TOP - 4.0
        # 1 fill
        self.step(1, "Fill: 150 µL in 8 P20 transfers, ASW first, sulfide last. A tip first", tool='pipette')
        self.travel(rack1[0][0] - PIP[0], rack1[0][1] - PIP[1])
        self.go(z=pick_z, dur=0.5)
        self.ev("tip_on", 0)
        self.travel(*A, dur=1.1)
        self.step(1, "Fill: the capper lifts stock A's cap (the tipped pipette hangs clear, 55 mm to the right)", tool='capper')
        self.go(z=capA_top + HANG, dur=0.6)
        self.ev("carry", "vA")
        self.go(z=TRAVEL, dur=0.45)
        self.step(1, "Fill: the pipette draws 18.75 µL, 30 mm under the rim; the capper holds the cap off to the left", tool='pipette')
        self.go(A[0] - PIP[0], A[1] - PIP[1], dur=0.8)
        self.go(z=VIAL_H - 30.0 + TIPLEN, dur=0.6)
        self.go(dur=0.3)
        self.travel(s1[0] - PIP[0], s1[1] - PIP[1], dur=1.0)
        self.step(1, "Fill: dispensed into S1's well from above the meniscus. Eight transfers fill it")
        self.go(z=LID_TOP + 3.0 + TIPLEN, dur=0.6)
        self.ev("well", (0.0, 0.15))
        self.go(dur=0.4)
        self.ev("well", (0.15, 1.0))
        self.ev("x8", None)
        self.go(dur=1.4)
        self.go(z=TRAVEL, dur=0.45)
        self.step(1, "Fill: stock A recapped, the tip into the waste", tool='capper')
        self.travel(*A, dur=1.0)
        self.go(z=capA_top + HANG, dur=0.6)
        self.ev("release", "vA")
        self.use("pipette")
        self.travel(TIP_WASTE[0] - PIP[0], TIP_WASTE[1] - PIP[1], dur=1.1)
        self.go(z=50.0 + 8.0 + TIPLEN, dur=0.5)
        self.ev("tip_drop", None)
        self.go(dur=0.5)
        # 2 leak check
        self.step(2, "Leak check: 2 min under the head camera. No liquid outside the O-ring", tool='camera')
        self.travel(s1[0] - CAM[0], s1[1] - CAM[1], dur=1.0)
        self.go(z=95.0, dur=0.5)
        self.ev("snap", None)
        self.go(dur=1.2)
        # 3 cap on
        self.step(3, "Cap on: tipless, the capper lifts the electrode cap off the park cup ...", tool='capper')
        self.travel(*CUPS["park"], dur=1.1)
        self.go(z=CUP_C + 16.0 + HANG, dur=0.6)
        self.ev("carry", "ecap")
        self.go(z=TRAVEL, dur=0.45)
        self.step(3, "... and sets it on S1. The lid's magnets pull it down; its pins land on the pads")
        self.travel(*s1, dur=1.1)
        self.go(z=SEAT_C + 16.0 + HANG, dur=0.7)
        self.ev("release", ("ecap", (*s1, SEAT_C)))
        self.go(z=TRAVEL, dur=0.45)
        self.travel(*PARK, dur=1.0)
        # 4-9 measure
        self.step(4, "Measure: OCP 30 min (EIS skipped: the EZstat-Pro has none), LPR ±10 mV, rest, +50 mV hold, OCP", tool=None)
        self.t_meas0 = self.t
        self.go(dur=9.0)
        self.t_meas1 = self.t
        # 10 cap off
        self.step(10, "Cap off: the cell is switched off first. Lift, dip in rinse 1 (DI) ...", tool='capper')
        self.travel(*s1, dur=1.0)
        self.go(z=SEAT_C + 16.0 + HANG, dur=0.6)
        self.ev("carry", "ecap")
        self.go(z=TRAVEL, dur=0.45)
        self.travel(*CUPS["rinse 1"], dur=1.1)
        self.go(z=CUP_C + 16.0 + HANG, dur=0.6)
        self.go(dur=0.4)
        self.go(z=TRAVEL, dur=0.45)
        self.step(10, "... then rinse 2 (ASW), where it waits for the next well")
        self.travel(*CUPS["rinse 2"], dur=0.8)
        self.go(z=CUP_C + 16.0 + HANG, dur=0.6)
        self.ev("release", ("ecap", (*CUPS["rinse 2"], CUP_C)))
        # 11 collect
        self.step(11, "Collect: a new tip; the well's 150 µL into a 0.5 mL tube, then one 150 µL DI rinse of the well", tool='pipette')
        self.travel(rack1[1][0] - PIP[0], rack1[1][1] - PIP[1], dur=1.1)
        self.go(z=pick_z, dur=0.5)
        self.ev("tip_on", 1)
        self.travel(s1[0] - PIP[0], s1[1] - PIP[1], dur=1.0)
        self.go(z=FACE + 1.0 + TIPLEN, dur=0.6)
        self.ev("well", (1.0, 0.0))
        self.go(dur=0.6)
        self.travel(tube[0] - PIP[0], tube[1] - PIP[1], dur=1.1)
        self.go(z=34.0 + TIPLEN, dur=0.6)
        self.ev("tube", (0.0, 0.9))
        self.go(dur=0.6)
        self.travel(TIP_WASTE[0] - PIP[0], TIP_WASTE[1] - PIP[1], dur=1.1)
        self.go(z=50.0 + 8.0 + TIPLEN, dur=0.5)
        self.ev("tip_drop", None)
        self.go(dur=0.4)
        # 12 acidify
        self.step(12, "Acidify: the night's acid tip, which never touches a sample. The capper opens the acid vial ...", tool='pipette')
        self.travel(rack1[2][0] - PIP[0], rack1[2][1] - PIP[1], dur=1.1)
        self.go(z=pick_z, dur=0.5)
        self.ev("tip_on", 2)
        self.travel(*acid, dur=1.1)
        self.use("capper")
        self.go(z=acid_top + HANG, dur=0.6)
        self.ev("carry", "vacid")
        self.go(z=TRAVEL, dur=0.45)
        self.use("pipette")
        self.go(acid[0] - PIP[0], acid[1] - PIP[1], dur=0.8)
        self.go(z=HOLDER_FLOOR + VIAL_H - 25.0 + TIPLEN, dur=0.6)
        self.go(dur=0.3)
        self.go(z=TRAVEL, dur=0.45)
        self.use("capper")
        self.travel(*acid, dur=0.8)
        self.go(z=acid_top + HANG, dur=0.6)
        self.ev("release", "vacid")
        self.step(12, "... and 20 µL of 1 M HNO₃ goes into the tube from above its rim: 62 mM, pH about 1.2", tool='pipette')
        self.travel(tube[0] - PIP[0], tube[1] - PIP[1], dur=1.1)
        self.go(z=45.0 + TIPLEN, dur=0.6)
        self.ev("tube", (0.9, 1.0))
        self.go(dur=0.5)
        self.go(z=TRAVEL, dur=0.45)
        # 13 image
        self.step(13, "Image: the head camera photographs the spot. About 67 min of deck time per spot", tool='camera')
        self.travel(s1[0] - CAM[0], s1[1] - CAM[1], dur=1.1)
        self.go(z=95.0, dur=0.5)
        self.ev("snap", None)
        self.go(dur=2.6)
        self.dur = self.t + 0.6
        self.rack1 = rack1
        # cameras
        cams = [(0.0, (190, 150, 30), 820, -112, 40), (3.0, (110, 120, 30), 560, -118, 36), (12.0, (150, 160, 30), 600, -105, 40),
                (self.steps[5][0], (230, 180, 30), 600, -100, 40), (self.steps[7][0] - 0.5, (160, 230, 30), 420, -100, 42),
                (self.t_meas0 + 0.6, (SX[0], SY, 32), 150, -112, 26), (self.t_meas1 - 0.6, (SX[0], SY, 32), 150, -78, 26),
                (self.t_meas1 + 0.4, (120, 230, 30), 430, -100, 42), (self.steps[11][0], (170, 120, 30), 620, -110, 40),
                (self.steps[12][0], (240, 90, 30), 600, -100, 40), (self.steps[14][0], (220, 200, 30), 480, -100, 44),
                (self.dur, (200, 220, 30), 420, -100, 46)]
        for c in cams:
            self.cam(*c)
        tube1, tube2 = [te for te, n_, a_ in self.events if n_ == "tube"]
        acid0 = self.steps[12][0]
        self.views = [(0.0, 470, -108, 36), (tube1 - 2.4, 470, -108, 36), (tube1 - 1.0, 360, -42, 32), (tube1 + 0.9, 360, -42, 32),
                      (tube1 + 2.4, 470, -104, 36), (acid0 + 0.3, 470, -104, 36), (acid0 + 1.8, 400, -48, 33), (tube2 + 1.0, 400, -48, 33),
                      (tube2 + 2.6, 470, -106, 38), (self.dur, 470, -106, 38)]
        tools = {"pipette": [k for k in self.head_keys if k in self.groups.get("pipette", [])],
                 "capper": [k for k in self.head_keys if k in self.groups.get("capper", [])],
                 "camera": [k for k in self.head_keys if k in self.groups.get("camera", [])]}
        self.tools = tools

    # --- per-frame state
    def _carried(self, t):
        state = {"vA": None, "vacid": None, "ecap": None}
        rest = {"ecap": (*CUPS["park"], CUP_C)}
        for te, name, arg in self.events:
            if te > t:
                break
            if name == "carry":
                state[arg] = te
            elif name == "release":
                key = arg[0] if isinstance(arg, tuple) else arg
                state[key] = None
                if isinstance(arg, tuple):
                    rest[key] = arg[1]
        return state, rest

    def _level(self, t, which):
        lv = 0.0
        for te, name, arg in self.events:
            if name != which or te > t + 1e-9:
                continue
            a, b = arg
            lv = a + (b - a) * ease((t - te) / 0.5)
        return lv

    def state(self, pl, t):
        h = self.head_at(t)
        carried, rest = self._carried(t)
        # vial caps
        vA_rest = (*STIR["A"], VIAL_H + CAP_ABOVE)
        ac = HOLDER_VIALS["1 M HNO₃"][0]
        vacid_rest = (*ac, HOLDER_FLOOR + VIAL_H + CAP_ABOVE)
        for o, key, home, base_rest in ((self.vcapA, "vA", vA_rest, (*STIR["A"], VIAL_H + CAP_ABOVE)),
                                        (self.vcap_acid, "vacid", vacid_rest, (*ac, HOLDER_FLOOR + VIAL_H + CAP_ABOVE))):
            if carried[key] is not None:
                o.actor.user_matrix = T(h[0] - base_rest[0], h[1] - base_rest[1], h[2] - HANG - base_rest[2])
            else:
                o.actor.user_matrix = np.eye(4)
        # electrode cap
        c = (h[0], h[1], h[2] - HANG - 16.0) if carried["ecap"] is not None else rest["ecap"]
        for o in self.ecap:
            o.actor.user_matrix = T(*c)
        # tips
        tip_on, picked, drop_t = None, set(), None
        for te, name, arg in self.events:
            if te > t:
                break
            if name == "tip_on":
                tip_on = arg
                picked.add(arg)
            elif name == "tip_drop":
                tip_on, drop_t = None, te
        for k in range(3):
            self.objs[f"racks:tip{k}"].actor.SetVisibility(k not in picked)
        pt = self.objs["ptip"].actor
        pt.SetVisibility(tip_on is not None)
        pt.user_matrix = T(h[0] + PIP[0], h[1] + PIP[1], h[2] - TIPLEN)
        dt = self.objs["droptip"].actor
        if drop_t is not None and t - drop_t < 0.6:
            u = (t - drop_t) / 0.6
            dt.SetVisibility(True)
            dt.user_matrix = T(TIP_WASTE[0], TIP_WASTE[1], h[2] - TIPLEN - 48.0 * u * u)
        else:
            dt.SetVisibility(False)
        # liquids
        lv = self._level(t, "well")
        wa = self.objs["well"].actor
        wa.SetVisibility(lv > 0.01)
        M = T(SX[0], SY, FACE)
        M[2, 2] = 4.8 * max(lv, 0.01)
        wa.user_matrix = M
        tl = self._level(t, "tube")
        ta = self.objs["tubeliq"].actor
        ta.SetVisibility(tl > 0.01)
        M = T(TUBES[0][0], TUBES[0][1], 3.0)
        M[2, 2] = 9.0 * max(tl, 0.01)
        ta.user_matrix = M
        # the tool at work, in orange
        active = self.active_tool(t)
        for name, keys in self.tools.items():
            for k in keys:
                a = self.objs[k].actor
                base = RB.hexrgb(self.objs[k].color) if isinstance(self.objs[k].color, str) else np.array(self.objs[k].color)
                a.prop.color = tuple(base + (np.array(ORANGE) / 255 - base) * (0.65 if name == active else 0.0))

    def active_tool(self, t):
        cur = None
        for ts, tool in self.tools_at:
            if ts <= t:
                cur = tool
        return cur

    # --- a camera that follows the tool at work, except for the overview and the measurement close-up
    def _action(self, t):
        h = self.head_at(t)
        off = {"pipette": PIP, "camera": CAM}.get(self.active_tool(t), (0.0, 0.0))
        return np.array((h[0] + 0.6 * off[0], h[1] + 0.6 * off[1], 36.0 + 0.4 * h[2]))

    def camera(self, t):
        f0, pos0 = Shot.camera(self, t)
        m0, m1 = self.t_meas0, self.t_meas1
        w = ease(min(lin((t - 1.6) / 1.8), 1.0 - lin((t - m0 - 0.1) / 1.3) + lin((t - m1 + 0.6) / 1.3)))
        if w <= 0.0:
            return f0, pos0
        f1 = np.mean([self._action(t + s) for s in np.linspace(-1.3, 1.3, 11)], axis=0)
        vs = self.views
        d, az, el = vs[-1][1:]
        for a, b in zip(vs, vs[1:]):
            if a[0] <= t <= b[0]:
                u = ease((t - a[0]) / max(b[0] - a[0], 1e-9))
                d, az, el = (a[i] + (b[i] - a[i]) * u for i in (1, 2, 3))
                break
        az, el = math.radians(az), math.radians(el)
        pos1 = f1 + d * np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
        return f0 + (f1 - f0) * w, pos0 + (pos1 - pos0) * w

    def panel(self, d, t, pl):
        cur = None
        for ts, n, text in self.steps:
            if ts <= t:
                cur = (n, text)
        names = [(1, "Fill"), (2, "Leak check"), (3, "Cap on"), (4, "Measure"), (10, "Cap off, rinse"), (11, "Collect"), (12, "Acidify"), (13, "Image")]
        x0, y0 = 16, 46
        d.rounded_rectangle([x0, y0, x0 + 206, y0 + 26 + 22 * len(names)], radius=8, fill=(252, 252, 251, 235), outline=(200, 198, 192, 255))
        d.text((x0 + 12, y0 + 6), "copper protocol §4", font=font(13, True), fill=INK2)
        for i, (n, nm) in enumerate(names):
            on = cur is not None and cur[0] == n
            y = y0 + 26 + 22 * i
            if on:
                d.rounded_rectangle([x0 + 6, y - 2, x0 + 200, y + 18], radius=5, fill=ORANGE + (255,))
            label = f"{n}" if n != 4 else "4–9"
            d.text((x0 + 12, y), label, font=font(14, True), fill=(255, 255, 255) if on else INK2)
            d.text((x0 + 50, y), nm, font=font(14, True if on else False), fill=(255, 255, 255) if on else INK)
        if cur is not None:
            RB.caption_bar(d, cur[1])
        # the measurement clock
        if self.t_meas0 <= t <= self.t_meas1 + 0.5:
            phases = [("OCP", 30.0, "#4c78a8"), ("LPR", 2.0, "#e45756"), ("rest", 5.0, "#9d9d9d"), ("+50 mV hold", 10.0, "#f58518"), ("OCP", 5.0, "#4c78a8")]
            total = sum(p[1] for p in phases)
            u = lin((t - self.t_meas0 - 0.3) / (self.t_meas1 - self.t_meas0 - 0.6))
            mins = total * u
            bx, by, bw = 250, 50, 760
            d.rounded_rectangle([bx - 12, by - 8, bx + bw + 12, by + 74], radius=8, fill=(252, 252, 251, 238), outline=(200, 198, 192, 255))
            x = bx
            for nm, m, col in phases:
                w_ = bw * m / total
                rgb = tuple(int(col[i:i + 2], 16) for i in (1, 3, 5))
                d.rectangle([x, by + 26, x + w_, by + 44], fill=rgb + (255,))
                if w_ > 40:
                    d.text((x + 4, by + 46), nm, font=font(12, True), fill=INK2)
                x += w_
            d.line([bx + bw * u, by + 20, bx + bw * u, by + 50], fill=INK + (255,), width=3)
            ph, acc = phases[-1][0], 0.0
            for nm, m, _ in phases:
                if mins <= acc + m:
                    ph = nm
                    break
                acc += m
            d.text((bx, by - 2), f"S1, cell on: {int(mins):d} of {int(total)} min · {ph}", font=font(17, True), fill=INK)
            d.text((bx + bw, by), "EZstat-Pro, through the tray's bus", font=font(13), fill=INK2, anchor="ra")


# ----------------------------------------------------------------------------------------- 3: the printed parts
class Plate(Shot):
    chapter = "3  the printed parts"
    dur = 19.0

    def build(self):
        sys.path.insert(0, str(AC / "bom" / "h2d"))
        sys.path.insert(0, str(AC / "bom" / "a1-mini"))
        import make_h2d_plate as h2d  # noqa: E402
        plate = json.loads((AC / "bom" / "h2d" / "plate.json").read_text())
        bx, by = plate["bed_mm"][0], plate["bed_mm"][1]
        self.add("bed", PL.box(-8, -8, -8, bx + 8, by + 8, -0.4), "#2f3135", specular=0.3, smooth_shading=False)
        self.add("pei", PL.box(0, 0, -0.4, bx, by, -0.02), "#9a8556", specular=0.25, smooth_shading=False)
        groups = {}
        for it in h2d.placed():
            tm = it["mesh"]
            faces = np.hstack([np.full((len(tm.faces), 1), 3), tm.faces]).ravel()
            pm = PL.fin(pv.PolyData(np.asarray(tm.vertices), faces), 35)
            key = f"part:{it['name']}"
            self.add(key, pm, COL["pla"], specular=0.15)
            groups.setdefault(it["key"], []).append((key, it))
        self.groups = groups
        reprint = [k for g_ in ("cap", "carrier", "tray", "lid_006", "lid_008", "lid_010") for k, _ in groups.get(g_, [])]  # bom/h2d/reprint-0.2
        for k in reprint:
            self.objs[k].hl.append((11.0, self.dur))
        sl = plate["slice"]

        def at(g_, i=0, dz=0.0):
            k, it = groups[g_][i]
            b = self.objs[k].mesh.bounds
            return ((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, b[5] + dz)
        tags = [("lid_006", "7 well lids (P03–P05)", (-120, -50)), ("cup_block", "cup block (P08)", (-150, -60)),
                ("tray", "coupon tray (P06)", (40, -80)), ("tip_waste", "tip waste (P09)", (60, 55)),
                ("cell_body", "bench cell body, clamp, cover", (-260, -40)), ("tube_rack", "tube rack (P10)", (30, -70)),
                ("cap", "2 electrode caps (P01)", (40, -40)), ("carrier", "3 carriers (P02)", (-60, -80)),
                ("clip_key", "14 clip-in keys (P19)", (-60, -40)), ("shim_1", "8 shims (P07)", (-40, -60))]
        for i, (g_, text, off) in enumerate(tags):
            if g_ in groups:  # shim 1 of the back row is behind the cell body: point at the last one
                self.tag(1.6 + 0.6 * i, 10.6, at(g_, len(groups[g_]) - 1 if g_ == "shim_1" else 0), text, off=off, small=True)
        self.card(0.2, 5.0, "The H2D plate, printed in white PETG", "printed",
                  [f"42 pieces, {sl['time_h']:.1f} h and {sl['filament_g']:.0f} g on the left 0.4 mm nozzle, textured PEI at 70 °C (sent 1 Dec, 04:32 UTC).",
                   "Fourteen magnets went into the lids at pause 1, six into the cup block at pause 2."])
        self.card(5.0, 11.0, "What the lab already had, so isn't on it", "onhand",
                  ["The vial caps, the 9-position holder, tip rack 1 (a second one is tip rack 2) and the stir modules' parts."])
        self.card(11.0, self.dur, "Going back on the H2D (Ben, 3 Dec)", "reprint",
                  ["The essential parts are good. These go back on with supports and the 0.2 mm nozzle, for their finer details:",
                   "the two electrode caps (P01), three carriers (P02), the coupon tray (P06) and all seven well lids (P03–P05). The tube rack stays as printed.",
                   "13 pieces, 26.7 h, 97 g, with the lids' 14 magnets at a pause. Ben gave the go at 23:19 UTC. Then check the fits (chapter 13)."])
        cx, cy = bx / 2, by / 2
        self.cam(0, (cx + 44, cy - 8, 10), 680, -100, 50)  # focal shifted to screen right: the plate sits left of the card
        self.cam(5.0, (cx + 42, cy - 37, 10), 560, -112, 44)
        self.cam(10.6, (cx + 65, cy + 2, 10), 590, -88, 52)
        self.cam(self.dur, (cx + 64, cy + 9, 10), 630, -78, 56)
        self.cap(0, 11.0, "Everything the lab didn't have, on one plate")
        self.cap(11.0, self.dur, "In orange: the parts going back on with the 0.2 mm nozzle")


# ----------------------------------------------------------------------------------------- 4: the well lid
class Lid(RB.Lid):
    chapter = "4  a well lid"

    def build(self):
        super().build()
        self.cards, self.caps = [], []
        self.tags = [(a, b, an, tx, (70, 60) if tx.startswith("brass pin") else off, sm) for a, b, an, tx, off, sm in self.tags]
        self.card(0.2, 2.4, "Well lid v2 (P03): 24 × 35 × 6 mm, with the Ø16 boss", "reprint",
                  ["Seven: five for the AS568-006, one -008 and one -010 for the calibration. Two magnets sealed in at pause 1.",
                   "All seven go back on the H2D with the 0.2 mm nozzle (Ben, 3 Dec)."], "P03")
        self.card(2.4, 6.6, "First, the counterbore's ceiling, where the O-ring seals", "ordered",
                  ["If the bridged layer came out rough, face it with a 7 mm or 1/4 in end mill in a drill press (the Prototyping lab's).",
                   "!0.05 mm at most: each 0.1 mm cuts the ring's squeeze from 21 % to about 16 %.",
                   "The AS568-006 sits loose in it: set the ring on the coupon, centred, and lower the lid over it."], "B01, B48")
        self.card(6.6, 9.2, "Brass pins through the lid", "cut",
                  ["6 mm lengths of the 1/16 in brass rod, pressed into the Ø1.6 holes at (±10, 15), flush top and bottom. A pogo pin in the tray pushes up on each."], "B12")
        self.card(9.2, 12.6, "Copper-foil pads (3M 1181)", "arrived",
                  ["Reference pad at −x, counter pad at +x: 2 mm wide at r 10–12 mm, ±30°, each with a tail along y to its brass pin.",
                   "Solder each tail to its pin top. The cap's spring pins land on the pads."], "B11")
        self.card(12.6, 15.5, "Inside: the two hold-down magnets", "printed",
                  ["4 × 2 mm N52 under a 0.4 mm skin, same pole up in every lid. They pull on the cap's steel slugs to hold it down against its spring pins.",
                   "!They sat over a 70 °C bed for 10 h: compare a lid's pull with a loose magnet's (bench test 1)."], "B08")
        self.cap(0, 15.5, "The same steps on all seven lids")


# ----------------------------------------------------------------------------------------- 5: the electrode cap
class Cap(Shot):
    chapter = "5  the electrode cap"
    dur = 31.0
    depth_peel = True

    def build(self):
        D = PL.DIMS
        piv = (0, 0, 8.0)
        flip = [(0.0, 0), (3.0, 0), (4.2, 180), (9.8, 180), (11.0, 0)]

        def fk(o, extra=()):
            for t, r in flip:
                o.key(t, (0, 0, 0), (r, 0, 0))
            return o

        cap = fk(self.add("cap", load(CU_CAD / "electrode_cap.stl"), COL["pla"], specular=0.2, pivot=piv))
        cap.okeys.append((11.0, 11.8, 1.0, 0.32))
        drill = PL.revolve([(0, 0), (1.03, 0.6), (1.03, 40), (0, 40)], 24)
        self.add("drill", drill, "#9da2a8", specular=0.8, show=(0.6, 2.8)).key(0.6, (0, 0, 30)).key(1.5, (0, 0, -3.5)).key(2.2, (0, 0, -3.5)).key(2.8, (0, 0, 30))
        # counterbores from below (the cap is upside down: the skirt's underside is at z 16): Ø2.1 x 1.57 deep
        for k, sx in enumerate((-11.0, 11.0)):
            cb = PL.revolve([(0, 0), (1.05, 0), (1.05, 30), (0, 30)], 24)
            self.add(f"cbore{k}", cb, "#8e949b", specular=0.8, show=(4.4, 6.3)).key(4.4, (sx, 0, 40)).key(5.0, (sx, 0, 16.0 - 1.57)).key(5.7, (sx, 0, 16.0 - 1.57)).key(6.3, (sx, 0, 40))
        slugs = load(CU_CAD / "cap_hold_steel.stl")
        o = self.add("slugs", slugs, COL["steel"], specular=0.7, pivot=piv, show=(6.6, 1e9))
        o.key(6.6, (0, 0, 14), (180, 0, 0)).key(7.4, (0, 0, 0), (180, 0, 0)).key(9.8, (0, 0, 0), (180, 0, 0)).key(11.0, (0, 0, 0), (0, 0, 0))
        cp = PL.cpg37()
        fz = 0.07 + D["cpg37"]["work_h"]
        for k, sx in enumerate((-11.0, 11.0)):
            for part in ("barrel", "plunger"):
                m_ = cp[part].rotate_x(180, inplace=False).translate((sx, 0, fz), inplace=False)
                o = self.add(f"cpg{k}{part}", m_, COL["gold"], specular=0.8, pivot=piv, show=(7.8 + 0.3 * k, 1e9))
                o.key(7.8 + 0.3 * k, (0, 0, 14), (180, 0, 0)).key(8.6 + 0.3 * k, (0, 0, 0), (180, 0, 0)).key(9.8, (0, 0, 0), (180, 0, 0)).key(11.0, (0, 0, 0), (0, 0, 0))
        car = load(CU_CAD / "electrode_carrier.stl")
        side = np.array((34.0, 0, -6.0))
        self.add("carrier", car, "#d8d4ca", specular=0.2, show=(11.2, 1e9)).key(11.2, side).key(15.8, side).key(17.2, (0, 0, 0))
        coil = load(CU_CAD / "pt_coil.stl")
        self.add("coil", coil, COL["pt"], specular=0.9, show=(11.5, 1e9), fade=0.1).key(11.5, side).key(15.8, side).key(17.2, (0, 0, 0))
        import vtk
        self.coilplane = vtk.vtkPlane()
        self.coilplane.SetNormal(0, 0, -1)
        self.hooks.append(self.wind)
        frit, barrel, wire = custom_ref()
        for nm, m_, col in (("frit", frit, "#f1ede2"), ("ref", barrel, COL["peek"])):
            self.add(nm, m_, col, specular=0.4, show=(17.4, 1e9)).key(17.4, (0, 0, 24)).key(19.2, (0, 0, 0))
        self.add("agwire", wire, COL["silver"], specular=0.9, show=(19.4, 1e9))
        zf = 14.42
        wr = PL.DIMS["wirewrap"]["od"] / 2
        tail_top = fz + D["cpg37"]["tail_l"]
        w_ref = PL.tube_path([(-11, 0, tail_top), (-11, 0, zf - 0.2)], wr, 10)
        w_ce = PL.tube_path([(2.625, 0, 7.3), (2.625, 0, zf), (6, 0, zf), (11, 0, zf), (11, 0, tail_top)], wr, 10)
        self.add("wref", w_ref, COL["wire_blue"], show=(21.0, 1e9))
        self.add("wce", w_ce, COL["wire_blue"], show=(21.6, 1e9))
        for k, (x, y) in enumerate(((-11, 0), (11, 0), (2.625, 0))):
            self.add(f"sold{k}", PL.fin(pv.Sphere(radius=0.55, center=(x, y, zf))), "#9fa3a6" if k == 0 else COL["solder"], specular=0.9, show=(22.2 + 0.15 * k, 1e9))
        disc = load(CU_CAD / "steel_disc.stl")
        self.add("disc", disc, COL["steel"], specular=0.6, show=(23.6, 1e9)).key(23.6, (0, 0, 18)).key(24.8, (0, 0, 0))
        self.card(0.2, 3.0, "Electrode cap (P01)", "reprint",
                  ["Open the reference bore to 2.05 mm by hand with a #46 drill in a pin vise (the Prototyping lab's).",
                   "Two caps: one in use, one spare. Both are going back on the H2D with the 0.2 mm nozzle."], "P01, B47")
        self.card(3.0, 6.4, "Counterbore the two pin holes, from below", "step",
                  ["Ø2.1 × 1.57 mm deep for the pin's flange and barrel, then Ø1.6 × 1.1 mm for its tail. Leave the 1.0 mm hole above for the wire.",
                   "!Not 'open to 1.3 mm' (the old note): that bottoms the pin out and holds the cap 1 mm off the lid."], "B06")
        self.card(6.4, 7.8, "Two steel slugs into the skirt", "cut",
                  ["3 mm drill rod cut to 2 mm, with a drop of CA. Over a lid they sit above its two magnets."], "B10")
        self.card(7.8, 11.0, "Two CPG-37 spring pins at (±11, 0)", "arrived",
                  ["Solder the 30 AWG wire-wrap to each pin's tail, thread it up the hole, then press the pin in, plunger toward the lid.",
                   "Set 0.2 mm recessed: mid-stroke, 30 gf, when the cap is seated."], "B06, B15")
        self.card(11.0, 15.8, "The Pt counter on the carrier (P02)", "arrived",
                  ["Anneal the 0.25 mm Pt wire, then wind five turns on a 5.0 mm mandrel. Tie the coil to the carrier's three legs, the lead up its 0.6 mm hole.",
                   "The 0.2 m makes two coils. Edison c2-01: keep Pt here, not graphite."], "B21")
        self.card(15.8, 17.4, "The carrier into the cap's socket", "reprint", ["The Ø5.95 plug presses into the Ø6.0 socket."], "P02")
        self.card(17.4, 21.0, "The custom leak-free reference, in from the top", "shipped",
                  ["2.0 × 15.5 mm, with a bare silver-wire lead (ME order 13760). Tip first, until it stands 3.0 mm below the skirt: 3.0 mm above the metal.",
                   "Bend the silver wire 90° about 2 mm above the barrel, into the −x groove, to the −x pin's hole. Seal the top and the bend with neutral-cure RTV."], "B19")
        self.card(21.0, 23.6, "Join the leads", "step",
                  ["−x: the pin's wire-wrap meets the silver wire at the hole's 1.6 mm mouth. Silver epoxy, or solder if the vendor says the electrode takes the heat.",
                   "+x: the wire-wrap along the +x groove to the coil's lead, soldered.", "!Keep both bare leads down in their grooves: touching the disc shorts RE to CE."], "B15")
        self.card(23.6, 25.6, "The steel disc goes on last", "onhand",
                  ["One of the capper's 1 in discs, in the Ø25.4 × 0.5 mm recess: the magnet lifts the cap by it. Measure its thickness first (1.0 mm assumed)."], "B09")
        self.card(25.6, self.dur, "The finished cap: mark an index", "check",
                  ["The lid's magnets hold it at 0° or 180°, and 180° swaps RE and CE. Set it by hand at the park cup; the OCP check at cap-on catches it backwards.",
                   "About 13.5 g. Carried, it hangs 35.8 mm below the carriage."], "")
        self.tag(1.4, 2.8, ("drill", (0, 0, 20)), "#46 drill, Ø2.06", off=(60, -40))
        self.tag(5.0, 6.2, ("cbore1", (0, 0, 12)), "Ø2.1 counterbore, 1.57 deep", off=(60, -60))
        self.tag(13.0, 15.8, ("coil", (2.6, 0, -3.0)), "Pt coil, 5 turns", off=(60, 30))
        self.tag(19.4, 21.0, ("frit", (0, 0, -2.5)), "reference tip, 3.0 mm out", off=(70, 40))
        self.tag(19.6, 21.0, ("agwire", (-6, 0, 14.42)), "silver wire, in the −x groove", off=(-300, -60))
        self.tag(22.4, 23.6, ("sold0", (-11, 0, 14.42)), "joint at the −x pin's mouth", off=(-280, -40))
        self.cam(0.0, (0, 0, 8), 110, -105, 35)
        self.cam(3.0, (0, 0, 8), 100, -100, 50)
        self.cam(4.4, (0, 0, 12), 90, -95, 55)
        self.cam(7.8, (0, 0, 8), 95, -90, 55)
        self.cam(11.0, (14, 0, 4), 120, -95, 25)
        self.cam(15.8, (16, 0, 2), 115, -90, 18)
        self.cam(17.4, (0, 0, 6), 100, -95, 22)
        self.cam(19.8, (-4, 0, 12), 75, -100, 62)
        self.cam(23.4, (-4, 0, 12), 75, -80, 62)
        self.cam(25.6, (0, 0, 6), 95, -100, 20)
        self.cam(self.dur, (0, 0, 6), 95, -60, 25)
        self.cap(0, self.dur, "Build guide §2: the steps are the same for both caps")

    def setup(self, pl):
        super().setup(pl)
        self.objs["coil"].actor.mapper.AddClippingPlane(self.coilplane)

    def wind(self, pl, t):
        u = lin((t - 11.6) / 3.8)
        o = self.objs["coil"]
        self.coilplane.SetOrigin(0, 0, o.matrix(t)[2, 3] - 3.8 + 11.2 * u)


# ----------------------------------------------------------------------------------------- 6: the coupon tray
class Tray(Shot):
    chapter = "6  the coupon tray"
    dur = 33.0
    depth_peel = True

    def build(self):
        D = PL.DIMS
        cen = np.array((222.5, 247.5, 10.75))
        T_DOWN, T_UP = (4.2, 5.2), (13.8, 14.8)

        def flipper(o, base=(0, 0, 0), t_show=None):
            """Key the object (mesh at its local origin, placed at base) through the tray's flips."""
            b = np.array(base, float)
            o.pivot = cen - b
            o.key(0.0, b, (0, 0, 0)).key(T_DOWN[0], b, (0, 0, 0)).key(T_DOWN[1], b, (180, 0, 0))
            o.key(T_UP[0], b, (180, 0, 0)).key(T_UP[1], b, (0, 0, 0))
            return o

        tray = flipper(self.add("tray", load(CU_CAD / "coupon_tray.stl"), COL["pla"], specular=0.2))
        tray.okeys += [(5.2, 5.6, 1.0, 0.45), (13.4, 13.8, 1.0, 1.0 / 0.45), (23.0, 23.6, 1.0, 0.28)]
        ins = PL.heat_set_insert()
        k = 0
        for sx in SX:
            for sg in (-1, 1):
                base = np.array((sx, SY + sg * 14, 21.5 - D["insert_m3"]["length"]))
                o = self.add(f"ins{k}", ins, COL["brass"], specular=0.7, show=(1.2 + 0.25 * k, 1e9))
                o.pivot = cen - base
                o.key(1.2 + 0.25 * k, base + (0, 0, 14)).key(1.7 + 0.25 * k, base).key(T_DOWN[0], base).key(T_DOWN[1], base, (180, 0, 0))
                o.key(T_UP[0], base, (180, 0, 0)).key(T_UP[1], base, (0, 0, 0))
                k += 1
        pp = PL.p75()
        L = D["p75"]["length"]
        k = 0
        for sx in SX:
            for x, y, top in [(sx, SY, 17.0), (sx - 10, SY + 15, 22.5), (sx + 10, SY + 15, 22.5)]:
                for part, col in (("barrel", COL["gold"]), ("plunger", COL["silver"])):
                    base = np.array((x, y, top - L))
                    o = self.add(f"p75_{k}{part}", pp[part], col, specular=0.8, show=(5.4 + 0.18 * k, 1e9))
                    o.pivot = cen - base
                    t0 = 5.4 + 0.18 * k
                    o.key(t0, base + (0, 0, -18), (180, 0, 0)).key(t0 + 0.5, base, (180, 0, 0)).key(T_UP[0], base, (180, 0, 0)).key(T_UP[1], base, (0, 0, 0))
                k += 1
        for i, m in enumerate(keys_of("coupon_tray")):
            o = self.add(f"key{i}", m, C["key"], specular=0.4, show=(8.0 + 0.35 * i, 1e9))
            o.pivot = cen
            t0 = 8.0 + 0.35 * i
            o.key(t0, (0, 0, -22), (180, 0, 0)).key(t0 + 0.6, (0, 0, 0), (180, 0, 0)).key(T_UP[0], (0, 0, 0), (180, 0, 0)).key(T_UP[1], (0, 0, 0), (0, 0, 0))
        zc = 1.2
        bus_we = PL.tube_path([(SX[0], SY, zc), (SX[-1], SY, zc)], 0.7, 10)
        bus_re = PL.tube_path([(SX[0] - 10, 254.3, zc), (SX[-1] - 10, 254.3, zc)], 0.7, 10)
        bus_ce = PL.tube_path([(SX[0] + 10, 255.7, zc + 0.3), (SX[-1] + 10, 255.7, zc + 0.3)], 0.7, 10)
        exits = [PL.tube_path([(222.5 + dx, yb, zc), (222.5 + dx, 270, zc), (222.5 + dx, 276, zc)], 0.7, 10) for dx, yb in ((-1.2, SY), (0.0, 254.3), (1.2, 255.7))]
        for i, (kname, m_, col) in enumerate((("bus_we", pv.merge([bus_we, exits[0]]), "#202020"), ("bus_re", pv.merge([bus_re, exits[1]]), "#7a3db8"),
                                               ("bus_ce", pv.merge([bus_ce, exits[2]]), "#c0392b"))):
            o = self.add(kname, m_, col, specular=0.3, show=(10.4 + 0.5 * i, 1e9))
            o.pivot = cen
            o.key(10.4, (0, 0, 0), (180, 0, 0)).key(T_UP[0], (0, 0, 0), (180, 0, 0)).key(T_UP[1], (0, 0, 0), (0, 0, 0))
        jst = PL.jst_xh4()
        jm = pv.merge([jst["housing"]] + jst["pins"] + [jst["plug"]]).rotate_x(90, inplace=False).translate((222.5, 278.5, 3.0), inplace=False)
        bel = PL.tube_path([(222.5, 285, 3.0), (222.5, 300, 4.0), (200, 330, 6.0), (150, 345, 6.0)], PL.DIMS["belden9534"]["od"] / 2, 18)
        for nm, m_, col, t0 in (("jst", jm, "#f2efe6", 12.0), ("belden", bel, COL["cable"], 12.5)):
            o = self.add(nm, m_, col, specular=0.2, show=(t0, 1e9))
            o.pivot = cen
            o.key(t0, (0, 0, 0), (180, 0, 0)).key(T_UP[0], (0, 0, 0), (180, 0, 0)).key(T_UP[1], (0, 0, 0), (0, 0, 0))
        # coupons, O-rings, lids, screws
        for i in range(4):
            base = np.array((SX[i], SY, FACE))
            t0 = 15.2 + 0.45 * i
            mesh = flatted_coupon() if i < 3 else load(CU_CAD / "ptfe_blank.stl")
            self.add(f"cpn{i}", mesh, STATION_COLS[i][1], specular=0.6 if i < 3 else 0.1, show=(t0, 1e9)).key(t0, base + (0, 0, 25)).key(t0 + 0.6, base)
        ring = PL.oring("006")
        lid = load(stl("well_lid_v2_006"))
        pads = load(CU_CAD / "lid_pads.stl")
        sc = PL.shcs_m3x8()
        for i in range(4):
            base = np.array((SX[i], SY, FACE))
            t0 = 17.4 + 0.3 * i
            self.add(f"ring{i}", ring, COL["fkm"], specular=0.15, show=(t0, 1e9)).key(t0, base + (0, 0, 15)).key(t0 + 0.5, base).key(20.2 + 0.4 * i, base).key(20.6 + 0.4 * i, base, scale=(1.0, 1.0, 1.40 / 1.78))
            t1 = 18.6 + 0.35 * i
            for part, mesh, col in (("lid", lid, COL["pla"]), ("pads", pads, COL["copper"])):
                o = self.add(f"lid{i}{part}", mesh, col, specular=0.2 if part == "lid" else 0.8, show=(t1, 1e9))
                o.key(t1, base + (0, 0, 30)).key(t1 + 0.7, base + (0, 0, 0.38)).key(20.2 + 0.4 * i, base + (0, 0, 0.38)).key(20.6 + 0.4 * i, base)
                if part == "lid":
                    o.okeys.append((23.0, 23.6, 1.0, 0.28))
            for sg in (-1, 1):
                for part in ("head", "shank", "socket"):
                    p0 = base + (0, sg * 14.0, 2.8)
                    o = self.add(f"scr{i}{sg}{part}", sc[part], "#b9bcbf" if part != "socket" else "#3b3b3b", specular=0.7, show=(19.6 + 0.4 * i, 1e9),
                                 lighting=part != "socket")
                    o.key(19.6 + 0.4 * i, p0 + (0, 0, 12), (0, 0, 0)).key(20.6 + 0.4 * i, p0 + (0, 0, 0.38), (0, 0, 720)).key(20.8 + 0.4 * i, p0, (0, 0, 800))
            for k2, dx in enumerate((-10.0, 10.0)):
                o = self.add(f"lidpin{i}{k2}", PL.cyl(PL.DIMS["brass_rod"]["d"] / 2, 0, 6.0, res=20), COL["brass"], specular=0.8, show=(t1, 1e9))
                o.key(t1, base + (dx, 15.0, 30)).key(t1 + 0.7, base + (dx, 15.0, 0.38)).key(20.2 + 0.4 * i, base + (dx, 15, 0.38)).key(20.6 + 0.4 * i, base + (dx, 15, 0))
        self.card(0.2, 1.2, "Coupon tray (P06): 105 × 55 × 21.5 mm", "reprint",
                  ["Four 20.6 mm pockets at x 185 / 210 / 235 / 260, y 240. Their floors set every coupon face at deck z 22.",
                   "15 mm deeper since 1 Dec, for a second pair of keys."], "P06")
        self.card(1.2, 4.2, "Eight M3 heat-set inserts", "onhand", ["Two per station at y ±14 mm, flush with the top. From ME order 13518."], "B13")
        self.card(4.2, 8.0, "Twelve P75-B1 pogo pins, from below", "ordered",
                  ["One under each pocket for the working electrode, its tip 1 mm above the floor: it presses on the coupon's back.",
                   "Two per station under the lid's brass pins, tips 1 mm above the top. The tray's 21.5 mm leaves each 16 mm pin's tail 1 mm above the deck."], "B07")
        self.card(8.0, 10.4, "Four clip-in deck keys (P19)", "printed",
                  ["Press each into its pocket by thumb, triangle to triangle: two under the front edge, two under the back.",
                   "!The front two pockets are turned 180°, so their keys go in the other way round."], "P19")
        self.card(10.4, 13.8, "The bus: three wires in the underside's channels", "ordered",
                  ["26 AWG silicone: WE joins the four pocket pins; RE the four −x pad pins; CE the four +x pad pins.",
                   "Only the well being measured may be wet: they share wires. They leave at x 222.5 for a JST-XH plug, then 3 ft of shielded cable (B17, arrived 3 Dec)."], "B16, B18")
        self.card(15.0, 17.4, "The pieces, face up", "todo",
                  ["S1–S3: slices of 1 in bar, flats milled 20 mm across, polished (C71500, C95800, C70600 drawn). S4: the PTFE disc for the night's blanks.",
                   "A thinner piece sits on a 1 or 3 mm shim (P07)."], "B43–B46")
        self.card(17.4, 23.0, "O-ring on the piece, lid over it, two screws", "ordered",
                  ["Each AS568-006 goes on its piece, centred on the spot to test. The lid drops over it; two M3 × 8 into the inserts, finger-tight (about 30 mN·m), squeeze it 21 %.",
                   "The squeezed ring wets 0.101–0.126 cm²: measure each spot's area afterwards."], "B01, B14")
        self.card(23.0, self.dur, "How a station connects", "step",
                  ["WE: the pin under the pocket presses the piece's back.",
                   "RE and CE: the pad pins push up on the brass pins, which carry the foil pads. The cap's two spring pins land on those pads."], "")
        self.tag(23.6, self.dur, ("p75_0barrel", (0, 0, 8)), "WE pin under S1", off=(-230, 60))
        self.tag(23.6, self.dur, ("p75_2barrel", (0, 0, 14)), "CE pad pin (+x)", off=(70, 30))
        self.tag(23.6, self.dur, ("p75_1barrel", (0, 0, 14)), "RE pad pin (−x)", off=(-190, -80))
        self.tag(24.4, self.dur, ("key0", (187.5, 225.0, -6)), "deck key", off=(-160, 40), small=True)
        self.cam(0.0, (222, 247, 10), 320, -105, 42)
        self.cam(4.2, (222, 247, 10), 290, -95, 48)
        self.cam(8.0, (222, 247, 20), 260, -80, 55)
        self.cam(13.8, (222, 247, 15), 280, -80, 50)
        self.cam(14.8, (222, 247, 10), 270, -100, 45)
        self.cam(20.2, (222, 247, 15), 250, -90, 40)
        self.cam(23.6, (198, 250, 12), 130, -118, 18)
        self.cam(self.dur, (198, 250, 12), 120, -78, 20)
        self.cap(0, 15.0, "Build guide §2, 'The tray'. Then 'Loading a station', below")
        self.cap(15.0, self.dur, "Loading a station: the same for all four")


# ----------------------------------------------------------------------------------------- 7: the deck keys
class Keys(Shot):
    chapter = "7  the deck keys"
    dur = 17.0
    depth_peel = True

    def build(self):
        cx, cy = TIP_WASTE
        piv = np.array((cx, cy, 25.0))
        plate = deck_plate(cx - 62.5, cy - 40.0, cx + 62.5, cy + 40.0, name="deck_keys_section")
        self.add("deck", plate, C["deck"], opacity=0.55, specular=0.3, smooth_shading=False, show=(5.8, 1e9))
        cup = self.add("cup", load(BOM_CAD / "tip_waste_cup.stl"), COL["pla"], specular=0.2, pivot=piv)
        cup.key(0.0, (0, 0, 70), (180, 0, 0)).key(3.4, (0, 0, 70), (180, 0, 0)).key(4.6, (0, 0, 70), (0, 0, 0)).key(6.2, (0, 0, 70), (0, 0, 0)).key(8.2, (0, 0, 0), (0, 0, 0))
        key = self.add("key", key_mesh("tip_waste_cup", 0), C["key"], specular=0.4, pivot=piv)
        key.key(0.0, (0, 0, 70 + 26), (180, 0, 0)).key(1.6, (0, 0, 70 + 26), (180, 0, 0)).key(2.6, (0, 0, 70), (180, 0, 0)).key(3.4, (0, 0, 70), (180, 0, 0))
        key.key(4.6, (0, 0, 70), (0, 0, 0)).key(6.2, (0, 0, 70), (0, 0, 0)).key(8.2, (0, 0, 0), (0, 0, 0))
        self.card(0.2, 2.6, "The clip-in key (P19), byu-vcl#354's", "printed",
                  ["A 10.4 mm pill that fits the deck's slots, latch arms that clip under the deck, and a triangular nub 0.05 mm a side over the part's pocket.",
                   "Twelve with the 0.05 mm nub, two line to line in case a pocket printed tight."], "P19")
        self.card(2.6, 5.8, "Press it into the part", "step",
                  ["Part upside down, triangle to triangle, by thumb. Only the nub's 2 mm press holds the key in the part.",
                   "Check it the next day: if a key has crept out, a drop of gel CA (or a line-to-line key with CA)."], "")
        self.card(5.8, 11.0, "Push the part down until its keys clip", "step",
                  ["The pill drops into the slot and the barbs snap under the 10 mm deck: about 15 N for two keys (byu-vcl's estimate).",
                   "To take a part off, push its keys up from under the deck. Pulling the part may leave the keys behind."], "")
        self.card(11.0, self.dur, "PETG: untested", "check",
                  ["Ben's keys on byu-vcl#354 were PLA. PETG is less stiff, so the press and the latch hold with less force.",
                   "Check that a key stays in its part, and that a keyed part doesn't lift off by hand. Keep the tape under the tray and the cup block until bench test 1."], "")
        self.tag(1.0, 2.6, ("key", (cx, cy, 1.0)), "nub: 0.05 mm press a side", off=(70, -60))
        self.tag(8.6, 11.0, ("key", (cx + 4.0, cy + 8.0, -9.5)), "barbs under the deck", off=(80, 50))
        self.cam(0.0, (cx, cy, 128), 175, -110, 28)  # the flipped cup's base is at z 120, the key above it
        self.cam(2.6, (cx, cy, 122), 165, -95, 36)
        self.cam(5.0, (cx, cy, 50), 200, -110, 25)
        self.cam(8.2, (cx, cy, 0), 140, -120, 8)
        self.cam(11.0, (cx, cy, 0), 140, -70, 10)
        self.cam(self.dur, (cx, cy, 10), 220, -95, 30)
        self.cap(0, self.dur, "Every printed deck part sits on these: 4 under the tray, 4 under the cup block, 2 under the tube rack, 1 under the tip waste")


# ----------------------------------------------------------------------------------------- 8: the stir modules
class Stir(Shot):
    chapter = "8  the stir modules"
    dur = 20.0
    depth_peel = True

    def build(self):
        plate = deck_plate(30.0, -20.0, 120.0, 195.0, name="deck_stir_section")
        self.add("deck", plate, C["deck"], opacity=0.5, specular=0.3, smooth_shading=False)
        t = 0.6
        for i, (nm, (x, y)) in enumerate(STIR.items()):
            first = i == 0
            parts = stir_parts(nm, x, y)
            t0 = t if first else 8.4 + 0.8 * (i - 1)
            dt = 0.9 if first else 0.4
            sched = {"drive": t0, "fan": t0, "frame": t0, "collar": t0 + (1.4 if first else 0.2), "screws": t0 + (2.6 if first else 0.3)}
            for part, (m, col) in parts.items():
                o = self.add(f"{nm}{part}", m, col, specular=0.3, show=(sched[part], 1e9))
                below = part in ("drive", "fan", "frame")
                o.key(sched[part], (0, 0, -40 if below else 40)).key(sched[part] + dt, (0, 0, 0))
            tv = t0 + (4.0 if first else 0.5)
            for key, m, col, kw in vial(f"v{nm}", x, y, 0.0, STIR_LIQ[nm][1]):
                kw = dict(kw)
                op = kw.pop("opacity", 1.0)
                o = self.add(key, m, col, opacity=op, show=(tv, 1e9), **kw)
                o.key(tv, (0, 0, 70)).key(tv + dt, (0, 0, 0))
        self.card(0.2, 2.0, "byu-vcl#348's under-deck stir module", "partly",
                  ["A is the module built on 24 Nov. B and C were printed on 30 Nov; D needs a third v2 set."], "")
        self.card(2.0, 4.6, "The drive goes under the deck", "step",
                  ["Frame and base, with the fan, its magnets and the Hall sensor, held up under the deck, its two bosses in the near halves of two diagonal slots."], "")
        self.card(4.6, 8.4, "The collar on top, two screws, the vial", "step",
                  ["The collar's four keys go into the same slots; two M3 × 12 clamp it to the bosses' inserts. No spacer: the deck is the spacer now.",
                   "The vial stands in the collar: 18 mm lower than in the 9-position holder."], "")
        self.card(8.4, 13.4, "Four in a column at x 75, from the front", "step",
                  ["A at y 22.5, B 67.5, C 112.5, D 157.5. Neighbours share slots.",
                   "!A needs the deck's front slot row, at y 0: check it's there. Without it the column holds three."], "")
        self.card(13.4, self.dur, "Wiring and stirring", "check",
                  ["Cables under the deck to a hub at the Uno: gates D10, D5, D6, D7; Hall sensors D2, D8, D12, A5.",
                   "The firmware for four isn't written yet: until then the Uno drives A, and B–D are tested on A's socket.",
                   "Stir capped, between runs, never during one."], "")
        for i, nm in enumerate(STIR):
            x, y = STIR[nm]
            self.tag(13.6 + 0.3 * i, self.dur, (x, y, 60.0), f"{nm}: {STIR_LIQ[nm][0]}", off=(-40, -75), small=True)
        self.cam(0.0, (75, 22.5, 0), 170, -125, 22)
        self.cam(2.0, (75, 22.5, -10), 170, -115, 10)
        self.cam(4.6, (75, 22.5, 10), 160, -105, 24)
        self.cam(8.4, (95, 72, 10), 330, -130, 22)  # focal shifted to screen right: the column sits left of the card
        self.cam(13.4, (90, 58, 20), 330, -150, 26)
        self.cam(self.dur, (86, 56, 20), 340, -165, 28)
        self.cap(0, self.dur, "stirrers/BUILD.md §3 and §6. What goes in them: A ASW, B ASW + 0.1 mg/L S, C ASW + 10 mg/L S, D a spare")


# ----------------------------------------------------------------------------------------- 12: the bench cell
class Bench(RB.Bench):
    chapter = "12  the bench cell"

    def build(self):
        super().build()
        o = self.objs["cpn"]
        o.mesh = flatted_coupon()
        self.cards, self.caps = [], []
        D = PL.DIMS
        self.card(0.2, 2.2, "Bench cell clamp plate (P16) and one P75 pin", "printed",
                  ["The coupon pocket on top, the WE pin up through its floor, four M3 × 8 from below.",
                   f"!The plate is 8 mm thick and the pin {D['p75']['length']:.0f} mm long: its tail hangs 13 mm below. Stand the cell on 15 mm feet."], "P16, B07")
        self.card(2.2, 4.2, "A reference coupon, face up", "todo", ["A polished slice of the same bar as the wells' pieces."], "B43–B45")
        self.card(4.2, 6.6, "AS568-013 under the body's floor", "ordered",
                  ["A 0.92 cm² window, squeezed 21 % by four M3 × 8 into the body's inserts."], "B04")
        self.card(6.6, 9.6, "250 mL of substitute seawater", "todo", ["Leak-test the body (P15) overnight with DI water first."], "P15, B38")
        self.card(9.6, 11.4, "Graphite counter on a collar", "ordered",
                  ["10 × 100 mm: leach it in hot dilute HNO₃ and run a blank first (Edison c2-01). The collar hangs it 30 mm above the window."], "B22")
        self.card(11.4, 16.0, "Ossila reference", "ordered",
                  ["The master reference: it also checks the cap's leak-free reference every night."], "B20")
        self.cap(0, 16.0, "The 1 cm² cell the wells are calibrated against, in plain seawater, before the first real spot (copper protocol §5)")


# ----------------------------------------------------------------------------------------- the 2D cards
def page(chapter):
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im, "RGBA")
    topbar(d, chapter)
    return im, d


def fade(t, dur, a=0.5):
    return max(0.0, min(1.0, t / a, (dur - t) / 0.4))


class Title(Card2D):
    chapter = ""
    dur = 7.0

    def image(self, t):
        im = Image.new("RGB", (W, H), PAPER)
        d = ImageDraw.Draw(im, "RGBA")
        a = int(255 * fade(t, self.dur, 0.6))
        d.text((90, 120), "The corrosion setup on the CubXL", font=font(42, True), fill=INK + (a,))
        d.text((90, 175), f"A walkthrough, as it stands on {DATE}", font=font(26), fill=INK2 + (a,))
        y = 240
        for line in wrap(d, "What every part on the deck is for, how each one goes together, how the deck is set up and wired, and what one "
                            "copper spot does, from the fill to the ICP-MS tube. Drawn from the current CAD and build guides of PR #264: the clip-in "
                            "keys, the four-key tray, the under-deck stir modules and the custom reference.", font(20), W - 200):
            d.text((90, y), line, font=font(20), fill=INK2 + (a,))
            y += 30
        y += 22
        x = 90
        for s in ("printed", "reprint", "arrived", "ordered", "shipped"):
            x += chip(d, x, y, s, 13) + 12
        x = 90
        for s in ("onhand", "todo", "cut", "step", "check"):
            x += chip(d, x, y + 34, s, 13) + 12
        d.text((90, H - 110), "Where it stands: the H2D plate is printed, and 13 of its pieces are going back on with a 0.2 mm nozzle (Ben's go, 3 Dec). The four Digi-Key lines,", font=font(16), fill=MUTED + (a,))
        d.text((90, H - 86), "the Pt wire and the Belden cable are in; the custom reference has shipped. Nothing is assembled or tested yet.", font=font(16), fill=MUTED + (a,))
        return np.asarray(im)


class Purpose(Card2D):
    chapter = "2  what one spot does"
    dur = 14.0
    STEPS = [("Fill", "150 µL into the well in 8 P20 transfers, from the stirred stocks: ASW first, sulfide last", ""),
             ("Leak check", "the head camera: no liquid outside the O-ring", "2 min"),
             ("Cap on", "the capper sets the electrode cap on the station: reference and Pt counter in the well", ""),
             ("Measure", "OCP 30 min, LPR ±10 mV, 5 min rest, +50 mV hold 10 min, OCP 5 min (EIS skipped on the EZstat-Pro)", "52 min"),
             ("Cap off", "the cell off, the cap lifted and rinsed in DI, then ASW", ""),
             ("Collect", "the well's liquid and one DI rinse into a 0.5 mL tube for ICP-MS", ""),
             ("Acidify", "20 µL of 1 M trace-metal HNO₃ into the tube", ""),
             ("Image", "the head camera photographs the spot", "")]

    def image(self, t):
        im, d = page(self.chapter)
        d.text((60, 58), "What the setup is for: one copper spot", font=font(28, True), fill=INK)
        d.text((60, 98), "A piece of each alloy under a lid; a spot of seawater about 4 mm across on it; a reference and a counter dipped in from above.",
               font=font(17), fill=INK2)
        y = 140
        for i, (head, body, dur) in enumerate(self.STEPS):
            a = int(255 * min(1.0, max(0.0, (t - 0.3 - 0.45 * i) / 0.4)))
            d.rounded_rectangle([60, y, 92, y + 32], radius=16, fill=ORANGE + (a,))
            d.text((76, y + 16), f"{i + 1}", font=font(16, True), fill=(255, 255, 255, a), anchor="mm")
            d.text((108, y + 5), head, font=font(18, True), fill=INK + (a,))
            d.text((250, y + 7), body, font=font(16), fill=INK2 + (a,))
            if dur:
                d.text((W - 60, y + 7), dur, font=font(16, True), fill=INK2 + (a,), anchor="ra")
            y += 50
        a = int(255 * min(1.0, max(0.0, (t - 4.6) / 0.5)))
        d.text((60, y + 14), "About 67 min of deck time a spot. A night: three pieces, two wells each, plus two blanks on the PTFE disc: about 9 h, 9 tubes.",
               font=font(16, True), fill=INK + (a,))
        d.text((60, y + 40), "The tubes go to ICP-MS for the metal each spot released; the spots to SEM. Chapter 11 runs one spot on the deck.",
               font=font(16), fill=INK2 + (a,))
        return np.asarray(im)


class Wiring(Card2D):
    chapter = "10  wiring the EZstat-Pro"
    dur = 15.0

    def image(self, t):
        im, d = page(self.chapter)
        d.text((60, 56), "The tray's bus to the EZstat-Pro", font=font(26, True), fill=INK)
        # the tray, from above
        tx, ty = 70, 150
        d.rounded_rectangle([tx, ty, tx + 330, ty + 170], radius=10, fill=(235, 231, 222), outline=(150, 146, 138), width=2)
        d.text((tx + 10, ty + 8), "coupon tray (from above)", font=font(13, True), fill=INK2)
        wires = [("WE", (32, 32, 32), "the four pins under the pieces", ty + 120), ("RE", (122, 61, 184), "the four −x (reference) pads", ty + 140),
                 ("CE", (192, 57, 43), "the four +x (counter) pads", ty + 158)]
        for i in range(4):
            sx = tx + 50 + 75 * i
            d.ellipse([sx - 22, ty + 45, sx + 22, ty + 89], fill=(250, 249, 245), outline=(150, 146, 138), width=2)
            d.text((sx, ty + 67), f"S{i + 1}", font=font(14, True), fill=INK, anchor="mm")
            d.line([sx, ty + 89, sx, wires[0][3]], fill=wires[0][1], width=3)
            d.line([sx - 14, ty + 80, sx - 14, wires[1][3]], fill=wires[1][1], width=3)
            d.line([sx + 14, ty + 80, sx + 14, wires[2][3]], fill=wires[2][1], width=3)
        jx = tx + 360
        for name, col, desc, y in wires:
            d.line([tx + 36, y, jx, y], fill=col, width=4)
        d.rounded_rectangle([jx, ty + 108, jx + 36, ty + 170], radius=4, fill=(242, 239, 230), outline=INK2, width=2)
        d.text((jx + 18, ty + 182), "JST-XH", font=font(13, True), fill=INK2, anchor="ma")
        d.text((jx + 18, ty + 198), "x 222.5, back edge", font=font(12), fill=MUTED, anchor="ma")
        # the cable
        cx0, cx1 = jx + 36, 800
        d.line([cx0, ty + 139, cx1, ty + 139], fill=(143, 146, 150), width=14)
        d.text(((cx0 + cx1) / 2, ty + 106), "shielded cable, 3 ft (Belden 9534)", font=font(14, True), fill=INK2, anchor="ma")
        d.text(((cx0 + cx1) / 2, ty + 154), "WE, RE, CE, a spare, and the shield", font=font(13), fill=MUTED, anchor="ma")
        # the EZstat and its leads
        ex = 840
        d.rounded_rectangle([ex, ty - 20, ex + 380, ty + 300], radius=12, fill=(47, 74, 107), outline=(27, 43, 62), width=3)
        d.text((ex + 190, ty - 6), "EZstat-Pro", font=font(20, True), fill=(255, 255, 255), anchor="ma")
        leads = [("WORKING (black), with WORKING SENSE (black) stacked into its back", (20, 20, 20), "WE"),
                 ("REFERENCE (white), on its own", (245, 245, 245), "RE"),
                 ("COUNTER (red)", (200, 40, 40), "CE"),
                 ("GROUND (green): the cable's shield, at this end only", (40, 160, 70), "shield")]
        for i, (txt, col, w_) in enumerate(leads):
            y = ty + 40 + 62 * i
            d.line([cx1, ty + 139, ex + 24, y + 12], fill=(143, 146, 150) if w_ != "shield" else (120, 120, 120), width=3)
            d.ellipse([ex + 16, y + 4, ex + 32, y + 20], fill=col, outline=(255, 255, 255), width=2)
            for k, line in enumerate(wrap(d, f"{w_} → {txt}", font(14, True), 318)):
                d.text((ex + 44, y + 2 + 18 * k), line, font=font(14, k == 0), fill=(255, 255, 255))
        notes = ["Tin the cable's far ends, or crimp small lugs, for the leads' push-on clips.",
                 "Connect with the cell off: ground, reference, counter, working sense, working. Disconnect in reverse.",
                 "Then byu-vcl PR #291's checks C1–C6, from a 10 kΩ resistor to the first well: the dummy cell (10 kΩ + 1 µF, B26) at the tray's end of the bus, with the steppers on.",
                 "The EZstat-Pro has no EIS: OCP runs 30 min. It runs only from its Windows PC, reached through the CubXL Pi by Remote Desktop.",
                 "Still to ask Dr. Porter: may it be used in salt water?"]
        y = 486
        for i, n in enumerate(notes):
            a = int(255 * min(1.0, max(0.0, (t - 1.0 - 0.8 * i) / 0.4)))
            d.text((60, y), "•", font=font(16, True), fill=ORANGE + (a,))
            for k, line in enumerate(wrap(d, n, font(16), W - 140)):
                d.text((80, y), line, font=font(16), fill=INK2 + (a,))
                y += 22
            y += 6
        return np.asarray(im)


class Next(Card2D):
    chapter = "13  what's next"
    dur = 18.0
    ITEMS = [("Reprint, then check the fits", "cap over a lid's boss; the carrier; a tube in the strip; a key in a pocket and one alone in a slot; all four tray keys together; a lid's magnets against a loose one; a steel disc in the cap's recess (measure its thickness)"),
             ("Assemble", "the two electrode caps once the reference arrives; the seven lids; the tray and its bus"),
             ("Bench tests 1–6", "the cap's lift and the magnet's pull; water loss from a capped well; the pins' force; the wetted area; the face-seal leak; whether the IR beam sees the cap"),
             ("Order the rest", "seawater, Sigma's 100 g of sodium sulfide, the nitric acid from Chem Stores, 500 tubes, the 1 µm diamond, and the alloy bars (C95800 by quote)"),
             ("Set up the deck", "keys in, tape under the tray and cup block, positions taught, decap height jogged; check the front slot row for stirrer A; jog a tipped pipette over a stirred cap"),
             ("Software and wiring", "the CubOS deck file and validate_setup; the EZstat-Pro wired, the dummy cell measured, checks C1–C6"),
             ("First runs", "water only past the stirred vials; stirring; the leak check; then the wells against the bench cell in plain seawater, with two tube blanks the first night")]

    def image(self, t):
        im, d = page(self.chapter)
        d.text((60, 54), "What's next, in order", font=font(28, True), fill=INK)
        y = 104
        for i, (head, body) in enumerate(self.ITEMS):
            a = int(255 * min(1.0, max(0.0, (t - 0.4 - 0.6 * i) / 0.4)))
            d.rectangle([60, y + 3, 78, y + 21], outline=INK2 + (a,), width=2)
            d.text((92, y), head, font=font(18, True), fill=INK + (a,))
            y += 26
            for line in wrap(d, body, font(15), W - 170):
                d.text((92, y), line, font=font(15), fill=INK2 + (a,))
                y += 20
            y += 10
        a = int(255 * min(1.0, max(0.0, (t - 5.0) / 0.5)))
        d.text((60, H - 46), "Record what arrives, prints, fits and fails in alloy-corrosion/build-log.md, and post it on PR #264.", font=font(16, True), fill=ORANGE + (a,))
        return np.asarray(im)


SHOTS = [Title, Glance, Purpose, Plate, Lid, Cap, Tray, Keys, Stir, SetUp, Wiring, Spot, Bench, Next]


# ----------------------------------------------------------------------------------------- render
def main():
    global CAPPER_CAD
    ap = argparse.ArgumentParser()
    ap.add_argument("--capper-cad", type=Path, default=None)
    ap.add_argument("--part", default=None, help="i/n: render this share of the chapters")
    ap.add_argument("--assemble", action="store_true")
    ap.add_argument("--only", default=None, help="comma-separated chapter class names")
    ap.add_argument("--at", default=None, help="with --only: comma-separated times for stills")
    ap.add_argument("--stills", action="store_true", help="one still per chapter, at 62 %%")
    args = ap.parse_args()
    if args.capper_cad:
        CAPPER_CAD = args.capper_cad
    if args.assemble:
        assemble()
        return
    shots = list(enumerate(SHOTS))
    if args.only:
        names = args.only.split(",")
        shots = [(i, S) for i, S in shots if S.__name__ in names]
    if args.part:
        a, n = map(int, args.part.split("/"))
        weight = {"Spot": 3.5, "SetUp": 3.0, "Glance": 3.0}
        est = sorted((((S.dur or 40) * (0.2 if issubclass(S, Card2D) else weight.get(S.__name__, 1.0))), i) for i, S in shots)[::-1]
        bins, load_ = [[] for _ in range(n)], [0.0] * n
        for w_, i in est:
            j = int(np.argmin(load_))
            bins[j].append(i)
            load_[j] += w_
        shots = [(i, S) for i, S in shots if i in bins[a]]
    SEG.mkdir(exist_ok=True)
    for i, S in shots:
        shot = S()
        if args.stills or args.at:
            ts = [float(x) for x in args.at.split(",")] if args.at else [shot.dur * 0.62]
            (HERE / "_stills").mkdir(exist_ok=True)
            for t in ts:
                frames = []
                RB.render_shot(shot, frames.append, [t])
                Image.fromarray(frames[0]).save(HERE / "_stills" / f"{i:02d}-{S.__name__.lower()}-{t:05.1f}.png")
            continue
        n = int(round(shot.dur * FPS))
        w_ = RB.writer(SEG / f"{i:02d}.mp4")
        RB.render_shot(shot, w_.append_data, [k / FPS for k in range(n)])
        w_.close()
        print(f"chapter {i} {S.__name__}: {n} frames", flush=True)


SHEET_AT = {"Glance": 0.34, "Plate": 0.8, "Lid": 0.75, "Cap": 0.7, "Tray": 0.85, "Keys": 0.55, "Stir": 0.8, "SetUp": 0.97,
            "Spot": 0.42, "Bench": 0.93}


def assemble():
    import imageio.v2 as imageio
    import imageio_ffmpeg
    segs = [SEG / f"{i:02d}.mp4" for i in range(len(SHOTS))]
    lst = SEG / "list.txt"
    lst.write_text("".join(f"file '{s.name}'\n" for s in segs))
    ff, joined = imageio_ffmpeg.get_ffmpeg_exe(), SEG / "joined.mp4"
    subprocess.run([ff, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(joined)], check=True, cwd=SEG)
    # the segments are CRF 20 (render_build.writer): 55 MB. CRF 26 looks the same on these flat renders, at about half
    subprocess.run([ff, "-y", "-loglevel", "error", "-i", str(joined), "-c:v", "libx264", "-crf", "26", "-preset", "slow", "-tune", "animation",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(OUT)], check=True)
    tiles, chapters, t = [], [], 0.0
    for S, seg in zip(SHOTS, segs):
        rd = imageio.get_reader(seg)
        n = rd.count_frames()
        chapters.append({"chapter": S.chapter or "title", "start_s": round(t, 1), "frames": n})
        t += n / FPS
        if S.__name__ in SHEET_AT:
            f = rd.get_data(int(n * SHEET_AT[S.__name__]) - 1)
            tiles.append((S.chapter, Image.fromarray(f).resize((480, 270), Image.LANCZOS)))
        rd.close()
    (HERE / "chapters.json").write_text(json.dumps({"total_s": round(t, 1), "fps": FPS, "chapters": chapters}, indent=1, ensure_ascii=False) + "\n")
    cols, pad, lab = 4, 8, 26
    rows = math.ceil(len(tiles) / cols)
    sheet = Image.new("RGB", (cols * 480 + (cols + 1) * pad, rows * (270 + lab) + (rows + 1) * pad), PAPER)
    d = ImageDraw.Draw(sheet)
    for k, (ch, im) in enumerate(tiles):
        x = pad + (k % cols) * (480 + pad)
        y = pad + (k // cols) * (270 + lab + pad)
        d.text((x + 2, y + 4), ch, font=font(15, True), fill=INK)
        sheet.paste(im, (x, y + lab))
    sheet.save(HERE / "walkthrough-sheet.png", optimize=True)
    # a GIF of the spot's middle: cap on, measure, cap off
    i = SHOTS.index(Spot)
    rd = imageio.get_reader(segs[i])
    n = rd.count_frames()
    a, b = int(n * 0.30), int(n * 0.60)
    frames = [Image.fromarray(f).resize((480, 270), Image.LANCZOS) for k, f in enumerate(rd) if a <= k <= b and k % 6 == 0]
    rd.close()
    frames[0].save(HERE / "walkthrough-spot.gif", save_all=True, append_images=frames[1:], duration=200, loop=0, optimize=True)  # 5 fps


if __name__ == "__main__":
    main()
