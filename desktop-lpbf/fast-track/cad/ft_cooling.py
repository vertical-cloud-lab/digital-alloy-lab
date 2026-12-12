"""The building chilled-water option for the fast track's cooling (issue 411; cooling/README.md).

A skid on a drip tray under the bench's left end, below the laser: reservoir, Procon pump, brazed-plate heat
exchanger, filter, and the building-side valve train (strainer, solenoid, globe valve, Belimo control valve,
rotameter, check valve). Insulated 3/4 in. PEX runs to it from a tee at the atomizer's chilled-water valves, up the
wall to 2.3 m, along the wall and down to the skid. Loop hoses run from the skid to the laser's rear water block and to
the scan head's hose ends at the bench's front edge.

**The room layout is assumed.** CB 154's public floor plan places no equipment, so the atomizer's position (and with
it the route's length) is a parameter, ``LAY["atomizer_valves_x"]``. The atomizer and its heat-exchanger cabinet are
envelopes (estimates), not their real shapes. Dimensions of bought parts are from the parts' pages where read
(cooling/parts-loop.csv) and estimates otherwise, as marked.

Run:  python desktop-lpbf/fast-track/cad/ft_cooling.py            # STEP + cooling-route.json
      xvfb-run -a -s "-screen 0 1920x1080x24" python desktop-lpbf/fast-track/cad/ft_cooling.py render
Writes cad/out/ft-cooling.step, cad/out/cooling-route.json and (render) img/cad-cooling*.png. Then re-run
cooling/cooling.py, which reads the route's length.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import cadquery as cq

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "cad"))
sys.path.insert(0, str(HERE))
from lpbf_model import box, comp, cyl, polyline_pipe, tube  # noqa: E402

V = cq.Vector
ZB = -272.6                       # ft_model.P["bench_z"]: the bench top
FLOOR = ZB - 914.4                # a 36 in. bench (the argon cylinder in ft_model stands on this floor)
C = dict(tray="#2f6f4f", board="#d9cfb8", tank="#f1f1ec", pump="#9aa4ad", motor="#3a4a5a", hx="#c9ced4",
         filt="#b8d8f0", brass="#c8a24a", valve="#d0412b", act="#e07020", ctrl="#202830", water="#3d8fd1",
         cold="#1f4e9e", insul="#2a2a2a", env="#b0b8c0", envhx="#8a96a2", wall="#eceae4", gauge="#f4f4f4",
         sens="#f2c230", red="#c02020")

# The layout: assumptions, parametric (bench frame of ft_model: +x right, +y to the back wall, +z up, mm)
LAY = dict(
    wall_y=700.0,                 # the back wall's face (assumed: the bench 270 mm off it for the laser's hoses)
    atomizer_valves_x=-5500.0,    # the atomizer's chilled-water valves on the same wall (assumed; sets the route)
    valves_z=FLOOR + 600.0,       # their height (estimate from the SOP's photo of the heat-exchanger cabinet)
    high_z=FLOOR + 2300.0,        # the run along the wall: above head height, under a 2.7 m ceiling (assumed)
    off_wall=60.0,                # pipe centers off the wall (clips)
    pitch=90.0,                   # supply and return 90 mm apart (two 48 mm insulated lines)
    drop_x=-930.0,                # the drop down the wall, just left of the bench's left end (x -860)
    skid=(-835.0, -310.0),        # the tray's front-left corner (x, y): under the bench's left end
)
TRAY = (914.4, 609.6, 120.7, 4.0)          # UltraTech 1034: 36 x 24 x 4.75 in. (W26), wall estimate
PEX_OD, INS = 22.2, 13.0                   # 3/4 in. PEX and a 1/2 in. (13 mm) Armaflex wall (W31, W32)
HOSE_OD, BRANCH_OD = 20.0, 16.0            # 1/2 in. ID EPDM (W30); 3/8 in. ID branch hose (estimate)
LASER_WATER = (-572.0, 520.0, -145.0)      # the YLR's rear water block: the middle of ft_model's hose-end keep-out
HEAD_ENDS = [(150.0, -388.0, -333.0), (180.0, -388.0, -333.0)]   # the head's Ø6 PU hoses leave the bench's front edge


def skid_parts():
    """Parts on the skid, in the bench frame. Returns [(name, shape, color, id)] and the skid's ports."""
    x0, y0 = LAY["skid"]
    z0 = FLOOR
    L, W, H, t = TRAY
    out = []

    def add(name, shape, col, pid):
        out.append((name, shape, C[col], pid))

    tray = box(x0, x0 + L, y0, y0 + W, z0, z0 + H).cut(box(x0 + t, x0 + L - t, y0 + t, y0 + W - t, z0 + t, z0 + H + 1))
    add("Drip tray, 36 x 24 x 4.75 in., 18 gal (UltraTech 1034)", tray, "tray", "W26")
    zb = z0 + t + 30.0                                              # the board on 30 mm feet, clear of the tray floor
    add("Skid board on feet (made)", box(x0 + 20, x0 + L - 20, y0 + 20, y0 + W - 20, zb - 18, zb), "board", "W36")
    add("Leak sensor on the tray floor (Dwyer WD3-LP-D2 probe)", cyl(18, (x0 + 60, y0 + 60, z0 + t), "z", 12), "sens", "W27")
    # reservoir (5 gal closed-top HDPE, Ø292 x 381 mm: estimate) at the left
    rx, ry = x0 + 180, y0 + 330
    add("Reservoir, 5 gal closed-top HDPE (Peabody 01-30353; Ø292 x 381, estimate)", cyl(146, (rx, ry, zb), "z", 381),
        "tank", "W18")
    add("Fill cap", cyl(45, (rx, ry, zb + 381), "z", 25), "ctrl", "W18")
    add("Low-level float switch (Madison M5600)", cyl(14, (rx + 95, ry, zb + 381), "z", 30), "sens", "W19")
    # pump and motor along x in front of the tank: 1/4 hp NEMA 48 motor Ø140 x 250, Procon pump Ø80 x 120 (estimates)
    ax_z = zb + 85.0
    mx = x0 + 360
    add("Pump motor, 1/4 hp, 115 V, NEMA 48 (Procon 803; Ø140 x 250, estimate)", cyl(70, (mx, y0 + 140, ax_z), "x", 250),
        "motor", "W3")
    add("Motor feet", box(mx + 20, mx + 230, y0 + 80, y0 + 200, zb, ax_z - 60), "motor", "W3")
    add("Rotary-vane pump, 190 gph (Procon 115B190F31XX) and V-band clamp", cyl(42, (mx + 250, y0 + 140, ax_z), "x", 120),
        "pump", "W2")
    add("Bypass valve, pump outlet to the tank (Procon 10820)", cyl(16, (mx + 330, y0 + 140, ax_z + 40), "z", 70),
        "brass", "W5")
    add("Relief valve, set 3.1 bar (Watts 530C)", cyl(18, (mx + 300, y0 + 210, ax_z), "z", 110), "brass", "W6")
    add("Pressure gauge, pump outlet (Winters PFQ803LF)", cyl(32, (mx + 360, y0 + 140, ax_z + 110), "y", 30), "gauge", "W25")
    # filter (10 in. housing Ø115 x 330 with its head) and the heat exchanger (199 x 85 x 107, Duda's table) at the right
    fx, fy = x0 + 720, y0 + 150
    add("Filter, 10 in. housing, 5 um (iSpring; Ø115 x 330 with head, estimate)", cyl(57, (fx, fy, zb), "z", 300),
        "filt", "W20")
    add("Filter head", box(fx - 70, fx + 70, fy - 45, fy + 45, zb + 300, zb + 345), "filt", "W20")
    hx_x, hx_y = x0 + 820, y0 + 400
    add("Brazed-plate heat exchanger, 40 plates (Duda B3-12A HX1240: 199 x 85 x 107)",
        box(hx_x - 42.5, hx_x + 42.5, hx_y - 53.5, hx_y + 53.5, zb + 40, zb + 239), "hx", "W1")
    add("Heat exchanger's insulation jacket (cut from W32)",
        box(hx_x - 55, hx_x + 55, hx_y - 66, hx_y + 66, zb + 30, zb + 250).cut(
            box(hx_x - 42.5, hx_x + 42.5, hx_y - 53.5, hx_y + 53.5, zb + 29, zb + 251)), "insul", "W32")
    for dz in (60.0, 219.0):                                        # its four 3/4 in. ports, all on the +y face
        for dx in (-25.0, 25.0):
            add("Heat exchanger port, 3/4 in. NPT", cyl(13, (hx_x + dx, hx_y + 66, zb + dz), "y", 14), "brass", "W1")
    # the panel at the back: the building-side train (in from the left, where the drop comes down), then the loop's
    # instruments and the controller below it
    py = y0 + W - 40.0
    add("Back panel, HDPE board (made)", box(x0 + 300, x0 + L - 30, py, py + 12, zb, zb + 560), "board", "W36")
    yl = py - 45.0                                                  # the building lines' axis, in front of the panel
    zs, zr = zb + 470.0, zb + 360.0                                  # building supply (top) and return runs
    x_in = x0 + 300.0                                               # where they come onto the skid (left end)
    ports = {"building_supply_in": (x_in, yl, zs), "building_return_out": (x_in, yl, zr)}
    x = x_in + 30
    for name, r, ln, col, pid in [("Ball valve, 3/4 in. (skid inlet)", 26, 50, "valve", "W17"),
                                  ("Y-strainer, 3/4 in. (Watts LF777SI)", 30, 90, "brass", "W12"),
                                  ("Solenoid valve, NC, 24 V DC (Burkert 6213; coil up)", 30, 70, "brass", "W13"),
                                  ("Globe valve: the flow cap", 26, 70, "brass", "W14"),
                                  ("Control valve (Belimo B209)", 26, 70, "brass", "W7")]:
        add(name, cyl(r, (x, yl, zs), "x", ln), col, pid)
        if "Solenoid" in name:
            add("Solenoid coil", box(x + 15, x + 55, yl - 25, yl + 25, zs + 30, zs + 85), "ctrl", "W13")
        if "Belimo" in name:
            add("Actuator, 24 V, 0-10 V (Belimo CQB24-SR-R)", box(x - 5, x + 75, yl - 40, yl + 40, zs + 25, zs + 105),
                "act", "W8")
        x += ln + 15
    add("Building supply on the skid, insulated",
        polyline_pipe([(x_in, yl, zs), (hx_x + 25, yl, zs), (hx_x + 25, yl, zb + 219), (hx_x + 25, hx_y + 80, zb + 219)],
                      PEX_OD / 2 + INS, smooth=False), "insul", "W32")
    x = x_in + 30
    for name, r, ln, col, pid in [("Ball valve, 3/4 in. (skid outlet)", 26, 50, "valve", "W17"),
                                  ("Check valve, 3/4 in.", 28, 60, "brass", "W16"),
                                  ("Rotameter, building flow (Dwyer VFB)", 28, 50, "gauge", "W15")]:
        if "Rotameter" in name:
            add(name, box(x, x + 50, yl - 15, yl + 15, zr - 200, zr - 10), col, pid)
        else:
            add(name, cyl(r, (x, yl, zr), "x", ln), col, pid)
        x += ln + 15
    add("Building return on the skid, insulated",
        polyline_pipe([(x_in, yl, zr), (hx_x - 25, yl, zr), (hx_x - 25, yl, zb + 60), (hx_x - 25, hx_y + 80, zb + 60)],
                      PEX_OD / 2 + INS, smooth=False), "insul", "W32")
    # loop side, low on the panel: branch rotameters, flow switches, needle valves, gauge; the controller to the right
    for k, xx in enumerate((x0 + 560, x0 + 620)):
        add(f"Rotameter, loop branch {k + 1} (Dwyer VFB)", box(xx, xx + 45, py - 30, py, zb + 30, zb + 230), "gauge", "W24")
    for k, xx in enumerate((x0 + 690, x0 + 730)):
        add(f"Flow switch {k + 1}, 1.0 gpm, NO (Gems FS-150)", cyl(15, (xx, py - 20, zb + 40), "z", 70), "sens", "W22")
        add(f"Needle valve {k + 1} (laser, head trim)", cyl(11, (xx, py - 20, zb + 130), "z", 45), "brass", "W23")
    add("Needle valve 3 (dump trim)", cyl(11, (x0 + 770, py - 20, zb + 130), "z", 45), "brass", "W23")
    add("Pressure gauge, manifold (Winters PFQ803LF)", cyl(32, (x0 + 650, py - 30, zb + 280), "-y", 30), "gauge", "W25")
    add("Pt100 RTD in the loop supply", cyl(4, (hx_x - 25, hx_y + 80, zb + 270), "z", 50), "ctrl", "W10")
    add("Controller box: SOLO SL4848 PID, K5 relay (Omron G7SA)", box(x0 + 330, x0 + 470, py - 110, py - 70, zb + 150, zb + 290),
        "ctrl", "W9")
    add("SOLO display", box(x0 + 375, x0 + 425, py - 112, py - 110, zb + 195, zb + 245), "red", "W9")
    # loop hoses on the skid: tank -> pump -> filter -> heat exchanger (bottom right in, top left out) -> manifold,
    # and the branches' returns to the tank
    hoses = [[(rx + 100, ry - 110, zb + 30), (rx + 100, y0 + 140, zb + 30), (mx - 10, y0 + 140, zb + 30), (mx - 10, y0 + 140, ax_z)],
             [(mx + 370, y0 + 140, ax_z), (mx + 370, y0 + 140, zb + 330), (fx - 60, fy, zb + 330)],
             [(fx + 60, fy, zb + 320), (hx_x + 80, fy, zb + 320), (hx_x + 80, hx_y + 80, zb + 320),
              (hx_x + 80, hx_y + 80, zb + 60), (hx_x + 25, hx_y + 80, zb + 60)],
             [(hx_x - 25, hx_y + 80, zb + 219), (hx_x - 75, hx_y + 80, zb + 219), (hx_x - 75, py - 20, zb + 219),
              (x0 + 690, py - 20, zb + 219), (x0 + 690, py - 20, zb + 175)],
             [(x0 + 560, py - 50, zb + 30), (rx + 60, py - 50, zb + 30), (rx + 60, ry + 60, zb + 381)]]
    add("Loop hoses on the skid, 1/2 in. EPDM", comp([polyline_pipe(h, HOSE_OD / 2, smooth=False) for h in hoses]),
        "water", "W30")
    ports["loop_out"] = (x0 + 770, py + 12, zb + 175)
    ports["loop_in"] = (x0 + 560, py + 12, zb + 230)
    return out, ports


def route(ports):
    """The building lines from the atomizer's chilled-water valves to the skid, and the loop's hoses to the loads."""
    wy = LAY["wall_y"] - LAY["off_wall"]
    xv, zv, zh, xd = LAY["atomizer_valves_x"], LAY["valves_z"], LAY["high_z"], LAY["drop_x"]
    out, lengths = [], {}
    for k, (key, pname) in enumerate((("supply", "building_supply_in"), ("return", "building_return_out"))):
        w = wy - k * LAY["pitch"]
        px, py, pz = ports[pname]
        pts = [(xv + 150 + k * LAY["pitch"], wy, zv), (xv + 150 + k * LAY["pitch"], w, zv),
               (xv + 150 + k * LAY["pitch"], w, zh - k * LAY["pitch"]), (xd + k * LAY["pitch"], w, zh - k * LAY["pitch"]),
               (xd + k * LAY["pitch"], w, pz), (xd + k * LAY["pitch"], py, pz), (px, py, pz)]
        lengths[key] = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
        out.append((f"Building chilled water {key}, 3/4 in. PEX in 13 mm Armaflex (route assumed)",
                    polyline_pipe(pts, PEX_OD / 2 + INS, smooth=False), C["insul"], "W31"))
        out.append((f"Tee and ball valve at the atomizer's {key} valve (Facilities' tie-in)",
                    comp([cyl(20, (pts[0][0] - 40, wy, zv), "x", 80), cyl(26, (pts[0][0], wy - 30, zv), "y", 60)]),
                    C["valve"], "W17"))
        lengths[key + "_pts"] = [[round(c, 1) for c in p] for p in pts]
    # loop hoses: skid -> the laser's rear block, and -> the head's hose ends at the bench's front edge
    lo, li = ports["loop_out"], ports["loop_in"]
    lw = [lo, (lo[0], 500.0, lo[2]), (LASER_WATER[0] - 20, 500.0, lo[2]), (LASER_WATER[0] - 20, 500.0, ZB - 60),
          (LASER_WATER[0] - 20, LASER_WATER[1], LASER_WATER[2])]
    lr = [(LASER_WATER[0] + 20, LASER_WATER[1], LASER_WATER[2]), (LASER_WATER[0] + 20, 470.0, ZB - 60),
          (LASER_WATER[0] + 20, 470.0, li[2]), (li[0], 470.0, li[2]), li]
    hs = [(lo[0] + 30, lo[1], lo[2] - 40), (lo[0] + 30, -420.0, lo[2] - 40), (HEAD_ENDS[0][0], -420.0, lo[2] - 40),
          (HEAD_ENDS[0][0], -420.0, HEAD_ENDS[0][2]), HEAD_ENDS[0]]
    hr = [HEAD_ENDS[1], (HEAD_ENDS[1][0], -440.0, HEAD_ENDS[1][2]), (HEAD_ENDS[1][0], -440.0, li[2] - 40),
          (li[0] + 30, -440.0, li[2] - 40), (li[0] + 30, li[1], li[2] - 40)]
    for name, pts, od in (("Loop hose to the laser (supply)", lw, HOSE_OD), ("Loop hose from the laser (return)", lr, HOSE_OD),
                          ("Loop hose to the scan head (supply)", hs, BRANCH_OD),
                          ("Loop hose from the scan head (return)", hr, BRANCH_OD)):
        out.append((name, polyline_pipe(pts, od / 2, smooth=False), C["water"], "W30"))
        lengths[name] = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    return out, lengths


def context_parts():
    """The atomizer and its heat-exchanger cabinet as envelopes (estimates), the wall and the floor patch."""
    xv, zv = LAY["atomizer_valves_x"], LAY["valves_z"]
    wy = LAY["wall_y"]
    out = [("Atomizer (AMAZEMET rePowder): envelope, 1.5 x 1.0 x 2.0 m (estimate)",
            box(xv - 2600, xv - 1100, wy - 1100, wy - 100, FLOOR, FLOOR + 2000), C["env"], "atomizer"),
           ("Atomizer's heat-exchanger cabinet: envelope, 0.6 x 0.6 x 1.2 m (estimate)",
            box(xv - 800, xv - 200, wy - 700, wy - 100, FLOOR, FLOOR + 1200), C["envhx"], "atomizer")]
    # its plant-water hoses from the wall valves (the SOP's photo: braided lines to the building)
    for k in range(2):
        out.append((f"Atomizer's plant-water hose {k + 1} (existing)",
                    polyline_pipe([(xv + 150 + k * LAY["pitch"], wy - 60, zv), (xv + 150 + k * LAY["pitch"], wy - 60, zv - 200),
                                   (xv - 200, wy - 300 - 80 * k, zv - 200)], 12, smooth=False), C["red"], "atomizer"))
        out.append((f"Atomizer's chilled-water valve {k + 1} (existing)",
                    cyl(24, (xv + 150 + k * LAY["pitch"], wy - 60, zv + 40), "z", 70), C["valve"], "atomizer"))
    return out


def build():
    sk, ports = skid_parts()
    rt, lengths = route(ports)
    return sk, rt, context_parts(), ports, lengths


def write_route(lengths, ports):
    one_way = (lengths["supply"] + lengths["return"]) / 2 / 1000
    d = dict(primary_one_way_m=round(one_way, 2),
             supply_m=round(lengths["supply"] / 1000, 2), return_m=round(lengths["return"] / 1000, 2),
             loop_hoses_m={k: round(v / 1000, 2) for k, v in lengths.items() if k.startswith("Loop")},
             supply_points=lengths["supply_pts"], return_points=lengths["return_pts"],
             layout={k: (list(v) if isinstance(v, tuple) else v) for k, v in LAY.items()},
             floor_z=FLOOR, assumed=("CB 154's public floor plan places no equipment: the atomizer's position, the wall "
                                     "and the 2.3 m run are assumptions; change LAY and re-run"),
             skid_ports={k: [round(c, 1) for c in v] for k, v in ports.items()})
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "cooling-route.json").write_text(json.dumps(d, indent=1))
    return d


def to_assembly(rows, name):
    a = cq.Assembly(name=name)
    for i, (nm, sh, col, pid) in enumerate(rows):
        r, g, b = (int(col[k:k + 2], 16) / 255 for k in (1, 3, 5))
        a.add(sh, name="".join(ch if ch.isalnum() else "_" for ch in f"{pid}_{nm}")[:60] + f"_{i:03d}", color=cq.Color(r, g, b))
    return a


def render(sk, rt, ctx):
    import numpy as np
    import pyvista as pv
    import ft_model as M
    from PIL import Image
    from ft_render import caption, hex2rgb, tess, MAT
    pv.OFF_SCREEN = True
    img = HERE.parent / "img"
    machine = M.build("FT-0", monitoring=False)

    def scene(rows, extra=()):
        pl = pv.Plotter(off_screen=True, window_size=(1400, 900))
        pl.set_background("#ffffff")
        for nm, sh, col, _pid in rows:
            m = tess(sh, 1.0, 0.4)
            if m is not None:
                pl.add_mesh(m, color=hex2rgb(col), **MAT)
        for p in extra:
            m = tess(p.shape, 1.0, 0.5)
            if m is not None:
                pl.add_mesh(m, color=hex2rgb(p.color), opacity=min(1.0, p.opacity), **MAT)
        return pl

    keep = [p for p in machine if p.sub not in ("keepout",)]
    xv = LAY["atomizer_valves_x"]
    wall = ("Wall (assumed)", box(xv - 2800, 900, LAY["wall_y"], LAY["wall_y"] + 20, FLOOR, FLOOR + 2700), C["wall"], "")
    floor = ("Floor", box(xv - 2800, 900, -1400, LAY["wall_y"], FLOOR - 20, FLOOR), "#dfe3e6", "")
    # 1: the room view (the route from the atomizer)
    pl = scene(sk + rt + ctx + [wall, floor], keep)
    pl.camera_position = [(-1200, -9000, 3500), (-2600, 0, -200), (0, 0, 1)]
    pl.camera.zoom(1.05)
    a = pl.screenshot(return_img=True)
    pl.close()
    d = json.loads((HERE / "out" / "cooling-route.json").read_text())
    a = caption(a, f"Building chilled water to the fast track: {d['primary_one_way_m']:.1f} m each way from the atomizer's "
               f"valves (layout assumed)",
            "Gray: the atomizer and its heat-exchanger cabinet (envelopes, estimates). Black: insulated 3/4 in. PEX. "
            "Blue: the loop's hoses. Green: the skid's drip tray under the bench")
    Image.fromarray(a).save(img / "cad-cooling.png")
    # 2: the skid close-up
    near = [p for p in keep if p.shape.BoundingBox().xmin < 100 and "Argon" not in p.name]
    pl = scene(sk + rt, near)
    x0, y0 = LAY["skid"]
    pl.camera_position = [(x0 + 1500, y0 - 1300, FLOOR + 1100), (x0 + 480, y0 + 330, FLOOR + 260), (0, 0, 1)]
    a = pl.screenshot(return_img=True)
    pl.close()
    a = caption(a, "The cooling skid on its drip tray, under the laser",
            "Left to right: reservoir, pump and motor, filter, heat exchanger (insulated). Back panel: the building-side "
            "valve train, rotameters, flow switches, the PID controller")
    Image.fromarray(a).save(img / "cad-cooling-skid.png")
    print("rendered", img / "cad-cooling.png", img / "cad-cooling-skid.png")


if __name__ == "__main__":
    sk, rt, ctx, ports, lengths = build()
    d = write_route(lengths, ports)
    print(json.dumps({k: d[k] for k in ("primary_one_way_m", "supply_m", "return_m", "loop_hoses_m")}, indent=1))
    if "--no-export" not in sys.argv:
        to_assembly(sk + rt + ctx, "FT_cooling").export(str(HERE / "out" / "ft-cooling.step"))
        print("wrote", HERE / "out" / "ft-cooling.step")
    if "render" in sys.argv:
        render(sk, rt, ctx)
