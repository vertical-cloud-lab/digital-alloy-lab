"""Enclosures (#352): the control cabinet (a wall-mount steel enclosure with its back panel, door, hinges, latches and
mounting feet) and the operator station (a push-button box).

Cabinet local frame: x across the door (width W), y up (height H), z out of the wall (depth D); the body's back face at
z = 0, its door's outer face at z = D (+ the door's own thickness and its latches), the body's lower-left back corner
at the origin. The back panel lies at z = panel_z on four studs. Dimensions from catalog.SPEC["cabinet"] (the maker's
drawing) where read; the sheet gauge, lip and stud details are noted there.
"""
from __future__ import annotations

import cadquery as cq

from .catalog import SPEC
from .geom import Item, V, box, comp, cyl, cut_all, rbox, tube


def wall_cabinet(spec=None, door_open_deg=0.0, glands=()):
    """A wall-mount enclosure: welded body (open front with a flanged lip), a flush door on hinges on its left side
    (x = 0), quarter-turn latches on the right, four welded mounting feet, a removable back panel on studs.
    glands: [(face, (u, v), thread)] holes to cut in the body for cable glands, face in {"bottom", "left", "right",
    "top", "back"}; (u, v) in that face's own coordinates (bottom: x, z; left/right: z, y; back: x, y)."""
    s = dict(SPEC["cabinet"]) if spec is None else spec
    W, H, D, t = s["W"], s["H"], s["D"], s["t"]
    lip = s["lip"]
    body = box(0, W, 0, H, 0, D).cut(box(t, W - t, t, H - t, t, D + 1))
    # the door's seat: a return flange (lip) inward around the opening
    opening = box(lip, W - lip, lip, H - lip, D - t - 0.5, D + 1)
    body = body.cut(opening)
    # gland holes
    cuts = []
    for face, (u, v), thread in glands:
        r = {"M16": 8.25, "M20": 10.25, "M25": 12.75}[thread]
        if face == "bottom":
            cuts.append(cyl(r, (u, -1, v), "y", t + 2))
        elif face == "top":
            cuts.append(cyl(r, (u, H - t - 1, v), "y", t + 2))
        elif face == "left":
            cuts.append(cyl(r, (-1, v, u), "x", t + 2))
        elif face == "right":
            cuts.append(cyl(r, (W - t - 1, v, u), "x", t + 2))
        elif face == "back":
            cuts.append(cyl(r, (u, v, -1), "z", t + 2))
    body = cut_all(body, cuts)
    # mounting feet: tabs welded on the back, top and bottom, each with a slotted hole
    feet = []
    fw, fl_, ft = s["foot"]
    for (fx, fy, sgn) in ((s["foot_x"], H, 1), (W - s["foot_x"], H, 1), (s["foot_x"], 0, -1),
                          (W - s["foot_x"], 0, -1)):
        f = box(fx - fw / 2, fx + fw / 2, fy if sgn > 0 else fy - fl_, fy + fl_ if sgn > 0 else fy, 0, ft)
        hy = fy + sgn * (fl_ - s["foot_hole_off"])
        f = f.cut(cq.Workplane("XY").slot2D(s["foot_slot"][1], s["foot_slot"][0], 90).extrude(ft + 2)
                  .val().translate(V(fx, hy, -1)))
        feet.append(f)
    # back panel on four studs
    pw, ph = s["panel"]
    px0, py0 = (W - pw) / 2, (H - ph) / 2
    pz = s["panel_z"]
    panel = box(px0, px0 + pw, py0, py0 + ph, pz, pz + s["panel_t"])
    studs = [cyl(s["stud_d"] / 2, (x, y, t), "z", pz - t) for x, y in s["studs"]]
    # the door: flush, on the lip, with its gasket
    dt = s["door_t"]
    door = rbox(lip - s["door_lap"], W - lip + s["door_lap"], lip - s["door_lap"], H - lip + s["door_lap"], D, D + dt,
                r=2.0)
    gasket = box(lip - s["door_lap"] + 3, W - lip + s["door_lap"] - 3, lip - s["door_lap"] + 3,
                 H - lip + s["door_lap"] - 3, D - 3.0, D).cut(
        box(lip - s["door_lap"] + 3 + s["gasket_w"], W - lip + s["door_lap"] - 3 - s["gasket_w"],
            lip - s["door_lap"] + 3 + s["gasket_w"], H - lip + s["door_lap"] - 3 - s["gasket_w"], D - 4.0, D + 1))
    # hinges (on the left edge, x = 0) and quarter-turn latches (right edge)
    hinges = [box(-s["hinge"][0], 0.0, hy - s["hinge"][1] / 2, hy + s["hinge"][1] / 2, D - 8.0, D + dt)
              for hy in s["hinge_y"]]
    latches = []
    for ly in s["latch_y"]:
        lx = W - lip - 14.0
        latches.append(cyl(9.5, (lx, ly, D + dt), "z", 6.0).fuse(box(lx - 2.5, lx + 2.5, ly - 7, ly + 7, D + dt + 6.0,
                                                                     D + dt + 9.0)))
        latches.append(box(lx - 6.0, lx + 6.0, ly - 12.0, ly + 12.0, D - 14.0, D))           # the cam behind the lip
    it = Item("cabinet", s["pn"])
    it.add("body", body, s.get("color", "enclosure"))
    it.add("feet", comp(feet), s.get("color", "enclosure"))
    it.add("panel", panel, "white")
    it.add("studs", comp(studs), "steel")
    door_parts = [("door", door, s.get("color", "enclosure")), ("gasket", gasket, "dark"),
                  ("latches", comp(latches), "dark")]
    if door_open_deg:
        door_parts = [(n, sh.rotate(V(0, 0, D), V(0, 1, D), -door_open_deg), c) for n, sh, c in door_parts]
    for n, sh, c in door_parts:
        it.add(n, sh, c)
    it.add("hinges", comp(hinges), "steel")
    it.meta.update(W=W, H=H, D=D, panel=(px0, py0, pw, ph), panel_top=pz + s["panel_t"], door_z=D + dt, t=t)
    return it


def door_cutouts(door_z, items):
    """Cutters for the devices on the door: items = [(cx, cy, w, h)] rectangular cutouts through the door."""
    return [box(cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2, door_z - 6.0, door_z + 1.0) for cx, cy, w, h in items]


def pushbutton_box(spec=None, holes=()):
    """A push-button enclosure lying on its back (lid up): body W x L x H, a lid of thickness lid_t on top, 22.3 mm
    holes at `holes` [(x, y)] in the lid, four lid screws, and a gland hole in one end.
    Local frame: the box's lower-left corner at the origin, the lid's top at z = H."""
    s = dict(SPEC["station_box"]) if spec is None else spec
    W, L, H, t, lt, r = s["W"], s["L"], s["H"], s["t"], s["lid_t"], s["r"]
    body = rbox(0, W, 0, L, 0, H - lt, r=r).cut(rbox(t, W - t, t, L - t, t, H, r=max(r - t, 0.5)))
    lid = rbox(0, W, 0, L, H - lt, H, r=r)
    lid = cut_all(lid, [cyl(11.15, (x, y, H - lt - 1), "z", lt + 2) for x, y in holes])
    screws = [cyl(3.0, (x, y, H - 0.8), "z", 0.8) for x, y in s["lid_screws"]]
    gl = s.get("gland")
    if gl:
        body = body.cut(cyl(gl[2] / 2, (W / 2, -1, gl[1]), "y", t + 2))
    it = Item("station_box", s["pn"])
    it.add("body", body, s.get("color", "yellow"))
    it.add("lid", lid, s.get("lid_color", s.get("color", "yellow")))
    it.add("screws", comp(screws), "steel")
    it.port("gland", (W / 2, -12.0, gl[1] if gl else H / 2), (0, -1, 0))
    it.meta.update(W=W, L=L, H=H, lid_top=H)
    return it
