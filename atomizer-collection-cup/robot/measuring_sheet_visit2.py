"""The second visit's measuring sheet: only what is still needed after Audrey's readings of Dec 29.

    xvfb-run -a python robot/measuring_sheet_visit2.py   # writes robot/measuring_sheet_visit2.pdf and out/img/measuring_sheet_visit2_p{1,2}.png

The full sheet (measuring_sheet.py) stays as it is. This one lists the questions her notes and photos left open
(readings.md, photo_readings_2026-12-29.md), then the items still to measure, in the order someone would take them
at the machine, each with the picture guide that shows where the tape or calipers go (out/img/*.png, from
visit2_guides.py, kf_clamp_guide.py and kf_spares_guide.py). Item numbers are the current full sheet's. Its two
sketches are 3-D renders of scene3d.py's model, drawn to read in black and white. It is laid out as HTML with the
full sheet's styles and printed with headless Chrome.

Updated with Audrey's answers of 2026-12-30: Q1, Q7 and Q8 are marked answered in place, so notes on a printed copy
still match; item 1 (the hoses) is done, since everything right of the couplings is out of bounds (S2 shows the zone);
and item 4 moves up beside item 8, since the cup is off now and both may be stored with it (Sterling, PR 647). From
her finished answers and Dec 30 photos (photo_readings_2026-12-30.md): F6 drops E3, which is compressed air; F7 adds
where the touchscreen arm's wall plate is; Q9 asks her two questions about those photos.
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import math  # noqa: E402

import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "catalog"))
import measuring_sheet as MS  # noqa: E402
import params_k as K  # noqa: E402
import readings as RD  # noqa: E402

OUT_PDF = HERE / "measuring_sheet_visit2.pdf"
OUT_IMG = HERE / "out" / "img"
M = RD.M
RED, BLUE, GRAY, BRASS, PURPLE = MS.RED, MS.BLUE, MS.GRAY, MS.BRASS, "#6c3483"
G = "robot/out/img/"


def _png(fig, dpi=330):
    """A matplotlib figure as an <img> tag (PNG, base64), for the 3-D sketches: sharper in print than an SVG whose
    raster gets resampled at the figure's dpi."""
    import base64
    import io
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, bbox_inches="tight", pad_inches=0.02, facecolor="white")
    plt.close(fig)
    w = fig.get_size_inches()[0]
    return (f'<img style="width:{w:.2f}in; display:block; margin:0 auto" '
            f'src="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}">')


def _tag3(ax, view, p3, text, dxy, color, fs=6.6):
    """A sheet tag (white on a dark box) beside a 3-D point, with a leader."""
    import scene3d as S
    x, y = S.px(view, p3)
    ax.annotate(text, xy=(x, y), xytext=(x + dxy[0], y + dxy[1]), fontsize=fs, color="white", fontweight="bold",
                ha="center", va="center", zorder=20, bbox=dict(boxstyle="round,pad=0.22", fc=color, ec="none"),
                arrowprops=dict(arrowstyle="-", color=color, lw=0.7, shrinkA=0, shrinkB=0))


def _lab3(ax, view, p3, text, dxy, color="k", fs=5.6, **kw):
    import scene3d as S
    x, y = S.px(view, p3)
    kw.setdefault("ha", "center")
    kw.setdefault("va", "center")
    if math.hypot(*dxy) > 40:
        ax.annotate(text, xy=(x, y), xytext=(x + dxy[0], y + dxy[1]), fontsize=fs, color=color, zorder=19,
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85),
                    arrowprops=dict(arrowstyle="-", color=color, lw=0.5, shrinkA=0, shrinkB=0), **kw)
    else:
        ax.text(x + dxy[0], y + dxy[1], text, fontsize=fs, color=color, zorder=19,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85), **kw)


def room_sketch():
    """S1, the room in 3-D from the operator's side, for F1 and 14: where to look for the arm's base. Drawn to read
    in black and white: the measured and wanted things dark, the machine see-through."""
    import scene3d as S
    pv = S.pv()
    parts = S.machine(cup=False)
    wy = M["walkway_y"]
    f1l, f1r = (-2050.0, -760.0, wy + 30, 650.0), (330.0, 1650.0, wy + 30, 650.0)
    r = M["door_swing_r"]
    hx, hy = S.DOOR["hinge"]
    arc = pv.CircularArc(pointa=(hx, hy - r, 2), pointb=(hx - r, hy, 2), center=(hx, hy, 2), resolution=40)
    ex = [(S.ring_floor(*f1l, z=S.MAT["t"] + 2, w=26), (0.10, 0.10, 0.10), 1.0),
          (S.ring_floor(*f1r, z=S.MAT["t"] + 2, w=26), (0.10, 0.10, 0.10), 1.0),
          (S.box(f1l[0], f1l[1], f1l[2], f1l[3], 0.5, 1.5), (0.62, 0.72, 0.88), 0.55),
          (S.box(f1r[0], f1r[1], f1r[2], f1r[3], S.MAT["t"] + 0.5, S.MAT["t"] + 1.5), (0.62, 0.72, 0.88), 0.55),
          (arc.tube(radius=9), (0.30, 0.18, 0.40), 1.0),
          (S.ring_floor(-640, 200, -440, 300, z=S.MAT["t"] + 3, w=9), (0.35, 0.35, 0.35), 1.0)]
    for (x, y, z) in (M["red_switch"], M["outlet"]):
        ex.append((S.box(x - 45, x + 45, y - 15, y + 15, z - 45, z + 45), (0.15, 0.15, 0.15), 1.0))
        ex.append((S.cyl((x, y, 0), (x, y, z - 45), 4), (0.45, 0.45, 0.45), 1.0))
    cam = ((-1350, -4200, 3000), (-420, 80, 300), (0, 0, 1))
    v = S.render(parts, cam, highlight=("tower",), solid=("floor", "mat", "markA", "markA_line", "walkway",
                                                          "walkway_line", "rails", "feet", "wall_base", "hoses",
                                                          "couplings"),
                 hide=("walls",), ghost=dict(cabinet=0.18, chamber=0.25, furnace=0.2, lid=0.2, door=0.35, cable=0.6,
                                             knob=0.5, door_knobs=0.5, hmi=0.25, switch=0.25, cone=0.3, handles=0.3,
                                             latch=0.3),
                 extras=ex, size=(1600, 880), view_angle=34, gray=True)
    fig = plt.figure(figsize=(3.75, 2.06))
    ax = fig.add_axes([0, 0, 1, 1])
    S.show(ax, v, crop=(0, 40, 1600, 880))
    _lab3(ax, v, (-2000, wy - 10, 10), "walkway: nothing fixed in front of this line (400 mm ahead of A)", (330, 95),
          color="#7b1f17", fs=5.4)
    _tag3(ax, v, ((f1l[0] + f1l[1]) / 2, (f1l[2] + f1l[3]) / 2, 2), "F1 left", (-260, -170), "#1b4f8a", fs=6.8)
    _tag3(ax, v, ((f1r[0] + f1r[1]) / 2, (f1r[2] + f1r[3]) / 2, 12), "F1 right", (60, -230), "#1b4f8a", fs=6.8)
    _tag3(ax, v, (S.TOWER["out_end"][0], 0, S.TOWER["out_end"][1]), "14", (-30, -230), "#4a235a")
    _lab3(ax, v, (hx - 212, hy - 212, 2), "door's\nswing", (-120, 90), color="#4a235a", fs=5.2)
    _lab3(ax, v, (0, -60, 2), "A", (25, 55), color="#7b1f17", fs=6.4, fontweight="bold")
    _lab3(ax, v, (M["wall_right_x"], -200, 160), "right wall 1.73 m", (-20, 70), fs=5.2)
    _lab3(ax, v, (-2600, wy + 200, 2), "left wall: 3.685 m from A", (40, -60), fs=5.0, ha="left")
    for (x, y, z), lab, d in ((M["red_switch"], "red switch", (-150, 20)), (M["outlet"], "outlet", (-150, -60))):
        _lab3(ax, v, (x, y, z + 45), lab, d, fs=5.0)
    _lab3(ax, v, (200, -440, 2), "S2's area", (110, 60), color="#333", fs=5.0)
    S.close(v)
    return _png(fig)


def close_sketch():
    """S2, close up at Mark A in 3-D, for 1, 2b, 3, 6, 16 and Q2: the floor under the cone from the front left."""
    import scene3d as S
    pv = S.pv()
    parts = S.machine(cup=False)
    wy = M["walkway_y"]
    Sp = K.SUPPORT
    face = M["face_to_floor"]
    lv = (0.22, 0.48, 0.30)
    ex = [(S.box(-300, 300, -14, 14, 0, 26), lv, 0.85), (S.box(-14, 14, -300, 300, 0, 26), lv, 0.45),       # 2b
          (S.box(Sp["x0"], 55.0, -Sp["half_w"], Sp["half_w"], 0.3, 2.0), (0.80, 0.62, 0.35), 0.55),       # 3
          (S.ring_floor(Sp["x0"], 55.0, -Sp["half_w"], Sp["half_w"], z=2.0, w=6), (0.45, 0.30, 0.10), 1.0),
          (S.box(-210, 0, -140, 125, face - 130, face - 95), (0.55, 0.40, 0.68), 0.30),                     # 16
          (pv.merge([S.ring_floor(-210, 0, -140, 125, z=face - 130, w=4)]), (0.30, 0.18, 0.40), 1.0)]
    for xq in (0.0, Sp["x0"]):                                                                             # Q2
        ex.append((S.arrow((xq, -Sp["half_w"] - 6, 12), (xq, wy + 6, 12), r=2.2), (0.30, 0.30, 0.30), 1.0))
    ex.append((S.stay_out_zone(), (0.12, 0.12, 0.12), 0.50, dict(edges=True, ambient=0.6)))           # Dec 30
    cam = ((-1250, -1250, 1000), (-170, 40, 110), (0, 0, 1))
    rail_front = S.box(S.RAILS["left"][0], S.RAILS["left"][1], S.RAILS["y0"], 110, S.RAILS["z"][0], S.RAILS["z"][1])
    ex.append((rail_front, (0.10, 0.10, 0.10), 1.0, dict(edges=True)))
    v = S.render(parts, cam, highlight=("hoses", "couplings"), solid=("floor", "mat", "markA", "markA_line",
                                                                       "walkway", "walkway_line", "rails", "feet",
                                                                       "tape670", "cone_flange", "side_port"),
                 hide=("walls", "wall_base", "furnace", "lid", "latch", "knob", "tower", "cable", "door",
                       "door_knobs", "hmi", "switch"),
                 ghost=dict(cabinet=0.22, chamber=0.22, cone=0.35, handles=0.35), extras=ex, size=(1600, 1000),
                 view_angle=31, gray=True)
    fig = plt.figure(figsize=(3.75, 2.34))
    ax = fig.add_axes([0, 0, 1, 1])
    S.show(ax, v, crop=(0, 0, 1600, 1000))
    _lab3(ax, v, (-560, wy - 5, 10), "walkway", (-10, 45), color="#7b1f17", fs=5.4)
    _lab3(ax, v, (S.STAY_OUT["x1"], S.STAY_OUT["y0"], 150), "stay-out zone (Dec 30):\nright of the couplings,\n"
          "down to the floor", (150, -120), color="#222", fs=5.0)
    _tag3(ax, v, (-300, 0, 26), "2b", (-110, -20), "#1e5631")
    _tag3(ax, v, (Sp["x0"] + 40, -Sp["half_w"], 2), "3", (-140, 90), "#7d4e0f")
    _lab3(ax, v, (Sp["x0"] + 40, -Sp["half_w"], 2), "the plate's floor: 225 left\nto 55 right, 152 deep",
          (-140, 160), color="#7d4e0f", fs=5.0)
    xl = sum(S.RAILS["left"]) / 2
    _tag3(ax, v, (xl, S.RAILS["y0"], S.RAILS["z"][1]), "6", (-90, -110), "#7b1f17")
    _lab3(ax, v, (xl, 60, S.RAILS["z"][1]), "left rail:\nits front end", (-150, -10), color="#7b1f17", fs=5.0)
    _tag3(ax, v, (-210, -140, face - 95), "16", (-150, -100), "#4a235a")
    _lab3(ax, v, (-210, -140, face - 95), "the toggle sweeps here,\n95-130 under the face", (-120, -160),
          color="#4a235a", fs=5.0)
    _lab3(ax, v, (0, (-Sp["half_w"] + wy) / 2, 12), "Q2: to the mat?", (95, 30), color="#333", fs=5.2)
    _lab3(ax, v, (0, -40, 2), "A", (30, 30), color="#7b1f17", fs=6.6, fontweight="bold")
    _lab3(ax, v, (sum(S.RAILS["right"]) / 2, 300, S.RAILS["z"][1]), "right rail", (60, -40), fs=5.0)
    S.close(v)
    return _png(fig)


# (#, title, how, tool, guide, blanks)
QUICK = [
    ("Q1", "Was the 246 mm (floor to the KF face) to the bare concrete? <i>Answered Dec 30: yes, every height at "
     "Mark A is to the concrete.</i>", None),
    ("Q2", "Where does the mat start: how far in front of Mark A, straight ahead and 225 mm to the left?",
     "ahead / 225 left"),
    ("Q3", "F3: is the atomizer 1.603 m tall (written as 6.603)?", "height"),
    ("Q4", "F2: \"use distance to wall of enclosure from above\": which distance is that?", "distance / to what"),
    ("Q5", "F7: the knob is 7 cm back: back from the chamber's front face?", "yes / from what"),
    ("Q6", "Does the cone ever swing out? If it does, which way? (If not, item 10 is done.)", "no / which way"),
    ("Q7", "The photos' tapes (photo questions 1-4). <i>Answered Dec 30: A3 was a step toward the 65.97; B1 is the "
     "KF face to the coupling's bottom; B2 and B3 are diameters; A1 is to the hose's near side. None is needed: "
     "everything right of the couplings, down to the floor, is out of bounds.</i>", None),
    ("Q8", "The rails' 460 and 205: to their inside faces or their centers? Is E3's copper line ground or gas? Is "
     "E6 the touchscreen? (photo questions 7-9) <i>Answered Dec 30: inside faces, remeasured about 463 and 205; E3 "
     "is compressed air into the atomizer; E6 is the touchscreen, installed, on a swing arm.</i>", None),
    ("Q9", "The Dec 30 photos: does photo H's tape (8214) start on the floor or on the base rail? Is the red rotary "
     "switch under the touchscreen a different one from Dec 29's big red switch (1.2 m left, 0.51 m up)?",
     "floor or rail / one or two"),
]

MACHINE = [
    ("2b", "The floor's flatness at Mark A", "Lay the level on the concrete across Mark A, left-right and "
     "front-back. The largest gap under it, and where: slide drill bits under it as feeler gauges, and write the "
     "biggest that fits. Any cracks within 300 mm of A.", "level, drill bits", "",
     MS.blanks("left-right: gap / where", "front-back: gap / where", "cracks")),
    ("3", "The floor where the support plate goes", "From 225 mm left of Mark A to 55 right, 76 forward to 76 back "
     "(sketch): anything on it (cables, the mat's edge)? And the rest of the floor out to the left rail.", "tape",
     "measured_plan.png", MS.blanks("on the plate's area", "out to the left rail")),
    ("6", "The left rail's front end", "So the support can be tied to it without drilling: a photo of its front end, "
     "its section (width × height) and any holes or flat faces a bar could bolt to.", "calipers, tape",
     "", MS.blanks("section W × H", "holes / flat faces")),
    ("16", "Room for the toggle to open", "Anything within 210 mm left of the axis, 95-130 mm below the KF face, from "
     "140 in front to 125 behind (sketch)? The closest thing: distance and what.", "tape", "",
     MS.blanks("closest: distance / what")),
    ("7", "The side port (at 0°)", "From the axis to its end (CAD: 48, from a photo), and its underside above the KF "
     "face (CAD: 12.4 ± 3; the KF clamp must fit under it).", "calipers", "",
     MS.blanks("axis to end / underside above face")),
    ("8", "The KF clamp", "Its stamp, and its width up and down at the hinge and at the wing nut. The cup is off "
     "now, so the clamp may be stored with it.", "calipers", "kf_clamp_guide.png", MS.blanks("stamp", "hinge / nut")),
    ("4", "The centering ring (the cup is off now)", "It may be stored with the cup. Its bore, across the O-ring and "
     "the O-ring's thickness, and any stamp.", "calipers", "centering_ring_guide.png",
     MS.blanks("bore", "O-ring: across / thick")),
    ("14", "The ultrasonic tower and its cable", "The tower's outer end: left of Mark A, forward (-) or back (+), "
     "height; its lowest point; where the cable and air hose go (the cable's low point, 620, is done).", "tape",
     "ultrasonic_tower_guide.png", MS.blanks("outer end: left / fwd-back / up", "lowest", "cable goes to")),
    ("F7", "The furnace lid's latch, the door's knobs, the touchscreen's arm", "The latch lever's top with the lid "
     "shut: height, left (-) or right (+), forward (-) or back (+); which way it opens. The side door's two black "
     "knobs: heights and positions. The touchscreen arm's wall plate (Dec 30 photos): right of A and back from A, "
     "to its pivots.", "tape", "latch_guide.png",
     MS.blanks("latch top: up / x / y", "opens which way", "door knobs", "arm's plate: right / back")),
    ("15", "A spare chamber port (robot only)", "Look only: where, which kind (plug, KF blank, capped branch), and "
     "its size (hex across flats, or flange OD).", "calipers, phone", "chamber_port_guide.png",
     MS.blanks("where / kind / size")),
    ("F6", "Ground", "The nearest ground point (photo E4's conduit may be it; E3 is compressed air), and ohms with "
     "the probes touching, then from it to a bare bolt on the frame. Atomizer off.", "multimeter", "ground_guide.png",
     MS.blanks("where / kind", "Ω leads / Ω to frame")),
    ("F1", "Free floor beside the atomizer, inside the 400 mm line", "The arm's base can't go out front any more. On "
     "the left, from the door out to 2 m, and on the right, from the hoses out to the wall (sketch): the free floor "
     "and what's there or above it (the door's swing, the tower's cable, a pump, outlets, the red switch).",
     "tape", "measured_plan.png", MS.blanks("left: free W × D / what's there", "right: free W × D / what's there")),
    ("5", "Spare KF parts in the cabinet", "What, how many, stamps; a blank's OD and a ring's bore.", "calipers",
     "kf_spares_guide.png", MS.blanks("what / how many", "OD / bore")),
    ("17", "Melt rate, from a run log (at a desk)", "A normal run's alloy and charge, and the time from opening the "
     "sealing rod to the crucible running empty.", "run log", "", MS.blanks("run / alloy / charge", "pour time")),
]


def table_quick():
    rows = "".join(f'<tr><td class="n">{n}</td><td>{q}</td><td class="blk">'
                   + (MS.blanks(b) if b else '<span style="color:#666">answered</span>') + '</td></tr>'
                   for n, q, b in QUICK)
    return ('<table class="t"><colgroup><col style="width:5%"><col style="width:67%"><col style="width:28%">'
            '</colgroup><tr><th>#</th><th>Question (from the Dec 29 notes and photos)</th><th>Answer</th></tr>'
            + rows + "</table>")


def table_machine(items):
    rows = []
    for n, title, how, tool, guide, bl in items:
        g = f'<code>{guide}</code>' if guide else "-"
        rows.append(f'<tr><td class="n">{n}</td><td><b>{title}.</b> {how}</td><td class="tool">{tool}</td>'
                    f'<td class="tool">{g}</td><td class="blk">{bl}</td></tr>')
    return ('<table class="t"><colgroup><col style="width:4.5%"><col style="width:44%"><col style="width:9.5%">'
            '<col style="width:15%"><col style="width:27%"></colgroup><tr><th>#</th><th>What, and how</th>'
            '<th>Tool</th><th>Guide</th><th>Readings (mm)</th></tr>' + "".join(rows) + "</table>")


def html(split=5):
    s1, s2 = room_sketch(), close_sketch()
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{MS.CSS}
td.tool code {{ font-size: 6.1pt; word-break: break-all; }}
</style></head><body>
<h1>Atomizer collection cup: what's left to measure after Dec 29</h1>
<div class="sub">CB 154, the AMAZEMET rePowder, for <a href="https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/647">PR 647</a>.
Audrey's Dec 29 readings and Dec 30 answers are in <code>robot/readings.md</code>, and her photos in <code>robot/photo_readings_2026-12-29.md</code> and <code>-12-30.md</code>.
This sheet has only what's still open. Item numbers are the full sheet's (<code>robot/measuring_sheet.pdf</code>). Each line's
guide, in <code>{G}</code>, shows where the tape or calipers go: print it or open it on a phone. Distances in mm from
Mark A (the floor under the cone's axis); left and right as you face the machine.</div>
<div class="fields"><span>Date:</span><span>Measured by:</span><span>Stock cup on or off:</span><span>Photos saved to:</span></div>
<div class="box"><b>Before you start</b>
<ul>
<li><b>Ask Gage first.</b> The atomizer must be off, cool and vented. Don't open the chamber or the furnace, and never
use compressed air near it (metal powder). Wear nitrile gloves.</li>
<li><b>New since Dec 29:</b> nothing fixed may stand more than 400 mm in front of Mark A (the walkway), and we avoid
drilling the floor. So the arm's base moves beside the atomizer (F1), and the support under the cup gets tied to the
left rail (item 6). <b>Since Dec 30:</b> every height is to the concrete, and the area right of the couplings is out of
bounds, down to the floor, so item 1 (the hoses) is done.</li>
<li><b>Photograph every reading</b> with the tape or calipers in the picture, and post the photos on PR 647.</li>
<li><b>Tools:</b> 5 m tape, 150 mm calipers, multimeter, phone, flashlight; a few drill bits will do as feeler gauges.</li>
</ul></div>
<div class="row">
<div class="fig" style="flex:1">{s1}<b>S1</b> The room in 3-D, seen from the operator's side: F1, where to look for the arm's base; 14, the ultrasonic tower (estimated); dotted, S2's area.</div>
<div class="fig" style="flex:1">{s2}<b>S2</b> Close up at Mark A, in 3-D from the front left: 2b, the level both ways; 3, the support plate's floor; 16, where the toggle opens; 6, the left rail's front end; gray box, the stay-out zone (Dec 30).</div>
</div>
<h2>Quick answers: no tools needed</h2>
{table_quick()}
<h2>At the machine, in this order</h2>
{table_machine(MACHINE[:split])}
<div class="pb"></div>
{table_machine(MACHINE[split:])}
<h2 class="gray">Not needed any more</h2>
<div class="small">Item 1 (the hoses): done Dec 30, since everything right of the couplings is out of bounds. Dec 24 items 6 (the cone flange's OD, measured anyway: 74.0, 73.71, 73.7), 14 (the lid station), 16
and 17 (the sensor mounts): the twist collar's only. Item 9's dial-indicator test: the face is "mostly level", which will
do. Item 10, if the cone never swings (Q6). O1-O8: only for repairing the stock cup.</div>
<div class="small" style="margin-top:4px">Generated by <code>atomizer-collection-cup/robot/measuring_sheet_visit2.py</code>.
What each reading changes: <code>robot/readings.md</code>.</div>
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
        pg.get_pixmap(dpi=110).save(OUT_IMG / f"measuring_sheet_visit2_p{i + 1}.png")
    if d.page_count > 2:
        print("WARNING: more than two pages")


if __name__ == "__main__":
    main()
