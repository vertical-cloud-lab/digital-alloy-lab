"""Power supplies (#352): Mean Well's enclosed supplies (HRP-600-24, LRS-350-24) on the panel, the DIN-rail ones
(SDR-240-24, HDR-150-15, HDR-60-5, DDR-15G-12) and Zaber's PS14S-48V37 desktop supply.

Enclosed supply local frame: lying on its mounting (bottom) face at z = 0, length along x with the terminal block at
the x = 0 end, width along y from 0, height z. DIN supply: the din.py rail frame (x along the rail, y up the panel, z
out of the panel, the rail's top at z = 7.5). Numbers from catalog.SPEC (the makers' drawings).
"""
from __future__ import annotations

import cadquery as cq

from .catalog import SPEC
from .din import RAIL_H, din_profile_body
from .geom import Item, V, box, comp, cyl, cut_all, rbox, slot_row


def enclosed_supply(key):
    """An enclosed (U-chassis and perforated cover) supply: terminal block with its clear cover at the x = 0 end,
    vent slots in the cover, the fan (if any), the LED and V-adj, mounting holes in the bottom face (drawn as blind
    tapped holes so the screw positions show)."""
    s = dict(SPEC[key])
    L, W, H = s["L"], s["W"], s["H"]
    case = box(0, L, 0, W, 0, H)
    # terminal pocket at the x = 0 end (the screw terminals sit in a recess under a hinged clear cover)
    tp = s["term"]
    pocket = box(-0.1, tp["depth"], tp["y0"], tp["y0"] + tp["n"] * tp["pitch"], tp["z0"], H + 0.1)
    case = case.cut(pocket)
    cuts = []
    for v in s.get("vents", ()):                                          # (face, n, pitch, w, L, x0/y0, along)
        face, n, pitch, w, Lv, c0, c1 = v
        if face == "top":
            cuts += slot_row(n, pitch, w, Lv, c0, c1, H - 0.8, 1.0, along="x")
        elif face == "side":
            cuts += [box(c0 + k * pitch - w / 2, c0 + k * pitch + w / 2, -0.1, 0.8, c1 - Lv / 2, c1 + Lv / 2)
                     for k in range(n)]
    for (hx, hy) in s.get("holes_bottom", ()):
        cuts.append(cyl(s["hole_d"] / 2, (hx, hy, -0.1), "z", s.get("hole_depth", 6.0)))
    case = cut_all(case, cuts)
    blocks = box(0.8, tp["depth"] - 0.5, tp["y0"] + 0.3, tp["y0"] + tp["n"] * tp["pitch"] - 0.3, tp["z0"],
                 tp["z0"] + tp["h"])
    screws = [cyl(tp["screw_d"] / 2, (tp["depth"] * 0.45, tp["y0"] + (k + 0.5) * tp["pitch"], tp["z0"] + tp["h"]),
                  "z", 1.5) for k in range(tp["n"])]
    cover = box(-1.5, tp["depth"] + 0.5, tp["y0"] - 0.5, tp["y0"] + tp["n"] * tp["pitch"] + 0.5, H - 1.0, H + 0.5) \
        if tp.get("cover") else None
    it = Item(key, s["pn"])
    it.add("case", case, s.get("color", "mw"))
    it.add("terminals", comp([blocks]), "black")
    it.add("screws", comp(screws), "steel")
    if cover is not None:
        it.add("cover", cover, "glass")
    if s.get("fan"):
        fx, fy, fd, face = s["fan"]
        if face == "top":
            fn = cyl(fd / 2, (fx, fy, H - 0.6), "z", 0.8)
        else:
            fn = cyl(fd / 2, (L - 0.2, fx, fy), "x", 0.8) if face == "end" else cyl(fd / 2, (fx, -0.2, fy), "y", 0.8)
        it.add("fan_grille", fn, "black")
    if s.get("label"):
        lx0, lx1, ly0, ly1 = s["label"]
        it.add("label", box(lx0, lx1, ly0, ly1, H, H + 0.2), "label")
    it.port("terminals", (-20.0, tp["y0"] + tp["n"] * tp["pitch"] / 2, tp["z0"] + tp["h"] / 2), (-1, 0, 0))
    it.meta.update(L=L, W=W, H=H)
    return it


def din_supply(key):
    """A DIN-rail supply with a slanted top: s["profile"] [(y, z)] gives its side profile above the rail's top; the
    input terminals on the lower front step, the output on the upper; a front label and the DC OK LED."""
    s = dict(SPEC[key])
    w = s["W"]
    body = din_profile_body(w, s["profile"], s.get("color", "mw"))
    cuts, screws = [], []
    for term in s["terms"]:                                     # (side, n, pitch, y_face, z, x0)
        side, n, pitch, yf, z, x0 = term
        for k in range(n):
            cx = x0 + (k + 0.5) * pitch
            cuts.append(box(cx - pitch * 0.38, cx + pitch * 0.38, yf - 6.0 if side > 0 else yf - 0.1,
                            yf + 0.1 if side > 0 else yf + 6.0, z - 3.5, z + 3.5))           # wire entry
            screws.append(cyl(1.6, (cx, yf - 3.0 * side, z + 4.0), "z", 6.0))
    for v in s.get("vents", ()):                                # (n, pitch, w, L, x0, y, z): slots on the top
        n, pitch, wv, Lv, x0, y, z = v
        cuts += [box(x0 + k * pitch - wv / 2, x0 + k * pitch + wv / 2, y - Lv / 2, y + Lv / 2, z - 1.0, z + 5.0)
                 for k in range(n)]
    body = cut_all(body, cuts)
    it = Item(key, s["pn"])
    it.add("case", body, s.get("color", "mw"))
    it.add("screws", comp(screws), "steel")
    if s.get("label"):
        y0, y1, zf = s["label"]
        it.add("label", box(2.0, w - 2.0, y0, y1, zf - 0.1, zf + 0.25), "label")
    if s.get("led"):
        ly, lz = s["led"]
        it.add("led", cyl(1.6, (w * 0.75, ly, lz - 0.5), "z", 1.0), "green")
    it.port("in", (w / 2, s["terms"][0][3] - 8 * s["terms"][0][0], s["terms"][0][4]), (0, -s["terms"][0][0], 0))
    it.port("out", (w / 2, s["terms"][-1][3] - 8 * s["terms"][-1][0], s["terms"][-1][4]), (0, -s["terms"][-1][0], 0))
    it.meta.update(w=w)
    return it


def desktop_brick(key):
    """A desktop supply brick (Zaber PS14S class): rounded body, the AC inlet at one end, the DC cable at the other."""
    s = dict(SPEC[key])
    L, W, H = s["L"], s["W"], s["H"]
    body = rbox(0, L, 0, W, 0, H, r=s.get("r", 6.0), edges="|Y")
    inlet = box(-0.1, 6.0, W / 2 - 10.0, W / 2 + 10.0, H / 2 - 7.0, H / 2 + 7.0)
    body = body.cut(inlet)
    relief = cyl(4.5, (L, W / 2, H / 2), "x", 14.0)
    it = Item(key, s["pn"])
    it.add("body", body, "black")
    it.add("relief", relief, "black")
    it.add("label", box(L * 0.25, L * 0.75, W * 0.2, W * 0.8, H, H + 0.2), "label")
    it.port("ac", (-30.0, W / 2, H / 2), (-1, 0, 0))
    it.port("dc", (L + 14.0, W / 2, H / 2), (1, 0, 0))
    return it
