"""Picture guides, in 3-D, for the measuring-sheet items that were unclear on the first visit (Audrey, Dec 29;
readings.md). Each one shows the whole machine from where a person would stand, with the part solid and the rest
see-through, and a close-up with the calipers or tape on the part.

    xvfb-run -a python robot/visit2_guides.py [centering_ring tower port ground latch]   # PNGs in robot/out/img/

  centering_ring_guide.png    item 4 now (Dec 24: 7): the centering ring inside the KF joint, as a section cut
  ultrasonic_tower_guide.png  item 14 now (Dec 24: 13): the ultrasonic tower on the side door, and its cable
  chamber_port_guide.png      item 15: a spare port on the chamber for a pressure switch (robot only)
  ground_guide.png            item F6: a ground point, and ohms from it to the atomizer's frame
  latch_guide.png             item F7: which latch (the furnace lid's), and the door's knobs

Rendered from scene3d.py's model: since 2026-12-31 the machine is byu-vcl's refined rePowder model (repowder_ref.py,
pinned to one commit), with this PR's hose loop and stay-out zone, and the KF joint's parts from the folder's CAD
(cad/parts.py, params.py). Parts the refined model has from the training videos (the furnace, latch, door, tower,
cable) are labeled estimated in each image.
The other unclear items have their own scripts: the KF clamp (kf_clamp_guide.py) and the spare KF parts
(kf_spares_guide.py). Dec 24 items 16 and 17 were the twist collar's only and are gone from the current sheet.
"""

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scene3d as S  # noqa: E402

M = S.M


# --------------------------------------------------------------------------------- 1. the centering ring
def centering_ring_guide():
    import dataclasses
    kf = S.P.JOINT
    ZM = S.DZ
    R_, K_, O_, G_ = S.RED_H, S.INK, S.ORANGE_H, S.GREEN_H
    parts = S.machine(cup=True)
    for p in parts:
        if p.key == "ring":
            p.meta = dict(p.meta, hi_color=S.HI)
    hide = ("walls", "wall_base", "walkway", "walkway_line", "tape670", "markA_line")
    # 1. where it is: the whole machine, the ring solid inside the see-through joint
    v1 = S.render(parts, ((-520, -1750, 1300), (-90, 40, 560), (0, 0, 1)), highlight=("ring",),
                  solid=("floor", "mat", "markA", "rails", "feet"), hide=hide,
                  ghost=dict(stock_cup=0.20, stock_flange=0.18, cone=0.3, cone_flange=0.2, side_port=0.4,
                             couplings=0.35, hoses=0.35, kf_clamp=0.15, oring=0.3, cabinet=0.12, chamber=0.16),
                  size=(900, 1340), view_angle=44)

    # 2 and 3. the joint cut open: the cone's flange, the ring and O-ring, the cup's flange and the clamp
    def joint(ring_kf, name):
        ring, oring = S.ring_meshes(ring_kf, 0.0, cut="quarter")
        clamp = [m for n, m, c in S.joint_parts(section=True) if n == "KF clamp"][0]
        cup = S.stock_parts(section=True)[0][1]
        return [S.Part("cone_flange", "cone's flange", S.cone_flange_section(), S.STEEL),
                S.Part("stock_flange", "cup's flange", cup, S.STEEL),
                S.Part("kf_clamp", "KF clamp", clamp, S.STEEL_DK),
                S.Part("ring", name, S.up(ring), S.HI),
                S.Part("oring", "O-ring", S.up(oring), S.FKM)]
    std = joint(kf, "centering ring")
    red = joint(dataclasses.replace(kf, ring_id=44.0), "reduced-bore ring")
    cam_j = ((240.0, -262.0, ZM + 118.0), (6.0, -6.0, ZM + 13.0), (0, 0, 1))
    jkw = dict(highlight=("ring",), solid=("cone_flange", "stock_flange", "oring"), ghost=dict(kf_clamp=0.32),
               size=(1000, 760), view_angle=13.5)
    v2 = S.render(std, cam_j, **jkw)
    v3 = S.render(red, cam_j, **jkw)

    # 4. the bore: the ring alone on a bench, cut in half, the small top jaws spread inside it
    zr = kf.ring_thk / 2 + kf.recess_depth                     # the ring's mid-height when it lies flat
    bench = S.box(-75, 75, -55, 60, -5, 0)
    ring_h, oring_h = S.ring_meshes(kf, zr, cut="half", free=True)
    rb = kf.ring_id / 2
    cal_b = S.calipers((-rb, 0.0, zr), (rb, 0.0, zr), side=(0, -1, 0), up_=(0, 0, -1), outside=False, scale=0.55)
    dim_b, mid_b = S.dim((-rb, -0.5, zr - 2.6), (rb, -0.5, zr - 2.6), (0, 0, 0), r=0.32)
    rp = [S.Part("bench", "bench", bench, (0.86, 0.85, 0.82), meta=dict(flat=True)),
          S.Part("ring", "centering ring", ring_h, S.HI), S.Part("oring", "O-ring", oring_h, S.FKM)]
    cam_b = ((20.0, -215.0, 52.0), (8.0, 4.0, 9.0), (0, 0, 1))
    v4 = S.render(rp, cam_b, highlight=("ring",), solid=("bench", "oring"),
                  extras=S.cal_extras(cal_b) + [(dim_b, S.DIM_RED, 1.0)], size=(1000, 760), view_angle=24)

    # 5. across the O-ring: the whole ring, the big jaws closed on the O-ring at its widest; and its thickness
    ring_w, oring_w = S.ring_meshes(kf, zr, cut=None, free=True)
    ro = kf.ring_od / 2 + kf.oring_cs
    cal_o = S.calipers((-ro, 0.0, zr), (ro, 0.0, zr), side=(0, 0, 1), up_=(0, -1, 0), scale=0.55,
                       jaw=0.55 * 40.0 + 14.0)
    dim_o, mid_o = S.dim((-ro, 0.0, zr), (ro, 0.0, zr), (0, 0, 9.0), r=0.35)
    rt0, rt1 = kf.ring_od / 2, ro
    dim_t, mid_t = S.dim(S.polar(rt0, -42, zr + kf.oring_cs / 2 + 0.3),
                         S.polar(rt1, -42, zr + kf.oring_cs / 2 + 0.3), (0, 0, 5.0), r=0.35)
    rw = [S.Part("bench", "bench", bench, (0.86, 0.85, 0.82), meta=dict(flat=True)),
          S.Part("ring", "centering ring", ring_w, S.STEEL_DK), S.Part("oring", "O-ring", oring_w, S.HI)]
    cam_o = ((40.0, -225.0, 185.0), (14.0, -12.0, 4.0), (0, 0, 1))
    v5 = S.render(rw, cam_o, highlight=("oring",), solid=("bench", "ring"),
                  extras=S.cal_extras(cal_o) + [(dim_o, S.DIM_RED, 1.0), (dim_t, S.DIM_RED, 1.0)],
                  size=(1000, 760), view_angle=24)

    fig = S.guide_figure("The centering ring: item 4 (item 7 on the Dec 24 sheet)",
                         "The metal ring, with an O-ring around it, between the cone's flange and the cup's flange, "
                         "inside the KF clamp. It seals the cup to the cone, and shows only when the cup is off. "
                         "The cup is off now: the ring is on the cone's flange or stored with the cup. Panels 1 to 3 "
                         "draw the cup on, to show where the ring sits.")
    r1 = [0.012, 0.045, 0.255, 0.80]
    r2, r3 = [0.278, 0.475, 0.245, 0.37], [0.532, 0.475, 0.245, 0.37]
    r4, r5 = [0.278, 0.045, 0.245, 0.37], [0.532, 0.045, 0.245, 0.37]
    S.panel_title(fig, r1, "1", "Where it is")
    S.panel_title(fig, r2, "2", "Inside the joint, cut open")
    S.panel_title(fig, r3, "3", "A reduced bore, if under 48.9")
    S.panel_title(fig, r4, "4", "Bore (cup off, ring out)")
    S.panel_title(fig, r5, "5", "Across the O-ring")
    axs = [fig.add_axes(r) for r in (r1, r2, r3, r4, r5)]
    S.show(axs[0], v1, crop=(120, 60, 900, 1340))
    for ax, v in zip(axs[1:], (v2, v3, v4, v5)):
        S.show(ax, v)
    a1, a2, a3, a4, a5 = axs
    S.ring_mark(a1, v1, (0, 0, ZM), r_px=34)
    S.callout(a1, v1, S.polar(40, -40, ZM), "the centering ring:\ninside the KF joint", (10, 1175), color=O_,
              fs=12.5, weight="bold")
    S.callout(a1, v1, (0, -60, ZM + 110), "the cone", (10, 600), color=K_, fs=11)
    S.callout(a1, v1, S.polar(60, -30, ZM - 150), "the cup\n(off now)", (600, 1090), color=K_, fs=11)
    S.callout(a1, v1, (0, 0, 2), "Mark A", (560, 1240), color=R_, fs=11)
    # 2
    S.callout(a2, v2, (25.4, 0.0, ZM + 1.0), "centering ring\n(the metal ring)", (20, 360), color=O_, fs=12,
              weight="bold")
    S.callout(a2, v2, (kf.ring_od / 2 + 3.0, 0.0, ZM), "O-ring", (760, 400), color=K_, fs=11.5)
    S.callout(a2, v2, (34.0, 0.0, ZM + 8.0), "cone's flange", (700, 120), color=K_, fs=11)
    S.callout(a2, v2, (34.0, 0.0, ZM - 8.0), "cup's flange", (720, 640), color=K_, fs=11)
    S.callout(a2, v2, S.polar(44.0, -90, ZM), "KF clamp (cut)", (60, 660), color=K_, fs=11)
    S.callout(a2, v2, (-10.0, 10.0, ZM + 30.0), "the bore: powder\nfalls through here", (40, 90), color=K_, fs=11)
    # 3
    S.callout(a3, v3, (22.0, 0.0, ZM + 4.0), "a ledge: the ring sticks\ninto the bore, and\nshot sits on it",
              (20, 110), color=R_, fs=11.5, weight="bold")
    S.callout(a3, v3, (25.4, 0.0, ZM - 1.0), "reduced-bore ring", (20, 560), color=O_, fs=11.5)
    # 4
    S.callout(a4, v4, mid_b, "bore: the small top jaws\nspread across the hole", (20, 80), color=R_, fs=11.5,
              weight="bold")
    S.callout(a4, v4, (-rb, 0.0, zr + 2.0), "jaw on the bore's wall", (20, 650), color=K_, fs=11)
    S.callout(a4, v4, (rb, 0.0, zr + 2.0), "and on the far wall", (985, 690), color=K_, fs=11, ha="right")
    S.callout(a4, v4, (kf.ring_od / 2 + 2.6, 0.0, zr + 1.0), "ring cut in half\nto show the jaws", (720, 470),
              color=K_, fs=10.5, tcolor=S.MUTED)
    # 5
    S.callout(a5, v5, mid_o, "across the O-ring:\nthe big jaws, at its widest", (20, 80), color=R_, fs=11.5,
              weight="bold")
    S.callout(a5, v5, mid_t, "O-ring thickness", (700, 150), color=R_, fs=11)
    S.callout(a5, v5, S.polar(kf.ring_od / 2 - 1.0, 240, zr + 3.5), "the metal ring", (20, 680), color=K_, fs=11)
    S.write_box(fig, [0.785, 0.045, 0.203, 0.80], [
        ("Calipers, to 0.1 mm.", {}),
        ("", {}),
        ("4a  Bore  ________ mm", dict(bold=True, size=12.5, color=R_)),
        ("Small top jaws across the hole. Rock them a little and keep the largest reading.", {}),
        ("4b  O-ring across  ______ mm", dict(bold=True, size=12.5, color=R_)),
        ("Big jaws, at its widest (KF-50: about 64).", {}),
        ("4c  O-ring thick  ______ mm", dict(bold=True, size=12.5, color=R_)),
        ("Without squeezing it (about 5.3).", {}),
        ("4d  Stamp  ________", dict(bold=True, size=12.5, color=R_)),
        ("On the metal ring, or \"none\". A second metal ring outside the O-ring? yes / no", {}),
        ("", {}),
        ("49.4 to 50.0: a standard ring.", dict(color=G_, bold=True)),
        ("Under 48.9: a reduced bore (panel 3). The parts list then buys a standard ring (catalog BOM line K8, "
         "$19). A photo suggested about 44.", dict(color=R_)),
        ("", {}),
        ("It may sit on the cone's flange, or be stored with the cup. Put it back the same way up. Film each "
         "reading with the calipers on it.", dict(color=S.MUTED, size=10.8)),
    ])
    S.footer(fig, "robot/visit2_guides.py with robot/scene3d.py. KF-50 sizes: params.py (Lesker, McMaster, A&N "
                  "drawings); the cone's flange and bore (48.88) by calipers, 2026-12-04 (cad/parts.py). The reduced "
                  "bore (44) is the photo's estimate, drawn only to show the ledge. The rest of the machine: "
                  f"see-through, byu-vcl's refined model ({S.RW.SHA[:7]}). Why it matters: robot/catalog/README.md, "
                  "the step at the KF joint.")
    for v in (v1, v2, v3, v4, v5):
        S.close(v)
    S.save_guide(fig, "centering_ring_guide.png")


# ------------------------------------------------------------------------------- 2. the ultrasonic tower
def tower_guide():
    R_, K_, G_, B_, P_ = S.RED_H, S.INK, S.GREEN_H, S.BLUE_H, S.PURPLE_H
    parts = S.machine(cup=False)
    for p in parts:
        if p.key == "tower":
            p.meta = dict(p.meta, hi_color=(0.55, 0.36, 0.72))
    import numpy as np
    tower = [p for p in parts if p.key == "tower"][0].mesh
    z_low = float(tower.bounds[4])                               # the tower's lowest point (the refined model's)
    (x1, z1), (x0, z0) = S.TOWER["door_end"], S.TOWER["out_end"]
    cab = [p for p in parts if p.key == "cable"][0].mesh         # the refined model's cable sags to 618 (read: 620)
    cable_low = tuple(np.asarray(cab.points)[int(np.argmin(np.asarray(cab.points)[:, 2]))])
    cable_far = tuple(np.asarray(cab.points)[int(np.argmax(np.asarray(cab.points)[:, 1]))])
    hide = ("walls", "wall_base", "walkway", "walkway_line", "tape670", "markA_line", "mat")
    gh = dict(chamber=0.16, door=0.30, door_knobs=0.45, furnace=0.14, lid=0.14, knob=0.3, latch=0.3, cabinet=0.08,
              hmi=0.08, switch=0.08, cone=0.18, cone_flange=0.2, couplings=0.15, hoses=0.15, side_port=0.2,
              handles=0.25)
    # 1. where it is: the whole machine from the front left, where a person would stand to see the door
    cam1 = ((-2350.0, -2150.0, 1650.0), (-470.0, 40.0, 640.0), (0, 0, 1))
    v1 = S.render(parts, cam1, highlight=("tower", "cable"), solid=("floor", "markA", "rails", "feet"), hide=hide,
                  ghost=gh, size=(900, 1340), view_angle=40)
    # 2. what to measure: tape on the floor from Mark A, a tape up to the outer end, the cable's low point (done)
    yt = -25.0
    t_left = S.tape((0.0, yt, 0.0), (x0, yt, 0.0), (0, 0, 1), case=False)
    t_up = S.tape((x0, -70.0, 0.0), (x0, -70.0, z0 + 40.0), (0, -1, 0), case=False)
    fb, _ = S.dim((x0, -170.0, 0.0), (x0, 170.0, 0.0), (0, 0, 0), r=2.2)
    m_low = S.arrow((x0 - 120.0, -70.0, z_low), (x0 - 12.0, -70.0, z_low), r=2.2)
    m_end = S.arrow((x0 - 120.0, -70.0, z0), (x0 - 12.0, -70.0, z0), r=2.2)
    d_cab, mid_cab = S.dim((cable_low[0], cable_low[1], 0.0), cable_low, (0, 0, 0), r=2.6)
    ex2 = (S.tape_extras(t_left) + S.tape_extras(t_up) +
           [(fb, S.BLUE_DIM, 1.0), (m_low, S.DIM_RED, 1.0), (m_end, S.DIM_RED, 1.0), (d_cab, (0.12, 0.48, 0.27), 1.0)])
    cam2 = ((-1650.0, -1500.0, 820.0), (-470.0, -10.0, 390.0), (0, 0, 1))
    v2 = S.render(parts, cam2, highlight=("tower", "cable"), solid=("floor", "markA", "rails", "feet"),
                  hide=hide + ("furnace", "lid", "knob", "latch", "hmi"), ghost=gh, extras=ex2, size=(1300, 1300),
                  view_angle=36)

    fig = S.guide_figure("The ultrasonic tower and its cable: item 14 (item 13 on the Dec 24 sheet)",
                         "The tower shakes the atomizing plate: a metal housing with the transducer inside, on the "
                         "side door on the chamber's left. A thick cable and an air hose run from it to the "
                         "generator. Its place and shape are estimated (photo E, the videos); only the cable's low "
                         "point, 620, is measured.")
    r1, r2 = [0.012, 0.045, 0.30, 0.80], [0.322, 0.045, 0.455, 0.80]
    S.panel_title(fig, r1, "1", "Where it is (estimated)")
    S.panel_title(fig, r2, "2", "What to measure (tape)")
    a1, a2 = fig.add_axes(r1), fig.add_axes(r2)
    S.show(a1, v1, crop=(40, 80, 900, 1340))
    S.show(a2, v2, crop=(0, 60, 1300, 1300))
    # 1
    mid_t = ((x0 + x1) / 2, -40.0, (z0 + z1) / 2)
    S.callout(a1, v1, mid_t, "ultrasonic tower\n(estimated)", (20, 520), color=P_, fs=13, weight="bold")
    S.callout(a1, v1, cable_far, "its cable\n(path estimated)", (20, 860), color=K_, fs=11.5)
    S.callout(a1, v1, (S.DOOR["x_out"] + 30, 0.0, 1060.0), "side door,\nhinged at the back", (20, 300), color=K_,
              fs=11)
    S.callout(a1, v1, S.DOOR["knob_pts"][0], "door knobs:\nnot the tower", (560, 150), color=S.MUTED, fs=10.5)
    S.callout(a1, v1, (0.0, 0.0, 2.0), "Mark A", (700, 1180), color=R_, fs=11)
    # 2
    S.callout(a2, v2, ((x0 - 30) / 2, yt, 0.0), "1  left of Mark A:\nalong the floor", (520, 1150), color=R_, fs=12,
              weight="bold")
    S.callout(a2, v2, (x0, -150.0, 0.0), "1  forward (-) or back (+)\nof Mark A's line", (20, 1150), color=B_,
              fs=11.5, weight="bold")
    S.callout(a2, v2, (x0 - 120.0, -70.0, z0), "1  outer end's height\n(its middle)", (195, 235), color=R_,
              fs=12, weight="bold")
    S.callout(a2, v2, (x0 - 120.0, -70.0, z_low), "2  its lowest point", (20, 560), color=R_, fs=12,
              weight="bold")
    S.callout(a2, v2, mid_cab, "3  cable: 620\n(done)", (300, 650), color=G_, fs=11.5)
    S.callout(a2, v2, cable_far, "3  where do the cable and the air hose\ngo? (back along the door,\npath "
              "estimated)", (20, 60), color=K_, fs=11.5)
    S.callout(a2, v2, (x0 + 10.0, -40.0, z0 + 25.0), "the outer end: the part\nfarthest from the door", (900, 200),
              color=P_, fs=11.5)
    S.callout(a2, v2, (0.0, 0.0, 2.0), "Mark A", (1150, 1000), color=R_, fs=11)
    S.write_box(fig, [0.785, 0.045, 0.203, 0.80], [
        ("Tape, mm", {}),
        ("", {}),
        ("1  Outer end", dict(bold=True, size=12.5, color=R_)),
        ("left of A ______", {}),
        ("forward (-) / back (+) ______", {}),
        ("height ______", {}),
        ("2  Lowest point  ______", dict(bold=True, size=12.5, color=R_)),
        ("3  Cable: 620 (done)", dict(bold=True, size=12.5, color=G_)),
        ("Where the cable and the air hose go: to which box, on which side.", {}),
        ("", {}),
        ("Photos from the front and from the left, with the tape in view.", {}),
        ("", {}),
        ("Don't touch the tower or pull on the cable: the transducer is very expensive (one slip: $5-10k). Hold "
         "the tape clear of it.", dict(color=R_)),
        ("", {}),
        ("Not the tower: the furnace on top, the door's two black knobs, the cone's handles, the control panel. "
         "Can't find it? Photograph the chamber's left side.", dict(color=S.MUTED, size=10.8)),
        ("Why: the arm will probably stand on the left, by the door, the tower and its cable.",
         dict(color=S.MUTED, size=10.8)),
    ])
    S.footer(fig, "robot/visit2_guides.py with robot/scene3d.py, on byu-vcl's refined model "
                  f"({S.RW.SHA[:7]}). Measured: Mark A, the floor, the rails and the cable's low point (Dec 29, "
                  "readings.md). From the training videos: the door and the tower (its housing, sloping down and out "
                  "at 45 deg, as in photo E); the cable's path is assumed. Rendered without the furnace in panel 2, "
                  "to show the tower.")
    for v in (v1, v2):
        S.close(v)
    S.save_guide(fig, "ultrasonic_tower_guide.png")


# --------------------------------------------------------------------------------- 3. a spare chamber port
def _port_examples():
    """Three kinds of spare port, in their own frame (the wall at y > 0, facing -y toward the viewer)."""
    import dataclasses
    import pyvista as pv
    import parts as PT
    wall = S.box(-75, 75, 0, 10, -45, 45)
    # a: a hex pipe plug in a threaded boss
    af = 22.0
    boss = S.cyl((0, 0, 0), (0, -12, 0), 15.0, res=48)
    hexp = pv.Cylinder(center=(0, -17, 0), direction=(0, -1, 0), radius=af / 2 / math.cos(math.radians(30)),
                       height=10.0, resolution=6, capping=True).rotate_y(30, point=(0, -17, 0), inplace=False)
    hexp = hexp.triangulate().compute_normals(auto_orient_normals=True)
    cal_a = S.calipers((-af / 2, -18.0, 0.0), (af / 2, -18.0, 0.0), side=(0, -1, 0), up_=(0, 0, 1), scale=0.45,
                       jaw=0.45 * 40.0 + 14.0)
    # b: a small KF port (KF-25 drawn) closed with a blank and a clamp
    kf = dataclasses.replace(S.P.KF50, name="KF-25", flange_od=40.0, tube_od=25.4, hub_od=30.0, lip=4.5,
                             ring_id=24.0, ring_od=28.0, ring_body_od=26.5, recess_d=27.0, recess_depth=1.5,
                             clamp_od=56.0, clamp_w=16.0)
    g = kf.ring_thk / 2
    port = S.cached("port_kf25_flange", lambda: PT.kf_flange(kf, -g, down=True, tube_len=24.0))
    blank = S.cached("port_kf25_blank", lambda: PT.kf_blank(kf, -g).mirror("XY"))
    clamp = S.cached("port_kf25_clamp", lambda: PT.kf_clamp(kf, 0.0, hinge_angle=90.0))
    ring = S.cached("port_kf25_ring", lambda: PT.kf_centring_ring(kf, 0.0)[0])
    # turn the port's axis (z) to point out of the wall at the viewer (-y), the tube's end on the wall (y = 0)
    shift = (0, 0, g + kf.lip + 24.0)
    kfb = [m.translate(shift, inplace=False).rotate_x(90, inplace=False) for m in (port, blank, clamp, ring)]
    t_y = -11.0                                  # on the tube, 11 mm out from the wall
    rt = kf.tube_od / 2
    cal_b = S.calipers((-rt, t_y, 0.0), (rt, t_y, 0.0), side=(0, -1, 0), up_=(0, 0, 1), scale=0.45,
                       jaw=0.45 * 40.0 + 30.0)
    # c: a capped branch on a line (a tee on a 1/2 in tube along x, its branch up)
    line = S.cyl((-75, -30, -20), (75, -30, -20), 6.35, res=48)
    branch = S.cyl((0, -30, -12), (0, -30, 12), 6.35, res=48)
    cap = S.cyl((0, -30, 10), (0, -30, 26), 8.4, res=6)
    tee = S.cyl((-13, -30, -20), (13, -30, -20), 8.0, res=48)
    cal_c = S.calipers((-6.35, -30.0, 4.0), (6.35, -30.0, 4.0), side=(0, -1, 0), up_=(0, 0, 1), scale=0.45,
                       jaw=0.45 * 40.0 + 6.0)
    return dict(wall=wall, a=(pv.merge([boss]), hexp, cal_a, af),
                b=(kfb, cal_b, kf), c=(pv.merge([line, tee]), branch, cap, cal_c))


def port_guide():
    R_, K_, O_ = S.RED_H, S.INK, S.ORANGE_H
    import pyvista as pv
    parts = S.machine(cup=False)
    ch = pv.merge([p.mesh for p in parts if p.key == "chamber"])
    hide = ("walls", "wall_base", "walkway", "walkway_line", "tape670", "markA_line", "chamber")
    gh = dict(cabinet=0.10, hmi=0.10, switch=0.10, furnace=0.22, lid=0.22, knob=0.3, latch=0.3, door=0.25,
              door_knobs=0.3, tower=0.25, cable=0.25, cone=0.15, couplings=0.15, hoses=0.15, handles=0.2,
              side_port=0.2, cone_flange=0.2, mat=0.0)
    cam1 = ((-1900.0, -2250.0, 2350.0), (-140.0, 60.0, 760.0), (0, 0, 1))
    v1 = S.render(parts, cam1, solid=("floor", "markA", "rails", "feet"), hide=hide, ghost=gh,
                  extras=[(ch, S.HI, 0.30, dict(edges=True))], size=(900, 1340), view_angle=40)
    ex = _port_examples()
    wall = ex["wall"]
    WALL = (0.80, 0.80, 0.78)
    cam = ((-70.0, -245.0, 80.0), (6.0, -20.0, 6.0), (0, 0, 1))
    boss, hexp, cal_a, af = ex["a"]
    va = S.render([S.Part("wall", "wall", wall, WALL), S.Part("boss", "boss", boss, S.STEEL),
                   S.Part("plug", "plug", hexp, S.HI)], cam, highlight=("plug",), solid=("wall", "boss"),
                  extras=S.cal_extras(cal_a), size=(800, 560), view_angle=30)
    kfb, cal_b, kf = ex["b"]
    vb = S.render([S.Part("wall", "wall", wall, WALL), S.Part("port", "port", kfb[0], S.HI),
                   S.Part("blank", "blank", kfb[1], S.STEEL), S.Part("clamp", "clamp", kfb[2], S.STEEL_DK)],
                  ((-185.0, -185.0, 115.0), (2.0, -16.0, 2.0), (0, 0, 1)), highlight=("port",), solid=("wall",),
                  ghost=dict(blank=0.22, clamp=0.22),
                  extras=S.cal_extras(cal_b), size=(800, 560), view_angle=30)
    line, branch, cap, cal_c = ex["c"]
    vc = S.render([S.Part("wall", "wall", wall, WALL), S.Part("line", "line", line, S.STEEL),
                   S.Part("branch", "branch", branch, S.HI), S.Part("cap", "cap", cap, S.STEEL_DK)], cam,
                  highlight=("branch",), solid=("wall", "line", "cap"), extras=S.cal_extras(cal_c), size=(800, 560),
                  view_angle=30)

    fig = S.guide_figure("A free chamber port for a pressure switch: item 15 (for the robot only)",
                         "Before the robot opens the cup, it has to know the chamber is vented. A small pressure "
                         "switch would tell it, and it needs a spare port: an opening into the chamber, or its vent "
                         "line, that is closed off and unused. Nobody has seen one yet. Look only.")
    r1 = [0.012, 0.045, 0.30, 0.80]
    ra, rb_, rc = [0.325, 0.62, 0.225, 0.225], [0.325, 0.333, 0.225, 0.225], [0.325, 0.045, 0.225, 0.225]
    S.panel_title(fig, r1, "1", "Where to look (none seen yet)")
    S.panel_title(fig, ra, "2", "A hex pipe plug")
    S.panel_title(fig, rb_, "3", "A small KF port, blanked")
    S.panel_title(fig, rc, "4", "A capped branch on a line")
    a1 = fig.add_axes(r1)
    S.show(a1, v1, crop=(30, 100, 900, 1340))
    axa, axb, axc = fig.add_axes(ra), fig.add_axes(rb_), fig.add_axes(rc)
    S.show(axa, va)
    S.show(axb, vb)
    S.show(axc, vc)
    # 1
    S.callout(a1, v1, (S.CH["x0"] + 2, -40.0, 950.0), "its left side\n(the door side)", (10, 420), color=O_, fs=11.5,
              weight="bold")
    S.callout(a1, v1, (-60.0, 40.0, S.CH["top"]), "its top, around\nthe furnace", (520, 150), color=O_, fs=11.5,
              weight="bold")
    S.callout(a1, v1, (S.CH["x1"] - 30, 60.0, 800.0), "its right side\nand the back, if\nyou can see them",
              (600, 700), color=O_, fs=11.5, weight="bold")
    S.callout(a1, v1, (-100.0, S.CH["y0"] + 2, 700.0), "the chamber\n(front and underside\nmeasured)", (10, 840),
              color=K_, fs=11)
    a1.text(10, 1215, "Also: where the argon, vacuum and vent lines join\nthe chamber, and along the vent line. "
            "They aren't\nin the model: their places are unknown.", fontsize=10.5, color=S.MUTED, va="top",
            bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.85))
    # 2-4
    S.callout(axa, va, (0.0, -22.5, af / 2 + 2), "hex: across the flats", (20, 520), color=R_, fs=11, weight="bold")
    S.callout(axb, vb, (-kf.tube_od / 2, -11.0, -4.0), "the tube behind it", (20, 520), color=R_, fs=11,
              weight="bold")
    S.callout(axb, vb, (-kf.clamp_od / 2 + 2, -30.0, 8.0), "blank and clamp\n(see-through)", (790, 465), color=K_,
              fs=10.5, ha="right")
    S.callout(axc, vc, (6.35, -30.0, 8.0), "the branch's OD", (20, 520), color=R_, fs=11, weight="bold")
    S.callout(axc, vc, (0.0, -30.0, 22.0), "cap", (780, 80), color=K_, fs=10.5, ha="right")
    for ax in (axa, axb, axc):
        ax.text(790, 548, "example", fontsize=9.5, color=S.MUTED, ha="right", va="bottom")
    S.write_box(fig, [0.565, 0.045, 0.423, 0.80], [
        ("For each one you find", dict(bold=True, size=13, color=R_)),
        ("1  Where: a photo with the tape in it.  ____________________________", {}),
        ("2  Kind: plug / KF blank / capped branch / other  ____________", {}),
        ("3  Size, with calipers: the hex across the flats, the flange's OD (or the tube behind it), or the "
         "branch's OD.  ________ mm", {}),
        ("", {}),
        ("None? Write \"none\": the switch can go on a tee in the vent line instead.", {}),
        ("", {}),
        ("Sizes", dict(bold=True, size=12.5)),
        ("KF flange OD 30: KF-16, 40: KF-25, 55: KF-40 (tube 19, 25 or 38). A hex plug's size varies by maker: "
         "send the reading, I'll work out the thread.", {}),
        ("", {}),
        ("Not a spare port", dict(bold=True, size=12.5)),
        ("Anything with a pipe, wire, gauge or valve already on it. The viewports, the door's seal, the lid's seal.",
         {}),
        ("", {}),
        ("Don't loosen, open or take off anything. Only look while the atomizer is idle.", dict(color=R_)),
        ("", {}),
        ("Why: the vented-chamber interlock, catalog BOM line KR1 (robot only; by hand the cup doesn't need it).",
         dict(color=S.MUTED, size=10.8)),
    ], width=62)
    S.footer(fig, "robot/visit2_guides.py with robot/scene3d.py. Panel 1: byu-vcl's refined model "
                  f"({S.RW.SHA[:7]}): the chamber's front and underside are measured (Dec 29), its D shape, its round "
                  "right end and the parts on it are from the training videos. The round end reaches 62 mm right of A in "
                  "that model; photo E puts it farther right (best fit 184, 95 to 235 by reference): not settled. "
                  "Panels 2 to 4: generic examples, not parts seen on the machine (the KF port is drawn as a KF-25).")
    for v in (v1, va, vb, vc):
        S.close(v)
    S.save_guide(fig, "chamber_port_guide.png")


# --------------------------------------------------------------------------------------------- 4. ground
COPPER, BRONZE, GREEN_W, YELLOW_M = (0.78, 0.45, 0.22), (0.72, 0.56, 0.25), (0.13, 0.55, 0.25), (0.96, 0.78, 0.12)


def _ground_kinds():
    """Three kinds of ground point side by side, each on a wall facing -y: a stud with a green-and-yellow wire, a
    copper ground bar with green wires, a ground clamp on a conduit. Returns [(key, mesh, color)]."""
    import pyvista as pv
    out = []
    # 1: a stud on a frame panel, a ring terminal and the wire
    out.append(("panel", S.box(-215, -85, 0, 6, -70, 70), (0.70, 0.72, 0.76)))
    out.append(("pt", pv.merge([S.cyl((-150, 0, 10), (-150, -20, 10), 4.0, res=24),
                                S.cyl((-150, -6, 10), (-150, -12, 10), 7.5, res=6)]), BRONZE))
    w1 = S.tube_path([(-150, -9, 10), (-150, -16, -8), (-146, -24, -40), (-140, -26, -75)], 3.0)
    out.append(("wire_g", w1, GREEN_W))
    out.append(("wire_y", S.tube_path([(-147.5, -9, 10), (-147.5, -16, -8), (-143.5, -24, -40), (-137.5, -26, -75)],
                                      1.2), YELLOW_M))
    # 2: a copper ground bar with screws and green wires, on a wall
    out.append(("wall2", S.box(-65, 65, 0, 6, -70, 70), (0.86, 0.86, 0.84)))
    out.append(("pt", S.box(-48, 48, -10, 0, -8, 8), COPPER))
    for x in (-33, -11, 11, 33):
        out.append(("screw", S.cyl((x, -10, 0), (x, -14, 0), 3.4, res=16), (0.45, 0.45, 0.47)))
        out.append(("wire_g", S.tube_path([(x, -12, -4), (x, -20, -30), (x + 4, -24, -75)], 2.6), GREEN_W))
    # 3: a clamp on a steel conduit
    out.append(("conduit", S.cyl((150, -16, -75), (150, -16, 75), 11.0, res=40), (0.72, 0.74, 0.76)))
    out.append(("pt", pv.merge([S.cyl((150, -16, -7), (150, -16, 7), 13.5, res=40),
                                S.box(158, 176, -34, -22, -7, 7)]), BRONZE))
    out.append(("wire_g", S.tube_path([(170, -30, 0), (178, -36, -30), (180, -38, -75)], 2.6), GREEN_W))
    return out


def ground_guide():
    import numpy as np
    import pyvista as pv
    R_, K_, B_, O_ = S.RED_H, S.INK, S.BLUE_H, S.ORANGE_H
    parts = S.machine(cup=False)
    ceil = 1603.0 + M["ceiling_over_top"]
    c = S.CAB
    # E3 and E4 (photo E): seen, but where along the cabinet's top isn't known: drawn at a guessed place. E3 is
    # compressed air going into the atomizer (Audrey, Dec 30): still drawn, so it isn't mistaken for a ground wire
    e3 = S.tube_path([(-120.0, 520.0, ceil), (-120.0, 520.0, c["z1"] + 160), (-140.0, 540.0, c["z1"] + 30),
                      (-140.0, 540.0, c["z1"])], 4.0)
    e4 = pv.merge([S.cyl((230.0, c["y1"] - 25, ceil), (230.0, c["y1"] - 25, c["z1"] + 60), 11.0, res=24),
                   S.cyl((230.0, c["y1"] - 25, c["z1"] + 60), (230.0, c["y1"] - 25, c["z1"]), 16.0, res=6)])
    top = S.box(c["x0"], c["x1"], c["y0"], c["y1"], c["z1"], c["z1"] + 3)
    hide = ("walls", "wall_base", "walkway", "walkway_line", "tape670", "markA_line", "mat")
    gh = dict(cabinet=0.22, hmi=0.15, switch=0.15, chamber=0.12, furnace=0.12, lid=0.12, knob=0.2, latch=0.2,
              door=0.15, door_knobs=0.2, tower=0.15, cable=0.15, cone=0.12, couplings=0.12, hoses=0.12, handles=0.15,
              side_port=0.15, cone_flange=0.15)
    ex1 = [(top, S.HI, 0.45, dict(edges=True)), (e3, COPPER, 1.0), (e4, (0.66, 0.68, 0.70), 1.0, dict(edges=True))]
    cam1 = ((1650.0, -2700.0, 2900.0), (-40.0, 260.0, 1250.0), (0, 0, 1))
    v1 = S.render(parts, cam1, solid=("floor", "markA", "rails", "feet"), hide=hide, ghost=gh, extras=ex1,
                  size=(900, 1340), view_angle=42)
    # 2. what a ground point looks like
    kinds = _ground_kinds()
    p2 = [S.Part(k, k, m, col) for k, m, col in kinds]
    cam2 = ((-10.0, -470.0, 170.0), (0.0, -10.0, -2.0), (0, 0, 1))
    v2 = S.render(p2, cam2, highlight=("pt",), solid=("panel", "wall2", "screw", "wire_g", "wire_y", "conduit"),
                  size=(1300, 640), view_angle=40)
    # 3. measuring it: the conduit's clamp on the left, a bare bolt on the frame on the right, the meter between
    frame = S.box(60, 230, 0, 8, -90, 90)
    bolt = pv.merge([S.cyl((150, 0, 20), (150, -7, 20), 9.0, res=6), S.cyl((150, 0, 20), (150, -2, 20), 12.0)])
    cond = S.cyl((-150, -16, -95), (-150, -16, 95), 11.0, res=40)
    clamp = pv.merge([S.cyl((-150, -16, -7), (-150, -16, 7), 13.5, res=40), S.box(-142, -124, -34, -22, -7, 7)])
    meter = S.box(-38, 38, -150, -120, -95, 15)
    screen = S.box(-28, 28, -151.5, -150, -15, 8)
    dial = S.cyl((0, -150, -50), (0, -156, -50), 16.0, res=40)
    tip1, tip2 = np.array([-133.0, -34.0, 2.0]), np.array([150.0, -7.5, 20.0])
    n1, b1 = S.probe(tip1, (0.55, 0.75, -0.35), length=80.0)
    n2, b2 = S.probe(tip2, (-0.45, 0.8, -0.4), length=80.0, color_body=(0.1, 0.1, 0.1))
    u1, u2 = S._unit((0.55, 0.75, -0.35)), S._unit((-0.45, 0.8, -0.4))
    e1_, e2_ = tip1 - u1 * 98.0, tip2 - u2 * 98.0
    lead1 = S.tube_path([e1_, e1_ + (-10, -40, -40), (-20, -150, -110), (-14, -150, -92)], 2.0)
    lead2 = S.tube_path([e2_, e2_ + (0, -40, -40), (20, -150, -110), (14, -150, -92)], 2.0)
    p3 = [S.Part("frame", "frame", frame, (0.30, 0.36, 0.62)), S.Part("bolt", "bolt", bolt, (0.75, 0.76, 0.78)),
          S.Part("conduit", "conduit", cond, (0.72, 0.74, 0.76)), S.Part("clamp", "clamp", clamp, BRONZE),
          S.Part("meter", "meter", meter, YELLOW_M), S.Part("screen", "screen", screen, (0.78, 0.90, 0.80)),
          S.Part("dial", "dial", dial, (0.2, 0.2, 0.2))]
    ex3 = [(n1, (0.8, 0.8, 0.8), 1.0), (b1, (0.80, 0.10, 0.10), 1.0), (n2, (0.8, 0.8, 0.8), 1.0),
           (b2, (0.12, 0.12, 0.12), 1.0), (lead1, (0.80, 0.10, 0.10), 1.0), (lead2, (0.12, 0.12, 0.12), 1.0)]
    cam3 = ((-60.0, -560.0, 210.0), (0.0, -60.0, -10.0), (0, 0, 1))
    v3 = S.render(p3, cam3, highlight=("bolt", "clamp"),
                  solid=("frame", "conduit", "meter", "screen", "dial"), extras=ex3, size=(1300, 640),
                  view_angle=36)

    fig = S.guide_figure("Ground: item F6",
                         "With metal powder around, nothing metal should hold a static charge: the arm's pedestal, "
                         "its pot stand and the cup's support will each get a wire to ground. So: where is the "
                         "nearest ground point, and is the atomizer's frame already connected to it?")
    r1 = [0.012, 0.045, 0.30, 0.80]
    r2, r3 = [0.325, 0.475, 0.455, 0.37], [0.325, 0.045, 0.455, 0.37]
    S.panel_title(fig, r1, "1", "Where to look")
    S.panel_title(fig, r2, "2", "What a ground point looks like")
    S.panel_title(fig, r3, "3", "Measuring it (atomizer off)")
    a1, a2, a3 = fig.add_axes(r1), fig.add_axes(r2), fig.add_axes(r3)
    S.show(a1, v1, crop=(30, 40, 900, 1340))
    S.show(a2, v2)
    S.show(a3, v3)
    # 1
    S.callout(a1, v1, (-120.0, 520.0, c["z1"] + 400), "E3: a thin copper line:\ncompressed air into\nthe atomizer "
              "(Dec 30),\nnot a ground\n(place guessed)", (10, 90), color=S.MUTED, fs=11)
    S.callout(a1, v1, (230.0, c["y1"] - 25, c["z1"] + 300), "E4: steel conduit:\nlook for a clamp\n(place guessed)",
              (560, 60), color=K_, fs=11)
    S.callout(a1, v1, (0.0, 300.0, c["z1"] + 2), "the blue cabinet's top:\nwhere E4 comes in", (10, 560),
              color=O_, fs=12, weight="bold")
    S.callout(a1, v1, (S.RAILS["right"][0], 300.0, S.RAILS["z"][1] - 10.0), "the frame: a bare,\n"
              "unpainted bolt", (600, 900), color=B_, fs=11.5, weight="bold")
    S.callout(a1, v1, (0.0, 0.0, 2.0), "Mark A", (560, 1190), color=R_, fs=11)
    # 2
    S.callout(a2, v2, (-150.0, -20.0, 10.0), "1  a stud with a green-\nand-yellow wire", (20, 60), color=K_, fs=11)
    S.callout(a2, v2, (0.0, -10.0, 8.0), "2  a copper bar with\ngreen wires (on a wall;\ndon't open panels)",
              (470, 60), color=K_, fs=11)
    S.callout(a2, v2, (163.0, -30.0, 7.0), "3  a clamp on a pipe\nor conduit", (1000, 60), color=K_, fs=11)
    a2.text(1290, 630, "examples", fontsize=9.5, color=S.MUTED, ha="right", va="bottom")
    # 3
    S.callout(a3, v3, tip1, "one probe on the ground\npoint's bare metal", (20, 60), color=K_, fs=11)
    S.callout(a3, v3, tip2, "the other on a bare,\nunpainted bolt of the frame", (1280, 60), color=B_, fs=11,
              ha="right")
    S.callout(a3, v3, (38.0, -140.0, -70.0), "the meter: ohms (Ω),\nthe lowest range", (1280, 560), color=K_, fs=11,
              ha="right")
    sx, sy = S.px(v3, (0.0, -152.0, -3.0))
    a3.text(sx, sy, "0.4 Ω", fontsize=10, fontweight="bold", ha="center", va="center", color="#1b3d22", zorder=22)
    S.write_box(fig, [0.785, 0.045, 0.203, 0.80], [
        ("Atomizer off. Meter on ohms (Ω), the lowest range.", {}),
        ("", {}),
        ("F6a  Where, which kind", dict(bold=True, size=12.5, color=R_)),
        ("________________________", {}),
        ("A photo, with the tape showing its distance from Mark A.", {}),
        ("F6b  Probes touching  ____ Ω", dict(bold=True, size=12.5, color=R_)),
        ("The leads: about 0.1 to 0.5.", {}),
        ("F6c  Point to frame  ____ Ω", dict(bold=True, size=12.5, color=R_)),
        ("Under 1 Ω: the frame is grounded. OL or a big number: not connected (worth knowing too).", {}),
        ("", {}),
        ("E3's copper line is compressed air (Audrey, Dec 30): not a ground point.", dict(color=S.MUTED)),
        ("", {}),
        ("Probes only on bare metal you can see. Never into an outlet, never inside an electrical panel.",
         dict(color=R_)),
        ("", {}),
        ("A stud like kind 1 on the atomizer is its bonding point: note where it is, even with nothing else "
         "nearby.", dict(color=S.MUTED, size=10.8)),
    ])
    S.footer(fig, "robot/visit2_guides.py with robot/scene3d.py. Why: robot/README.md, \"Grounding\" (static near "
                  "reactive powder). E3 and E4 are from photo E (photo_readings_2026-12-29.md); where they meet the "
                  "cabinet's top is guessed; E3 is compressed air (Dec 30). The cabinet's size: byu-vcl's refined "
                  f"model ({S.RW.SHA[:7]}), its front and underside measured. Panels 2 and 3: generic examples.")
    for v in (v1, v2, v3):
        S.close(v)
    S.save_guide(fig, "ground_guide.png")


# ---------------------------------------------------------------------------------------------- 5. latch
def latch_guide():
    import numpy as np
    R_, K_, G_, B_, O_ = S.RED_H, S.INK, S.GREEN_H, S.BLUE_H, S.ORANGE_H
    parts = S.machine(cup=False)
    for p in parts:
        if p.key in ("latch", "door_knobs"):
            p.meta = dict(p.meta, hi_color=S.HI)
    L, D = S.LATCH, S.DOOR
    top = np.array([L["x"], L["y"], L["top"]])                     # the lever's top, at its pin (from the videos)
    hide = ("walls", "wall_base", "walkway", "walkway_line", "tape670", "markA_line", "mat")
    gh = dict(cabinet=0.08, hmi=0.08, switch=0.08, chamber=0.14, furnace=0.20, lid=0.20, door=0.25, tower=0.15,
              cable=0.15, cone=0.15, couplings=0.12, hoses=0.12, handles=0.35, side_port=0.15, cone_flange=0.15)
    # 1. which latch: the whole machine from the front right, where a person stands to see it
    cam1 = ((1500.0, -2350.0, 2250.0), (-170.0, 20.0, 880.0), (0, 0, 1))
    v1 = S.render(parts, cam1, highlight=("latch",), solid=("floor", "markA", "rails", "feet", "knob"), hide=hide,
                  ghost=gh, size=(900, 1340), view_angle=40)
    # 2. the latch: a tape up from the floor to the lever's top, a plumb line down, a tape from Mark A to it
    plumb = S.cyl(top, (top[0], top[1], 0.0), 1.4, res=8)
    tq = (top[0] - 10.0, top[1] - 125.0)                              # the tape, held up in front of the latch
    t_up = S.tape((tq[0], tq[1], 0.0), (tq[0], tq[1], L["top"]), (0, -1, 0), case=False)
    t_x = S.tape((0.0, top[1], 0.0), (top[0], top[1], 0.0), (0, 0, 1), case=False)
    m_top = S.arrow((tq[0], tq[1], L["top"]), top + (2.0, -8.0, 0.0), r=2.2)
    pin = np.array(L["pin"])                                       # the lever turns about its pin, at the top
    end = np.array([L["x"], L["y"], L["bottom"]]) - pin            # its free end hangs below; it swings out and up
    arc = [pin + np.array([end[0] * math.cos(math.radians(a)) - end[2] * math.sin(math.radians(a)), 0.0,
                           end[0] * math.sin(math.radians(a)) + end[2] * math.cos(math.radians(a))]) + (0, -30.0, 0)
           for a in (10, 25, 40, 55)]
    swing = pv_merge([S.tube_path(arc, 2.4, n=40, sides=12),
                      S.arrow(arc[-1], arc[-1] + (arc[-1] - arc[-2]) * 0.5, r=2.4, head=16.0)])
    fb, _ = S.dim((top[0], -150.0, 0.0), (top[0], 90.0, 0.0), (0, 0, 0), r=2.2)
    ex2 = (S.tape_extras(t_up) + S.tape_extras(t_x) + [(plumb, (0.55, 0.12, 0.10), 0.9), (m_top, S.DIM_RED, 1.0),
                                                       (swing, (0.45, 0.20, 0.60), 1.0), (fb, S.BLUE_DIM, 1.0)])
    cam2 = ((900.0, -1450.0, 1300.0), (-150.0, -40.0, 700.0), (0, 0, 1))
    v2 = S.render(parts, cam2, highlight=("latch",), solid=("floor", "markA", "rails", "feet", "knob"), hide=hide,
                  ghost=gh, extras=ex2, size=(820, 1380), view_angle=44)
    # 3. the side door's two black knobs, on the chamber's left: their heights and where they are
    kx, ky = D["knob_pts"][0][0], D["knob_pts"][0][1]
    t_k = S.tape((kx - 110.0, D["y0"] - 40.0, 0.0), (kx - 110.0, D["y0"] - 40.0, D["knobs"][0]), (0, -1, 0),
                 case=False)
    mk = [S.arrow((kx - 110.0, D["y0"] - 40.0, z), (kx - 8.0, ky - 6.0, z), r=2.2) for z in D["knobs"]]
    cam3 = ((-1250.0, -1500.0, 950.0), (-420.0, -50.0, 520.0), (0, 0, 1))
    v3 = S.render(parts, cam3, highlight=("door_knobs",), solid=("floor", "markA", "rails", "feet"), hide=hide,
                  ghost=dict(gh, door=0.45), extras=S.tape_extras(t_k) + [(m, S.DIM_RED, 1.0) for m in mk],
                  size=(720, 1380), view_angle=44)

    fig = S.guide_figure("Which latch: item F7",
                         "F7's \"latch\" is the furnace lid's latch: the tall steel lever on the furnace's right "
                         "side, which pulls the lid down with a wire loop over a plate on the lid. Not the lid's knob, "
                         "the side door's black knobs or the cone's handles. Its place and shape are estimated.")
    r1, r2, r3 = [0.012, 0.045, 0.255, 0.80], [0.276, 0.045, 0.262, 0.80], [0.548, 0.045, 0.228, 0.80]
    S.panel_title(fig, r1, "1", "Which latch (estimated)")
    S.panel_title(fig, r2, "2", "The latch, lid shut")
    S.panel_title(fig, r3, "3", "The door's two knobs")
    a1, a2, a3 = fig.add_axes(r1), fig.add_axes(r2), fig.add_axes(r3)
    S.show(a1, v1, crop=(30, 60, 900, 1340))
    S.show(a2, v2)
    S.show(a3, v3)
    # 1
    S.callout(a1, v1, top + (8.0, 0.0, -40.0), "THIS ONE:\nthe lid's latch\n(estimated)", (500, 560), color=O_,
              fs=12, weight="bold")
    S.callout(a1, v1, np.array(S.KNOB) + (0, 0, 15.0), "the lid's knob:\ndone (1.4 m up)", (20, 200), color=G_,
              fs=11)
    S.callout(a1, v1, D["knob_pts"][0], "not this: the door's\nblack knobs (panel 3)", (20, 800), color=S.MUTED,
              fs=11)
    S.callout(a1, v1, (95.0, -131.0, 350.0), "not this: the cone's\nhandles (done)", (560, 990), color=S.MUTED,
              fs=11)
    S.callout(a1, v1, (0.0, 0.0, 2.0), "Mark A", (600, 1190), color=R_, fs=11)
    arm = S.RW.box("hmi_arm")                    # the touchscreen arm, as the refined model places it (videos)
    S.callout(a1, v1, (arm[0] + 3.0, arm[3] - 20.0, (arm[4] + arm[5]) / 2), "F7d: the touchscreen's\narm: where "
              "its wall\nplate is (Dec 30)", (885, 230), color=R_, fs=11, weight="bold", ha="right")
    # 2
    S.callout(a2, v2, (tq[0], tq[1], L["top"]), "1  height of the\nlever's top", (20, 40), color=R_, fs=12,
              weight="bold")
    S.callout(a2, v2, arc[2], "2  which way does\nit open? (look only)", (515, 270), color=S.PURPLE_H, fs=11.5)
    S.callout(a2, v2, (top[0] / 2, top[1], 0.0), "1  left (-) or right (+)\nof A, to where a plumb\nline from "
              "the top\nlands", (430, 700), color=R_, fs=11.5, weight="bold")
    S.callout(a2, v2, (top[0], -150.0, 0.0), "1  forward (-)\nor back (+)", (20, 1190), color=B_, fs=11.5,
              weight="bold")
    S.callout(a2, v2, (0.0, 0.0, 2.0), "Mark A", (650, 1330), color=R_, fs=11)
    # 3
    S.callout(a3, v3, D["knob_pts"][0], "3  upper knob: height,\nleft of and in front of A",
              (715, 100), color=R_, fs=11.5, weight="bold", ha="right")
    S.callout(a3, v3, D["knob_pts"][1], "3  lower knob:\nthe same", (715, 570), color=R_,
              fs=11.5, weight="bold", ha="right")
    S.callout(a3, v3, (D["x_out"] + 40, 0.0, D["z1"] - 20), "side door (hinged\nat the back)", (20, 30), color=K_,
              fs=11)
    S.write_box(fig, [0.785, 0.045, 0.203, 0.80], [
        ("Tape, mm. Look, don't open: the lid stays shut.", {}),
        ("", {}),
        ("F7a  The lever's top", dict(bold=True, size=12.5, color=R_)),
        ("height ______", {}),
        ("left (-) / right (+) of A ______", {}),
        ("forward (-) / back (+) ______", {}),
        ("F7b  Opens which way", dict(bold=True, size=12.5, color=R_)),
        ("front / back / out to the side; how far ______", {}),
        ("F7c  The door's knobs", dict(bold=True, size=12.5, color=R_)),
        ("heights ______ / ______", {}),
        ("left of A ______  in front ______", {}),
        ("F7d  The touchscreen arm's wall plate", dict(bold=True, size=12.5, color=R_)),
        ("right of A ______  back ______, to its pivots", {}),
        ("", {}),
        ("Photos: the latch from the front and from the right.", {}),
        ("", {}),
        ("Why: the arm should later work the lid's knob, this latch and the door as well as the cup. Their places "
         "decide where its base can go, within 400 mm of Mark A.", dict(color=S.MUTED, size=10.8)),
    ])
    S.footer(fig, "robot/visit2_guides.py with robot/scene3d.py, on byu-vcl's refined model "
                  f"({S.RW.SHA[:7]}). Measured Dec 29: Mark A, the floor, the lid's knob, the door's swing, the cone's "
                  "handles. From the training videos: the furnace, the latch (photo E shows a draw latch on the "
                  "furnace's right face), the door and its two swing bolts' knobs, the touchscreen's arm.")
    for v in (v1, v2, v3):
        S.close(v)
    S.save_guide(fig, "latch_guide.png")


def pv_merge(meshes):
    import pyvista as pv
    return pv.merge(meshes)


GUIDES = dict(centering_ring=lambda: centering_ring_guide(), tower=lambda: tower_guide(),
              port=lambda: port_guide(), ground=lambda: ground_guide(), latch=lambda: latch_guide())


def main(names=None):
    for n in names or GUIDES:
        GUIDES[n]()


if __name__ == "__main__":
    main(sys.argv[1:])
