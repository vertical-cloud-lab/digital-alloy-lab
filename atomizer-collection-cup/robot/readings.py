"""The measurements taken at the machine, checked against what the design assumes.

    python robot/readings.py      # writes robot/readings.md and robot/out/img/measured_plan.png

Each visit is a list of readings, as written on the sheet, with the item numbers of the sheet that was used and of
the current one (robot/measuring_sheet.py). The checks below turn them into what they change for the catalog cup
(robot/catalog/) and the fixed UR10e. Positions: x to the operator's right, y away from the operator (into the
machine), from Mark A, the floor under the cone's axis; heights above the floor unless marked.

Visit 1: Audrey Christiansen, Dec 29 (Provo time), on the Dec 24 printout (the twist collar's sheet, commit 4b624328),
annotated in blue and posted on PR 647 on 2026-12-30 UTC. Her photos came separately (atomizer_measurements.zip);
photo_readings_2026-12-29.md reads them, and what they settle is folded in below.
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

# The readings as numbers (mm), for the checks and the plan
M = dict(
    face_to_floor=246.0, mat_t=8.86, walkway_y=-400.0, lane_w=670.0,
    coupling_r=65.97, coupling_deg=0.0, side_port_deg=0.0, flange_od=(74.0, 73.71, 73.7),
    chamber_front_y=-120.0, chamber_bot_above_face=179.0,
    handles_drop=90.0, underside_w=240.0, handles_swing=180.0,
    cabinet_front_y=148.0, cabinet_bot=134.0,
    rail_left_x=-460.0, rail_right_x=205.0, rail_top=134.0, rail_bot=92.0, rail_front_y=4.0,
    tower_cable_low=620.0,
    wall_left_x=-3685.0, wall_right_x=1730.0, ceiling_over_top=1140.0, height_as_written=6603.0,
    outlet=(-1100.0, 1150.0, 400.0), red_switch=(-1200.0, 970.0, 510.0),
    knob=dict(x=-180.0, y_back_of_front=70.0, above_underside=980.0),
    door_swing_r=300.0,
)


# ------------------------------------------------------------------------------------------------- checks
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
    c["coupling_r_cad"] = R.MACHINE["couplings"]["r_in"]
    c["coupling_halfw_cad"] = R.MACHINE["couplings"]["y_half"]
    # the cabinet: how far back anything of the cup and support reaches (the bracket, the toggle's hinge at the back)
    back = max(c["bracket_xy"][1] + S["bracket"][0] / 2, K.CLAMP3["od"] / 2 + 14.0, S["half_w"])
    c["cabinet_gap"] = M["cabinet_front_y"] - back
    c["back_reach"] = back
    # the handles: their bottom above the KF face, against the model's cone latches
    c["handles_bottom"] = M["chamber_bot_above_face"] - M["handles_drop"]
    cl = R.ROOM["cone_latches"][0]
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
    kx, ky, kzc = R.ROOM["lid_knob"]
    c["knob_cad"] = dict(x=kx, y=ky, above_floor=kzc - K.G + P.Z_JOINT_FACE)
    return c


# ---------------------------------------------------------------------------------------------------- plan
RED, BLUE, GRAY, BRASS, GREEN = "#c0392b", "#1f5fa8", "#888888", "#a86a1c", "#1e8449"


def _lab(ax, xy, text, color="k", **kw):
    kw.setdefault("fontsize", 7.2)
    ax.text(*xy, text, color=color, **kw)


def plan(c):
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(15.5, 6.6), gridspec_kw=dict(width_ratios=[1.55, 1.0]))
    for a in (ax, bx):
        a.set_aspect("equal")
        a.set_xticks([])
        a.set_yticks([])
        for s in a.spines.values():
            s.set_visible(False)
    # ---------------------------------------------------------------- the room around the atomizer
    wy = M["walkway_y"]
    ax.add_patch(Rectangle((M["wall_left_x"], -1900), M["wall_right_x"] - M["wall_left_x"], 1900 + wy,
                           fc="#fdf2f0", ec="#eab3ab", lw=0, hatch="//", zorder=0))
    ax.plot([M["wall_left_x"], M["wall_right_x"]], [wy, wy], color=RED, lw=1.6, zorder=3)
    _lab(ax, (-1650, wy - 150), "walkway: keep clear from 400 mm in front of Mark A (measured)", RED, ha="center",
         fontsize=8.5, fontweight="bold")
    for xw, lab in ((M["wall_left_x"], "left wall\n3.685 m from A"), (M["wall_right_x"], "right wall\n1.73 m")):
        ax.plot([xw, xw], [-1900, 1700], color="k", lw=3.0, zorder=3)
        _lab(ax, (xw + (90 if xw < 0 else -90), 1450), lab, ha="left" if xw < 0 else "right", fontsize=7.6)
    _lab(ax, (-1000, 1560), "wall behind: too many cords to use (distance not taken)", ha="center", fontsize=7.6,
         color="#555")
    # the atomizer, roughly: measured edges where we have them, the maker's 1000 x 800 envelope otherwise
    x0a, x1a = M["rail_left_x"] - 20, M["rail_right_x"] + 20
    ax.add_patch(Rectangle((x0a, M["chamber_front_y"]), x1a - x0a, 820, fc="#eef1f4", ec="k", lw=0.9, ls="--",
                           zorder=1))
    ax.add_patch(Rectangle((x0a, M["cabinet_front_y"]), x1a - x0a, 520, fc="#cfe0f5", ec="none", zorder=2,
                           alpha=0.8))
    _lab(ax, ((x0a + x1a) / 2, 420), "atomizer\n(width: its rails;\ndepth estimated)", ha="center", fontsize=6.8)
    # the door on the chamber's left face (the face's x is the model's), its swing, and the ultrasonic tower
    xd = -403.0
    ax.plot([xd, xd], [-128, 128], color="#6c3483", lw=2.4, zorder=4)
    ax.add_patch(Arc((xd, 128), 2 * M["door_swing_r"], 2 * M["door_swing_r"], theta1=180, theta2=270,
                     color="#6c3483", lw=0.9, ls="--", zorder=4))
    _lab(ax, (xd - 40, -330), "chamber door: hinged at its back\nedge, swings ~300 mm (measured)", "#6c3483",
         ha="right", fontsize=6.8)
    ax.add_patch(Rectangle((-666, -60), 263, 120, fc="#d7bde2", ec="#6c3483", lw=0.6, ls=":", zorder=4))
    _lab(ax, (-700, 120), "ultrasonic tower on the door\n(model's estimate; item 14)", "#6c3483", ha="right",
         fontsize=6.8)
    # people's things measured on the left
    for (x, y, z), lab in ((M["red_switch"], "big red switch\n(0.51 m up)"), (M["outlet"], "outlet (0.4 m up)")):
        ax.plot([x], [y], marker="s", color=GREEN if "outlet" in lab else RED, ms=6, zorder=6)
        _lab(ax, (x - 80, y), lab, ha="right", va="center", fontsize=6.8)
    # Mark A, the knob
    ax.plot([0], [0], marker="^", color=RED, ms=7, zorder=7)
    _lab(ax, (40, -80), "A", RED, fontsize=9, fontweight="bold")
    k = c["knob"]
    ax.plot([k["x"]], [k["y"]], marker="o", color="k", ms=4, zorder=7)
    _lab(ax, (k["x"] + 40, k["y"] - 200), "lid knob, 1.4 m up", ha="left", fontsize=6.4)
    # the base study's pick, now inside the walkway
    fb = json.loads((HERE / "out" / "fixed_base.json").read_text())
    pick = next(cc for cc in fb["candidates"] if cc["key"] == fb["recommended"])
    for name, (x0, y0, x1, y1) in pick["footprints"]:
        if not name:
            continue
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="none", ec=GRAY, lw=1.0, ls="--", zorder=5))
        ax.plot([x0, x1], [y0, y1], color=RED, lw=1.0, zorder=5)
        ax.plot([x0, x1], [y1, y0], color=RED, lw=1.0, zorder=5)
    _lab(ax, (-450, -1500), "Dec 24's pick for the arm's pedestal and the pot stand:\nruled out by the walkway",
         RED, ha="center", fontsize=7.2)
    # where to look now
    ax.add_patch(Rectangle((-2100, wy), 1400, 900, fc="none", ec=BLUE, lw=1.4, ls=(0, (5, 3)), zorder=5))
    _lab(ax, (-1400, -300), "where to look for the arm's base now?\nfree floor here: F1 again", BLUE, ha="center",
         fontsize=7.4, fontweight="bold")
    ax.set_xlim(M["wall_left_x"] - 60, M["wall_right_x"] + 60)
    ax.set_ylim(-1900, 1700)
    ax.set_title("The room around the atomizer, from above (operator at the bottom)", fontsize=10, loc="left")
    _lab(ax, (M["wall_left_x"] + 60, 1620), "seen from above; x right, y back, from Mark A", fontsize=6.6,
         color="#555")

    # ------------------------------------------------------------------ close-up around the cone
    b = bx
    b.add_patch(Rectangle((-520, -480), 820, wy + 480, fc="#fdf2f0", ec="#eab3ab", lw=0, hatch="//", zorder=0))
    b.plot([-520, 300], [wy, wy], color=RED, lw=1.6, zorder=3)
    _lab(b, (-500, wy - 32), "walkway from here (400 mm)", RED, fontsize=7.4, fontweight="bold")
    # the mat, from Mark A forward (its sides not measured)
    b.add_patch(Rectangle((-110, wy), 410, wy * -1 - 70, fc="#eee6f5", ec="#8e44ad", lw=0.8, ls="--", zorder=0))
    _lab(b, (-100, -330), "antistatic mat, 8.86 mm: its edge is in front\nof Mark A and to its right (photos);\n"
         "where exactly: not measured", "#5b2c6f", fontsize=6.6)
    # chamber's front face (179 above the KF face), cabinet front, rails
    b.plot([-520, 300], [M["chamber_front_y"]] * 2, color="#555", lw=1.0, ls="--", zorder=2)
    _lab(b, (-505, M["chamber_front_y"] + 8), "chamber's front face, overhead (120 ahead)", "#555", fontsize=6.4)
    b.add_patch(Rectangle((-520, M["cabinet_front_y"]), 820, 80, fc="#cfe0f5", ec="k", lw=0.6, zorder=2))
    _lab(b, (-200, M["cabinet_front_y"] + 30), "blue cabinet: 148 behind, underside 134 up", fontsize=6.6)
    for xr in (M["rail_left_x"], M["rail_right_x"]):
        b.add_patch(Rectangle((xr - 20, M["rail_front_y"]), 40, M["cabinet_front_y"] - M["rail_front_y"], fc="0.55",
                              ec="k", lw=0.5, zorder=2))
    _lab(b, (M["rail_left_x"] + 26, 50), "left rail\n460 left,\n92-134 up", fontsize=6.4)
    _lab(b, (M["rail_right_x"] - 26, 50), "right rail\n205 right", fontsize=6.4, ha="right")
    for xr, xo in ((M["rail_left_x"], -388.0), (M["rail_right_x"], 326.0)):
        if -520 < xo < 300:
            b.plot([xo, xo], [-150, 140], color=GRAY, lw=0.8, ls=":", zorder=1)
    _lab(b, (-384, -190), "rail: Dec 24's guess\n(to 150 ahead)", GRAY, fontsize=6.0, ha="center")
    # the support plate, its post and V stop, the bracket, the pot slid out
    S = K.SUPPORT
    b.add_patch(Rectangle((S["x0"], -S["half_w"]), S["x1"] - S["x0"], 2 * S["half_w"], fc="#fdebd0", ec=BRASS, lw=0.8,
                          zorder=3))
    _lab(b, (S["x0"] + 6, -S["half_w"] + 8), "robot's support plate", BRASS, fontsize=6.6)
    x0p, x1p = c["post_x"]
    b.add_patch(Rectangle((x0p, -S["post"][1] / 2), x1p - x0p, S["post"][1], fc="0.6", ec="k", lw=0.6, zorder=6))
    bxy = c["bracket_xy"]
    b.add_patch(Circle(bxy, 7, fc="0.6", ec="k", lw=0.6, zorder=6))
    _lab(b, (bxy[0] - 10, bxy[1] + 12), "clamp bracket", fontsize=6.2, ha="right")
    b.add_patch(Circle((-160, 0), K.CLAMP3["od"] / 2, fc="none", ec=GRAY, lw=0.7, ls=":", zorder=4))
    _lab(b, (-160, -10), "pot slid out\n(robot)", "#555", fontsize=6.0, ha="center")
    # the cup: the clamp's band and the cone's flange
    b.add_patch(Circle((0, 0), K.CLAMP3["od"] / 2, fc="#ecd9b0", ec=BRASS, lw=0.7, zorder=5))
    b.add_patch(Circle((0, 0), sum(M["flange_od"]) / 6, fc="#c8ccd2", ec="k", lw=0.6, zorder=5))
    b.plot([0], [0], marker="^", color=RED, ms=7, zorder=8)
    # the couplings and the hoses hanging to the floor, from r 66 on the 0 deg line (the width isn't measured:
    # the model's 2 x 28 mm)
    r0, hw = M["coupling_r"], c["coupling_halfw_cad"]
    b.add_patch(Rectangle((r0, -hw), 184.0 - r0, 2 * hw, fc="#9fc5e8", ec="#1f5fa8", lw=0.8, hatch="xx", zorder=7,
                          alpha=0.85))                     # out to 184: the loop's far leg (photo A1, 166 + 18)
    _lab(b, (r0 + 2, -hw - 70), "couplings at 66 mm, 0°: their\nhoses fill 66-184 mm down\nto the floor "
         "(front-back\nspread not measured)", BLUE, fontsize=6.4)
    b.annotate("side port: 0° too", (40, 4), (110, 95), fontsize=6.4, color=BLUE,
               arrowprops=dict(arrowstyle="-", color=BLUE, lw=0.6))
    # the clash
    b.add_patch(Rectangle((r0, -S["post"][1] / 2), x1p - r0, S["post"][1], fc="none", ec=RED, lw=2.0, zorder=9))
    b.annotate("the post and V stop (and the\nplate's end) stand where the\nhoses hang: they must move",
               (x1p, -S["post"][1] / 2), (60, -265), fontsize=7.0, color=RED, fontweight="bold",
               arrowprops=dict(arrowstyle="-|>", color=RED, lw=0.9))
    # by hand: the pot slides forward about 170
    b.add_patch(FancyArrowPatch((0, -K.CLAMP3["od"] / 2), (0, -170), arrowstyle="-|>", mutation_scale=9, lw=1.0,
                                color=GREEN, zorder=8))
    _lab(b, (8, -168), "by hand: ~170 forward,\ninside the 400", GREEN, fontsize=6.4)
    b.set_xlim(-520, 300)
    b.set_ylim(-480, 240)
    b.set_title("Close-up at the floor, around the cone", fontsize=10, loc="left")
    fig.text(0.01, 0.01, "robot/readings.py, from Audrey's readings of Dec 29 (sheet of Dec 24). Measured: walkway, "
             "mat, couplings, side port, chamber front, cabinet, rails, walls, door swing, outlet, red switch, knob. "
             "Estimated: the atomizer's outline, the door's face, the tower, the couplings' width.", fontsize=6.6,
             color="#555")
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    OUT_IMG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_IMG, dpi=130)
    plt.close(fig)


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
      "[`photo_readings_2026-12-29.md`](photo_readings_2026-12-29.md); what they settle is folded in here.\n")
    w("![measured plan](out/img/measured_plan.png)\n")
    w("### What changes\n")
    w(f"1. **The walkway: nothing fixed may stand more than 400 mm in front of Mark A.** The arm's pedestal planned "
      f"1050 mm out (`{c['recommended']}`) is ruled out. None of the 11 bases in the study fits inside the line: "
      f"the nearest, `left` and `right`, reach {-max(r[3] for r in c['bases'] if r[0] in ('left', 'right')):.0f}-"
      f"{-min(r[3] for r in c['bases'] if r[0] in ('left', 'right')):.0f} mm out with their pot stands. "
      + (f"Inside the line: {', '.join(r[0] for r in inside)}. " if inside else "") +
      "The base needs a new study. Beside the atomizer on the left looks likeliest: the pot already slides out to "
      "the left, and the right side has the hoses. It needs the free floor there measured (F1 again), and a "
      "pedestal held by ballast or a frame, since the floor shouldn't be drilled (F4). By hand nothing changes: the "
      "pot slides about 170 mm forward, inside the 400.\n")
    w(f"2. **The cup still fits, mat or no mat.** The KF face is 246 mm above the floor. The photos show Mark A "
      f"taped on bare concrete, with the mat's edge in front of it and to its right, so the 246 is most likely to "
      f"the concrete. That leaves {cc['cap']:.1f} mm under the cap and {cc['lowest']:.1f} mm under the lower clamp. "
      f"Even if the 8.86 mm mat did run under the cup, the floor would be {cm['face']:.1f} mm down, leaving "
      f"{cm['cap']:.1f} and {cm['lowest']:.1f} mm. The cup needs 8 mm under the lower clamp (the 3 mm drop "
      f"plus 5 for the floor), so it fits from a {c['min_face']:.0f} mm face height up. The longest adapter that "
      f"would still fit is {cc['max_L']:.0f} mm on the concrete, {cm['max_L']:.0f} mm on the mat; the one we'd buy "
      f"is 107.88.\n")
    w(f"3. **The robot's support plate stands on the concrete, clear of the mat.** Its top must be 3 mm under the "
      f"lower clamp: a plate {cc['plate']:.1f} mm thick on the concrete at 246 ({cm['plate']:.1f} mm if it had to "
      "sit on the mat, which would let it rock and sink). It reaches 225 mm left of the axis and 76 mm forward, so "
      "it has to stop short of the mat's edge, or the mat gets trimmed. To hold it without drilling (F4), tie it to "
      "the left rail. The 3/8 in (9.5 mm) UHMW sheet in the BOM is too thin for 15.1 mm: it needs 5/8 in faced "
      "down, or a shim.\n")
    w(f"4. **The hoses hang where the support's post stands.** The couplings' closest edge is {M['coupling_r']:.0f} "
      f"mm from the axis on the 0° line, and their pipes reach down to the floor there. The post with the V stop "
      f"spans x {c['post_x'][0]:.0f}-{c['post_x'][1]:.0f} mm on that line ({c['post_in_hoses']:.0f} mm into the "
      f"hoses), and the plate's right end reaches x {K.SUPPORT['x1']:.0f}. Both have to move: put the V stop on "
      f"the clamp bracket's upright at the back right ({c['bracket_xy'][0]:.0f} mm right, {c['bracket_xy'][1]:.0f} "
      f"mm back), and "
      f"cut the plate back to about x 55. Whether the bracket itself clears depends on how wide the hoses spread "
      f"(the model assumed ±{c['coupling_halfw_cad']:.0f} mm), so this waits for the hose photos. The clamps' "
      f"bands clear the couplings by {c['band_gap']:.0f} mm, and nothing of the cup turns toward 0°: the toggle's "
      "lever is at the front left and its free half swings left. Point the lower clamp's wing nut left or front as "
      "well.\n")
    w("5. **The side port is at 0°, with the couplings.** The KF clamp's wing nut already points the other way "
      "(left, 180°) in the design, and the whole left side stays free for the arm.\n")
    w(f"6. **More room than assumed in front and on the left.** The base rails end about 4 mm behind the axis "
      f"(not 150 mm in front), and the left one is 460 mm out (not 388). The chamber's front is where the model "
      f"put it (120 mm ahead), and its underside is 3 mm higher (179). The blue cabinet is 17 mm closer (148 "
      f"behind), but nothing of the cup or support reaches past y {c['back_reach']:.0f}, which leaves "
      f"{c['cabinet_gap']:.0f} mm. The handles under the chamber come down to {c['handles_bottom']:.0f} mm above "
      f"the KF face, higher than the model's cone latches ({c['latch_bottom_cad']:.0f}), so the arm checks were "
      f"on the safe side. When a person uses them they sweep out to about ±{c['handles_reach_x']:.0f} mm, above "
      "the KF face; nothing fixed stands there, and the arm must keep out while they're used.\n")
    w(f"7. **The model is about 58 mm high near the top too.** The lid knob is {k['above_floor']:.0f} mm above the "
      f"floor by your reading (179 + 980 above the KF face, 246 up), {-k['x']:.0f} mm left; the model has it "
      f"{kc['above_floor']:.0f} mm up and {-kc['x']:.0f} left. That fits the model's known 56 mm offset at the "
      "cone.\n")
    w("### Every reading\n")
    w("| Dec 24 item | Current item | What | Reading | The design assumed |")
    w("|---|---|---|---|---|")
    for d24, now, what, reading, cad in VISIT1:
        w(f"| {d24} | {now} | {what} | {reading} | {cad} |")
    w("")
    w("Dec 24 items 6, 14, 16 and 17 were only for the twist collar and aren't on the current sheet. The cone "
      "flange's OD (74.0, 73.71, 73.7) is round to 0.3 mm and a KF-50 either way; it is 2 mm under Gage's 75.89 "
      "of Dec 4, perhaps a chord rather than a full diameter. Nothing in the catalog cup depends on it.\n")
    w("### Questions back\n")
    w("1. The photos show Mark A on bare concrete and the mat's edge in front of it. Was the 246 mm to the "
      "concrete? And how far in front of Mark A does the mat start, straight ahead and 225 mm to the left?")
    w(f"2. F3: the atomizer's height is written as 6.603 m. The maker's envelope is 1.6 m, so is it 1.603 m? Then "
      f"the ceiling is about {c['ceiling_if_1603'] / 1000:.2f} m up, which the block courses in the ceiling photo "
      f"agree with (about 2.6-2.7 m).")
    w("3. F2: \"use distance to wall of enclosure from above\": which distance is that?")
    w("4. F7: the knob is \"7 cm back from underside of chamber\": back from the chamber's front face? (Taken that "
      "way here.)")
    w("5. Does the cone swing out at all? If it never moves, skip item 10 and the repeatability half of item 9.")
    w("6. The questions about the photos (what the 70.145, 63, 33.64 and 20 mm tapes are, the rails' faces, the "
      "copper line) are in [`photo_readings_2026-12-29.md`](photo_readings_2026-12-29.md#questions-for-audrey).\n")
    w("### Still to measure, with picture guides\n")
    w("All of this, with the questions above, is on a two-page sheet for the next visit: "
      "[`measuring_sheet_visit2.pdf`](measuring_sheet_visit2.pdf) (`measuring_sheet_visit2.py`).\n")
    w("| Current item | Dec 24 item | What's left | Guide |")
    w("|---|---|---|---|")
    rows = [
        ("1", "3", "one photo of the hoses from the right side or from above, with a tape along the 0° line", ""),
        ("2", "2", "concrete or mat, and where the mat starts (question 1); flatness: drill bits under the level "
         "will do as gauges", ""),
        ("3", "1", "the floor to the left and right of the cone, out to the rails: anything on it besides the mat?",
         ""),
        ("4", "7", "the centering ring, next time the cup is off", "centering_ring_guide.png"),
        ("5", "18", "spare KF parts in the cabinet", "kf_spares_guide.png"),
        ("6", "-", "how to tie the support down without drilling: a photo of the left rail's front end", ""),
        ("7", "4", "how far the side port sticks out", "kf_clamp_guide.png (top)"),
        ("8", "5", "the KF clamp: stamp, two widths", "kf_clamp_guide.png"),
        ("10", "9", "whether the cone swings out (question 5)", ""),
        ("14", "13", "the ultrasonic tower and its cable", "ultrasonic_tower_guide.png"),
        ("15", "15", "a free chamber port for a pressure switch (robot only)", "chamber_port_guide.png"),
        ("16", "-", "room for the toggle to open, left of the cone", ""),
        ("17", "-", "the melt rate, from a run log (at a desk)", ""),
        ("F1", "F1", "free floor beside the atomizer, inside the 400 mm line (left first)", "the plan above"),
        ("F6", "F6", "a ground point, and ohms to the frame", "ground_guide.png"),
        ("F7", "F7", "the furnace lid's latch", "latch_guide.png"),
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
