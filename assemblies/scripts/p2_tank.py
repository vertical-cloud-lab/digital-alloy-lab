"""P2-tank: SDL / Velo3D half-ESPA Ti-6Al-4V propellant tank in an ESPA-class microsatellite's propulsion module.

Anchor mesh: the catalog reconstruction (grade C). Around it:
- ESPA ring: 62 in (1.575 m) diameter, 24 in (0.61 m) tall, six 15 in ports (Moog ESPA user's guide, stated;
  wall and pocket details est.) -> grade B for the envelope, D for details.
- Microsatellite bus: the ESPA payload envelope (24 x 28 x 38 in, stated) with honeycomb panels; layout est. (D).
- Propulsion module: deck, feed system (latch valve, filter, transducer) and four thrusters; layout est. (D).
"""
import math

import lib
from lib import M

PART_ID = "P2-tank"
TITLE = "SDL / Velo3D half-ESPA titanium propellant tank in an ESPA-class propulsion module"
SYSTEM = "ESPA ring, ESPA-class microsatellite bus and its propulsion module"
STL = f"{lib.AERO}/sdl-velo3d-half-espa-titanium-propellant-tank/sdl-velo3d-half-espa-titanium-propellant-tank.stl"
IN = 0.0254

R_ESPA = 62 * IN / 2
H_ESPA = 24 * IN
BUS_X0 = R_ESPA + 0.07          # separation system stack height (est.)
BUS_L = 0.80                    # radial length used (inside the 38 in envelope)
BUS_W = 28 * IN                 # 0.711 m
BUS_H = 24 * IN                 # 0.610 m
ZC = H_ESPA / 2


def build():
    a = lib.Asm(PART_ID, TITLE)
    x1 = BUS_X0 + BUS_L

    # ESPA ring with six ports
    c = a.comp("espa", "ESPA ring (62 in, six 15 in ports)", role="context", explode=(0, 0, 0), order=0, grade="B",
               note="envelope stated by Moog's ESPA guide; pockets est.")
    lib.tube("espa_ring", R_ESPA, R_ESPA - 0.025, H_ESPA, M("al"), seg=96, parent=c.root)
    for i in range(6):
        ang = 2 * math.pi * i / 6
        lib.tube(f"espa_port{i}", 7.5 * IN + 0.02, 7.5 * IN - 0.03, 0.02, M("al"),
                 loc=(R_ESPA * math.cos(ang), R_ESPA * math.sin(ang), ZC),
                 rot=(0, math.radians(90), ang), parent=c.root)
    lib.tube("espa_flange_top", R_ESPA + 0.012, R_ESPA - 0.06, 0.02, M("al"), seg=96, parent=c.root, z0=H_ESPA - 0.02)
    lib.tube("espa_flange_bot", R_ESPA + 0.012, R_ESPA - 0.06, 0.02, M("al"), seg=96, parent=c.root)

    # neighbors on the other ports and the primary payload adapter (context, always ghosted)
    c = a.comp("neighbors", "Other ESPA payloads and the primary adapter", role="context", explode=(0, 0, 0),
               order=0, grade="D")
    for i in (2, 4):
        ang = 2 * math.pi * i / 6
        lib.box(f"neighbor{i}", (0.6, 0.6, 0.55), M("mli_gold"),
                loc=((R_ESPA + 0.38) * math.cos(ang), (R_ESPA + 0.38) * math.sin(ang), ZC),
                rot=(0, 0, ang), parent=c.root)
    lib.cyl("adapter_cone", R_ESPA, 0.45, M("al"), loc=(0, 0, H_ESPA), r2=0.6, parent=c.root, seg=96)
    for o in c.objects():
        o["ghost"] = 1.0

    # separation system (Lightband-type, 15 in)
    c = a.comp("sepsys", "15 in separation system", role="context", explode=(0.25, 0, 0), order=1, grade="D")
    lib.tube("sep_ring", 7.6 * IN, 6.6 * IN, BUS_X0 - R_ESPA, M("al_anod_black"), loc=(R_ESPA, 0, ZC),
             rot=(0, math.radians(90), 0), parent=c.root)

    # bus panels (aluminum honeycomb)
    t = 0.02
    panels = {
        "panel_inboard": ((t, BUS_W, BUS_H), (BUS_X0 + t / 2, 0, ZC), (-0.35, 0, 0)),
        "panel_outboard": ((t, BUS_W, BUS_H), (x1 - t / 2, 0, ZC), (0.55, 0, 0)),
        "panel_minus_y": ((BUS_L, t, BUS_H), (BUS_X0 + BUS_L / 2, -BUS_W / 2 + t / 2, ZC), (0, -0.55, 0)),
        "panel_plus_y": ((BUS_L, t, BUS_H), (BUS_X0 + BUS_L / 2, BUS_W / 2 - t / 2, ZC), (0, 0.55, 0)),
        "panel_top": ((BUS_L, BUS_W, t), (BUS_X0 + BUS_L / 2, 0, ZC + BUS_H / 2 - t / 2), (0, 0, 1.0)),
        "panel_bottom": ((BUS_L, BUS_W, t), (BUS_X0 + BUS_L / 2, 0, ZC - BUS_H / 2 + t / 2), (0, 0, -0.45)),
    }
    order = {"panel_inboard": 2, "panel_bottom": 3, "panel_plus_y": 4, "panel_outboard": 9, "panel_minus_y": 10,
             "panel_top": 11}
    names = {"panel_inboard": "Bus panel on the ring side (Al honeycomb)",
             "panel_outboard": "Outboard bus panel (Al honeycomb)",
             "panel_minus_y": "Side bus panel, -Y (Al honeycomb)",
             "panel_plus_y": "Side bus panel, +Y, with stowed array",
             "panel_top": "Top panel with solar cells",
             "panel_bottom": "Bottom panel (thruster mounts)"}
    for nm, (size, loc, ex) in panels.items():
        c = a.comp(nm, names[nm], role="occluder", explode=ex, order=order[nm], grade="D")
        lib.box(nm, size, M("honeycomb"), loc=loc, parent=c.root, bevel=0.003)
        if nm == "panel_top":
            lib.box("top_cells", (BUS_L * 0.9, BUS_W * 0.9, 0.004), M("solar"), loc=(loc[0], 0, loc[2] + t / 2 + 0.002),
                    parent=c.root)
        if nm == "panel_plus_y":
            lib.box("stowed_array", (BUS_L * 0.92, 0.03, BUS_H * 0.9), M("solar"),
                    loc=(loc[0], BUS_W / 2 + 0.02, ZC), parent=c.root, bevel=0.004)

    z_deck = ZC - BUS_H / 2 + 0.10
    tx = BUS_X0 + BUS_L * 0.60
    c = a.comp("deck", "Propulsion deck", role="context", explode=(0, 0, -0.12), order=5, grade="D")
    lib.box("prop_deck", (BUS_L - 2 * t, BUS_W - 2 * t, 0.016), M("honeycomb"), loc=(BUS_X0 + BUS_L / 2, 0, z_deck - 0.008),
            parent=c.root)

    # anchor: tank bolted to the deck by its eight-bolt flange, outlet cone through the deck
    c = a.comp("tank", "Printed Ti-6Al-4V tank (anchor)", role="anchor", explode=(0, 0, 0.62), order=6,
               grade="C", note="catalog reconstruction")
    lib.import_stl(STL, "tank", M("ti64"), parent=c.root)
    c.root.location = (tx, 0, z_deck)
    c.home = c.root.location.copy()

    # feed system under the deck: outlet -> filter -> latch valve -> four thrusters on the bottom panel
    c = a.comp("feed", "Feed system: filter, latch valve, transducer", role="context", explode=(0.0, -0.45, -0.25),
               order=7, grade="D")
    zf = z_deck - 0.05
    lib.pipe("feed_main", [(tx, 0, z_deck - 0.04), (tx, 0, zf), (tx - 0.05, 0, zf), (tx - 0.25, 0, zf)], 0.0032,
             M("steel"), parent=c.root)
    lib.cyl("filter", 0.012, 0.05, M("steel"), loc=(tx - 0.12, 0, zf), rot=(0, math.radians(90), 0), parent=c.root)
    lib.box("latch_valve", (0.045, 0.035, 0.04), M("paint_blue"), loc=(tx - 0.20, 0, zf), parent=c.root, bevel=0.003)
    lib.cyl("transducer", 0.009, 0.04, M("steel"), loc=(tx - 0.16, 0, zf), parent=c.root)
    thr = [(tx - 0.25 + dx, dy, ZC - BUS_H / 2) for dx in (-0.12, 0.12) for dy in (-0.25, 0.25)]
    for i, (x, y, z) in enumerate(thr):
        lib.pipe(f"thr_line{i}", [(tx - 0.25, 0, zf), (x, y * 0.5, zf), (x, y, zf), (x, y, z + 0.03)], 0.0024,
                 M("steel"), parent=c.root)
    c = a.comp("thrusters", "Four thrusters", role="context", explode=(0, 0, -0.30), order=4, grade="D")
    for i, (x, y, z) in enumerate(thr):
        lib.lathe(f"thruster{i}", [(0, 0.05), (0.012, 0.05), (0.012, 0.0), (0.007, -0.01), (0.016, -0.05),
                                   (0.014, -0.05), (0.006, -0.012), (0, -0.012)], M("in625"),
                  loc=(x, y, z), parent=c.root)

    # avionics, wheels, battery, star tracker (context)
    c = a.comp("avionics", "Avionics, wheels, battery, star tracker", role="context", explode=(0, 0, 0.0), order=3,
               grade="D")
    for i in range(4):
        lib.cyl(f"wheel{i}", 0.05, 0.035, M("al_anod_black"),
                loc=(BUS_X0 + 0.12 + 0.11 * (i % 2), -0.2 + 0.4 * (i // 2), ZC - 0.2), parent=c.root)
    lib.box("obc", (0.18, 0.15, 0.10), M("al_anod_black"), loc=(BUS_X0 + 0.25, 0.05, ZC + 0.12), parent=c.root,
            bevel=0.004)
    lib.box("battery", (0.16, 0.20, 0.12), M("paint_gray"), loc=(BUS_X0 + 0.25, -0.18, ZC + 0.05), parent=c.root,
            bevel=0.004)
    lib.cyl("star_tracker", 0.03, 0.09, M("al_anod_black"), loc=(BUS_X0 + 0.32, 0.22, ZC + BUS_H / 2),
            r2=0.045, parent=c.root)
    return a


SHOTS = {
    "exploded": dict(az=-40, el=34, fill=0.9, lens=50, hide=["neighbors"]),
    "assembly": dict(az0=-70, az1=-40, el0=26, el1=34, lens0=40, lens1=60, end_fill=0.55,
                     ghost_final=["panel_minus_y", "panel_top", "panel_outboard", "feed", "avionics", "espa",
                                  "sepsys", "panel_inboard"],
                     ghost_on_arrive=["panel_minus_y", "panel_top"], ignore_fit=["neighbors"], always_ghost=["neighbors"], end_az=-45,
                     end_el=36),
}
