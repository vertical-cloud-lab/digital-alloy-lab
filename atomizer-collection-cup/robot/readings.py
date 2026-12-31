"""The measurements taken at the machine, checked against what the design assumes.

    xvfb-run -a python robot/readings.py      # writes robot/readings.md and robot/out/img/measured_plan.png (3-D)

Each visit is a list of readings, as written on the sheet, with the item numbers of the sheet that was used and of
the current one (robot/measuring_sheet.py). The checks below turn them into what they change for the catalog cup
(robot/catalog/) and the fixed UR10e. Positions: x to the operator's right, y away from the operator (into the
machine), from Mark A, the floor under the cone's axis; heights above the floor unless marked.

Visit 1: Audrey Christiansen, Dec 29 (Provo time), on the Dec 24 printout (the twist collar's sheet, commit 4b624328),
annotated in blue and posted on PR 647 on 2026-12-30 UTC. Her photos came separately (atomizer_measurements.zip);
photo_readings_2026-12-29.md reads them, and what they settle is folded in below. Her answers to the questions
the photos left open came on 2026-12-30 (ANSWERS below): stay out of everything right of the couplings, from the
couplings down to the floor, and every height at Mark A is to the concrete. Her finished post of 2026-12-31 UTC
(Dec 30 in Provo) answers the rest: the rails' 460 and 205 are to their inside faces, remeasured 463 and 205; E3 is
compressed air; E6 is the touchscreen, installed, on a swing arm. It came with a photo of the hoses from the right
and 13 photos of the touchscreen's arm, read in photo_readings_2026-12-30.md.
"""

import json
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Arc, Circle, FancyArrowPatch, Polygon, Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "catalog"))
import params as P  # noqa: E402
import params_k as K  # noqa: E402
import params_r as R  # noqa: E402

OUT_MD = HERE / "readings.md"
OUT_IMG = HERE / "out" / "img" / "measured_plan.png"
GUIDES = "out/img/"

# ------------------------------------------------------------------------------------------- visit 1, Dec 29
# (Dec 24 item, current item, what, reading as written, what the design assumed)
VISIT1 = [
    ("2", "2", "Floor to the KF face (2a)", "246 mm (also on the sketch: \"distance from bottom of flange to floor\")",
     "240 (a photo: 244); the catalog cup fits down to 236"),
    ("2", "2", "Mat or edges near Mark A", "an antistatic mat, 8.86 mm thick, from Mark A forward the whole 600 mm",
     "nothing on the floor"),
    ("2", "2", "Floor flatness (2b)", "not measured: no feeler gauges", "flat to 5 mm"),
    ("1", "3", "Clear room in front, 30, 120 and 210 mm under the face",
     "400 mm at each depth: the walkway starts there, and it can't be narrowed", "about 160 (a photo)"),
    ("1", "3", "Width of the lane", "670 mm between the frame's feet", "-"),
    ("3", "1", "Water couplings", "65.97 mm from the axis to the coupling's closest edge, on the 0° line (right of "
     "Mark A); the pipes come close enough to the floor to treat that side as blocked down to it",
     "r 62 at 0°, down to 70 under the face"),
    ("4", "7", "Side port's angle", "0° (right), like the couplings", "not known; drawn about 140° (back left)"),
    ("5", "8", "The KF clamp", "unclear: asked for a picture", "26.4 wide"),
    ("6", "-", "Cone flange OD at 0°, 60°, 120°", "74.0, 73.71, 73.7 mm (and 73.71 on the sketch)",
     "75.89 (Gage, calipers, Dec 4); KF-50 is 75.0"),
    ("7", "4", "Centering ring", "unclear: asked for a picture", "bore 49.4-50; a photo suggests about 44"),
    ("8", "9", "Is the KF face level", "mostly level; no dial indicator, so assume level and repeatable",
     "level, ±2 mm"),
    ("9", "10", "The cone's swing-out path", "nothing to run into within a 111 mm circle centered on Mark A; the "
     "direction isn't given", "not known"),
    ("10", "11", "Chamber's front face; its underside", "120 mm ahead of the axis; 179 mm above the KF face",
     "120; 176"),
    ("10", "11", "Handles under the chamber", "they hang 90 mm below the underside, which is 240 mm wide; in use they "
     "need another 180 mm beyond its edges, left and right", "the cone's latches, to 104 under the underside"),
    ("11", "12", "Blue cabinet: front; underside", "148 mm behind the axis; 134 mm above the floor",
     "165 behind; 175 up"),
    ("12", "13", "Base rails", "left 460 mm, right 205 mm from the axis; top 134, bottom 92 mm above the floor; they "
     "end about 4 mm behind the axis", "-388 / +326; 110-175 up; 150 ahead"),
    ("13", "14", "Ultrasonic tower and its cable", "the cable's lowest point 620 mm; the rest unclear: asked for a "
     "picture", "\"left\" only"),
    ("14", "-", "Room for the lid station", "clear, but a stand there would sit on the mat: give it a base off the "
     "mat, or tie it to a wall, rather than balance it on the mat", "nothing there"),
    ("15", "15", "A free chamber port", "unclear: asked for a picture", "not known"),
    ("16", "-", "Mount behind the pot", "unclear: asked for a picture", "not known"),
    ("17", "-", "Mount for the locked sensor", "unclear: asked for a picture", "not known"),
    ("18", "5", "Spare KF parts in the cabinet", "unclear: asked for a picture", "not known"),
    ("F1", "F1", "Free floor for the arm's pedestal", "1050 mm in front is too far: it keeps people from walking to "
     "the rest of the room. Limit: 400 mm from Mark A", "1st choice 450 left, 1050 in front"),
    ("F2", "F2", "Walls", "behind: too many cords to use it (\"use distance to wall of enclosure from above\"); left "
     "3.685 m; right 1.73 m; no outlets in line with Mark A, but extension cords can be run round the machine", "-"),
    ("F3", "F3", "Ceiling", "the atomizer is 6.603 m tall (as written) and its top is about 1.14 m under the "
     "ceiling; some lights, but a large open space (ceiling photos referred to)", "the maker's envelope: 1.6 m tall"),
    ("F4", "F4", "The floor itself", "bare concrete, some cracks; avoid drilling holes in the floor as much as "
     "possible", "anchors assumed"),
    ("F5", "F5", "Power", "the nearest outlet: 1.15 m back, 1.1 m left, 0.4 m up", "-"),
    ("F6", "F6", "Ground", "unclear: \"not sure where this is\"", "-"),
    ("F7", "F7", "The furnace lid's knob", "98 cm above the chamber's underside, 7 cm back from it, 18 cm left of "
     "Mark A", "x -160, y -15, 1463 up"),
    ("F7", "F7", "Its latch", "unclear: there are latches in several places (the door's? the cone's?)", "-"),
    ("F7", "F7", "The chamber door", "the side door, hinged on its back edge, swings on a radius of about 30 cm",
     "on the left face, hinged at the back, 256 wide"),
    ("F7", "F7", "Touchscreen", "not installed yet", "-"),
    ("F7", "F7", "The big red switch", "about 0.97 m back, 1.2 m left, 0.51 m up", "-"),
]

# Her answers of Dec 30 to the photo questions (photo_readings_2026-12-29.md): (no., question, answer)
ANSWERS = [
    ("1", "A3, 70.145 mm: from the axis to what?", "the hose's closest edge, at a point off the tube's largest "
     "diameter: a step toward the 65.97, which is the number to use. Not needed"),
    ("2", "B1, 63 mm, arrow down: from the KF face to the coupling's bottom?", "yes; but stay out of that space "
     "entirely (\"too tight a space to be useful\")"),
    ("3", "B2 and B3, 33.64 and 20 mm: across or along?", "diameters; not needed"),
    ("4", "A1, 166 mm: to the hose's near or far side?", "the near side, so the loop's far leg spans 166-184 mm. "
     "Not needed: \"too messy an area\" to go to"),
    ("5", "Was the 246 mm to the concrete? Where does the mat start?", "yes: every height at Mark A is to the "
     "concrete; \"adjust for the mat accordingly\". Where the mat starts: still open"),
    ("6", "A photo of the hoses from the side or above", "the closer hose hangs in the plane through the axis (the "
     "0° line); the other is in the stay-out zone. The photo came with her finished post, \"in case we have to "
     "revisit it later\" ([`photo_readings_2026-12-30.md`](photo_readings_2026-12-30.md), photo F)"),
    ("7", "The rails' 460 and 205: inside faces or centers?", "inside faces; remeasured, about **463** and 205. The "
     "670 between the feet is a little more because of the soft feet"),
    ("8", "E3's copper line: ground or gas?", "**compressed air** into the atomizer: not a ground"),
    ("9", "E6: the touchscreen the sheet calls \"not yet installed\"?", "yes, it's the touchscreen, and it is "
     "installed; the note meant some camera screens that aren't. It's on a swing arm, so its distance from Mark A "
     "varies (13 photos of the arm: photos G-L)"),
]

# The readings as numbers (mm), for the checks and the plan
M = dict(
    face_to_floor=246.0, mat_t=8.86, walkway_y=-400.0, lane_w=670.0,
    coupling_r=65.97, coupling_deg=0.0, side_port_deg=0.0, flange_od=(74.0, 73.71, 73.7),
    chamber_front_y=-120.0, chamber_bot_above_face=179.0,
    handles_drop=90.0, underside_w=240.0, handles_swing=180.0,
    cabinet_front_y=148.0, cabinet_bot=134.0,
    # the rails' inside faces (Dec 30: 460 and 205 were to the inside faces; 463 remeasured); rail_w is estimated
    rail_left_in=-463.0, rail_right_in=205.0, rail_w=40.0, rail_top=134.0, rail_bot=92.0, rail_front_y=4.0,
    tower_cable_low=620.0,
    wall_left_x=-3685.0, wall_right_x=1730.0, ceiling_over_top=1140.0, height_as_written=6603.0,
    outlet=(-1100.0, 1150.0, 400.0), red_switch=(-1200.0, 970.0, 510.0),
    knob=dict(x=-180.0, y_back_of_front=70.0, above_underside=980.0),
    door_swing_r=300.0,
    # Dec 30: the stay-out zone is right of the coupling's closest edge, from the couplings down to the floor
    stay_out_x=65.97, coupling_bot_below_face=63.0, hose_near_x=166.0, hose_d=18.0,
    # Dec 30 photos G-L (photo_readings_2026-12-30.md): the touchscreen's swing arm, read off her tapes; heights are
    # above the tape's lower end in photo H (the floor, or the base rail: question back 8)
    hmi_plate_z=(1160.0, 1330.0), hmi_link1=200.0, hmi_link2=142.0, hmi_top_to_tilt=222.0, hmi_screen_h=300.0,
    hmi_screen_d=59.0, red_rotary_z=(990.0, 1070.0),
)
# the rails' centers, as scene3d.py draws them (a box rail_w wide on each center)
M["rail_left_x"] = M["rail_left_in"] - M["rail_w"] / 2      # -483
M["rail_right_x"] = M["rail_right_in"] + M["rail_w"] / 2    # 225


# ------------------------------------------------------------------------------------------------- checks
def _bracket_max_x(deg, r=None):
    """The clamp bracket's upright (a flat bar on edge, its thickness radial) at deg: its farthest point in +x."""
    S = K.SUPPORT
    r = S["bracket_r"] if r is None else r
    w, t = S["bracket"]
    a = math.radians(deg)
    return r * math.cos(a) + t / 2 * abs(math.cos(a)) + w / 2 * abs(math.sin(a))


def stay_out_reach():
    """How far right (+x) each part of the catalog cup and the robot's support reaches, against the stay-out zone's
    edge (Audrey, Dec 30: right of the coupling's closest edge, from the couplings to the floor). The same numbers as
    the CAD's bounding boxes (catalog/cad_k.py: 45.5, 60.0, 64.3, 80.0, 80.0)."""
    S = K.SUPPORT
    x = M["stay_out_x"]
    rows = [("adapter, spool, cap, gaskets", K.TC.flange_od / 2),
            ("both 3 in clamps, hinges on the right as drawn", K.CLAMP3["od"] / 2 + 4.0),   # the hinge's Ø8 pin block
            (f"support: clamp bracket (at {S['bracket_deg']:.0f}°)", _bracket_max_x(S["bracket_deg"])),
            ("support: post with the V stop", S["post_x"] + S["post"][0] / 2),
            ("support: slide plate", S["x1"])]
    return dict(rows=[(n, r, x - r) for n, r in rows], bracket60=_bracket_max_x(60.0), plate_cut=55.0)


def checks():
    c = {}
    # the cup's height: the face over the bare concrete, or over the mat if the mat runs under the cup
    for key, h in (("concrete", M["face_to_floor"]), ("mat", M["face_to_floor"] - M["mat_t"])):
        s = K.stack(h)
        c[key] = dict(face=h, cap=s["cap_bottom"], lowest=s["lowest"], plate=s["after_drop"],
                      max_L=K.max_cone_length(h))
    c["min_face"] = M["face_to_floor"] - (c["concrete"]["lowest"] - 8.0)     # 8 mm under the lower clamp
    # the couplings and hoses against the robot's support (catalog/params_k.SUPPORT)
    S = K.SUPPORT
    px = S["post"][0]
    c["post_x"] = (S["post_x"] - px / 2, S["post_x"] + px / 2)
    c["post_in_hoses"] = c["post_x"][1] - M["coupling_r"]
    c["plate_in_hoses"] = S["x1"] - M["coupling_r"]
    a = math.radians(S["bracket_deg"])
    c["bracket_xy"] = (S["bracket_r"] * math.cos(a), S["bracket_r"] * math.sin(a))
    c["band_gap"] = M["coupling_r"] - K.CLAMP3["od"] / 2
    c["reach"] = stay_out_reach()
    c["coupling_r_cad"] = R.MACHINE_DEC24["couplings"]["r_in"]
    c["coupling_halfw_cad"] = R.MACHINE_DEC24["couplings"]["y_half"]
    # the cabinet: how far back anything of the cup and support reaches (the bracket, the toggle's hinge at the back)
    back = max(c["bracket_xy"][1] + S["bracket"][0] / 2, K.CLAMP3["od"] / 2 + 14.0, S["half_w"])
    c["cabinet_gap"] = M["cabinet_front_y"] - back
    c["back_reach"] = back
    # the handles: their bottom above the KF face, against the model's cone latches
    c["handles_bottom"] = M["chamber_bot_above_face"] - M["handles_drop"]
    cl = R.ROOM_DEC24["cone_latches"][0]
    c["latch_bottom_cad"] = cl[0][2] - K.G
    c["handles_reach_x"] = M["underside_w"] / 2 + M["handles_swing"]
    # the walkway against the base study's candidates (robot/out/fixed_base.json)
    fb = json.loads((HERE / "out" / "fixed_base.json").read_text())
    rows = []
    for cand in fb["candidates"]:
        front = min(f[1][1] for f in cand["footprints"] if f[1])
        rows.append((cand["key"], cand["base_mm"][0], cand["base_mm"][1], front, front >= M["walkway_y"]))
    c["bases"] = rows
    c["recommended"] = fb["recommended"]
    # F3: the height as written, and as 1.603 m (the maker's envelope is 1.6 m)
    c["ceiling_if_1603"] = 1603.0 + M["ceiling_over_top"]
    # F7: the knob, in the machine frame, against the model (params_r.ROOM)
    face = M["face_to_floor"]
    kz = M["chamber_bot_above_face"] + M["knob"]["above_underside"]
    c["knob"] = dict(x=M["knob"]["x"], y=M["chamber_front_y"] + M["knob"]["y_back_of_front"], above_face=kz,
                     above_floor=face + kz)
    kx, ky, kzc = R.ROOM_DEC24["lid_knob"]
    c["knob_cad"] = dict(x=kx, y=ky, above_floor=kzc - K.G + P.Z_JOINT_FACE)
    return c


# ---------------------------------------------------------------------------------------------------- plan
RED, BLUE, GRAY, BRASS, GREEN = "#c0392b", "#1f5fa8", "#888888", "#a86a1c", "#1e8449"


def _lab(ax, xy, text, color="k", **kw):
    kw.setdefault("fontsize", 7.2)
    ax.text(*xy, text, color=color, **kw)


def plan(c):
    """out/img/measured_plan.png: the atomizer in 3-D from the CAD (scene3d.py) with the Dec 29 readings. Left, the
    room from the operator's side: Mark A, the 400 mm walkway line, the mat, the rails, the hoses and the open floor on
    the left (F1). Right, close up at Mark A from the front right: what each reading measured."""
    import scene3d as S
    plt = S.mpl()
    parts = S.machine(cup=False)                      # the cup was off on Dec 29 (photos A and D)
    pv = S.pv()
    wy = M["walkway_y"]
    sup = K.SUPPORT
    # what goes on the floor: the open floor to look at (F1), Dec 24's pick, the support plate's floor
    f1l, f1r = (-2050.0, -760.0, wy + 30, 650.0), (330.0, 1650.0, wy + 30, 650.0)
    fb = json.loads((HERE / "out" / "fixed_base.json").read_text())
    pick = next(cc for cc in fb["candidates"] if cc["key"] == fb["recommended"])
    xs = []
    for name, (x0, y0, x1, y1) in pick["footprints"]:
        if name:
            xs.append(pv.merge([S.ring_floor(x0, x1, y0, y1, z=S.MAT["t"] + 2, w=16),
                                S.bar_floor((x0, y0), (x1, y1), w=16, z=S.MAT["t"] + 2),
                                S.bar_floor((x0, y1), (x1, y0), w=16, z=S.MAT["t"] + 2)]))
    door_r = M["door_swing_r"]
    hx, hy = S.DOOR["hinge"]
    arc = pv.CircularArc(pointa=(hx, hy - door_r, 2), pointb=(hx - door_r, hy, 2), center=(hx, hy, 2),
                         resolution=40)
    room_x = [(S.ring_floor(*f1l, z=S.MAT["t"] + 2, w=22), S.hexc((0.12, 0.37, 0.66)), 1.0),
              (S.ring_floor(*f1r, z=S.MAT["t"] + 2, w=22), S.hexc((0.12, 0.37, 0.66)), 1.0),
              (S.box(f1l[0], f1l[1], f1l[2], f1l[3], 0.5, 1.5), (0.55, 0.70, 0.90), 0.45),
              (S.box(f1r[0], f1r[1], f1r[2], f1r[3], S.MAT["t"] + 0.5, S.MAT["t"] + 1.5), (0.55, 0.70, 0.90), 0.45),
              (arc.tube(radius=6), S.PURPLE, 1.0)]
    room_x += [(m, (0.78, 0.16, 0.13), 0.9) for m in xs]
    room_x.append((S.stay_out_zone(), (0.86, 0.13, 0.10), 0.32, dict(edges=True, ambient=0.6)))   # Dec 30
    cam = ((-1500, -3900, 2900), (-560, 60, 260), (0, 0, 1))
    solid = ("floor", "mat", "markA", "markA_line", "walkway", "walkway_line", "rails", "feet", "wall_base",
             "tape670")
    v1 = S.render(parts, cam, highlight=("hoses", "couplings"), solid=solid, hide=("walls",),
                  ghost=dict(cabinet=0.16, chamber=0.20, furnace=0.18, lid=0.18, door=0.30, tower=0.35, cable=0.45,
                             knob=0.6, door_knobs=0.4, hmi=0.25, switch=0.25, cone=0.3, cone_flange=0.5,
                             side_port=0.5,
                             handles=0.3, latch=0.4),
                  extras=room_x, size=(1500, 1000), view_angle=36)
    # close up at Mark A, from the front right
    plate = S.ring_floor(sup["x0"], 55.0, -sup["half_w"], sup["half_w"], z=1.5, w=7)
    dims = []
    cz = M["face_to_floor"] - 30
    d_cpl, m_cpl = S.dim((0, -60, 3), (M["coupling_r"], -60, 3), (0, 0, 0), r=1.6)
    d_rl, m_rl = S.dim((0, 20, 3), (M["rail_left_in"], 20, 3), (0, 0, 0), r=1.6)   # to its inside face (463, Dec 30)
    d_wk, m_wk = S.dim((-300, 0, 12), (-300, wy, 12), (0, 0, 0), r=1.6)
    d_cab, m_cab = S.dim((-330, 0, 3), (-330, M["cabinet_front_y"], 3), (0, 0, 0), r=1.6)
    d_face, m_face = S.dim((-62, 0, 0), (-62, 0, M["face_to_floor"]), (0, 0, 0), r=1.6)
    lines = [S.box(-62.5, -61.5, -0.5, 0.5, 0, 1)]
    for m in (d_cpl, d_rl, d_wk, d_cab, d_face):
        dims.append((m, S.hexc((0.75, 0.10, 0.10)), 1.0))
    guide = [S.cyl((0, 0, 3), (0, 0, M["face_to_floor"] - 2), 0.8, res=8)]       # the axis, A up to the face
    close_x = dims + [(plate, S.hexc((0.66, 0.42, 0.11)), 1.0), (pv.merge(guide), (0.2, 0.2, 0.2), 0.6),
                      (S.stay_out_zone(), (0.86, 0.13, 0.10), 0.30, dict(edges=True, ambient=0.6))]
    cam2 = ((620, -1350, 820), (-90, 10, 120), (0, 0, 1))
    v2 = S.render(parts, cam2, highlight=("hoses", "couplings", "side_port"),
                  solid=solid + ("cone_flange",),
                  ghost=dict(cabinet=0.22, chamber=0.25, cone=0.35, handles=0.35, furnace=0.0, lid=0.0, latch=0.0,
                             knob=0.0, door=0.0, door_knobs=0.0, tower=0.0, cable=0.0, hmi=0.0, switch=0.0),
                  hide=("walls", "wall_base"), extras=close_x, size=(1200, 1000), view_angle=33)

    fig = plt.figure(figsize=(17.0, 8.6))
    ax = fig.add_axes([0.0, 0.035, 0.555, 0.85])
    bx = fig.add_axes([0.56, 0.035, 0.44, 0.85])
    S.show(ax, v1, crop=(0, 30, 1500, 1000))
    S.show(bx, v2, crop=(40, 60, 1200, 1000))
    fig.text(0.01, 0.975, "The atomizer and the floor around it, measured Dec 29 (with Audrey's answers of Dec 30)",
             fontsize=19, fontweight="bold", va="top")
    fig.text(0.01, 0.935, f"3-D: byu-vcl's refined model ({S.RW.SHA[:7]}) with this PR's hose loop. Solid: what was "
             "measured; see-through: the rest of the machine. The cup is off. Distances in mm from Mark A, the floor "
             "under the cone's axis.", fontsize=11.5, va="top", color="#333")
    R_, B_, P_, K_ = "#b03024", "#1f5fa8", "#6c3483", "#222"
    # the room
    S.note(ax, v1, (-1500, wy - 10, 10), "walkway: nothing fixed in front of\nthis line, 400 mm ahead of A",
           (-40, 150), color=R_, fs=11.5, weight="bold")
    S.note(ax, v1, (0, 0, 2), "Mark A", (90, 95), color=R_, fs=12, weight="bold")
    S.callout(ax, v1, ((f1l[0] + f1l[1]) / 2, (f1l[2] + f1l[3]) / 2, 2),
              "F1 on the left: free floor for the arm's base?\nMeasure it, and what stands there: photo E\n"
              "shows a black unit and a vacuum on this side", (20, 120), color=B_, fs=11, weight="bold", ha="left")
    S.note(ax, v1, ((f1r[0] + f1r[1]) / 2, (f1r[2] + f1r[3]) / 2, 12), "F1 on the right", (0, -120),
           color=B_, fs=11, weight="bold")
    S.note(ax, v1, (900, -1000, 9), "mat, 8.86 mm\n(edges estimated)", (10, 0), color=K_, fs=10.5)
    S.note(ax, v1, (S.STAY_OUT["x1"], S.STAY_OUT["y0"], S.STAY_OUT["z1"] / 2), "stay-out zone (Dec 30)", (190, -70),
           color=R_, fs=10.5, weight="bold")
    S.note(ax, v1, (hx - 212, hy - 212, 2), "the side door\nswings ~300", (-140, 40), color=P_, fs=10.5)
    S.callout(ax, v1, (S.TOWER["out_end"][0], 0, S.TOWER["out_end"][1]), "ultrasonic tower\n(estimated)", (690, 225),
              color=P_, fs=10.5, ha="right")
    xs0 = next(fp for nm, fp in pick["footprints"] if nm)
    S.note(ax, v1, ((xs0[0] + xs0[2]) / 2, xs0[1], 10), "Dec 24's arm base, 1050 out:\nruled out by the walkway",
           (40, 75), color=R_, fs=10.5)
    S.note(ax, v1, (-2600, -900, 2), "left wall: 3.685 m from A,\noff to the left", (40, 40), color=K_, fs=10,
           ha="left", leader=False)
    S.note(ax, v1, (M["wall_right_x"], 600, 160), "right wall, 1.73 m", (-60, -60), color=K_, fs=10)
    # the close-up
    for (m, t, d, col) in ((m_wk, "400 to the walkway", (-150, 10), R_), (m_cpl, "66 to the coupling", (150, 40), R_),
                           (m_rl, "463 to the left rail", (-60, 45), R_), (m_cab, "148 to the cabinet", (-150, -10), R_),
                           (m_face, "246: floor to KF face", (-170, -95), R_)):
        S.note(bx, v2, m, t, d, color=col, fs=11, weight="bold")
    S.note(bx, v2, (sum(S.RAILS["left"]) / 2, S.RAILS["y0"], S.RAILS["z"][1]), "the rails end 4 behind A", (-60, -80),
           color=B_, fs=10.5)
    S.note(bx, v2, (40, 0, M["face_to_floor"] + 20), "side port, at 0°", (110, -60), color=K_, fs=10.5)
    S.note(bx, v2, (S.COUPLING["x"], 0, 230), "coupling", (110, -10), color=K_, fs=10.5)
    S.note(bx, v2, (S.STAY_OUT["x1"], S.STAY_OUT["y0"], 200), "stay-out zone (Dec 30): right of 66,\nfrom the "
           "couplings down to the floor;\nboth hoses are in it", (90, 70), color=R_, fs=10.5, weight="bold")
    S.note(bx, v2, (sup["x0"], 0, 2), "the robot support's floor,\ncut back to 55", (-40, 120), color="#8a5a12",
           fs=10.5)
    S.note(bx, v2, (350, -330, 9), "mat (edge estimated)", (60, 40), color=K_, fs=10.5)
    S.note(bx, v2, (0, -95, 1), "Mark A", (-20, 175), color=R_, fs=12, weight="bold")
    fig.text(0.01, 0.012, "robot/readings.py with robot/scene3d.py. Measured Dec 29: the walkway, Mark A, the couplings, "
             "the hose loop, the side port's angle, the chamber's front, the cabinet, the rails, the walls, the door's "
             "swing. Dec 30: heights are to the concrete; the stay-out zone (red).\nEstimated: the machine above the "
             "chamber's underside, the hoses' path, the mat's edges, the tower. The left wall (3.685 m) is beyond the "
             "picture.", fontsize=9, color="#555", va="bottom")
    OUT_IMG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_IMG, dpi=125, facecolor="white")
    plt.close(fig)
    S.close(v1)
    S.close(v2)


# ------------------------------------------------------------------------------------------------ write-up
def write_md(c):
    cc, cm = c["concrete"], c["mat"]
    k, kc = c["knob"], c["knob_cad"]
    inside = [r for r in c["bases"] if r[4]]
    L = []
    w = L.append
    w("# Measurements at the machine\n")
    w("Written by `robot/readings.py` from the readings on the measuring sheet, checked against the catalog cup "
      "(`catalog/`) and the fixed UR10e. Positions are from Mark A (the floor under the cone's axis): x to the "
      "operator's right, y back into the machine; heights above the floor unless marked.\n")
    w("## Visit 1: Audrey Christiansen, Dec 29, on the Dec 24 printout\n")
    w("The printout was the twist collar's sheet (commit 4b624328), so its item numbers differ from the current "
      "sheet's; both are given. Her photos, posted separately, are read in "
      "[`photo_readings_2026-12-29.md`](photo_readings_2026-12-29.md); what they settle is folded in here, with "
      "her answers of Dec 30 to the questions they left open ([below](#her-answers-dec-30)).\n")
    w("![measured plan](out/img/measured_plan.png)\n")
    w("### What changes\n")
    w(f"1. **The walkway: nothing fixed may stand more than 400 mm in front of Mark A.** The arm's pedestal planned "
      f"1050 mm out (`{c['recommended']}`) is ruled out. None of the 11 bases in the study fits inside the line: "
      f"the nearest, `left` and `right`, reach {-max(r[3] for r in c['bases'] if r[0] in ('left', 'right')):.0f}-"
      f"{-min(r[3] for r in c['bases'] if r[0] in ('left', 'right')):.0f} mm out with their pot stands. "
      + (f"Inside the line: {', '.join(r[0] for r in inside)}. " if inside else "") +
      "The base needs a new study. Beside the atomizer on the left looks likeliest: the pot already slides out to "
      "the left, and the right side is out of bounds (change 4). It needs the free floor there measured (F1 again), and a "
      "pedestal held by ballast or a frame, since the floor shouldn't be drilled (F4). By hand nothing changes: the "
      "pot slides about 170 mm forward, inside the 400.\n")
    w(f"2. **The cup still fits: {cc['cap']:.1f} mm under the cap, {cc['lowest']:.1f} mm under the lower clamp.** "
      f"The KF face is 246 mm above the concrete: every height Audrey took at Mark A is to the concrete (her answer "
      f"of Dec 30), and the photos show Mark A on bare concrete. The cup needs 8 mm under the lower clamp (the 3 mm "
      f"drop plus 5 for the floor), so it fits from a {c['min_face']:.0f} mm face height up. The longest adapter that "
      f"would still fit is {cc['max_L']:.0f} mm; the one we'd buy is 107.88. **Adjusting for the mat:** where the "
      f"8.86 mm mat lies, the floor is that much higher, which leaves {cm['cap']:.1f} mm under the cap and "
      f"{cm['lowest']:.1f} mm under the lower clamp. By hand, the pot comes down until its lower clamp sits on the "
      f"concrete, {cc['lowest']:.0f} mm down; as it comes forward, lift it over the mat's edge rather than push it "
      f"into the edge.\n")
    w(f"3. **The robot's support plate stands on the concrete, clear of the mat.** Its top must be 3 mm under the "
      f"lower clamp: a plate {cc['plate']:.1f} mm thick on the concrete. A plate partly on the mat would rock and "
      f"sink (on the mat it would have to be {cm['plate']:.1f} mm), so it must stop short of the mat's edge, or the "
      "mat be trimmed. It reaches 225 mm left of the axis and 76 mm forward; where the mat starts is still open "
      "(question 1). To hold it without drilling (F4), tie it to the left rail. The 3/8 in (9.5 mm) UHMW sheet in "
      "the BOM is too thin for 15.1 mm: it needs 5/8 in faced down, or a shim.\n")
    rc = c["reach"]
    w(f"4. **Stay out of everything right of the couplings, from the couplings down to the floor (Audrey, Dec 30).** "
      f"The zone starts at the coupling's closest edge, {M['stay_out_x']:.0f} mm right of the axis on the 0° line. "
      "Both hoses are in it: the closer one hangs in the plane through the axis, the other behind it. It is too "
      "tight and too messy to use, so the couplings' bottom (63 mm under the face) and the hose loop (166-184 mm "
      "out) don't matter any more. Each part's reach to the right (+x), against the zone's edge at 65.97 mm:")
    for n, r, gap in rc["rows"]:
        w(f"   - {n}: x {r:.1f}, " + (f"{gap:.1f} mm clear" if gap > 0 else f"**{-gap:.1f} mm in**"))
    w("")
    w(f"   The cup is clear. Point the lower clamp's wing nut to the front, so its hinge goes to the back instead "
      f"of 6 mm from the zone. The support isn't clear yet: put the V stop on the clamp bracket's upright, cut the "
      f"plate back to about x {rc['plate_cut']:.0f} ({M['stay_out_x'] - rc['plate_cut']:.0f} mm clear), and turn the "
      f"bracket from {K.SUPPORT['bracket_deg']:.0f}° to about 60° (x {rc['bracket60']:.0f}, "
      f"{M['stay_out_x'] - rc['bracket60']:.0f} mm clear). The clamps' bands clear the coupling by "
      f"{c['band_gap']:.0f} mm, and nothing of the cup turns toward 0°: the toggle's lever is at the front left and "
      "its free half swings left. No arm base, reach or stand can come in from the right, so the arm works from the "
      "left or the front.\n")
    w("5. **The side port is at 0°, with the couplings.** The KF clamp's wing nut already points the other way "
      "(left, 180°) in the design, and the whole left side stays free for the arm.\n")
    w(f"6. **More room than assumed in front and on the left.** The base rails end about 4 mm behind the axis "
      f"(not 150 mm in front), and the left one's inside face is {-M['rail_left_in']:.0f} mm out (not 388; "
      f"Dec 30: the 460 and 205 were to the inside faces, and 463 is remeasured). The chamber's front is where the "
      f"model put it (120 mm ahead), and its underside is 3 mm higher (179). The blue cabinet is 17 mm closer (148 "
      f"behind), but nothing of the cup or support reaches past y {c['back_reach']:.0f}, which leaves "
      f"{c['cabinet_gap']:.0f} mm. The handles under the chamber come down to {c['handles_bottom']:.0f} mm above "
      f"the KF face, higher than the model's cone latches ({c['latch_bottom_cad']:.0f}), so the arm checks were "
      f"on the safe side. When a person uses them they sweep out to about ±{c['handles_reach_x']:.0f} mm, above "
      "the KF face; nothing fixed stands there, and the arm must keep out while they're used.\n")
    w(f"7. **The model is about 58 mm high near the top too.** The lid knob is {k['above_floor']:.0f} mm above the "
      f"floor by your reading (179 + 980 above the KF face, 246 up), {-k['x']:.0f} mm left; the model has it "
      f"{kc['above_floor']:.0f} mm up and {-kc['x']:.0f} left. That fits the model's known 56 mm offset at the "
      "cone.\n")
    p1, p2 = M["hmi_plate_z"]
    reach = M["hmi_link1"] + M["hmi_link2"]
    w(f"8. **The touchscreen is installed, on a swing arm (Dec 30).** E6 is the atomizer's touchscreen; the \"not "
      "installed yet\" note meant some camera screens. It hangs on a two-link arm (a full-motion monitor mount) "
      "bolted to the blue cabinet beside the chamber's round right end, with the red rotary switch on its yellow "
      f"plate just below. From her tapes ([photos G-L](photo_readings_2026-12-30.md)): the wall plate spans about "
      f"{p1 / 1000:.2f}-{p2 / 1000:.2f} m up (above the tape's lower end: question back 8); the first link (two "
      f"parallel bars) is about {M['hmi_link1']:.0f} mm between pivots and the second about "
      f"{round(M['hmi_link2'], -1):.0f}, so the screen's head swings up to about {round(reach, -1):.0f} mm from the "
      f"wall plate's pivots; the screen is about {M['hmi_screen_h']:.0f} mm tall and "
      f"{M['hmi_screen_d']:.0f} deep, its tilt pivot {M['hmi_top_to_tilt']:.0f} mm below its top edge. So there "
      "is no one distance from Mark A: the screen can be swung toward whatever presses it. The Dec 24 arm study "
      "drew it fixed on the far side and couldn't reach it; the new base study (waiting on F1) should take the "
      "screen's swing into account. Still needed: where the wall plate is from Mark A (added to F7).\n")
    w("9. **E3 is compressed air, not a ground (Dec 30).** The copper line into the cabinet's top is the "
      "atomizer's air supply, so it isn't a ground point. F6 starts with the steel conduit (E4), or a ground stud "
      "on the atomizer itself.\n")
    w("### Every reading\n")
    w("| Dec 24 item | Current item | What | Reading | The design assumed |")
    w("|---|---|---|---|---|")
    for d24, now, what, reading, cad in VISIT1:
        w(f"| {d24} | {now} | {what} | {reading} | {cad} |")
    w("")
    w("Dec 24 items 6, 14, 16 and 17 were only for the twist collar and aren't on the current sheet. The cone "
      "flange's OD (74.0, 73.71, 73.7) is round to 0.3 mm and a KF-50 either way; it is 2 mm under Gage's 75.89 "
      "of Dec 4, perhaps a chord rather than a full diameter. Nothing in the catalog cup depends on it.\n")
    w("Corrected since, by her answers of Dec 30: the rails' 460 and 205 are to their inside faces (463 remeasured), "
      "and the touchscreen is installed (\"not installed yet\" meant some camera screens).\n")
    w("### Her answers, Dec 30\n")
    w("To the questions about her photos ([`photo_readings_2026-12-29.md`](photo_readings_2026-12-29.md#questions-"
      "for-audrey), where they're quoted). In short: the numbers to use for the hoses are the 65.97 mm and "
      "\"blocked to the floor\"; the rest were steps toward them, or are for a place we won't go. Her finished "
      "post (late on Dec 30, Provo time) answers 7-9 too, and adds a photo of the hoses from the right and 13 photos "
      "of the touchscreen's arm, read in [`photo_readings_2026-12-30.md`](photo_readings_2026-12-30.md).\n")
    w("| Photo question | Asked | Answer |")
    w("|---|---|---|")
    for n, q, a in ANSWERS:
        w(f"| {n} | {q} | {a} |")
    w("")
    w("### Questions back\n")
    w("1. Where does the mat start: how far in front of Mark A, straight ahead and 225 mm to the left? (Its first "
      "half, whether the 246 mm was to the concrete, is answered: yes.)")
    w(f"2. F3: the atomizer's height is written as 6.603 m. The maker's envelope is 1.6 m, so is it 1.603 m? Then "
      f"the ceiling is about {c['ceiling_if_1603'] / 1000:.2f} m up, which the block courses in the ceiling photo "
      f"agree with (about 2.6-2.7 m).")
    w("3. F2: \"use distance to wall of enclosure from above\": which distance is that?")
    w("4. F7: the knob is \"7 cm back from underside of chamber\": back from the chamber's front face? (Taken that "
      "way here.)")
    w("5. Does the cone swing out at all? If it never moves, skip item 10 and the repeatability half of item 9.")
    w("6. The photo questions in [`photo_readings_2026-12-29.md`](photo_readings_2026-12-29.md#questions-for-"
      "audrey): all nine are answered (above).")
    w(f"7. The big red switch on the Dec 29 sheet (about 1.2 m left, 0.97 m back, 0.51 m up): is it a different "
      f"switch from the red rotary switch under the touchscreen? That one is on the right of the chamber, about "
      f"{M['red_rotary_z'][0] / 1000:.2f}-{M['red_rotary_z'][1] / 1000:.2f} m up (photos G and H).")
    w("8. Photo H (8214): does the tape start on the floor, or on the base rail? The heights of the touchscreen's "
      "wall plate and the red switch are read from it.\n")
    w("### Still to measure, with picture guides\n")
    w("All of this, with the questions above, is on a two-page sheet for the next visit: "
      "[`measuring_sheet_visit2.pdf`](measuring_sheet_visit2.pdf) (`measuring_sheet_visit2.py`). Item 1, the hoses, "
      "is done: her answers of Dec 30 replace the photo it asked for.\n")
    w("| Current item | Dec 24 item | What's left | Guide |")
    w("|---|---|---|---|")
    rows = [
        ("2", "2", "where the mat starts (question 1); flatness: drill bits under the level will do as gauges", ""),
        ("3", "1", "the floor to the left and right of the cone, out to the rails: anything on it besides the mat?",
         ""),
        ("4", "7", "the centering ring: the cup is off now (Dec 30), and the ring may be stored with it",
         "centering_ring_guide.png"),
        ("5", "18", "spare KF parts in the cabinet", "kf_spares_guide.png"),
        ("6", "-", "how to tie the support down without drilling: a photo of the left rail's front end", ""),
        ("7", "4", "how far the side port sticks out", "kf_clamp_guide.png (top)"),
        ("8", "5", "the KF clamp: stamp, two widths (with the cup off, it may be stored with the cup)",
         "kf_clamp_guide.png"),
        ("10", "9", "whether the cone swings out (question 5)", ""),
        ("14", "13", "the ultrasonic tower and its cable", "ultrasonic_tower_guide.png"),
        ("15", "15", "a free chamber port for a pressure switch (robot only)", "chamber_port_guide.png"),
        ("16", "-", "room for the toggle to open, left of the cone", ""),
        ("17", "-", "the melt rate, from a run log (at a desk)", ""),
        ("F1", "F1", "free floor beside the atomizer, inside the 400 mm line (left first)", "the plan above"),
        ("F6", "F6", "a ground point (E4's conduit first: E3 is compressed air), and ohms to the frame",
         "ground_guide.png"),
        ("F7", "F7", "the furnace lid's latch; where the touchscreen arm's wall plate is from Mark A (photos G-L give "
         "its height)", "latch_guide.png"),
    ]
    for now, d24, what, guide in rows:
        g = f"[`{guide.split()[0]}`]({GUIDES}{guide.split()[0]})" + (" " + " ".join(guide.split()[1:]) if " " in
                                                                    guide else "") if guide.endswith(
            (".png", "(top)")) else guide
        w(f"| {now} | {d24} | {what} | {g} |")
    w("")
    OUT_MD.write_text("\n".join(L) + "\n")


def main():
    c = checks()
    plan(c)
    write_md(c)
    cc, cm = c["concrete"], c["mat"]
    print(f"face 246 on concrete: cap {cc['cap']:.1f}, lower clamp {cc['lowest']:.1f}, plate {cc['plate']:.1f}")
    print(f"face {cm['face']:.2f} on the mat: cap {cm['cap']:.1f}, lower clamp {cm['lowest']:.1f}, plate "
          f"{cm['plate']:.1f}; min face {c['min_face']:.1f}")
    print(f"post x {c['post_x']}, {c['post_in_hoses']:.1f} into the hoses; plate end {c['plate_in_hoses']:.1f} in; "
          f"bracket {c['bracket_xy']}; cabinet gap {c['cabinet_gap']:.1f}")
    print("bases inside the walkway line:", [r[0] for r in c["bases"] if r[4]], [(r[0], r[3]) for r in c["bases"]])
    print("knob", c["knob"], "cad", c["knob_cad"])
    print(f"wrote {OUT_MD.name}, {OUT_IMG.name}")


if __name__ == "__main__":
    main()
