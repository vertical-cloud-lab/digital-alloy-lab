"""The second visit's measuring sheet: only what is still needed after Audrey's readings of Dec 29.

    python robot/measuring_sheet_visit2.py   # writes robot/measuring_sheet_visit2.pdf and out/img/measuring_sheet_visit2_p{1,2}.png

The full sheet (measuring_sheet.py) stays as it is. This one lists the questions her notes and photos left open
(readings.md, photo_readings_2026-12-29.md), then the items still to measure, in the order someone would take them
at the machine, each with the picture guide that shows where the tape or calipers go (out/img/*.png, from
visit2_guides.py, kf_clamp_guide.py and kf_spares_guide.py). Item numbers are the current full sheet's. It is laid
out as HTML with the full sheet's styles and printed with headless Chrome.
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Arc, Circle, Rectangle  # noqa: E402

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


def _lab(ax, xy, text, color="k", fs=5.4, **kw):
    ax.text(*xy, text, color=color, fontsize=fs, zorder=9, **kw)


def room_sketch():
    """S1, the floor round the atomizer from above, for F1 and 14: where to look for the arm's base."""
    fig, ax = plt.subplots(figsize=(3.75, 1.95))
    ax.set_aspect("equal")
    ax.axis("off")
    wy = M["walkway_y"]
    ax.add_patch(Rectangle((-2150, -650), 4100, 650 + wy, fc="#fdf2f0", ec="#e6a39a", lw=0, hatch="///", zorder=0))
    ax.plot([-2150, 1950], [wy, wy], color=RED, lw=1.1, zorder=3)
    _lab(ax, (-2130, wy - 50), "walkway: nothing fixed in front of this line (400 mm ahead of A)", RED, va="top")
    ax.plot([M["wall_right_x"]] * 2, [-650, 1250], color="k", lw=2.0)
    _lab(ax, (M["wall_right_x"] - 30, 1200), "right wall\n1.73 m", ha="right", va="top")
    x0, x1 = M["rail_left_x"] - 20, M["rail_right_x"] + 20
    ax.add_patch(Rectangle((x0, M["chamber_front_y"]), x1 - x0, 900, fc="#eef1f4", ec="k", lw=0.6, ls="--", zorder=1))
    _lab(ax, ((x0 + x1) / 2, 640), "atomizer", ha="center", fs=5.8)
    # the side door (hinged at its back edge, ~300 swing: measured) and the tower on it (estimated)
    r = M["door_swing_r"]
    ax.plot([-403, -403], [128 - r, 128], color=PURPLE, lw=1.4, zorder=4)
    ax.add_patch(Arc((-403, 128), 2 * r, 2 * r, theta1=180, theta2=270, color=PURPLE, lw=0.6, ls="--", zorder=4))
    ax.add_patch(Rectangle((-666, -60), 263, 120, fc="#d7bde2", ec=PURPLE, lw=0.5, zorder=4))
    MS._tag(ax, (-540, 260), "14", color=PURPLE)
    _lab(ax, (-720, -230), "door's\nswing", PURPLE, fs=4.8, ha="right")
    ax.add_patch(Rectangle((-640, -440), 840, 740, fc="none", ec="#555", lw=0.5, ls=":", zorder=5))
    ax.plot([0], [0], marker="^", color=RED, ms=3.5, zorder=7)
    _lab(ax, (25, -40), "A", RED, fs=5.8, fontweight="bold", va="top")
    for (xa, xb), lab in (((-2050, -760), "F1 left"), ((330, 1650), "F1 right")):
        ax.add_patch(Rectangle((xa, wy), xb - xa, 1000, fc="none", ec=BLUE, lw=1.0, ls=(0, (4, 2)), zorder=5))
        _lab(ax, ((xa + xb) / 2, wy + 880), lab, BLUE, fs=6.2, ha="center", fontweight="bold")
    for (x, y, z), lab in ((M["red_switch"], "red switch"), (M["outlet"], "outlet")):
        ax.plot([x], [y], marker="s", ms=2.4, color="k", zorder=6)
        _lab(ax, (x - 50, y), lab, fs=4.8, ha="right", va="center")
    ax.set_xlim(-2150, 1950)
    ax.set_ylim(-650, 1250)
    return MS._svg(fig)


def close_sketch():
    """S2, close up at Mark A from above, for 1, 2b, 3, 6, 16 and Q2."""
    fig, ax = plt.subplots(figsize=(3.75, 2.35))
    ax.set_aspect("equal")
    ax.axis("off")
    wy = M["walkway_y"]
    ax.add_patch(Rectangle((-650, wy - 40), 990, 40, fc="#fdf2f0", ec="#e6a39a", lw=0, hatch="///", zorder=0))
    ax.plot([-650, 340], [wy, wy], color=RED, lw=1.1, zorder=3)
    _lab(ax, (-640, wy + 12), "walkway", RED, fs=5.0)
    # the rails, from 4 mm behind the axis back (460 left, 205 right; their width is a guess)
    for xr in (M["rail_left_x"], M["rail_right_x"]):
        ax.add_patch(Rectangle((xr - 20, M["rail_front_y"]), 40, 260, fc="#d5d8dc", ec="#555", lw=0.5, zorder=2))
    _lab(ax, (M["rail_left_x"] + 26, 230), "left rail", fs=4.8)
    _lab(ax, (M["rail_right_x"] - 26, 230), "right\nrail", fs=4.8, ha="right")
    MS._tag(ax, (M["rail_left_x"], -45), "6", color=RED)
    _lab(ax, (M["rail_left_x"] + 32, -45), "its front end", RED, fs=4.8, va="center")
    # the support plate on the floor (3), cut back to x 55 clear of the hoses
    S = K.SUPPORT
    ax.add_patch(Rectangle((S["x0"], -S["half_w"]), 55 - S["x0"], 2 * S["half_w"], fc="#fdebd0", ec=BRASS, lw=0.7,
                           zorder=3))
    ax.plot([-330, S["x0"] + 15], [-205, -S["half_w"]], color=RED, lw=0.5, zorder=4)
    MS._tag(ax, (-345, -215), "3", color=RED)
    _lab(ax, (-320, -215), "the plate's floor: 225 left\nto 55 right, 152 deep", BRASS, fs=4.8, va="center")
    # the toggle's sweep (16), 95-130 under the KF face
    ax.add_patch(Rectangle((-210, -140), 210, 265, fc="none", ec=PURPLE, lw=0.8, ls=":", zorder=4))
    MS._tag(ax, (-235, 165), "16", color=PURPLE)
    _lab(ax, (-205, 165), "the toggle sweeps here,\n95-130 under the face", PURPLE, fs=4.8, va="center")
    # the hoses (1): 66-184 right of A; their spread front to back isn't known
    ax.add_patch(Rectangle((M["coupling_r"], -45), 184 - M["coupling_r"], 90, fc="#cfe2f3", ec=BLUE, lw=0.5,
                           hatch="....", zorder=3))
    MS._tag(ax, (125, 75), "1", color=BLUE)
    _lab(ax, (125, -60), "hoses\nspread?", BLUE, fs=4.8, ha="center", va="top")
    # 2b: the level across A both ways; Q2: how far ahead the mat starts, at A and at the plate's left corner
    ax.plot([-300, 300], [0, 0], color="#1e8449", lw=1.0, zorder=5)
    ax.plot([0, 0], [-300, 300], color="#1e8449", lw=1.0, zorder=5)
    MS._tag(ax, (-300, 18), "2b", color="#1e8449")
    for xq in (0.0, S["x0"]):
        MS._arrow(ax, (xq, -S["half_w"] - 4), (xq, wy + 4), color="#777", lw=0.6)
    _lab(ax, (8, -330), "Q2: to the mat?", "#555", fs=4.8)
    ax.add_patch(Circle((0, 0), K.CLAMP3["od"] / 2, fc="#ecd9b0", ec=BRASS, lw=0.5, zorder=6))
    ax.plot([0], [0], marker="^", color=RED, ms=4, zorder=7)
    _lab(ax, (16, -14), "A", RED, fs=6, fontweight="bold", va="top")
    ax.set_xlim(-650, 340)
    ax.set_ylim(wy - 40, 262)
    return MS._svg(fig)


# (#, title, how, tool, guide, blanks)
QUICK = [
    ("Q1", "Was the 246 mm (floor to the KF face) to the bare concrete?", "yes / no"),
    ("Q2", "Where does the mat start: how far in front of Mark A, straight ahead and 225 mm to the left?",
     "ahead / 225 left"),
    ("Q3", "F3: is the atomizer 1.603 m tall (written as 6.603)?", "height"),
    ("Q4", "F2: \"use distance to wall of enclosure from above\": which distance is that?", "distance / to what"),
    ("Q5", "F7: the knob is 7 cm back: back from the chamber's front face?", "yes / from what"),
    ("Q6", "Does the cone ever swing out? If it does, which way? (If not, item 10 is done.)", "no / which way"),
    ("Q7", "The photos' tapes (photo questions 1-4): A3, 70.145: from the axis to what (the coupling's metal, the "
     "hose)? B1, 63, arrow down: from where to where (the KF face to the coupling's bottom?)? B2 and B3, 33.64 and "
     "20: across or along? A1, 166: to the near or the far side of the hose, and how high?", "A3 / B1 / B2, B3 / A1"),
    ("Q8", "The rails' 460 and 205: to their inside faces or their centers? Is E3's copper line ground or gas? Is "
     "E6 the touchscreen? (photo questions 7-9)", "rails / E3 / E6"),
]

MACHINE = [
    ("1", "The hoses from the side", "One photo of the hoses from the right side or from above, with a tape on the "
     "floor straight right from Mark A: how far they spread front to back.", "phone, tape", "photo_key_2026-12-29.jpg",
     MS.blanks("photo no. / spread front-back")),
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
    ("8", "The KF clamp", "Its stamp, and its width up and down at the hinge and at the wing nut.", "calipers",
     "kf_clamp_guide.png", MS.blanks("stamp", "hinge / nut")),
    ("14", "The ultrasonic tower and its cable", "The tower's outer end: left of Mark A, forward (-) or back (+), "
     "height; its lowest point; where the cable and air hose go (the cable's low point, 620, is done).", "tape",
     "ultrasonic_tower_guide.png", MS.blanks("outer end: left / fwd-back / up", "lowest", "cable goes to")),
    ("F7", "The furnace lid's latch, and the door's knobs", "The latch lever's top with the lid shut: height, left "
     "(-) or right (+), forward (-) or back (+); which way it opens. The side door's two black knobs: heights and "
     "positions.", "tape", "latch_guide.png", MS.blanks("latch top: up / x / y", "opens which way", "door knobs")),
    ("15", "A spare chamber port (robot only)", "Look only: where, which kind (plug, KF blank, capped branch), and "
     "its size (hex across flats, or flange OD).", "calipers, phone", "chamber_port_guide.png",
     MS.blanks("where / kind / size")),
    ("F6", "Ground", "The nearest ground point (photos E3 and E4 may be it), and ohms with the probes touching, then "
     "from it to a bare bolt on the frame. Atomizer off.", "multimeter", "ground_guide.png",
     MS.blanks("where / kind", "Ω leads / Ω to frame")),
    ("F1", "Free floor beside the atomizer, inside the 400 mm line", "The arm's base can't go out front any more. On "
     "the left, from the door out to 2 m, and on the right, from the hoses out to the wall (sketch): the free floor "
     "and what's there or above it (the door's swing, the tower's cable, a pump, outlets, the red switch).",
     "tape", "measured_plan.png", MS.blanks("left: free W × D / what's there", "right: free W × D / what's there")),
    ("4", "The centering ring (only when the cup is off, with Gage)", "Its bore, across the O-ring and the O-ring's "
     "thickness, and any stamp.", "calipers", "centering_ring_guide.png", MS.blanks("bore", "O-ring: across / thick")),
    ("5", "Spare KF parts in the cabinet", "What, how many, stamps; a blank's OD and a ring's bore.", "calipers",
     "kf_spares_guide.png", MS.blanks("what / how many", "OD / bore")),
    ("17", "Melt rate, from a run log (at a desk)", "A normal run's alloy and charge, and the time from opening the "
     "sealing rod to the crucible running empty.", "run log", "", MS.blanks("run / alloy / charge", "pour time")),
]


def table_quick():
    rows = "".join(f'<tr><td class="n">{n}</td><td>{q}</td><td class="blk">{MS.blanks(b)}</td></tr>'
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


def html(split=6):
    s1, s2 = room_sketch(), close_sketch()
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{MS.CSS}
td.tool code {{ font-size: 6.1pt; word-break: break-all; }}
</style></head><body>
<h1>Atomizer collection cup: what's left to measure after Dec 29</h1>
<div class="sub">CB 154, the AMAZEMET rePowder, for <a href="https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/647">PR 647</a>.
Audrey's Dec 29 readings are in <code>robot/readings.md</code> and her photos in <code>robot/photo_readings_2026-12-29.md</code>.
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
left rail (item 6).</li>
<li><b>Photograph every reading</b> with the tape or calipers in the picture, and post the photos on PR 647.</li>
<li><b>Tools:</b> 5 m tape, 150 mm calipers, multimeter, phone, flashlight; a few drill bits will do as feeler gauges.</li>
</ul></div>
<div class="row">
<div class="fig" style="flex:1">{s1}<b>S1</b> From above, the operator at the bottom: F1, where to look for the arm's base; 14, the ultrasonic tower (estimated); dotted, S2's area.</div>
<div class="fig" style="flex:1">{s2}<b>S2</b> Close up at Mark A: 2b, the level both ways; 3, the support plate's floor; 16, where the toggle opens; 6, the left rail's front end; 1, the hoses.</div>
</div>
<h2>Quick answers: no tools needed</h2>
{table_quick()}
<h2>At the machine, in this order</h2>
{table_machine(MACHINE[:split])}
<div class="pb"></div>
{table_machine(MACHINE[split:])}
<h2 class="gray">Not needed any more</h2>
<div class="small">Dec 24 items 6 (the cone flange's OD, measured anyway: 74.0, 73.71, 73.7), 14 (the lid station), 16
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
