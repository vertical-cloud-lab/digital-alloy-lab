"""The measuring sheet for the all-catalog cup (robot/catalog/) and a fixed UR10e: one Letter page, front and back.

    python robot/measuring_sheet.py     # writes robot/measuring_sheet.pdf and robot/out/img/measuring_sheet_p{1,2}.png

It lays the sheet out as HTML, with sketches drawn here in matplotlib (SVG), and prints it with headless Chrome. The
sketches are schematic: the cup's sizes on them are the catalog parts' (catalog/params_k.py), and the machine's are
what the CAD assumes now (params_r.py), not measurements.

The order is the order someone would take them standing at the machine: the four that come before ordering first
(the hoses, the cone's height, the room at the floor, the centering ring), then the cone and the frame around it,
then the room around the atomizer for the arm's fixed base, and last the stock-cup items that only matter for
repairing it (optional). The twist collar's version of this sheet (not the current plan) is at commit 4b624328.
"""

import io
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, Polygon, Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "catalog"))
import params as P  # noqa: E402
import params_k as K  # noqa: E402
import params_r as R  # noqa: E402

OUT_PDF = HERE / "measuring_sheet.pdf"
OUT_IMG = HERE / "out" / "img"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 6.6, "svg.fonttype": "none"})
RED = "#c0392b"
BLUE = "#1f5fa8"
GRAY = "#888888"
BRASS = "#a86a1c"
S = K.SUPPORT
R_FL = K.TC.flange_od / 2                     # 45.45: a 3 in tri-clamp ferrule
R_TUBE = K.SPOOL["od"] / 2                    # 38.1
R_BAND = K.CLAMP3["od"] / 2                   # 56: the clamp's band


def _svg(fig):
    buf = io.StringIO()
    fig.savefig(buf, format="svg", bbox_inches="tight", pad_inches=0.02, transparent=True)
    plt.close(fig)
    s = buf.getvalue()
    return s[s.index("<svg"):]


def _arrow(ax, p0, p1, color=RED, lw=0.9, both=True):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="<|-|>" if both else "-|>", mutation_scale=6, lw=lw, color=color,
                                 shrinkA=0, shrinkB=0, zorder=6))


def _tag(ax, xy, text, color=RED, **kw):
    kw.setdefault("ha", "center")
    kw.setdefault("va", "center")
    ax.text(*xy, text, color="white", fontsize=6.4, fontweight="bold", zorder=8,
            bbox=dict(boxstyle="round,pad=0.18", fc=color, ec="none"), **kw)



# --------------------------------------------------------------------------------------------- sketches
def _stack(ax, y0=0.0, dz=0.0, ls="-", alpha=1.0):
    """The catalog cup in side view (catalog/params_k.py): the adapter, the two clamps' bands, the spool and the cap."""
    C = K.CONE
    z0 = K.Z_KF_FACE + dz
    zl, zn, zc, zf_ = z0 - C["kf_lip"], z0 - C["neck_len"], z0 - C["cone_end"], K.Z_FA + dz
    rk, rn = C["kf_od"] / 2, C["neck_od"] / 2
    prof = [(rk, z0), (rk, zl), (rn, zl), (rn, zn), (R_TUBE, zc), (R_TUBE, zf_ + 6.0), (R_FL, zf_ + 6.0), (R_FL, zf_)]
    pts = [(y0 - r, z) for r, z in prof] + [(y0 + r, z) for r, z in prof[::-1]]
    kw = dict(lw=0.6, ls=ls, alpha=alpha, zorder=3)
    ax.add_patch(Polygon(pts, closed=True, fc="#d5d9de", ec="k", **kw))
    st, sb = K.Z_SPOOL_TOP + dz, K.Z_SPOOL_BOT + dz
    ax.add_patch(Rectangle((y0 - R_TUBE, sb), 2 * R_TUBE, st - sb, fc="#e4e7ea", ec="k", **kw))
    for z in (st - 6.0, sb):
        ax.add_patch(Rectangle((y0 - R_FL, z), 2 * R_FL, 6.0, fc="#d5d9de", ec="k", **kw))
    ax.add_patch(Rectangle((y0 - R_FL, K.Z_CAP_BOT + dz), 2 * R_FL, K.CAP["t"], fc="#d5d9de", ec="k", **kw))
    for zj in (K.Z_UPPER_JOINT, K.Z_LOWER_JOINT):
        ax.add_patch(Rectangle((y0 - R_BAND, zj + dz - K.CLAMP3["w"] / 2), 2 * R_BAND, K.CLAMP3["w"], fc="#ecd9b0",
                               ec=BRASS, lw=0.6, ls=ls, alpha=alpha, zorder=4))


def sketch_side():
    """Side view from the operator's right: the operator on the left, the machine on the right."""
    zf = P.Z_FLOOR                                   # -238: floor, from the KF joint's mid-plane
    fig, ax = plt.subplots(figsize=(4.15, 2.55))
    ax.set_aspect("equal")
    ax.axis("off")
    # floor and the mat
    ax.add_patch(Rectangle((-470, zf - 18), 810, 18, fc="#d9d4c7", ec="none", zorder=1))
    ax.plot([-470, 340], [zf, zf], color="k", lw=0.8, zorder=2)
    # chamber (estimated) and blue cabinet
    ax.add_patch(Rectangle((-120, 176), 460, 120, fc="#e9ecef", ec="k", lw=0.6, zorder=1))
    ax.text(110, 236, "atomization chamber\n(front face estimated)", ha="center", va="center", fontsize=6)
    cab_z = zf + 175
    ax.add_patch(Rectangle((165, cab_z), 175, 176 - cab_z, fc="#cfe0f5", ec="k", lw=0.6, zorder=1))
    ax.text(252, 60, "blue\ncabinet", ha="center", va="center", fontsize=6)
    # the cone above the KF joint
    cone = [(-37.9, 0), (-37.9, 10), (-27.6, 12), (-27.6, 52), (-105, 176), (105, 176), (27.6, 52), (27.6, 12),
            (37.9, 10), (37.9, 0)]
    ax.add_patch(Polygon(cone, closed=True, fc="#c8ccd2", ec="k", lw=0.6, zorder=3))
    ax.text(48, 70, "cone", fontsize=6.2, va="center")
    ax.plot([-60, 60], [-2, -2], color=BLUE, lw=1.4, zorder=5)
    ax.annotate("KF face (bottom of the\ncone's flange)", (-38, -2), (-455, 55), fontsize=6, color=BLUE,
                arrowprops=dict(arrowstyle="-", color=BLUE, lw=0.6), va="center")
    # the new cup, seated, and the robot's support plate under it
    _stack(ax)
    ax.add_patch(Rectangle((-S["half_w"], zf), 2 * S["half_w"], K.Z_LOWEST - K.DROP - zf, fc="#f3f0e6", ec="k",
                           lw=0.5, zorder=6))
    ax.text(-62, -160, "new cup\n(catalog)", ha="right", va="center", fontsize=5.8, color="#555")
    _tag(ax, (96, zf + 22), "6")
    ax.text(110, zf + 22, "support plate (robot)", fontsize=5.4, ha="left", va="center", color=RED)
    # 1: the couplings are on the near side of the cone (estimated), the hoses hang from them
    c = R.MACHINE["couplings"]
    ax.add_patch(Rectangle((-c["y_half"], c["z_bot"]), 2 * c["y_half"], c["z_top"] - c["z_bot"], fc="none", ec="#2c7fb8",
                           lw=0.8, ls="--", zorder=7))
    zc_ = (c["z_top"] + c["z_bot"]) / 2 - 8
    _tag(ax, (-c["y_half"] - 22, zc_), "1")
    ax.text(-c["y_half"] - 36, zc_, "couplings and hoses\n(on your side)", fontsize=5.4, ha="right", va="center",
            color=RED)
    # the axis and Mark A
    ax.plot([0, 0], [zf, 200], color=GRAY, lw=0.5, ls=(0, (6, 3, 1, 3)), zorder=2)
    ax.plot([0], [zf], marker="^", color=RED, ms=6, zorder=8)
    ax.text(25, zf - 30, "Mark A", color=RED, ha="left", va="center", fontsize=6.2, fontweight="bold")
    # 2: floor to the KF face at the axis, and the floor's flatness across Mark A
    _arrow(ax, (100, zf), (100, -2), color=BLUE)
    _tag(ax, (100, -150), "2a", color=BLUE)
    ax.plot([-2, 100], [-2, -2], color=BLUE, lw=0.5, ls=":", zorder=4)
    ax.add_patch(Rectangle((-300, zf - 10), 400, 8, fc="#f1c40f", ec="k", lw=0.5, zorder=5))
    _tag(ax, (-460, zf - 30), "2b level across Mark A", color=BLUE, ha="left")
    # 3: clear room at the floor, forward (by hand)
    _arrow(ax, (-R_BAND, zf + 45), (-200, zf + 45))
    _tag(ax, (-222, zf + 45), "3")
    ax.text(-242, zf + 45, "clear at the floor: ~170\nforward by hand; the\nrobot's way is to the left",
            fontsize=5.4, ha="right", va="center", color=RED)
    # 11, 12: the chamber's front and the cabinet's front
    _arrow(ax, (0, 186), (-120, 186), color="#6c3483")
    _tag(ax, (-60, 205), "11", color="#6c3483")
    _arrow(ax, (0, cab_z - 12), (165, cab_z - 12), color="#6c3483")
    _tag(ax, (132, cab_z + 10), "12", color="#6c3483")
    ax.text(-465, 300, "← operator (front)", fontsize=6.2, va="center")
    ax.text(340, 300, "back →", fontsize=6.2, va="center", ha="right")
    ax.set_xlim(-475, 345)
    ax.set_ylim(zf - 48, 310)
    return _svg(fig)


def sketch_below():
    """Plan around the cone, seen from above (the operator at the bottom). Angles: 0 = right, 90 = back."""
    fig, ax = plt.subplots(figsize=(3.2, 3.3))
    ax.set_aspect("equal")
    ax.axis("off")
    c = R.MACHINE["couplings"]
    # the robot's support plate and its post; the pot slid out on it
    ax.add_patch(Rectangle((S["x0"], -S["half_w"]), S["x1"] - S["x0"], 2 * S["half_w"], fc="#f3f0e6", ec="k", lw=0.5,
                           zorder=1))
    px, py = S["post"][:2]
    ax.add_patch(Rectangle((S["post_x"] - px / 2, -py / 2), px, py, fc="0.6", ec="k", lw=0.4, zorder=2))
    ax.add_patch(Circle((-160, 0), R_BAND, fc="none", ec=GRAY, lw=0.6, ls=":", zorder=2))
    ax.text(-160, -26, "pot slid out\n(robot)", fontsize=5.0, ha="center", va="center", color="#555")
    _tag(ax, (S["x0"] + 22, S["half_w"] - 16), "6")
    _tag(ax, (S["x0"] + 22, -S["half_w"] + 16), "3")
    ax.text(S["x0"] + 4, -S["half_w"] - 11, "support plate (robot): 225 left to 80 right, 152 wide", fontsize=5.0,
            ha="left", va="center", color=RED)
    # 16: where the toggle's lever and free half sweep when it opens (clamp_ur.py)
    ax.add_patch(Rectangle((-210, -140), 210, 265, fc="none", ec="#6c3483", lw=0.7, ls="--", zorder=3))
    _tag(ax, (-190, 108), "16", color="#6c3483")
    ax.text(-172, 108, "toggle opens here", fontsize=5.0, ha="left", va="center", color="#6c3483")
    # the cone's flange, the clamp's band, the couplings, the side port
    ax.add_patch(Circle((0, 0), R_BAND, fc="#ecd9b0", ec=BRASS, lw=0.6, zorder=4))
    ax.add_patch(Circle((0, 0), 75.89 / 2, fc="#c8ccd2", ec="k", lw=0.6, zorder=5))
    ax.plot([0], [62], marker="s", ms=3.0, color="k", zorder=6)
    ax.text(8, 64, "hinge", fontsize=5.0, ha="left", va="bottom")
    ax.plot([-8, -83], [-59, -59], color="k", lw=2.0, solid_capstyle="round", zorder=6)
    ax.text(-90, -59, "lever", fontsize=5.0, ha="right", va="center")
    ax.add_patch(Rectangle((c["r_in"], -c["y_half"]), c["x_extent"], 2 * c["y_half"], fc="#9fc5e8", ec="k", lw=0.5,
                           zorder=5))
    ax.text(c["r_in"] + 15, c["y_half"] + 6, "water\ncouplings", fontsize=5.4, ha="center", va="bottom")
    _tag(ax, (c["r_in"] + 15, -c["y_half"] - 16), "1")
    ax.add_patch(FancyArrowPatch((0, 0), (-50, 42), arrowstyle="-|>", mutation_scale=6, lw=0.8, color="k", zorder=7))
    ax.text(-58, 50, "side port\n(angle?)", fontsize=5.2, ha="right", va="bottom", zorder=7)
    _tag(ax, (-60, 30), "7")
    # 3: forward by hand
    _arrow(ax, (0, -R_BAND), (0, -170))
    ax.text(6, -165, "~170 by hand", fontsize=5.0, ha="left", va="center", color=RED)
    for a, lab in ((0, "0°"), (90, "90° (back)")):
        r = 130 if a else 125
        ax.text(r * math.cos(math.radians(a)) + (12 if a == 0 else 40), r * math.sin(math.radians(a)), lab,
                fontsize=5.4, ha="center", va="center", color=GRAY)
    ax.text(-238, -138, "← 13 left rail\n    (~390 left)", fontsize=5.2, ha="left", va="center", color=RED)
    ax.text(198, -138, "13 right rail →\n(~330 right)    ", fontsize=5.2, ha="right", va="center", color=RED)
    ax.text(-238, 150, "← 14 tower (left; where?)", fontsize=5.2, ha="left", va="center", color=RED)
    ax.text(0, -192, "operator (front)", fontsize=6, ha="center", va="center")
    ax.set_xlim(-240, 200)
    ax.set_ylim(-200, 165)
    return _svg(fig)


def sketch_room():
    """Plan of the floor in front of the atomizer: where the fixed arm's base would go (estimates, not measured).

    The spots and footprints come from fixed_base_r.py's study (out/fixed_base.json): its pick on the left, and the
    same spot on the right as the fallback. The support plate under the cone is the catalog cup's (params_k.SUPPORT).
    """
    import json
    fb = json.loads((HERE / "out" / "fixed_base.json").read_text())
    cands = {c["key"]: c for c in fb["candidates"]}
    pick = cands[fb["recommended"]]
    alt = cands["front_right_out" if fb["recommended"] != "front_right_out" else "front_left_out"]
    fig, ax = plt.subplots(figsize=(3.3, 2.5))
    ax.set_aspect("equal")
    ax.axis("off")
    # the machine, roughly (params_r.ROOM): its front is the chamber's face, 120 mm in front of the axis
    ax.add_patch(Rectangle((-800, -120), 1700, 820, fc="#eef1f4", ec="k", lw=0.7, zorder=1))
    ax.text(380, 360, "atomizer\n(size estimated)", ha="center", va="center", fontsize=5.6)
    ax.plot([0], [0], marker="o", ms=3.2, color=RED, zorder=5)
    ax.text(70, 50, "A", fontsize=6.6, color=RED, va="bottom", ha="left", fontweight="bold")
    # the support plate under the cone (the pot slides out to the left on it)
    ax.add_patch(Rectangle((S["x0"], -S["half_w"]), S["x1"] - S["x0"], 2 * S["half_w"], fc="#fdebd0", ec=BRASS,
                           lw=0.5, zorder=2))
    for c, lab, col, ls in ((pick, "1st", BLUE, "-"), (alt, "2nd", GRAY, "--")):
        (x0, y0, x1, y1) = c["footprints"][0][1]
        bx, by = c["base_mm"][:2]
        cx = (c["footprints"][1][1][0] + c["footprints"][1][1][2]) / 2
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="none", ec=col, lw=0.8, ls=ls, zorder=4))
        ax.add_patch(Rectangle((bx - 225, by - 225), 450, 450, fc=col, alpha=0.2, ec="none", zorder=3))
        ax.add_patch(Rectangle((cx - 110, by - 200), 220, 400, fc="none", ec=col, lw=0.6, ls=ls, zorder=4))
        ax.text(bx, y0 - 60, lab, ha="center", va="top", fontsize=6.2, color=col, fontweight="bold")
        ax.text(cx, by - 250, "pot\nstand", ha="center", va="top", fontsize=5.2, color=col)
        _arrow(ax, (0, by), (bx, by), color=col, lw=0.6)
        ax.text(bx / 2, by + 30, f"{abs(bx):.0f}", ha="center", va="bottom", fontsize=5.4, color=col)
    by = pick["base_mm"][1]
    _arrow(ax, (0, 0), (0, by), color=BLUE, lw=0.6)
    ax.text(-40, by / 2 - 150, f"{abs(by):.0f}", ha="right", va="center", fontsize=5.4, color=BLUE, rotation=90)
    _tag(ax, (pick["footprints"][0][1][0] + 70, pick["footprints"][0][1][3] + 90), "F1", color=BLUE)
    ax.plot([-1750, 1650], [950, 950], color="k", lw=2.2)
    ax.text(-50, 1000, "wall behind? (F2)   ceiling above A? (F3)", ha="center", va="bottom", fontsize=5.8)
    ax.plot([-1750, -1750], [-1550, 950], color="k", lw=2.2, ls=(0, (6, 3)))
    ax.text(-1690, 500, "wall left?\n(F2)", ha="left", va="center", fontsize=5.8)
    ax.set_xlim(-1850, 1700)
    ax.set_ylim(-1600, 1180)
    return _svg(fig)


# ----------------------------------------------------------------------------------------------- content
def blanks(*labels):
    return "".join(f'<span class="bl"><i>{lab}</i></span>' for lab in labels)



FIRST = [
    ("1", "Where the cooling hoses hang",
     "The water couplings are on the cone's right (S2). From the axis to their inner edge, their angle (S2's angles), "
     "and the lowest point below the KF face of the couplings and of each hose, and where each hose runs from "
     "there. Photograph from below and from the front. The new cup's upper clamp sits <b>101-125 mm below the "
     "face</b>, about 29 under the couplings' estimated lowest point; the hoses aren't modeled. <i>CAD now: r 62 at "
     "0&deg;, down to 70.</i>",
     "tape, calipers, protractor card",
     blanks("couplings: inner edge r / angle / lowest", "each hose: lowest under face / r / angle",
            "where they run (photo no.)")),
    ("2", "The cone's face height, and the floor's flatness",
     "<b>2a</b> (cup off): tape from the floor straight up to the KF face at Mark A. The design takes 240 (a photo "
     "suggests 244); the new cup fits down to about <b>236</b>. <b>2b</b>: lay the level on the floor across Mark "
     "A, left-right and front-back (S1). Write the largest gap under it (feeler gauges) and where, and any mat, tape "
     "or cable cover within 400 mm of A, with its thickness.",
     "tape, 600 mm level, feeler gauges",
     blanks("2a floor to KF face", "2b left-right: largest gap / where", "2b front-back: largest gap / where",
            "mat or edges, thickness")),
    ("3", "Clear room at the floor",
     "<b>By hand</b> the pot drops 12 mm to the floor and slides out on its lower clamp (112 across): it needs about "
     "<b>170 mm</b> clear from the axis, forward or to a side (a photo suggests about 160 forward). <b>For the "
     "robot</b> the support plate covers the floor from <b>225 mm left of the axis to 80 right, 152 wide</b> (S2), "
     "and the arm reaches in from the front left. From Mark A, forward, left and right: the first thing in the way "
     "below the KF face, how far and how high.",
     "tape, square",
     blanks("forward: distance / what / height", "left: distance / what / height",
            "right: distance / what / height", "plate's area (S2): clear? / what's on it")),
    ("4", "The centering ring's bore (next time the cup is off)",
     "Take the ring out; calipers on its bore and its O-ring's section. A bore under 48.88 leaves a step inside the "
     "cone, and a standard ring (BOM line K8) replaces it. <i>CAD now: 49.4-50; the photo suggests about 44.</i>",
     "calipers", blanks("bore / O-ring section", "stamp")),
]

MACHINE = [
    ("5", "Spare KF blanks, clamps and rings in the cabinet", "Are they KF-50? Read the stamps; calipers on a "
     "blank's OD (KF-50: 75) and a ring's bore (49.4-50).", "calipers",
     blanks("what / how many / stamps", "blank's OD / ring's bore"), "not known"),
    ("6", "How the support can be fixed down (robot only)", "The plate (S2; drawings sheet 3) must not move when the "
     "arm slides the pot (7 N) or closes the toggle (44 N). Screw it to the floor (F4), or tie it to a rail (13) or "
     "the frame? Anything under it: a drain, a cable cover?", "tape, look",
     blanks("floor under the cone", "anchors OK? / or tie to what"), "not known"),
    ("7", "Side port on the cone's neck", "Its angle around the axis (a photo from below with the protractor card on "
     "the flange), and how far it sticks out.", "protractor card", blanks("angle / sticks out"), "not known"),
    ("8", "The KF clamp", "Read its stamped size; calipers across it at the hinge and at the wing nut.", "calipers",
     blanks("stamp", "width at hinge / at nut"), "26.4 wide"),
    ("9", "Is the KF face level, and does it come back to the same place?",
     "The level on a KF blank clamped to the face, front-back and left-right. Then a dial indicator on a magnetic "
     "base on the frame, on the flange's edge and then its face: swing the cone out and back five times and write "
     "the spread. The robot needs ±2 mm and ±1°.",
     "level, KF blank, dial indicator", blanks("level F-B / L-R", "spread at edge / at face"),
     "assumed level, ±2 mm"),
    ("10", "The cone's swing-out path, with the new cup on", "Which way it swings. The new cup hangs to 228 mm under "
     "the face (12 above the floor), 112 across. Swing slowly with a cardboard tube that size taped under the face: "
     "what does it touch, or how close?", "cardboard tube, tape", blanks("direction", "closest / to what"),
     "not known"),
    ("11", "The chamber's front face and its underside", "Horizontally from the axis to the chamber's front face, "
     "and up from the KF face to its underside (S1). The arm's wrist passes under it.", "tape, square",
     blanks("front, ahead of axis", "underside, above face"), "120 ahead; 176 above"),
    ("12", "The blue cabinet behind the pot", "From the axis back to its front face, and its underside above the "
     "floor (S1).", "tape", blanks("front, behind axis", "underside above floor"), "165 behind; 175 up"),
    ("13", "The base rails on either side", "Each rail's center from the axis (left and right), its top and bottom "
     "above the floor, and how far in front of the axis it ends.", "tape",
     blanks("left x", "right x", "top / bottom", "front end"), "-388 / +326; 110-175 up; 150 ahead"),
    ("14", "The ultrasonic tower and its cable (left side)", "From the axis to the tower, left and forward or back; "
     "the cable's lowest loop above the floor. The robot works on the left.", "tape",
     blanks("left", "fwd / back", "cable low point"), "\"left\" only"),
    ("15", "A free chamber port (pressure switch)", "For the vented-chamber interlock (BOM line KR1): a spare 1/4 NPT "
     "or KF port on the chamber or its vent line.", "look, photo", blanks("where", "type and size"), "not known"),
    ("16", "Room for the toggle to open (left of the cone)", "Opening, its lever and free half sweep the cone's left "
     "out to about 210 mm from the axis, from 140 in front to 125 behind, 95-130 under the KF face (S2). The "
     "closest thing there: distance, angle, what.", "tape", blanks("closest: r / angle", "what / height"),
     "nothing there"),
    ("17", "Melt rate, from a run log (at a desk)", "From a normal run's log or video: the alloy, the charge, and the "
     "time from opening the sealing rod to the crucible running empty. The stop rule needs it (50 g in 30 s is "
     "1.7 g/s).", "run log", blanks("run / alloy / charge (g)", "pour time (s) / g/s"), "not known"),
]

BASE = [
    ("F1", "Free floor for the arm's pedestal",
     "The arm's base will be bolted down. 1st choice (S3): a 450 mm square pedestal centered 450 mm left of Mark A "
     "and 1050 mm in front of it; the parked arm needs 600 × 600 mm round it, and a pot stand on a post goes 750 mm "
     "further left. 2nd: the same on the right. At each, tape the free floor and list what is there: mat, tape "
     "lines, cable covers, cylinder rack, glovebox, door swings, the path to the exit.",
     "tape", blanks("left (1st): free W × D / what's there", "right (2nd): ...")),
    ("F2", "Walls near the atomizer",
     "From Mark A to the nearest wall behind, left and right. What each wall is made of (concrete block, studs and "
     "drywall, the enclosure's panels: knock or use a stud finder), and what is on it 0.5-2.0 m up (outlets, "
     "conduit, panels).", "tape, stud finder",
     blanks("behind: distance / made of", "left", "right")),
    ("F3", "Ceiling above the atomizer",
     "Height from the floor to the ceiling or the enclosure's roof above A and above each spot; what structure is up "
     "there (joists, strut channel, the enclosure's frame) and what is in the way (lights, ducts, sprinklers).",
     "tape or laser measure", blanks("height above A", "structure", "in the way")),
    ("F4", "The floor itself",
     "Bare concrete, epoxy or tile? Any trench, drain or floor channel near the spots? Ask Facilities (work order "
     "R4939) whether it is a slab on grade, how thick, and whether anchors may be drilled.",
     "look; ask Facilities", blanks("surface", "trench / drain", "slab, thickness, anchors OK?")),
    ("F5", "Power",
     "The nearest 120 V outlet to each spot: distance, type (5-15, 5-20, GFCI) and the circuit label on its plate. "
     "The UR control box needs one single-phase outlet.", "tape, look",
     blanks("left spot", "right spot")),
    ("F6", "Ground",
     "The nearest building ground point (ground bar, the atomizer's bonding point, bonded conduit). With the "
     "multimeter on ohms, read it to the atomizer's frame.", "multimeter",
     blanks("where", "Ω to the frame")),
    ("F7", "Where the arm's other jobs are",
     "Height above the floor, and distance left/right and forward/back from Mark A, of: the furnace lid's knob; its "
     "latch lever; the chamber door's handle (and which side it is hinged on, how far it swings); the touchscreen's "
     "center (and which way it faces); the big red switch (a person's job, but the arm must not block it).",
     "tape", blanks("lid knob", "latch", "door handle / hinge / swing", "touchscreen", "red switch")),
]

OPTIONAL = [
    ("O1", "Stock cup height, KF face to the bottom (cup off the machine)", "~225; model 220"),
    ("O2", "The glass tube: OD, wall, length; photograph its stamp", "96-100 OD, 5-6 wall, ~110 long"),
    ("O3", "The plates' seal grooves: ID, OD and depth", "see ../repair.md"),
    ("O4", "The tie rods: thread (thread gauge) and the bolt circle (across opposite rods)", "4 × M12, ~145"),
    ("O5", "The valve: markings, bore and seat", "DN65 butterfly"),
    ("O6", "The splash plate: its size, and which way it faces (photo in place)", "not known"),
    ("O7", "The two \"Splash Catching Plates\" in the cabinet: are they the cone shields?", "compare with video 5"),
    ("O8", "The stock cup's mass (bench scale)", "~6 kg"),
]


def table_first():
    rows = []
    for n, title, how, tool, bl in FIRST:
        rows.append(f'<tr class="big"><td class="n">{n}</td><td><b>{title}{'' if title.endswith('?') else '.'}</b> {how}</td><td class="tool">{tool}</td>'
                    f'<td class="blk">{bl}</td></tr>')
    return ('<table class="t"><colgroup><col style="width:4%"><col style="width:52%"><col style="width:10%">'
            '<col style="width:34%"></colgroup><tr><th>#</th><th>What, and how</th><th>Tool</th>'
            '<th>Readings (mm)</th></tr>' + "".join(rows) + "</table>")


def table_machine(items):
    rows = []
    for n, title, how, tool, bl, now in items:
        rows.append(f'<tr><td class="n">{n}</td><td><b>{title}{'' if title.endswith('?') else '.'}</b> {how}</td><td class="tool">{tool}</td>'
                    f'<td class="blk">{bl}</td><td class="now">{now}</td></tr>')
    return ('<table class="t"><colgroup><col style="width:4%"><col style="width:46%"><col style="width:11%">'
            '<col style="width:27%"><col style="width:12%"></colgroup><tr><th>#</th><th>What, and how</th>'
            '<th>Tool</th><th>Readings (mm, °)</th><th>CAD now</th></tr>' + "".join(rows) + "</table>")


def table_base():
    rows = []
    for n, title, how, tool, bl in BASE:
        rows.append(f'<tr><td class="n">{n}</td><td><b>{title}{'' if title.endswith('?') else '.'}</b> {how}</td><td class="tool">{tool}</td>'
                    f'<td class="blk">{bl}</td></tr>')
    return ('<table class="t"><colgroup><col style="width:4%"><col style="width:51%"><col style="width:10%">'
            '<col style="width:35%"></colgroup><tr><th>#</th><th>What, and how</th><th>Tool</th>'
            '<th>Readings (mm)</th></tr>' + "".join(rows) + "</table>")


def table_optional():
    rows = []
    half = (len(OPTIONAL) + 1) // 2
    for (n1, w1, c1), (n2, w2, c2) in zip(OPTIONAL[:half], OPTIONAL[half:]):
        rows.append(f'<tr><td class="n">{n1}</td><td>{w1} <span class="now">(now: {c1})</span></td><td class="blk1"></td>'
                    f'<td class="n">{n2}</td><td>{w2} <span class="now">(now: {c2})</span></td><td class="blk1"></td></tr>')
    return ('<table class="t opt"><colgroup><col style="width:5%"><col style="width:31%"><col style="width:14%">'
            '<col style="width:5%"><col style="width:31%"><col style="width:14%"></colgroup>' + "".join(rows) + "</table>")


CSS = """
@page { size: letter; margin: 0.32in 0.36in; }
* { box-sizing: border-box; }
body { font-family: 'DejaVu Sans Condensed', 'DejaVu Sans', sans-serif; font-size: 7.15pt; line-height: 1.22;
       margin: 0; color: #111; }
h1 { font-size: 11.5pt; margin: 0 0 2px 0; }
h2 { font-size: 8.6pt; margin: 5px 0 2px 0; padding: 1px 4px; background: #222; color: #fff; }
h2.blue { background: #1f5fa8; } h2.gray { background: #777; }
.sub { font-size: 7.2pt; margin: 0 0 3px 0; }
.fields { display: flex; gap: 10px; margin: 2px 0 4px 0; font-size: 7.6pt; }
.fields span { flex: 1; border-bottom: 0.8px solid #000; padding-top: 6px; }
.box { border: 0.8px solid #444; padding: 3px 5px; margin: 0 0 3px 0; }
.box ul { margin: 1px 0 0 0; padding-left: 12px; } .box li { margin: 0 0 1px 0; }
.row { display: flex; gap: 6px; align-items: flex-start; }
.fig { text-align: center; font-size: 6.6pt; color: #333; }
.fig svg { display: block; margin: 0 auto; }
table.t { width: 100%; border-collapse: collapse; table-layout: fixed; margin: 0 0 2px 0; }
table.t th { background: #e8e8e8; font-size: 6.9pt; text-align: left; padding: 1px 3px; border: 0.6px solid #888; }
table.t td { border: 0.6px solid #888; padding: 1.5px 3px; vertical-align: top; }
td.n { font-weight: bold; text-align: center; font-size: 7.6pt; }
td.tool { font-size: 6.6pt; color: #333; }
td.now, span.now { font-size: 6.6pt; color: #555; }
td.blk { padding: 0 3px; }
td.blk1 { border-bottom: 0.6px solid #888; }
span.bl { display: block; border-bottom: 0.6px solid #aaa; min-height: 12.5px; padding-top: 1px; }
span.bl i { font-style: normal; font-size: 5.9pt; color: #666; }
tr.big span.bl { min-height: 15px; }
table.opt td { padding: 2.5px 3px; }
.pb { page-break-before: always; }
.small { font-size: 6.6pt; color: #333; }
"""



def html(split=9):
    s1, s2, s3 = sketch_side(), sketch_below(), sketch_room()
    first = table_first()
    m1, m2 = table_machine(MACHINE[:split]), table_machine(MACHINE[split:])
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<h1>Atomizer collection cup: measuring sheet for the all-catalog cup and a fixed UR10e</h1>
<div class="sub">CB 154, the AMAZEMET rePowder. For <a href="https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/647">PR 647</a>
(issue 646); the cup is in <code>robot/catalog/</code>. Bring the filled sheet and the photos back to the PR. Distances in mm unless marked.</div>
<div class="fields"><span>Date:</span><span>Measured by:</span><span>Stock cup on or off:</span><span>Photos saved to:</span></div>
<div class="row">
<div class="box" style="flex:1.05">
<b>Before you start</b>
<ul>
<li><b>Ask Gage first.</b> The atomizer must be off, cool and vented. Don't open the chamber or the furnace, and
never use compressed air near it (metal powder). Wear nitrile gloves.</li>
<li><b>Words.</b> <i>The cone</i> is the steel funnel under the chamber; the collection cup hangs from the flange at
its bottom. <i>The KF face</i> is that flange's flat bottom face. <i>The axis</i> is the cone's center line.
<i>Front</i> is where you stand to work at the cup; <i>left</i> and <i>right</i> are as you face it. <i>The new
cup</i> is a catalog adapter, a 4 in spool and a cap, joined by two 3 in clamps (drawings sheet 1).</li>
<li><b>Mark A.</b> Hold a square or a plumb line at the front edge of the cone's flange and mark the floor under it
with tape. Mark A (the floor under the axis) is 38 mm behind that mark. Measure floor distances from A.</li>
<li><b>Photograph every reading</b> with the tape or calipers in the picture.</li>
<li><b>Tools:</b> 5 m metric tape, 150 mm calipers, feeler gauges, 600 mm level, square, plumb line, dial indicator
on a magnetic base, protractor card, multimeter, flashlight, stud finder, phone.</li>
</ul></div>
<div class="fig" style="flex:1.4">{s1}<b>S1</b> Side view from the right. The cup's sizes are the catalog parts'.</div>
</div>
<h2>First: the four to measure before ordering</h2>
{first}
<h2>At the cone and the frame, in order</h2>
{m1}
<div class="pb"></div>
{m2}
<div class="row" style="margin-top:3px">
<div class="fig" style="flex:1.4">{s2}<b>S2</b> Around the cone, seen from above. Angles: 0&deg; right, 90&deg; back.</div>
<div style="flex:2.2">
<h2 class="blue" style="margin-top:0">For the fixed arm (the arm is bolted down; nothing drives away)</h2>
{table_base()}
</div></div>
<div class="row">
<div style="flex:2.15">
<h2 class="gray">Optional: only for repairing the stock cup</h2>
{table_optional()}
</div>
<div class="fig" style="flex:1.3">{s3}<b>S3</b> Floor in front of the atomizer (schematic): the support plate under the cone, the arm's pedestal, parked arm and pot stand, first and second choice.</div>
</div>
<div class="small">Generated by <code>atomizer-collection-cup/robot/measuring_sheet.py</code>. "CAD now" is what the design
assumes (<code>catalog/params_k.py</code> for the cup, <code>params_r.py</code> for the machine);
<code>robot/catalog/README.md</code> says why each matters. Where the calipers go: item 5,
<code>robot/out/img/kf_spares_guide.png</code>; item 8, <code>robot/out/img/kf_clamp_guide.png</code>. The twist collar's version of this sheet (not the current plan) is at commit 4b624328.</div>
</body></html>"""


def main():
    OUT_IMG.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        h = Path(td) / "sheet.html"
        h.write_text(html())
        chrome = shutil.which("google-chrome") or shutil.which("chromium")
        pdf = Path(td) / "sheet.pdf"
        subprocess.run([chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={pdf}", h.as_uri()], check=True, capture_output=True, timeout=120)
        shutil.copy(pdf, OUT_PDF)
    import pymupdf
    d = pymupdf.open(OUT_PDF)
    print(f"{OUT_PDF.name}: {d.page_count} pages")
    for i, pg in enumerate(d):
        pg.get_pixmap(dpi=110).save(OUT_IMG / f"measuring_sheet_p{i + 1}.png")
    if d.page_count > 2:
        print("WARNING: more than two pages")


if __name__ == "__main__":
    main()
