"""IDEC 22 mm operators and the FB control box of the interlock station (#352), drawn from IDEC's catalog drawings and
from measurements of IDEC's own STEP files (sections every 1-3 mm along the operator's axis, read 2026-12-10).

IDEC's site terms forbid copying its materials without consent, so its STEP files are never committed: vendor_cad.py
holds their names, sizes and sha256, and swaps them in when they are in the local cache (grade A); without the cache
these drawn models stand (grade B). FIDELITY.md has the sources.

Local frame of an operator: the panel's front face at z = 0, the operator +z, the body behind the panel -z, centered
on x = y = 0; the HW contact blocks on the +x half of the adapter (IDEC's own frame, so the maker's solids drop in).
"""
from __future__ import annotations

import math

import cadquery as cq

from .catalog import SPEC
from .geom import Item, box, comp, cut_all, cyl, rbox

PANEL_T = 3.0            # the FB box's cover where the operators mount (IDEC: "mounting area thickness 3")


def _stack(rows):
    return comp([cyl(d / 2, (0, 0, z0), "z", z1 - z0) for z0, z1, d in rows])


def _behind_hw(blocks, panel_t=PANEL_T):
    """The HW operator's parts behind the panel: the threaded body in the hole, the locking ring on the panel's back,
    the mounting adapter with its latch lever, and `blocks` contact blocks (1: +x half only; 2: both halves)."""
    h = SPEC["hw_block"]
    r0, r1, rd = h["lock_ring"]
    ring = cyl(rd / 2, (0, 0, -panel_t - (r1 - r0)), "z", r1 - r0)
    neck = cyl(11.0, (0, 0, h["adapter"][5]), "z", -h["adapter"][5])
    x0, x1, y0, y1, z0, z1 = h["adapter"]
    adapter = box(x0, x1, y0, 18.5, z0, z1).fuse(box(-6.0, 6.0, 18.5, y1, z1 - 7.0, z1))     # the latch lever at +y
    bx0, bx1 = h["x"]
    by0, by1 = h["y"]
    bz0, bz1 = h["z"]
    halves = [(bx0, bx1)] if blocks == 1 else [(bx0, bx1), (-bx1, -bx0)]
    blks = [rbox(a, b, by0, by1, bz0, bz1, r=1.0) for a, b in halves]
    screws = [cyl(2.9, ((a + b) / 2, y, bz0 + 4.0), "y", 1.5) for a, b in halves for y in (by1 - 1.5, by0)]
    return ring, neck, adapter, blks, screws


def estop(spec=None):
    """XW1E-BV403M-R: the ø40 head (red from z 7.4), its collar and bezel, the unibody housing behind the panel
    (18.5 + 20.1 wide, 37 tall, 47.2 deep, IDEC's drawing), the locking ring, the terminal cover XW9Z-VL2M."""
    from .vendor_cad import swap                                              # noqa: PLC0415
    s = dict(SPEC["estop"]) if spec is None else spec
    rows = s["front"]
    rf = s["red_from"]
    red = _stack([(max(z0, rf), z1, d) for z0, z1, d in rows if z1 > rf])
    bezel = _stack([(z0, min(z1, rf), d) for z0, z1, d in rows if z0 < rf])
    n0, n1, nd = s["neck"]
    neck = cyl(nd / 2, (0, 0, n0), "z", n1 - n0)
    ring = cyl(14.2, (0, 0, -PANEL_T - 5.0), "z", 5.0)
    x0, x1, y0, y1, z0, z1 = s["housing"]
    housing = rbox(x0, x1, y0, y1, z0, z1, r=3.0)
    cw, ch, c0, c1 = s["cover"]
    cover = box(-cw, cw, -ch - 0.7, ch, c0, c1)
    screws = [cyl(2.75, (x, y, z0 + 6.0), "z", 1.0) for x in (-9.5, 9.5) for y in (-13.0, 13.0)]
    it = Item("estop", s["pn"])
    it.add("head", red, "red")
    it.add("bezel", comp([bezel, neck, ring]), "black")
    it.add("housing", comp([housing, cover]), "dark")
    it.add("screws", comp(screws), "steel")
    it.port("wires", (0, 0, z0 - 6.0), (0, 0, -1))
    it.meta.update(hole=22.3, front=s["proj"], depth=s["behind_cover"])
    return swap(it, "xw1e")


def key_switch(spec=None):
    """HW1K-2PB11: the ø29.4 bezel, the key cylinder, the key (its bow 16.4 x 2.4, turned 45° as IDEC draws it), the
    adapter and two contact blocks (1 NO + 1 NC)."""
    from .vendor_cad import swap                                              # noqa: PLC0415
    s = dict(SPEC["key_switch"]) if spec is None else spec
    bezel = _stack(s["front"])
    k0, k1, kw, kt = s["key"]
    key = box(-kw / 2, kw / 2, -kt / 2, kt / 2, k0, k1).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 45)
    face = cyl(8.1, (0, 0, 0.6), "z", 12.5)
    ring, neck, adapter, blks, screws = _behind_hw(s["blocks"])
    it = Item("key_switch", s["pn"])
    it.add("bezel", comp([bezel, neck, ring]), "black")
    it.add("cylinder", face, "steel")
    it.add("key", key, "brass")
    it.add("adapter", adapter, "dark")
    it.add("blocks", comp(blks), "blue")
    it.add("screws", comp(screws), "steel")
    it.port("wires", (0, 0, -s["behind"] - 6.0), (0, 0, -1))
    it.meta.update(hole=22.3, front=k1, depth=s["behind"])
    return swap(it, "hw1k")


def push_button(color="blue", spec=None):
    """HW1B-M1F10-S: the ø29 bezel, the flush ø23.6 button (blue), the adapter and one contact block (1 NO)."""
    from .vendor_cad import swap                                              # noqa: PLC0415
    s = dict(SPEC["push_button"]) if spec is None else spec
    bezel = _stack(s["front"])
    b0, b1, bd = s["button"]
    btn = cyl(bd / 2, (0, 0, b0), "z", b1 - b0)
    ring, neck, adapter, blks, screws = _behind_hw(s["blocks"])
    it = Item(f"button_{color}", f"{s['pn']} ({color})")
    it.add("bezel", comp([bezel, neck, ring]), "black")
    it.add("button", btn, color)
    it.add("adapter", adapter, "dark")
    it.add("blocks", comp(blks), "blue")
    it.add("screws", comp(screws), "steel")
    it.port("wires", (0, 0, -s["behind"] - 6.0), (0, 0, -1))
    it.meta.update(hole=22.3, front=b1, depth=s["behind"])
    return swap(it, "hw1b")


def pilot_light(color="red", spec=None):
    """HW1P-1FQD-R-24V: the ø28.9 bezel, the ø23.5 red lens 7 mm proud, the LED unit and its terminals behind."""
    from .vendor_cad import swap                                              # noqa: PLC0415
    s = dict(SPEC["pilot_light"]) if spec is None else spec
    bezel = _stack(s["front"])
    l0, l1, ld = s["lens"]
    lens = cyl(ld / 2, (0, 0, l0), "z", l1 - l0)
    ring = cyl(14.2, (0, 0, -PANEL_T - 5.0), "z", 5.0)
    neck = cyl(11.0, (0, 0, -11.0), "z", 11.0)
    unit = comp([rbox(-9.9, 9.9, -9.7, 9.7, -31.0, -11.0, r=1.0), rbox(-10.0, 10.0, -7.6, 7.6, -s["behind"], -31.0,
                                                                         r=1.0)])
    it = Item(f"lamp_{color}", f"{s['pn']} ({color})")
    it.add("bezel", comp([bezel, neck, ring]), "black")
    it.add("lens", lens, color)
    it.add("unit", unit, "dark")
    it.port("wires", (0, 0, -s["behind"] - 6.0), (0, 0, -1))
    it.meta.update(hole=22.3, front=l1, depth=s["behind"])
    return swap(it, "hw1p")


def fb_box(spec=None, label_under=None):
    """IDEC FB3W-413Z on its back (cover up): a polycarbonate base (dark) and a cover (beige) 200 x 76 x 59.5 overall,
    corners R6 (est. from IDEC's drawing), the cover's top 3 mm thick with four ø22.3 holes at 36 mm centers along its
    length, each with IDEC's 3.2 mm key notch toward +y; four cover screws 6.5 in from the corners; a ø21.3 knockout
    in each end, 18 up from the back, the +y end's opened for the station's M20 gland; four M4 rear holes 144 x 62.
    `label_under`: the hole index that gets a yellow background label (ISO 13850's yellow behind an E-stop).
    Local frame: the box's back at z = 0, its center on x = y = 0 (y along the 200), the cover's top at z = H."""
    s = dict(SPEC["station_box"]) if spec is None else spec
    L, W, H, ct, w, r = s["L"], s["W"], s["H"], s["cover_t"], s["wall"], s["r"]
    hc = s["cover_h"]
    outer = rbox(-W / 2, W / 2, -L / 2, L / 2, 0.0, H, r=r)
    cavity = rbox(-W / 2 + w, W / 2 - w, -L / 2 + w, L / 2 - w, s["floor"], H - ct, r=max(r - w, 0.5))
    shell = outer.cut(cavity)
    split = H - hc
    holes_y = [(k - (s["n_holes"] - 1) / 2) * s["pitch"] for k in range(s["n_holes"])]
    kw, kh = s["key"]
    cuts = []
    for y in holes_y:
        cuts.append(cyl(s["hole_d"] / 2, (0, y, H - ct - 1.0), "z", ct + 2.0))
        cuts.append(box(-kw / 2, kw / 2, y, y + kh - s["hole_d"] / 2, H - ct - 1.0, H + 1.0))
    ko = [cyl(s["ko_d"] / 2, (0, y0, s["ko_z"]), "y", w + 2.0) for y0 in (L / 2 - w - 1.0,)]
    shell = cut_all(shell, cuts + ko)
    base = shell.intersect(box(-W, W, -L, L, -1.0, split))
    cover = shell.intersect(box(-W, W, -L, L, split, H + 1.0))
    sx, sy = s["screws"]
    screws = [cyl(2.6, (x, y, H - 0.6), "z", 0.6) for x in (-W / 2 + sx, W / 2 - sx) for y in (-L / 2 + sy, L / 2 - sy)]
    ko_other = cyl(s["ko_d"] / 2, (0, -L / 2 - 0.01, s["ko_z"]), "y", 0.6)          # the closed knockout's ring
    it = Item("station_box", s["pn"])
    it.add("base", comp([base, ko_other]), s["base_color"])
    it.add("cover", cover, s["color"])
    it.add("screws", comp(screws), "steel")
    if label_under is not None:
        y = holes_y[label_under]
        lab = rbox(-W / 2 + 4.0, W / 2 - 4.0, y - 20.0, y + 20.0, H, H + 0.3, r=2.0)      # 68 x 40 (this model)
        lab = lab.cut(cyl(17.0, (0, y, H - 1.0), "z", 3.0))                         # the E-stop's ø33 gasket inside
        it.add("E-stop background label", lab, "yellow")
    it.port("gland", (0.0, L / 2, s["ko_z"]), (0, 1, 0))
    it.meta.update(L=L, W=W, H=H, lid_top=H, holes_y=holes_y, panel_t=ct)
    return it
