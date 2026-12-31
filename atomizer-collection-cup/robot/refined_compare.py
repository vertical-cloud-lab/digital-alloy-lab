"""The atomizer this PR drew before (scene3d.py and params_r.py at 62cd0e46) against byu-vcl's refined rePowder model,
part by part.

    python robot/refined_compare.py      # writes robot/out/refined_compare.md

The refined values are read live through repowder_ref.py, so moving its pin re-runs the table on the new model; the
"before" columns are this PR's values at commit 62cd0e46, written out here. All in Mark A's frame: mm, x to the
operator's right, y back into the machine, z up from the concrete. params_r.py works in the CAD frame (z 0 at the KF
joint's mid-plane, its floor at -238), so its heights are given above its own floor (z + 238).

The photo-E row is the camera fit of 2026-12-31 (robot/photo_fit/): a pinhole camera fitted to Audrey's photo E (8182)
from points on the blue cabinet, the yellow switch plate and the lid's knob, then the chamber's outline projected for
both right ends.
"""

from pathlib import Path

import repowder_ref as RW

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "refined_compare.md"


def f(v, nd=0):
    return f"{v:.{nd}f}".replace("-", "−")


def rng(a, b, nd=0):
    return f"{f(a, nd)} to {f(b, nd)}"


def rows():
    b = RW.box
    ch, fu, ho, la, do = b("chamber"), b("furnace_body"), b("hood"), b("latch_lever"), b("door")
    st, cab, cpl, fr = b("stack_cover"), b("cabinet"), b("cone_couplings"), b("base_frame")
    hmi, sw, grip = b("hmi"), b("main_switch"), b("cone_latch_r_grip")
    pin, lid = RW.joint("latch")["point"], RW.point("lid_knob_ball")
    k0, k1 = b("clamp0"), b("clamp1")
    out_end, door_end, r_st = RW.stack_axis()
    cable_low = b("pipe_tower_cable")[4]
    tip = RW.dim("chamber.round_c_x") + RW.dim("chamber.depth") / 2
    st_ = lambda key: RW.dim_row(key)["status"]  # noqa: E731
    return [
        # part, scene3d.py before, params_r.py before, refined (status), what the drawings use now
        ("KF face above the concrete", "246", "240 (Gage, Dec 4)", f"{f(RW.face())} ({st_('cone.kf_face_z')})",
         "246; the arm study's floor moves to CAD z −244. The cup's design keeps 240; its checks re-run at 246"),
        ("Chamber: the round right end's tip, x", "**182**", "62", f"**{f(tip)}** ({st_('chamber.round_c_x')})",
         "62, the refined model. **Open:** photo E fits it farther right (below)"),
        ("Chamber: top, z", "1070", "1130", f"{f(ch[5])} ({st_('chamber.top_z')})", "refined: 60 higher"),
        ("Chamber: underside, z", "425", "420 (ROOM), 414 (MACHINE)", f"{f(RW.dim('chamber.underside_z'))} "
         f"({st_('chamber.underside_z')})", "425"),
        ("Chamber: front y, left x", "−120, −403", "−120, −403",
         f"{f(RW.dim('chamber.front_y'))} (measured), {f(RW.dim('chamber.left_x'))} (videos)", "same"),
        ("Furnace: top of the body, z", "1290", "1345", f"{f(fu[5])} (videos)", "refined: 55 higher"),
        ("Lid: top, z", "1440", "1500", f"{f(ho[5])} (videos)", "refined: 86 higher"),
        ("Lid's knob", "Audrey's reading (−180, −50, 1405)", "(−160, −15, 1463)",
         f"reading kept; the drawn ball at ({f(lid[0])}, {f(lid[1])}, {f(lid[2])}), its surface within 13 per axis",
         "the drawn knob; which point Audrey read is open (Q5)"),
        ("Lid's latch lever", "x −156, y −30, z 1105 to 1255", "pivot (−138, 72, 1330)",
         f"x {rng(la[0], la[1])}, y {rng(la[2], la[3])}, z {rng(la[4], la[5])}, pin ({f(pin[0])}, {f(pin[1])}, "
         f"{f(pin[2])}), opens {f(RW.joint('latch')['deg'])}° (videos)", "refined: 102 farther back, 89 higher"),
        ("Side door", "on x −403, z 715 to 1055", "z 775 to 1115, hinge (−423, 128), 100°",
         f"x {rng(do[0], do[1])}, z {rng(do[4], do[5])}, hinge (−423, 128), {f(RW.joint('door')['deg'])}° "
         f"(videos); Audrey's 30 cm swing against 246 to 268 drawn", "refined: 60 higher"),
        ("Side door's knobs, z", "975, 780", "1035, 840", f"{f((k0[4] + k0[5]) / 2)}, {f((k1[4] + k1[5]) / 2)} (videos)",
         "refined: 60 higher"),
        ("Ultrasonic tower: door end to outer end (x, z)", "(−410, 820) to (−655, 575), r 45",
         "box x −666 to −403, z 604 to 878",
         f"({f(door_end[0])}, {f(door_end[2])}) to ({f(out_end[0])}, {f(out_end[2])}), r {f(r_st)} (videos); "
         f"its cable down to {f(cable_low)} (620 measured)", "refined: the door end 96 farther left; item 14 asks"),
        ("Couplings: nearest edge from the axis; height", "65.97; z 183 to 304", "62; z 168 to 248",
         f"{RW.dim('couplings.edge_r'):.2f} (measured); box z {rng(cpl[4], cpl[5])}, the elbow at "
         f"{f(RW.dim('couplings.stub_z'))} (fitted to photo A, ±10)", "refined"),
        ("Hose loop: the far leg's center from the axis", "175", "(not modeled)",
         f"{f(RW.dim('couplings.loop_far_r'))}", "**175 kept**: Audrey's leg spans 166 to 184"),
        ("Stay-out zone (Dec 30)", "right of 65.97, the chamber's front to the cabinet's, floor to the elbow",
         "(none)", "the handles' and swing zones only", "**kept from this PR**"),
        ("Base frame rails", "centers at x −460 and 205, z 92 to 134, from y 4",
         "centers at x −388 and 326, z 110 to 175, from y −150",
         f"inside faces at −460 and 205: the frame spans x {rng(fr[0], fr[1])}, z {rng(fr[4], fr[5])}, "
         f"y {rng(fr[2], fr[3])} (measured; inside faces: Audrey, Dec 30)",
         "refined. Audrey remeasured the left one at 463 (Dec 30): 3 farther out, not redrawn. The arm study's "
         "rails were 154 farther forward"),
        ("Cabinet", "x −403 to 342, front y 148, z 134 to 1600", "front y 165, z 175 to 1600",
         f"x {rng(cab[0], cab[1])} (videos), front y {f(cab[2])} (measured), z {rng(cab[4], cab[5])} (top: vendor)",
         "refined; sides still from the videos"),
        ("Touchscreen", "flat on the cabinet's front at (420, 120, 1420)", "center (512, 40, 1450), turned −25°",
         f"on a swing arm: x {rng(hmi[0], hmi[1])}, z {rng(hmi[4], hmi[5])} (videos)",
         "refined. Installed (Audrey, Dec 30): links about 200 and 142, the screen about 300 tall; its heights and "
         "the wall plate's place are open (`photo_readings_2026-12-30.md`)"),
        ("Main switch (yellow plate)", "(not drawn)", "(not modeled)",
         f"x {rng(sw[0], sw[1])}, z {rng(sw[4], sw[5])} on the cabinet's front (videos)",
         "refined. Audrey's Dec 30 photos show it just under the touchscreen arm's wall plate"),
        ("Cone's handles: lowest point, z", "from the cone's CAD, raised 5 to the underside", "310",
         f"{f(grip[4])} (the drop measured, their x {f(RW.dim('handles.x'))} assumed)", "refined"),
        ("Cone and its KF flange", "this folder's CAD", "this folder's CAD",
         "the refined chute, built from this folder's parameters at 9f93493",
         "the refined chute in the machine views (within 1.7 of the CAD for 90 % of points, 4.7 at most, at the "
         "flange's collar); the CAD in the KF close-ups and sections"),
        ("Argon cylinder, vacuum pump, heat exchanger, air unit", "(not drawn)",
         "pump and heat exchanger as boxes", "all four, assumed",
         "**not drawn**: assumed, and photo E shows a cylinder chained by the right wall, not at the back left"),
        ("Collection cup", "the stock cup from this folder's CAD", "(not modeled)", "the videos' container (videos)",
         "the stock cup from the CAD (measured Dec 4)"),
    ]


PHOTO_E = [
    ("the cabinet where both models put it", "about 185"),
    ("the furnace", "about 140"),
    ("the chamber's front slots", "about 115"),
    ("the cabinet centered on the measured rails (97 farther left)", "93 to 107"),
]


def main():
    tip = RW.dim("chamber.round_c_x") + RW.dim("chamber.depth") / 2
    lines = [
        "# The atomizer before and after byu-vcl's refined model",
        "",
        f"Refined model: byu-vcl `vertical-lab/repowder/export/` at `{RW.SHA[:7]}` (pinned in `repowder_ref.py`). "
        "Before: this PR's `scene3d.py` (the guides and plan) and `params_r.py` (the arm study) at `62cd0e46`. "
        "Mark A's frame, mm: x to the operator's right, y back, z up from the concrete. Each refined value's status "
        "(measured, video, vendor, assumed) is from `repowder_dims.json`. Generated by `robot/refined_compare.py`.",
        "",
        "| Part | `scene3d.py` before | `params_r.py` before | Refined model (status) | Used now |",
        "|---|---|---|---|---|",
    ]
    for r in rows():
        lines.append("| " + " | ".join(r) + " |")
    lines += [
        "",
        "## The chamber's round right end: 62 or 182?",
        "",
        f"The refined model ends the chamber at x {f(tip)}; this PR's `scene3d.py` drew it at 182, while `params_r.py` "
        "already had 62. The 182 came in with this PR's first 3-D plan (7ed3ab9b) as an estimate, with no source "
        "recorded. The photos that show the area say:",
        "",
        "- **Photos A to D** show the cone, the couplings and the floor, but not the chamber's right end.",
        "- **Photo E** (8182) shows the end, but not the cone or Mark A. A pinhole camera fitted to the blue cabinet's "
        "top corners and front edges, the yellow switch plate and the lid's knob (41.8 px RMS; the cabinet alone 7.2 "
        "px), with the end's seam and right edge fitted on top, puts the tip at **184** (177 to 234 over pick subsets, "
        "a free focal length and the cabinet's back or top moved). Against each reference alone:",
        "",
        "| Anchored on | Tip x |",
        "|---|---|",
    ]
    lines += [f"| {a} | {b_} |" for a, b_ in PHOTO_E]
    lines += [
        "",
        "62 fails against every reference in the photo: drawn there, the end runs through the middle of the photo's "
        "front panel. So the round end very likely reaches farther right than the refined model has it, somewhere "
        "from about 95 to 235, but **the photos can't settle the number relative to the cone's axis**: everything in "
        "photo E was placed from the training videos, and the cabinet's sides were never taped. The cone's 210 mm "
        "top (assumed) reaching x 105 and its frame reaching 78 past the refined end, as byu-vcl lists, point the same "
        "way. One tape from Mark A to the round end's right edge settles it. Until then the drawings use the refined "
        "model's 62. Nothing at the cup depends on it (the chamber's underside is 179 above the KF face); the arm "
        "study's reach above the cone does, and that study waits on F1 anyway.",
        "",
        "The fit's overlay: `out/img/photoE_chamber_end_fit.jpg` (blue: tip 182, on the photo's seam and edge; red: "
        "tip 62).",
        "",
    ]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines))
    print(OUT.relative_to(HERE.parent.parent))


if __name__ == "__main__":
    main()
