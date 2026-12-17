"""P6-horn: PolarCube's printed AlSi10Mg 118.75 GHz corrugated feed horn in a 3U CubeSat radiometer.

Anchor mesh: the catalog reconstruction (grade B). Around it:
- 3U CubeSat structure: 100 x 100 x 340.5 mm with corner rails (CubeSat Design Specification, stated) -> grade B.
- Radiometer: an offset reflector with an 8 cm projected aperture (stated) spun about the satellite's long axis
  over the feed horn, the receiver block behind the horn's WR-08 port, a scan motor and a warm calibration
  target; layout and sizes est. (D).
- Bus: solar panels, battery, boards and UHF tape antennas (est., D).
"""
import math

import lib
from lib import M

PART_ID = "P6-horn"
TITLE = "PolarCube 118.75 GHz printed feed horn in its 3U CubeSat radiometer"
SYSTEM = "3U CubeSat (PolarCube class) with a spinning-reflector 118.75 GHz radiometer"
STL = f"{lib.AERO}/polarcube-corrugated-feed-horn-118ghz/polarcube-corrugated-feed-horn-118ghz.stl"
MM = 0.001
W = 0.100
L = 0.3405
RAIL = 0.0085


def dish(name, f, ap_r, mat, parent, n=24):
    """Offset paraboloid patch: z = (x^2 + y^2) / 4f, centered at (x0, 0), aperture radius ap_r."""
    x0 = 2.2 * ap_r
    verts, faces = [], []
    for i in range(n + 1):
        for j in range(n + 1):
            u, v = -1 + 2 * i / n, -1 + 2 * j / n
            s = max(abs(u), abs(v))
            k = math.hypot(u, v)
            sc = (s / k) if k > 1e-9 else 0
            x, y = x0 + ap_r * u * sc, ap_r * v * sc
            verts.append((x, y, (x * x + y * y) / (4 * f)))
    for i in range(n):
        for j in range(n):
            a = i * (n + 1) + j
            faces.append((a, a + n + 1, a + n + 2, a + 1))
    ob = lib.mesh_obj(name, verts, faces, mat, smooth_angle=80, parent=parent)
    md = ob.modifiers.new("thick", "SOLIDIFY")
    md.thickness = 0.0015
    return ob, x0


def build():
    a = lib.Asm(PART_ID, TITLE)
    # Z along the satellite's long axis; payload end at +Z

    c = a.comp("frame", "3U structure and rails (CDS)", role="context", explode=(0, 0, 0), order=0, grade="B",
               note="CubeSat Design Specification envelope, stated")
    for sx in (-1, 1):
        for sy in (-1, 1):
            lib.box(f"rail{sx}{sy}", (RAIL, RAIL, L), M("al_anod_black"), loc=(sx * (W - RAIL) / 2, sy * (W - RAIL) / 2,
                                                                              L / 2), parent=c.root)
    for z in (0.003, L / 3, 2 * L / 3, L - 0.003):
        lib.tube(f"ring{z:.3f}", W / 2, W / 2 - 0.004, 0.003, M("al"), seg=4, loc=(0, 0, z - 0.0015),
                 rot=(0, 0, math.radians(45)), parent=c.root)

    c = a.comp("panels", "Body solar panels", role="occluder", explode=(0, -0.12, 0), order=6, grade="D")
    for k, (nx, ny) in enumerate(((0, -1), (1, 0))):
        lib.box(f"solar{k}", (W - 2 * RAIL if nx == 0 else 0.002, W - 2 * RAIL if ny == 0 else 0.002, L * 0.66),
                M("solar"), loc=(nx * (W / 2 - 0.001), ny * (W / 2 - 0.001), L * 0.33), parent=c.root)
    c2 = a.comp("panels_back", "Body solar panels (far side)", role="context", explode=(0, 0.12, 0), order=1,
                grade="D")
    for k, (nx, ny) in enumerate(((0, 1), (-1, 0))):
        lib.box(f"solarb{k}", (W - 2 * RAIL if nx == 0 else 0.002, W - 2 * RAIL if ny == 0 else 0.002, L * 0.66),
                M("solar"), loc=(nx * (W / 2 - 0.001), ny * (W / 2 - 0.001), L * 0.33), parent=c2.root)

    c = a.comp("bus", "Boards, battery and radio", role="context", explode=(0.15, 0, -0.05), order=2, grade="D")
    for i in range(5):
        lib.box(f"pcb{i}", (0.09, 0.09, 0.0016), M("pcb"), loc=(0, 0, 0.02 + i * 0.022), parent=c.root)
    lib.box("battery", (0.07, 0.07, 0.03), M("paint_gray"), loc=(0, 0, 0.15), parent=c.root, bevel=0.003)
    lib.box("uhf_box", (0.08, 0.08, 0.01), M("al_anod_black"), loc=(0, 0, 0.005), parent=c.root)

    c = a.comp("receiver", "118.75 GHz receiver block (mixer, LO, IF)", role="context", explode=(-0.12, 0, 0),
               order=3, grade="D")
    lib.box("receiver", (0.06, 0.05, 0.035), M("al"), loc=(0, 0, 0.245), parent=c.root, bevel=0.002)
    lib.box("lo_chain", (0.03, 0.04, 0.03), M("brass"), loc=(0.025, 0.0, 0.215), parent=c.root, bevel=0.002)

    c = a.comp("horn", "Printed AlSi10Mg feed horn (anchor)", role="anchor", explode=(0, 0, 0.10), order=4,
               grade="B", note="catalog reconstruction")
    lib.import_stl(STL, "feed_horn", M("alsi10mg"), parent=c.root)
    c.root.location = (0, 0, 0.278)
    c.home = c.root.location.copy()

    c = a.comp("scanner", "Scan motor and spinning offset reflector (8 cm aperture)", role="occluder",
               explode=(0, 0, 0.22), order=5, grade="D")
    lib.cyl("scan_motor_ring", 0.045, 0.012, M("al_anod_black"), loc=(0, 0, L - 0.012), parent=c.root, seg=48)
    rot = lib.empty("reflector_rot", (0, 0, L), parent=c.root)
    d, x0 = dish("reflector", 0.05, 0.04, M("al"), rot)
    d.rotation_euler = (0, math.radians(-50), 0)
    d.location = (-0.035, 0, 0.055)
    lib.box("reflector_arm", (0.01, 0.01, 0.06), M("al_anod_black"), loc=(0.03, 0, 0.03), parent=rot)
    c.spin = rot

    c = a.comp("cal_target", "Warm calibration target", role="context", explode=(0.10, 0.0, 0.0), order=6,
               grade="D")
    lib.box("cal_target", (0.012, 0.06, 0.05), M("paint_dark"), loc=(0.043, 0, L - 0.03), parent=c.root, bevel=0.002)

    c = a.comp("antennas", "UHF tape antennas", role="context", explode=(0, 0, -0.06), order=7, grade="D")
    for k in range(4):
        ang = math.pi / 2 * k
        lib.box(f"uhf{k}", (0.17, 0.004, 0.0003), M("steel"),
                loc=(0.085 * math.cos(ang) + 0.05 * math.cos(ang), 0.085 * math.sin(ang) + 0.05 * math.sin(ang), 0.0),
                rot=(0, 0, ang), parent=c.root)
    # lay the 3U body along X so the exploded stack fits a 16:9 frame
    a.orient((0, math.radians(90), 0))
    return a


SHOTS = {
    "exploded": dict(az=-75, el=24, fill=0.92, lens=50),
    "assembly": dict(az0=-100, az1=-65, el0=20, el1=28, lens0=45, lens1=80, end_fill=0.55,
                     ghost_final=["panels", "scanner", "frame", "cal_target"], ghost_on_arrive=["panels"],
                     end_az=-70, end_el=30),
}
