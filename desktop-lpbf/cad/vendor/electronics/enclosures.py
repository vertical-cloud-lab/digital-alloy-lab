"""Enclosures (#352): the control cabinet (a wall-mount steel enclosure with its back panel, door, hinges, screw
clamps, hasp and keyhole feet) and the operator station (a push-button box).

Cabinet local frame: x across the door (width W), y up (height H), z out of the wall (depth D); the body's back face at
z = 0, its front flange's outer face at z = D, the door's outer face 27 mm further out (the item's meta door_z), the
body's lower-left back corner at the origin. The back panel is a pan on four studs, its face at z = panel_z[1].
Dimensions from catalog.SPEC["cabinet"], measured on Saginaw's own STEP for the part number (#407).
"""
from __future__ import annotations

import cadquery as cq

from .catalog import SPEC
from .geom import Item, V, box, comp, cyl, cut_all, fuse, rbox, tube


def wall_cabinet(spec=None, door_open_deg=0.0, glands=()):
    """Saginaw SCE-24H2408LP as Saginaw's own STEP draws it (#407: catalog.SPEC["cabinet"], measured on that file):
    a welded 14 ga body whose four walls turn in at the front into a 32 mm flange, with a formed collar standing 20.6 mm
    off the flange round the opening (drawn upright: the STEP's top 10.5 mm leans out 2.6 mm); the door a formed pan
    with 21 mm returns over the collar, 27 mm proud of the flange, its poured gasket landing on the collar's top and a
    print pocket on its inside; two concealed hinges in the trough on the left (x = 0); two screw clamps and a padlock
    hasp in the trough on the right; four keyhole feet bolted to the back; a 1/8 in. flanged back panel on four 3/8-16
    collar studs with flange nuts. The hardware is drawn as its outline, each piece where the STEP has it.
    glands: [(face, (u, v), thread)] holes to cut in the body for cable glands, face in {"bottom", "left", "right",
    "top", "back"}; (u, v) in that face's own coordinates (bottom: x, z; left/right: z, y; back: x, y)."""
    s = dict(SPEC["cabinet"]) if spec is None else spec
    W, H, D, t = s["W"], s["H"], s["D"], s["t"]
    c0, ctop = s["collar"]
    body = box(0, W, 0, H, 0, D).cut(box(t, W - t, t, H - t, t, D - t))
    body = body.cut(box(c0 + t, W - c0 - t, c0 + t, H - c0 - t, D - t - 1, D + 1))           # the opening
    body = body.fuse(box(c0, W - c0, c0, H - c0, D, ctop).cut(box(c0 + t, W - c0 - t, c0 + t, H - c0 - t, D - 1,
                                                                   ctop + 1)))             # the collar
    cuts = [box(585.26, 594.57, s["hasp_y"] - 9.4, s["hasp_y"] + 9.4, D - t - 1, D + 1)]    # the hasp's slot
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
    # the feet: plates on the back (a hole at the top, an open keyhole slot at the bottom), each on a carriage bolt
    fw, fl, fout, ft, fgap = s["foot"]
    hd, hoff = s["foot_hole"]
    by, bd, bz, nd, nh = s["foot_bolt"]
    feet, hw = [], []
    for fx in s["feet"]:
        for top in (True, False):
            y0 = H + fout - fl if top else -fout
            f = box(fx - fw / 2, fx + fw / 2, y0, y0 + fl, -fgap - ft, -fgap)
            hy = H + hoff if top else -hoff
            hole = cyl(hd / 2, (fx, hy, -fgap - ft - 1), "z", ft + 2)
            if not top:
                hole = hole.fuse(box(fx - hd / 2, fx + hd / 2, y0 - 1, hy, -fgap - ft - 1, -fgap + 1))
            feet.append(f.cut(hole))
            yb = H - by if top else by
            cuts.append(cyl(bd / 2 + 0.3, (fx, yb, -1), "z", t + 2))
            hw.append(cyl(bd / 2, (fx, yb, -fgap - ft), "z", bz + fgap + ft).fuse(cyl(nd / 2, (fx, yb, t), "z", nh)))
    body = cut_all(body, cuts)
    # the back panel, a pan on its studs
    px0, py0, pw, ph = s["panel"]
    pt, (pz0, pz1) = s["panel_t"], s["panel_z"]
    nd_, nz_, cd_, cz_, td_, tz_ = s["stud"]
    r_ = s["panel_ret"]
    panel = fuse([box(px0, px0 + pw, py0, py0 + ph, pz1 - pt, pz1),
                  box(px0, px0 + pt, py0 + r_, py0 + ph - r_, pz0, pz1 - pt),
                  box(px0 + pw - pt, px0 + pw, py0 + r_, py0 + ph - r_, pz0, pz1 - pt),
                  box(px0 + r_, px0 + pw - r_, py0, py0 + pt, pz0, pz1 - pt),
                  box(px0 + r_, px0 + pw - r_, py0 + ph - pt, py0 + ph, pz0, pz1 - pt)])
    hs, hm, hp = s["panel_holes"]
    panel = cut_all(panel, [cyl(hs / 2, (x, y, pz1 - pt - 1), "z", pt + 2) for x, y in s["studs"]]
                    + [cyl(hm / 2, (x, y, pz1 - pt - 1), "z", pt + 2) for x, y in hp])
    for x, y in s["studs"]:
        hw.append(fuse([cyl(nd_ / 2, (x, y, t), "z", nz_ - t), cyl(cd_ / 2, (x, y, nz_), "z", cz_ - nz_),
                        cyl(td_ / 2, (x, y, cz_), "z", tz_ - cz_), cyl(s["nut"][0] / 2, (x, y, pz1), "z", s["nut"][1])]))
    # the door: the pan, its print pocket, its gasket; the hinges' knuckles pass through notches in it
    dx0, dx1, dy0, dy1, dz0, dz1 = s["door"]
    door = box(dx0, dx1, dy0, dy1, dz0, dz1).cut(box(dx0 + t, dx1 - t, dy0 + t, dy1 - t, dz0 - 1, dz1 - t))
    fx0, wx0, wx1, fx1, qy0, qy1, qz, qt = s["pocket"]
    face = dz1 - t
    pocket = fuse([box(fx0, wx0, qy0, qy1, face - qt, face), box(wx1, fx1, qy0, qy1, face - qt, face),     # flanges
                   box(wx0, wx0 + qt, qy0, qy1, qz, face), box(wx1 - qt, wx1, qy0, qy1, qz, face),         # walls
                   box(wx0, wx1, qy0, qy0 + qt, qz, face), box(wx0, wx1, qy0, qy1, qz, qz + qt)])          # bottom, floor
    dip = s["pocket_dip"]
    u = cq.Workplane("XY").polyline(list(dip) + [(dip[-1][0], qy1 + 5.0), (dip[0][0], qy1 + 5.0)]).close()
    pocket = pocket.cut(u.extrude(face - qz + 2.0).val().translate(V(0, 0, qz - 1.0)))
    door = door.fuse(pocket)
    gx0, gx1, gy0, gy1, gw, gz0, gz1, gr = s["gasket"]
    gasket = box(gx0, gx1, gy0, gy1, gz0, gz1).cut(box(gx0 + gw, gx1 - gw, gy0 + gw, gy1 - gw, gz0 - 1, gz1 + 1))
    try:                                                     # the poured bead's rounded edges, toward the collar
        gasket = cq.Workplane("XY").add(gasket).edges("<Z").fillet(gr).val()
    except Exception:  # noqa: BLE001
        pass
    hinges, notches = [], []
    for hy in s["hinge_y"]:
        knuckle = box(6.0, 23.3, hy - 12.7, hy + 12.7, 211.1, 231.8)
        notches.append(knuckle)
        hinges.append(fuse([box(10.1, 34.0, hy - 32.5, hy + 32.5, D, 227.7).cut(
            box(12.1, 32.0, hy - 30.5, hy + 30.5, D + 2.0, 228.0)), knuckle,
            box(12.0, 26.7, hy - 44.9, hy + 44.9, 216.7, 221.7), box(19.1, 31.8, hy - 21.55, hy + 21.55, 198.6, D - t)]))
    door = cut_all(door, notches)
    clamps = []
    for cy_ in s["clamp_y"]:                                 # screw clamps in the right trough, beside the door's edge
        clamps.append(fuse([box(588.0, 607.6, cy_ - 7.95, cy_ + 7.95, D, 216.6),
                             cyl(6.45, (601.45, cy_, 216.6), "z", 224.8 - 216.6),
                             cyl(7.15, (588.35, cy_, 196.2), "z", D - t - 196.2)]))
    hy = s["hasp_y"]                                         # the hasp's staple, through its slot in the flange
    clamps.append(box(585.3, 594.6, hy - 16.7, hy + 16.7, 190.5, 229.5).cut(
        box(584.3, 595.6, hy - 10.4, hy + 10.4, 206.0, 226.3)).cut(box(584.3, 595.6, hy - 10.4, hy + 10.4, 190.0, D + 0.5)))
    tab = box(dx1, 607.6, hy - 33.8, hy + 33.8, 207.5, 210.7).cut(box(dx1 - 1, 596.6, hy - 18.0, hy + 18.0, 206.0, 212.0))
    # the door's hasp tab is its "latches" (it swings with the door: video v3's door rule moves "[gasket, latches]")
    it = Item("cabinet", s["pn"])
    it.add("body", body, s.get("color", "enclosure"))
    it.add("feet", comp(feet), s.get("color", "enclosure"))
    it.add("panel", panel, "white")
    it.add("studs", comp(hw), "steel")
    door_parts = [("door", door, s.get("color", "enclosure")), ("gasket", gasket, "dark"), ("latches", tab, "dark")]
    if door_open_deg:
        door_parts = [(n, sh.rotate(V(dx0, 0, dz1), V(dx0, 1, dz1), -door_open_deg), c) for n, sh, c in door_parts]
    for n, sh, c in door_parts:
        it.add(n, sh, c)
    it.add("hinges", comp(hinges), "steel")
    it.add("clamps", comp(clamps), "steel")
    it.meta.update(W=W, H=H, D=D, panel=(px0, py0, pw, ph), panel_top=pz1, door_z=dz1, t=t)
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
