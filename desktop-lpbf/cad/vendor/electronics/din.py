"""DIN-rail hardware and the DIN-mounted devices (#352).

Local frame for everything on a rail: x along the rail, y up the panel (the rail's center line at y = 0), z out of the
panel (the panel's face at z = 0). The rail is TS35 x 7.5 (EN 60715): its top at z = 7.5, so a device's back face sits
at z = 7.5 and its hook-and-slider clip wraps the rail's brims inside a 35.2 x 7.6 recess in the device's back, which
is cut here so a device and its rail never share volume.

A DIN module is drawn as its side profile (y-z) extruded across its width (x): the stepped "breaker" profile with the
45 mm front window, a power supply's slanted top, a relay's narrow shell. Terminals are drawn as screw holes in the
profile's steps, with the wire entries on the faces where the wires really go in.
"""
from __future__ import annotations

import math

import cadquery as cq

from .geom import COLORS, Item, V, box, comp, cyl, cut_all, rbox

RAIL_H, RAIL_W, RAIL_T = 7.5, 35.0, 1.0


def din_rail(L, slot=(18.0, 6.3), pitch=25.0, end=12.5, h=RAIL_H, t=RAIL_T):
    """TS35 x 7.5 steel rail (AutomationDirect DN-R35S1: 1.0 thick, 27 across its base), L long along x from x = 0,
    slotted 6.3 x 18 every 25 (its drawing). h=15, t=1.5: the deep TS35 x 15 (EN 60715; AutomationDirect DN-R35HS1,
    slotted, its slots taken as the 7.5 rail's); a device on it sits h - 7.5 further out (#408)."""
    w = RAIL_W
    wi = 13.5 - t                                         # the walls' inner faces
    prof = [(-13.5, 0.0), (13.5, 0.0), (13.5, h - t), (17.5, h - t), (17.5, h), (wi, h), (wi, t), (-wi, t),
            (-wi, h), (-17.5, h), (-17.5, h - t), (-13.5, h - t)]
    s = cq.Workplane("YZ").polyline(prof).close().extrude(L).val()
    cuts = []
    x = end
    while x + slot[0] / 2 <= L - 2:
        cuts.append(rbox(x - slot[0] / 2, x + slot[0] / 2, -slot[1] / 2, slot[1] / 2, -1, t + 1, r=slot[1] / 2 - 0.01))
        x += pitch
    s = cut_all(s, cuts)
    it = Item("din_rail", f"DIN rail TS35 x {h:g}, {L:.0f} mm")
    it.add("rail", s, "din")
    it.meta.update(L=L, h=h, t=t, slots=[end + pitch * k for k in range(int((L - 2 - end - slot[0] / 2) // pitch) + 1)])
    return it


def _clip_recess(w):
    """The recess in a DIN device's back that takes the rail (35.2 wide, from the panel to the rail's top)."""
    return box(-1.0, w + 1.0, -17.6, 17.6, -1.0, RAIL_H + 0.05)


def din_profile_body(w, profile, color, x0=0.0):
    """A body from a side profile [(y, z), ...] (z from the panel), extruded w along x from x0, clip recess cut."""
    s = cq.Workplane("YZ").polyline(profile).close().extrude(w).val().translate(V(x0, 0, 0))
    return s.cut(_clip_recess(w).translate(V(x0, 0, 0)))


def end_stop(x0, side=+1):
    """AutomationDirect DN-EB35 end bracket: 9.0 along the rail, 58.0 across it, 36.0 above the rail's top (its STEP;
    the drawn profile is est. between those)."""
    from .vendor_cad import solids                                            # noqa: PLC0415
    w = 9.0
    xs = x0 if side > 0 else x0 - w
    prof = [(-29.0, RAIL_H), (29.0, RAIL_H), (29.0, RAIL_H + 8.0), (9.0, RAIL_H + 36.0), (-9.0, RAIL_H + 36.0),
            (-29.0, RAIL_H + 8.0)]
    it = Item("end_stop", "End bracket, AutomationDirect DN-EB35")
    ss = solids("dn_eb35")
    if ss:
        it.add("body", comp([sh.translate(V(xs, 0, 0)) for sh, _ in ss]), "gray")
        it.meta.update(grade="A")
    else:
        it.add("body", din_profile_body(w, prof, "gray", x0=xs), "gray")
    it.meta.update(w=w)
    return it


def breaker_profile(H=90.0, D=70.0, front=45.0, step_z=44.0, nose=8.0):
    """The classic modular-device profile: H tall, D deep from the rail's top, a front window `front` tall from z =
    step_z (shoulders where the terminals are) to D, rounded off by `nose` (est. 45 mm window per DIN 43880)."""
    z0 = RAIL_H
    zs = z0 + step_z
    zt = z0 + D
    hf = front / 2
    return [(-H / 2, z0), (H / 2, z0), (H / 2, zs), (hf, zs + 2.0), (hf, zt - nose * 0.3), (hf - 2.0, zt),
            (-hf + 2.0, zt), (-hf, zt - nose * 0.3), (-hf, zs + 2.0), (-H / 2, zs)]


def modular_device(key, label, w, H, D, color, n_top=0, n_bot=0, front=45.0, step_z=None, color2=None,
                   window=None, leds=()):
    """A DIN 43880 module (a breaker, an HDR supply, a small DC-DC): stepped profile, screw terminals on both
    shoulders (n_top along +y, n_bot along -y), wire entries in the shoulder faces, an optional front window."""
    step_z = step_z if step_z is not None else D * 0.55
    body = din_profile_body(w, breaker_profile(H, D, front, step_z), color)
    zs = RAIL_H + step_z
    cuts, screws = [], []
    for n, sgn in ((n_top, 1), (n_bot, -1)):
        if not n:
            continue
        pitch = w / n
        for k in range(n):
            cx = (k + 0.5) * pitch
            yc = sgn * (front / 2 + (H / 2 - front / 2) / 2)
            cuts.append(cyl(min(2.6, pitch * 0.3), (cx, yc, zs - 6.0), "z", 8.0))                 # screw well
            cuts.append(box(cx - min(2.4, pitch * 0.3), cx + min(2.4, pitch * 0.3),
                            sgn * H / 2 - (3.0 if sgn > 0 else -3.0) - (0 if sgn > 0 else 0), sgn * H / 2 + sgn * 0.5,
                            zs - 12.0, zs - 6.0) if sgn > 0 else
                        box(cx - min(2.4, pitch * 0.3), cx + min(2.4, pitch * 0.3), -H / 2 - 0.5, -H / 2 + 3.0,
                            zs - 12.0, zs - 6.0))                                                    # wire entry
            screws.append(cyl(min(2.0, pitch * 0.25), (cx, yc, zs - 3.0), "z", 2.0))
    body = cut_all(body, cuts)
    it = Item(key, label)
    it.add("body", body, color)
    if screws:
        it.add("screws", comp(screws), "brass")
    if window:
        wx, wy, wh = window
        it.add("window", box(w / 2 - wx / 2, w / 2 + wx / 2, wy - wh / 2, wy + wh / 2, RAIL_H + D - 0.6, RAIL_H + D),
               color2 or "label")
    for (lx, ly) in leds:
        it.add("led", cyl(1.5, (lx, ly, RAIL_H + D - 0.5), "z", 1.0), "green")
    it.meta.update(w=w, H=H, D=D)
    it.port("top_wires", (w / 2, H / 2 + 5, RAIL_H + step_z - 9), (0, 1, 0))
    it.port("bot_wires", (w / 2, -H / 2 - 5, RAIL_H + step_z - 9), (0, -1, 0))
    return it


TERMINALS = {
    # AutomationDirect DN-T12-A feed-through (24-12 AWG, 20 A) and DN-G10 earth: width along the rail, the profile
    # across it (y) and out from the panel (z), the clamp screws' y (their STEP files; the profile between is est.)
    "dn_t12": dict(w=5.0, profile=[(-24.78, RAIL_H), (22.2, RAIL_H), (22.2, 28.0), (13.0, 43.5), (-14.0, 43.5),
                                   (-24.78, 28.0)], screws=(-7.48, 7.48), color="term_gray"),
    "dn_g10": dict(w=7.0, profile=[(-29.0, RAIL_H), (29.0, RAIL_H), (29.0, 26.0), (16.0, 42.0), (-16.0, 42.0),
                                   (-29.0, 26.0)], screws=(-8.0, 0.0, 8.0), color="pe_yellow"),
}


def terminal_block(n, pitch=None, H=None, D=None, color=None, key="dn_t12", label=None, pe_every=0):
    """n terminals side by side on the rail: DN-T12-A feed-throughs, every `pe_every`-th a DN-G10 earth terminal, and
    an end cover (1.5, est.). The makers' STEP when cached (vendor_cad), else the drawn profile. `pitch`, `H`, `D`
    and `color` are kept for the old call signature and ignored: the terminals' own sizes rule."""
    from .vendor_cad import solids                                            # noqa: PLC0415
    blocks, pe, screws = [], [], []
    x = 0.0
    grade = "A"
    for k in range(n):
        kind = "dn_g10" if (pe_every and k % pe_every == pe_every - 1) else "dn_t12"
        t = TERMINALS[kind]
        ss = solids(kind)
        if ss:
            shp = comp([sh.translate(V(x, 0, 0)) for sh, _ in ss])
        else:
            grade = "B"
            shp = din_profile_body(t["w"] - 0.05, t["profile"], t["color"], x0=x)
            zt = max(z for _, z in t["profile"])
            shp = cut_all(shp, [box(x + 0.9, x + t["w"] - 0.95, y - 2.2, y + 2.2, zt - 14.0, zt + 1.0)
                                for y in t["screws"]])
            screws += [cyl(1.5, (x + t["w"] / 2, y, zt - 9.0), "z", 1.5) for y in t["screws"]]
        (pe if kind == "dn_g10" else blocks).append(shp)
        x += t["w"]
    cover = din_profile_body(1.5, TERMINALS["dn_t12"]["profile"], "term_gray", x0=x)
    it = Item(key, label or f"Terminal blocks, {n} x DN-T12-A")
    it.add("blocks", comp(blocks + [cover]), "term_gray")
    if pe:
        it.add("pe", comp(pe), "pe_yellow")
    if screws:
        it.add("screws", comp(screws), "steel")
    it.meta.update(w=x + 1.5, n=n, grade=grade)
    return it


def relay_module(n=1, w=None, H=None, D=None, key="plc_rsc", label=None):
    """n Phoenix Contact PLC-RSC-24DC/21 relay modules side by side, a 2 mm PLC-ATP BK end plate at each end of the
    group. Each module: Phoenix's side profile (catalog.SPEC["plc_rsc"], traced off its vector drawings in
    fit/plc_rsc.py), 6.2 wide, the bridge shafts through it; the relay in its window, the lever and the LED as their
    own bodies; the wire entries in the step walls and the screws from the front. Ports: "coil" (A1+, A2-, out of the
    latch side, -y) and "contacts" (11, 14, 12, out of the lever side, +y), each at the group's middle."""
    from .catalog import SPEC                                                 # noqa: PLC0415
    s = SPEC[key]
    w, ep = s["w"], s["end_plate"]
    y0r, y1r, z0r, z1r = s["relay"]
    lever_cut = cq.Workplane("YZ").polyline(s["lever_cut"]).close().extrude(w + 2.0).val()
    ly0, ly1, lz0, lz1 = s["led"]
    ew, eh, ed = s["entry"]
    one = din_profile_body(w - 0.05, s["profile"], "term_gray", x0=0.0)
    xm = (w - 0.05) / 2
    relay = box(xm - s["relay_w"] / 2, xm + s["relay_w"] / 2, y0r, y1r, z0r, z1r)
    lever = one.intersect(lever_cut.translate(V(-1.0, 0, 0))).intersect(
        box(xm - s["lever_w"] / 2, xm + s["lever_w"] / 2, -100, 100, 0, 200))
    led = one.intersect(box(xm - s["led_w"] / 2, xm + s["led_w"] / 2, ly0, ly1, lz0, lz1))
    cuts = [box(-1.0, w + 1.0, y0r, y1r, z0r, z1r + 5.0), lever_cut.translate(V(-1.0, 0, 0)),
            box(-1.0, w + 1.0, ly0, ly1, lz0, lz1)]
    heads = []
    for side, sg in (("contacts", 1.0), ("coil", -1.0)):
        for (yw, za, zb) in s["walls"][side]:                     # the wire entries, ed deep into the wall
            zc = (za + zb) / 2
            y_in = yw - sg * ed
            cuts.append(box(xm - ew / 2, xm + ew / 2, min(yw, y_in) - 0.1 * (sg < 0), max(yw, y_in) + 0.1 * (sg > 0),
                            zc - eh / 2, zc + eh / 2))
        for (ys, zs) in s["screws"][side]:                        # the screws: a well from the front, the head 2 down
            cuts.append(cyl(s["screw_d"] / 2, (xm, ys, zs - 4.0), "z", 6.0))
            heads.append(cyl(s["screw_d"] / 2 - 0.2, (xm, ys, zs - 3.0), "z", 1.0))
    base = one
    for c in cuts:                                                # one by one: the cutters overlap each other
        base = base.cut(c)
    heads_one = comp(heads)
    bases, relays, levers, leds, screws = [], [], [], [], []
    for k in range(n):
        x0 = ep + k * w
        bases.append(base.translate(V(x0, 0, 0)))
        relays.append(relay.translate(V(x0, 0, 0)))
        levers.append(lever.translate(V(x0, 0, 0)))
        leds.append(led.translate(V(x0, 0, 0)))
        screws.append(heads_one.translate(V(x0, 0, 0)))
    plates = [din_profile_body(ep, s["atp"], "dark", x0=0.0), din_profile_body(ep, s["atp"], "dark", x0=ep + n * w)]
    it = Item(key, label or f"Relay modules, {n} x PLC-RSC-24DC/21")
    it.add("bases", comp(bases), "light_gray")
    it.add("end plates (PLC-ATP BK)", comp(plates), "black")
    it.add("relays", comp(relays), "white")
    it.add("levers", comp(levers), "orange")
    it.add("LEDs", comp(leds), "yellow")
    it.add("terminal screws", comp(screws), "steel")
    it.meta.update(w=n * w + 2 * ep, H=s["H"], D=s["D"], n=n, grade="B",
                   threads="terminal screws M3, 0.6-0.8 Nm, strip 8 mm (Phoenix 2966171 data sheet, 2025)")
    xc = ep + n * w / 2
    (yc, zc0, zc1), (yk, zk0, zk1) = s["walls"]["contacts"][1], s["walls"]["coil"][0]
    it.port("contacts", (xc, yc + 5.0, (zc0 + zc1) / 2), (0, 1, 0))
    it.port("coil", (xc, yk - 5.0, (zk0 + zk1) / 2), (0, -1, 0))
    return it


def mos_ttl(n=8, key="mos_ttl", label=None):
    """n Weidmüller MICROOPTO MOS 5VTTL/24VDC 0,1A side by side (the Pi's 3.3 V outputs to 24 V: on at about 2 V,
    under 0.1 mA in, 100 mA sourced out): the stepped housing from the maker's drawing, its foot over the rail and the
    latch slider beside it, three screw clamps at each end on the tiers' tops (positions scaled from the plan view,
    est.). Control end (0 V, TTL, +5 V) at -y, load end (+24 V, 14, 0 V) at +y."""
    from .catalog import SPEC                                                 # noqa: PLC0415
    s = SPEC[key]
    w = s["w"]
    bodies, feet, screws = [], [], []
    fy0, fy1, fz0, fz1 = s["foot"]
    ly0, ly1, lz0, lz1 = s["latch"]
    for k in range(n):
        x0 = k * w
        bodies.append(cq.Workplane("YZ").polyline(s["profile"]).close().extrude(w - 0.05).val()
                      .translate(V(x0, 0, 0)))
        feet.append(box(x0 + 0.4, x0 + w - 0.45, fy0, fy1, fz0, fz1).fuse(
            box(x0 + 0.8, x0 + w - 0.85, ly0, ly1, lz0, lz1)))
        screws += [cyl(1.7, (x0 + w / 2, y, z - 2.5), "z", 2.0) for y, z in s["screws"]]
    it = Item(key, label or f"{n} x {s['pn']}")
    it.add("housings", comp(bodies), "cream")
    it.add("feet", comp(feet), "dark")
    it.add("screws", comp(screws), "steel")
    it.port("control", (n * w / 2, s["profile"][0][0] - 2.0, 60.0), (0, -1, 0))
    it.meta.update(w=n * w, H=s["profile"][2][0] - s["profile"][0][0], D=s["profile"][7][1], n=n, grade="B")
    return it


def from_spec(key, label=None):
    """A modular device from catalog.SPEC[key]: drawn from its side profile (breakers, HDR/DDR supplies, the safety
    relay, the contactor) with its terminal screws in wells, toggle, LED, push-in holes; swapped for the maker's STEP
    when cached. Without a profile, the generic DIN 43880 module."""
    from .catalog import SPEC                                                 # noqa: PLC0415
    from .vendor_cad import swap                                              # noqa: PLC0415
    s = SPEC[key]
    if "profile" not in s:
        it = modular_device(key, label or s["pn"], s["w"], s["H"], s["D"], s.get("color", "gray"), s.get("n_top", 0),
                            s.get("n_bot", 0), s.get("front", 45.0), s.get("step_z"), window=s.get("window"),
                            leds=s.get("leds", ()))
        return swap(it, key)
    w = s["w"]
    body = din_profile_body(w, s["profile"], s.get("color", "gray"))
    sd = s.get("screw_d", 5.0)
    cuts, screws = [], []
    for (x, y, z) in s.get("screws", ()):
        cuts.append(cyl(sd / 2 + 0.4, (x, y, z - 5.0), "z", 30.0))
        screws.append(cyl(sd / 2, (x, y, z - 5.0), "z", 2.0))
    for (x, y) in s.get("holes", ()):
        cuts.append(cyl(s["hole_d"] / 2, (x, y, s["hole_z"] - 6.0), "z", 7.0))
    body = cut_all(body, cuts)
    it = Item(key, label or s["pn"])
    it.add("body", body, s.get("color", "gray"))
    if screws:
        it.add("screws", comp(screws), "steel")
    if s.get("toggle"):
        y0, y1, z0, z1 = s["toggle"]
        it.add("toggle", box(1.5, w - 1.5, y0, y1, z0, z1), "dark")
    if s.get("led"):
        lx, ly, lz = s["led"]
        it.add("led", cyl(1.5, (lx, ly, lz - 0.5), "z", 0.8), "green")
    if s.get("led_block"):
        x0, x1, y0, y1, z0, z1 = s["led_block"]
        it.add("led_block", box(x0, x1, y0, y1, z0, z1), "dark")
    ys = [y for y, _ in s["profile"]]
    zs = sorted(z for _, z in s["profile"])
    it.meta.update(w=w, H=s["H"], D=s["D"])
    it.port("top_wires", (w / 2, max(ys) + 5.0, zs[len(zs) // 2] - 9.0), (0, 1, 0))
    it.port("bot_wires", (w / 2, min(ys) - 5.0, zs[len(zs) // 2] - 9.0), (0, -1, 0))
    return swap(it, key)


def _clip_profile(profile, z0=None, z1=None):
    """The part of a side profile [(y, z)] between z0 and z1 (shapely), as a list of polygons' exteriors."""
    from shapely.geometry import Polygon, box as sbox                         # noqa: PLC0415
    p = Polygon(profile).buffer(0)
    ys = [y for y, _ in profile]
    cut = p.intersection(sbox(min(ys) - 1.0, z0 if z0 is not None else -1e3, max(ys) + 1.0, z1 if z1 is not None else 1e3))
    geoms = getattr(cut, "geoms", [cut])
    return [list(g.exterior.coords)[:-1] for g in geoms if g.area > 0.5]


def weg_contactor(key="contactor", label=None):
    """WEG CWBS12-33-30C03 safety contactor (K1, K2): the side profile traced off AutomationDirect's vector drawing
    (catalog.SPEC; fit/weg_cwbs12.py), the body 44.8 wide to z 101.1 and the front auxiliary block 42.0 wide in front
    of it with its front tab; the 12 terminal screws where the STEP has them and the block's 8 where the drawing's
    front view has them, each in a well open to the front; the main poles' wire entries in the top and bottom faces;
    the 4 dia. 4.5 screw holes in the feet (35 x 70). The STEP (vendor_cad, AutomationDirect) replaces the body when
    cached. It lacks the block: with WEG's BFB-22 file cached too, that block's solids replace the drawn one
    (fit/weg_bfb22.py), each pocketed against the contactor's; otherwise the drawn block stays."""
    from .catalog import SPEC                                                 # noqa: PLC0415
    from .vendor_cad import MODELS, solids, swap                              # noqa: PLC0415
    s = SPEC[key]
    bx0, bx1 = s["body_x"]
    kx0, kx1 = s["block_x"]
    zc = s["block_z0"]
    body = None
    for pr in _clip_profile(s["profile"], z1=zc):
        b = din_profile_body(bx1 - bx0, pr, s["color"], x0=bx0)
        body = b if body is None else body.fuse(b)
    block = None
    for pr in _clip_profile(s["profile"], z0=zc - 0.01):
        b = cq.Workplane("YZ").polyline(pr).close().extrude(kx1 - kx0).val().translate(V(kx0, 0, 0))
        block = b if block is None else block.fuse(b)
    cuts, screws = [], []
    r = s["screw_d"] / 2
    for (x, y, z) in s["screws"]:
        cuts.append(cyl(r + 0.4, (x, y, z - 0.5), "z", 40.0))               # the screwdriver's well
        screws.append(cyl(r, (x, y, z - 1.2), "z", 1.2))
    ymax = max(y for y, _ in s["profile"])
    ymin = min(y for y, _ in s["profile"])
    for (x, y, z) in s["screws"]:
        if abs(y) > 30.0:                                                     # the main poles: wires in from the ends
            cuts.append(box(x - 2.6, x + 2.6, y, ymax + 1.0, z - 11.0, z - 4.0) if y > 0 else
                        box(x - 2.6, x + 2.6, ymin - 1.0, y, z - 11.0, z - 4.0))
    for (x, y) in s["holes"]:
        cuts.append(cyl(s["hole_d"] / 2, (x, y, RAIL_H - 6.0), "z", s["hole_z"] - RAIL_H + 6.5))
    body = cut_all(body, cuts)
    kcuts, kscrews = [], []
    kr = s["block_screw_d"] / 2
    zf = max(z for _, z in s["profile"])
    for (x, y, z) in s["block_screws"]:
        kcuts.append(cyl(s["block_well_d"] / 2, (x, y, z - 0.5), "z", zf - z + 2.0))
        kscrews.append(cyl(kr, (x, y, z - 1.2), "z", 1.2))
    block = cut_all(block, kcuts)
    tx0, tx1, ty0, ty1, th = s["block_tab"]
    block = block.fuse(box(tx0, tx1, ty0, ty1, zf - 0.01, zf + th))           # the actuator's tab through the plate
    # the block's marking field (the drawing's front view: 20 x 7 inside a groove 1 wide, 22 x 9 outside; the BFB-22's
    # front has the same groove, 0.3 deep), with K1's or K2's tag in it, flush: a 0.2 pocket, so the outside is unchanged
    mx0, mx1, my0, my1, mg, md, mt = s["marker"]
    ring = box(mx0 - mg, mx1 + mg, my0 - mg, my1 + mg, zf - md, zf + 0.01).cut(box(mx0, mx1, my0, my1, zf - 1.0, zf + 1.0))
    block = block.cut(ring).cut(box(mx0, mx1, my0, my1, zf - mt, zf + 0.01))   # one at a time: they share faces
    it = Item(key, label or s["pn"])
    it.add("body", body, s["color"])
    it.add("aux block", block, s["block_color"])
    it.add("screws", comp(screws), "steel")
    it.add("aux block screws", comp(kscrews), "steel")
    it.add("marker tag", box(mx0, mx1, my0, my1, zf - mt, zf), "label")
    it.meta.update(w=bx1 - bx0, H=s["H"], D=s["D"], grade="B",
                   threads="Phillips no. 2 screws: 1.7 Nm on the main terminals, 1.0 Nm on the coil and built-in "
                           "auxiliary ones; the front block's M3.5 at 1.0 Nm (WEG CWBS catalog 50070878, p. 18)",
                   labels=[dict(name="marker tag", center=((mx0 + mx1) / 2, (my0 + my1) / 2, zf), size=(mx1 - mx0, my1 - my0),
                                normal=(0, 0, 1), source="the front block's marking field: the drawing's front view "
                                "(fit/weg_views.py), the BFB-22's groove")])
    zt = s["screws"][0][2]
    it.port("top_wires", ((bx0 + bx1) / 2, ymax + 5.0, zt - 7.5), (0, 1, 0))
    it.port("bot_wires", ((bx0 + bx1) / 2, ymin - 5.0, zt - 7.5), (0, -1, 0))
    out = swap(it, key)
    if out.meta.get("grade") == "A":
        # the STEP's front carries the cover a fitted block replaces (y -14.2..16.8, standing 2.5 to z 103.65), which
        # the drawing's side view hides, and no recesses for a block's clips and slide: the block is pocketed against
        # the contactor's solid, so the two seat face to face
        drawn = ("aux block", "aux block screws", "marker tag")
        mk = [sh for n, sh, _ in out.bodies if n not in drawn]
        blk = solids("contactor_block")
        if blk:
            names = MODELS["contactor_block"]["names"]
            kept = [(n, sh, c) for n, sh, c in out.bodies if n not in drawn]
            cut = []
            for sh, col in blk:
                for m in mk:
                    sh = sh.cut(m)
                cut.append((names.get(col, "aux block"), sh, col))
            # the BFB-22's marking field is flush with its plate: the tag goes in a 0.2 pocket there too
            probe = box(mx0 + 1.0, mx1 - 1.0, my0 + 1.0, my1 - 1.0, zc, zf + 5.0)
            zt = max((sh.intersect(probe).BoundingBox().zmax for n, sh, _ in cut
                      if n == "aux block" and sh.intersect(probe).Volume() > 1e-6), default=None)
            if zt is not None:
                pocket = box(mx0, mx1, my0, my1, zt - mt, zt + 0.01)
                cut = [(n, sh.cut(pocket) if n == "aux block" else sh, c) for n, sh, c in cut]
                cut.append(("marker tag", box(mx0, mx1, my0, my1, zt - mt, zt), "label"))
                out.meta["labels"] = [dict(out.meta["labels"][0], center=((mx0 + mx1) / 2, (my0 + my1) / 2, round(zt, 2)))]
            out.bodies = kept + cut
            out.meta["source"] = f'{out.meta["source"]} + {MODELS["contactor_block"]["file"]}'
        else:
            bodies = []
            for n, sh, c in out.bodies:
                if n == "aux block":
                    for m in mk:
                        sh = sh.cut(m)
                bodies.append((n, sh, c))
            out.bodies = bodies
    return out


def ssr_heatsink(key="ssr_hs", label=None):
    """A Crydom D1D20 DC SSR on a Crydom HS201DR DIN heat sink: the sink (45 along the rail, 81 along the panel,
    80 out) on its 6.5 DIN bracket, with four through-channels running up the panel (6.8 wide at 10.5 pitch, 71 tall,
    est.) and corner tabs to 88.1; the SSR (44.5 x 57.3 x 22.6, output end up) on its face with the four terminal
    screws, the input pair 25.4 apart and the output pair 27.9 apart, 43.2 between the rows."""
    from .catalog import SPEC                                                 # noqa: PLC0415
    s = SPEC[key]
    w, H, D = s["w"], s["H"], s["D"]
    sl, sw, sh = s["ssr"]
    z0 = RAIL_H
    zb = z0 + 6.5                                                  # the bracket's top: the sink's back
    zf = z0 + D                                                    # the sink's front face, where the SSR sits
    bracket = box(4.0, w - 4.0, -s["tabs"] / 2, s["tabs"] / 2, z0, zb).cut(_clip_recess(w))
    sink = box(0.0, w, -H / 2, H / 2, zb, zf)
    cw, cp, ch = s["channel"]
    sink = cut_all(sink, [box(w / 2 + (k - 1.5) * cp - cw / 2, w / 2 + (k - 1.5) * cp + cw / 2, -H / 2 - 0.1,
                              H / 2 + 0.1, (zb + zf) / 2 - ch / 2, (zb + zf) / 2 + ch / 2) for k in range(4)])
    ssr = box(w / 2 - sw / 2, w / 2 + sw / 2, -sl / 2, sl / 2, zf, zf + sh * 0.8)
    cover = box(w / 2 - sw / 2 + 2.0, w / 2 + sw / 2 - 2.0, -sl / 2 + 8.0, sl / 2 - 8.0, zf + sh * 0.8, zf + sh)
    screws = [cyl(3.0, (w / 2 + dx, dy, zf + sh * 0.8), "z", 2.0)
              for dx, dy in ((-13.95, 21.6), (13.95, 21.6), (-12.7, -21.6), (12.7, -21.6))]
    it = Item(key, label or s["pn"])
    it.add("sink", comp([sink, bracket]), "light_gray")
    it.add("ssr", comp([ssr]), "dark")
    it.add("cover", cover, "glass")
    it.add("screws", comp(screws), "steel")
    it.meta.update(w=w, H=H, D=D + sh)
    return it


def wire_duct(L, key="duct", label=None):
    """Slotted PVC wiring duct along x from 0 to L, on the panel (z = 0): base, two slotted walls, the snap-on cover."""
    from .catalog import SPEC
    s = SPEC[key]
    w, d, t = s["w"], s["d"], s["t"]
    body = box(0.0, L, -w / 2, w / 2, 0.0, d - 2.0).cut(box(-1.0, L + 1.0, -w / 2 + t, w / 2 - t, t, d))
    pitch = s["finger"] + s["slot"]
    cuts = []
    x = pitch / 2
    while x + s["slot"] / 2 < L - 2.0:
        cuts.append(box(x - s["slot"] / 2, x + s["slot"] / 2, -w / 2 - 1.0, w / 2 + 1.0, 12.0, d))
        x += pitch
    body = cut_all(body, cuts)
    cover = box(0.0, L, -w / 2 - 1.0, w / 2 + 1.0, d - 2.0, d)
    it = Item(key, label or f"Wiring duct {w:g} x {d:g}, {L:.0f} mm")
    it.add("duct", body, "light_gray")
    it.add("cover", cover, "light_gray")
    it.meta.update(L=L, w=w, d=d)
    return it
