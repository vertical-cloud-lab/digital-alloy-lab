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


def din_rail(L, slot=(15.0, 5.2), pitch=25.0, end=12.5):
    """TS35 x 7.5 steel rail, L long along x from x = 0, slotted every `pitch` (the slotted "PERF" pattern)."""
    h, w, t = RAIL_H, RAIL_W, RAIL_T
    prof = [(-13.5, 0.0), (13.5, 0.0), (13.5, h - t), (17.5, h - t), (17.5, h), (12.5, h), (12.5, t), (-12.5, t),
            (-12.5, h), (-17.5, h), (-17.5, h - t), (-13.5, h - t)]
    s = cq.Workplane("YZ").polyline(prof).close().extrude(L).val()
    cuts = []
    x = end
    while x + slot[0] / 2 <= L - 2:
        cuts.append(rbox(x - slot[0] / 2, x + slot[0] / 2, -slot[1] / 2, slot[1] / 2, -1, t + 1, r=slot[1] / 2 - 0.01))
        x += pitch
    s = cut_all(s, cuts)
    it = Item("din_rail", f"DIN rail TS35 x 7.5, {L:.0f} mm")
    it.add("rail", s, "din")
    it.meta.update(L=L)
    return it


def _clip_recess(w):
    """The recess in a DIN device's back that takes the rail (35.2 wide, from the panel to the rail's top)."""
    return box(-1.0, w + 1.0, -17.6, 17.6, -1.0, RAIL_H + 0.05)


def din_profile_body(w, profile, color, x0=0.0):
    """A body from a side profile [(y, z), ...] (z from the panel), extruded w along x from x0, clip recess cut."""
    s = cq.Workplane("YZ").polyline(profile).close().extrude(w).val().translate(V(x0, 0, 0))
    return s.cut(_clip_recess(w).translate(V(x0, 0, 0)))


def end_stop(x0, side=+1):
    """A screwless end clamp (Phoenix CLIPFIX 35 class): 9.5 wide, 50 tall, 34 deep from the rail's top (est.)."""
    prof = [(-25.0, RAIL_H), (25.0, RAIL_H), (25.0, RAIL_H + 12.0), (8.0, RAIL_H + 34.0), (-8.0, RAIL_H + 34.0),
            (-25.0, RAIL_H + 12.0)]
    it = Item("end_stop", "End clamp, CLIPFIX 35 class")
    it.add("body", din_profile_body(9.5, prof, "gray", x0=x0 if side > 0 else x0 - 9.5), "gray")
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


def terminal_block(n, pitch=5.2, H=42.5, D=47.5, color="term_gray", key="ut2_5", label=None, pe_every=0):
    """n feed-through screw terminals side by side (Phoenix UT 2.5 class: 5.2 wide, 42.5 long, 47.5 high on the rail;
    est. until the drawing is read), each with two screw wells and two wire entries (y = +-H/2), an end cover."""
    z0, zt = RAIL_H, D
    prof = [(-H / 2, z0), (H / 2, z0), (H / 2, z0 + 14.0), (H / 2 - 7.0, zt - 6.0), (6.0, zt), (-6.0, zt),
            (-H / 2 + 7.0, zt - 6.0), (-H / 2, z0 + 14.0)]
    blocks, screws, pe = [], [], []
    w = pitch - 0.05
    for k in range(n):
        x0 = k * pitch
        b = din_profile_body(w, prof, color, x0=x0)
        cuts = []
        for sgn in (1, -1):
            yc = sgn * (H / 2 - 10.0)
            cuts.append(box(x0 + 0.8, x0 + w - 0.8, yc - 2.0, yc + 2.0, zt - 18.0, zt + 1))          # screw shaft
            cuts.append(box(x0 + 0.9, x0 + w - 0.9, sgn * H / 2 - (5.0 if sgn > 0 else -5.0) - (0 if sgn > 0 else 0),
                            sgn * H / 2 + sgn * 0.5, z0 + 6.0, z0 + 11.0) if sgn > 0 else
                        box(x0 + 0.9, x0 + w - 0.9, -H / 2 - 0.5, -H / 2 + 5.0, z0 + 6.0, z0 + 11.0))      # wire entry
            screws.append(cyl(1.6, (x0 + w / 2, yc, zt - 9.0), "z", 1.5))
        b = cut_all(b, cuts)
        (pe if (pe_every and (k % pe_every == pe_every - 1)) else blocks).append(b)
    cover = din_profile_body(2.2, prof, color, x0=n * pitch)
    it = Item(key, label or f"Terminal blocks, {n} x {pitch:g} mm")
    it.add("blocks", comp(blocks + [cover]), color)
    if pe:
        it.add("pe", comp(pe), "pe_yellow")
    it.add("screws", comp(screws), "steel")
    it.meta.update(w=n * pitch + 2.2, H=H, D=D, n=n)
    return it


def relay_module(n=1, w=6.2, H=80.0, D=94.0, key="plc_rsc", label=None):
    """Phoenix PLC-RSC-24DC/21 class relay modules (6.2 wide, est. 80 x 94 until the data sheet is read): a narrow gray
    base with screw terminals at both ends and the relay's black shell on top."""
    z0 = RAIL_H
    base = [(-H / 2, z0), (H / 2, z0), (H / 2, z0 + 30.0), (H / 2 - 14.0, z0 + 38.0), (-H / 2 + 14.0, z0 + 38.0),
            (-H / 2, z0 + 30.0)]
    shell_y = (-24.0, 24.0)
    bases, shells, screws = [], [], []
    for k in range(n):
        x0 = k * w
        b = din_profile_body(w - 0.05, base, "term_gray", x0=x0)
        cuts = []
        for sgn in (1, -1):
            yc = sgn * (H / 2 - 7.0)
            cuts.append(box(x0 + 0.7, x0 + w - 0.75, yc - 2.0, yc + 2.0, z0 + 18.0, z0 + 31.0))
            screws.append(cyl(1.4, (x0 + w / 2, yc, z0 + 24.0), "z", 1.2))
        bases.append(cut_all(b, cuts))
        shells.append(rbox(x0 + 0.3, x0 + w - 0.35, shell_y[0], shell_y[1], z0 + 38.0, D, r=0.8, edges="|X"))
    it = Item(key, label or f"Relay modules, {n} x {w:g} mm")
    it.add("bases", comp(bases), "term_gray")
    it.add("relays", comp(shells), "dark")
    it.add("screws", comp(screws), "steel")
    it.meta.update(w=n * w, H=H, D=D, n=n)
    return it


def from_spec(key, label=None):
    """A modular device (breaker, HDR supply, safety relay, contactor) from catalog.SPEC[key]."""
    from .catalog import SPEC
    s = SPEC[key]
    it = modular_device(key, label or s["pn"], s["w"], s["H"], s["D"], s.get("color", "gray"), s.get("n_top", 0),
                        s.get("n_bot", 0), s.get("front", 45.0), s.get("step_z"), window=s.get("window"),
                        leds=s.get("leds", ()))
    return it


def ssr_heatsink(key="ssr_hs", label=None):
    """A DC SSR (Crydom 1-DC "hockey puck") on a finned aluminum DIN-rail heat sink: the sink's base on the rail, its
    fins running up the panel (y), the SSR on its flat front face with its four terminal screws."""
    from .catalog import SPEC
    s = SPEC[key]
    w, H, D = s["w"], s["H"], s["D"]
    sl, sw, sh = s["ssr"]
    z0 = RAIL_H
    zf = z0 + D - sh                                               # the sink's front face, where the SSR sits
    sink = box(0.0, w, -H / 2, H / 2, z0, zf).cut(_clip_recess(w))
    nf = s.get("fins", 9)
    pitch = w / nf
    fins = [box(k * pitch + 1.2, (k + 1) * pitch - 1.2, -H / 2 - 0.1, H / 2 + 0.1, z0 + 8.0, zf - 8.0)
            for k in range(nf)]
    sink = cut_all(sink, fins)
    ssr = box(w / 2 - sw / 2, w / 2 + sw / 2, -sl / 2, sl / 2, zf, zf + sh * 0.75)
    cover = box(w / 2 - sw / 2 + 2.0, w / 2 + sw / 2 - 2.0, -sl / 2 + 3.0, sl / 2 - 3.0, zf + sh * 0.75, zf + sh)
    screws = [cyl(3.0, (w / 2 + dx, dy, zf + sh * 0.75), "z", 2.0) for dx in (-12.0, 12.0) for dy in (-20.0, 20.0)]
    it = Item(key, label or s["pn"])
    it.add("sink", sink, "light_gray")
    it.add("ssr", comp([ssr]), "dark")
    it.add("cover", cover, "glass")
    it.add("screws", comp(screws), "steel")
    it.meta.update(w=w, H=H, D=D)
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
