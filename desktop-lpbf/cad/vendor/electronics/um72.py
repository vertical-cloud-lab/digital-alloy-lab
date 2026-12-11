"""The eletechsup 24DIA16_R (16-channel opto input, RS485 Modbus) as it ships "with rail box": its board in a Phoenix
UM 72 PCB carrier, two side elements with feet (UM 72-SEFE-L/R) on the rail and the profile (UM 72-PROFIL) between
them, the board in the profile's top grooves, and three pluggable 5.08 mm terminal blocks on the board (#363, PR 364,
child 5).

The repo used to draw it as a closed 70 x 88 x 47 case with terminal rows on its ends. eletechsup's photos show the
open board on this carrier, and its "70*88*47 (with Case)" is this module: 70.5 along the rail (Phoenix: profile =
board - 3.5, module = profile + 2 x 3), 89.6 across it (the side elements), 47.6 from the rail's top to the plugs' tops.

Sources (catalog.SPEC["opto16"], fit/um72.py, FIDELITY.md): Phoenix's UM 72 drawings (profile 2906225, the profile on
foot 2959382, side element 2959353, order key 2959256), the 2EDG 5.08 mm drawings (HanElectricity 2EDGK plug, Degson
2EDGVC vertical header), eletechsup's text and photos (the blocks' places and the components, est. +-3 mm).

din.py's frame: x along the rail, y up the panel from the rail's center, z out of the panel (the rail's top at 7.5).
"""
from __future__ import annotations

from .catalog import SPEC
from .din import _clip_recess
from .geom import Item, box, comp, cut_all, cyl
import cadquery as cq


def _poly_x(pts, x0, x1):
    """A solid from a (y, z) polygon, extruded along x from x0 to x1."""
    return cq.Workplane("YZ").polyline(pts).close().extrude(x1 - x0).val().translate(cq.Vector(x0, 0, 0))


def _mirror(half):
    """A closed (y, z) outline from its y >= 0 half, listed from the axis at the bottom round to the axis at the top."""
    return [(-y, z) for y, z in reversed(half) if y > 0] + list(half)


def _profile_solid(s, x0, x1):
    """The UM 72 profile (2906225): two walls, their grooves, the floor and the slotted underside, x0..x1."""
    zt = s["profile_ztop"]
    sh = _poly_x(_mirror(s["profile_half"]), x0, x1)
    cuts = []
    for dz in s["grooves"]:                               # the board grooves, 1.9 tall (the board is 1.6), 1.7 deep
        for sg in (-1, 1):
            y0, y1 = sorted((sg * (s["lip_gap"] / 2 - 0.5), sg * s["groove_w"] / 2))
            cuts.append(box(x0 - 1, x1 + 1, y0, y1, zt - dz - 0.95, zt - dz + 0.95))
    for yc in s["tslots"]:                                # the underside's T-slots (for the foot elements)
        cuts.append(box(x0 - 1, x1 + 1, yc - 2.0, yc + 2.0, s["profile_z0"] - 1.0, s["profile_z0"] + 3.0))
    for sg in (-1, 1):                                    # the screw channels the side elements' screws go into
        cuts.append(cyl(1.6, (x0 - 1, sg * s["screw_yz"][0], s["screw_yz"][1]), "x", x1 - x0 + 2))
    return cut_all(sh, cuts)


def _block(x0, n, side, z0, s, pts=None):
    """A 2EDGK plug on a 2EDGVC vertical header, n ways from x0 along +x, on the board's edge at side (+1 or -1): the
    header 8.2 deep and 12.1 tall, its outer face s["hdr_y"] from the rail's center; the plug 15.1 deep and 8.4 above
    the header, its back flush with the header's inner face, its screw face out (overhanging the header by 6.9), the
    wires in from its top. Returns (header, plug, wire entries [(x, y, z)])."""
    hd, hh = s["vc_header"]
    pd, ph = s["plug"]
    L = 5.08 * n + s["hdr_extra"]
    yo = side * s["hdr_y"]                                # the header's outer face
    yi = yo - side * hd                                   # its inner face (the plug's back)
    ys = yi + side * pd                                   # the plug's screw face
    header = box(x0, x0 + L, min(yi, yo), max(yi, yo), z0, z0 + hh)
    plug = box(x0 + 0.1, x0 + L - 0.1, min(yi, ys), max(yi, ys), z0 + hh, z0 + hh + ph)
    yw = ys - side * s["wire_from_screw_face"]            # the wire axis (= the contact's), 11.2 in from the screw face
    zt = z0 + hh + ph
    cuts, ents = [], []
    x_first = x0 + (L - 5.08 * (n - 1)) / 2
    for k in range(n):
        cx = x_first + 5.08 * k
        cuts.append(box(cx - 1.8, cx + 1.8, yw - 1.8, yw + 1.8, zt - 6.0, zt + 0.1))                 # wire entry
        cuts.append(cyl(1.5, (cx, ys + side * 0.1, zt - s["screw_below_top"]), (0, -side, 0), 3.0))   # screw access
        ents.append((cx, yw, zt))
    return header, cut_all(plug, cuts), ents


def opto16(key="opto16", label=None):
    """The eletechsup 24DIA16_R on its UM 72 carrier: 70.5 along the rail, 89.6 across it, 55.1 off the panel."""
    s = SPEC[key]
    t, Lm = s["sefe_t"], s["length"]
    px0, px1 = t - s["sefe_overlap"], Lm - t + s["sefe_overlap"]     # the profile: 64.5 long, 2.0 into each element
    prof = _profile_solid(s, px0, px1)
    bl, bw, bt = s["board"]
    zt = s["profile_ztop"]
    zb0 = zt - s["grooves"][0] - bt / 2                               # the board in the top groove
    bx0 = (Lm - bl) / 2
    board = box(bx0, bx0 + bl, -bw / 2, bw / 2, zb0, zb0 + bt)
    z0 = zb0 + bt                                                     # the board's top
    sefe_pts = s["sefe_profile"]
    headers, plugs, ports = [], [], {}
    for name, n, xs, side in s["blocks"]:
        h, p, ents = _block(xs, n, side, z0, s)
        headers.append(h)
        plugs.append(p)
        xm = sum(e[0] for e in ents) / len(ents)
        ports[name] = ((xm, ents[0][1], ents[0][2] + 5.0), (0, 0, 1))
    se, screws = [], []
    for xa in (0.0, Lm - t):
        e = _poly_x(sefe_pts, xa, xa + t).cut(_clip_recess(200.0).translate(cq.Vector(-100.0, 0, 0)))
        e = e.cut(prof).cut(box(bx0 - 0.1, bx0 + bl + 0.1, -bw / 2 - 0.1, bw / 2 + 0.1, zb0 - 0.1, z0 + 0.1))
        xo = xa if xa < 1 else xa + t                                 # the element's outer face
        dirn = 1.0 if xa < 1 else -1.0
        for sg in (-1, 1):
            p = (xo, sg * s["screw_yz"][0], s["screw_yz"][1])
            cb = cyl(s["screw_head"][0] / 2 + 0.2, (xo - dirn * 0.1, p[1], p[2]), (dirn, 0, 0), s["screw_head"][1] + 0.1)
            e = e.cut(cb).cut(cyl(1.6, (xo, p[1], p[2]), (dirn, 0, 0), t + 0.1))
            screws.append(cyl(s["screw_head"][0] / 2, (xo, p[1], p[2]), (dirn, 0, 0), s["screw_head"][1]))
            screws.append(cyl(1.25, (xo + dirn * s["screw_head"][1], p[1], p[2]), (dirn, 0, 0), t - s["screw_head"][1] + 4.0))
        se.append(cut_all(e, headers))                                # the 0.23 notches for the 12-way row
    comps_dark, comps_light = [], []
    for (x, y, w, l, h, kind) in s["parts"]:
        b = (cyl(w / 2, (x, y, z0), "z", h) if kind == "cap" else
             box(x - w / 2, x + w / 2, y - l / 2, y + l / 2, z0, z0 + h))
        (comps_light if kind in ("module", "dip") else comps_dark).append(b)
    it = Item(key, label or s["pn"])
    it.add("carrier", comp(se + [prof]), s["carrier_color"])
    it.add("carrier screws", comp(screws), "steel")
    it.add("board", board, "pcb")
    it.add("terminal headers", comp(headers), s["term_color"])
    it.add("terminal plugs", comp(plugs), s["term_color"])
    it.add("components", comp(comps_dark), "dark")
    it.add("isolation module, DIP switch", comp(comps_light), "white")
    top = z0 + s["vc_header"][1] + s["plug"][1]
    it.meta.update(w=Lm, H=max(abs(y) for y, _ in sefe_pts) * 2, D=top, grade="B", board_top=z0,
                   threads="the 2EDGK plugs' clamp screws M2.5 (the plug maker's drawing)")
    for k, (p, d) in ports.items():
        it.port(k, p, d)
    return it
