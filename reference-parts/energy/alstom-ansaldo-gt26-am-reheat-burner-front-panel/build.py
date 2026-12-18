"""Alstom/Ansaldo GT26 reheat (SEV) burner front panel printed in one piece, replacing a brazed three-layer panel;
engine-tested 2016 (GT2016-57458). Reconstruction for issue 578 (grade D): only the abstract is readable; it gives
the three-layer brazed construction and the one-piece AM replacement. The panel is drawn as a flat three-layer
effusion/impingement panel around the burner opening. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Reheat burner front panel produced by additive manufacturing: challenges, strategies and engine "
           "validation (GT2016-57458)", "Alstom Power, ASME Turbo Expo 2016", "2016",
           "https://doi.org/10.1115/GT2016-57458", "copyrighted, cited only",
           "abstract only (full paper not read): the conventional front panel is three metal layers brazed together; "
           "the AM panel is one piece; qualification adapted for AM; heavy-duty engine test program"),
]
d = {
    "width": Dim(260.0, "est.: front panel of one SEV burner of the annular GT26 reheat combustor (24 burners)", "+-35 %"),
    "height": Dim(190.0, "est.", "+-35 %"),
    "opening_dia": Dim(90.0, "est.: burner exit opening", "+-30 %"),
    "hot_plate": Dim(3.0, "plausible", "+-1"),
    "gap1": Dim(4.0, "plausible: effusion plenum", "+-2"),
    "imp_plate": Dim(2.5, "plausible: impingement layer", "+-1"),
    "gap2": Dim(6.0, "plausible: feed plenum", "+-3"),
    "cold_plate": Dim(3.0, "plausible", "+-1"),
    "rib": Dim(1.8, "plausible", "+-0.6"),
    "eff_hole": Dim(0.8, "plausible: effusion holes in the hot plate", "unknown"),
    "imp_hole": Dim(1.5, "plausible: impingement holes", "unknown"),
    "pitch": Dim(10.0, "plausible", "unknown"),
}
W, H = d["width"].value, d["height"].value
ro = d["opening_dia"].value / 2
t1, g1, t2, g2, t3 = (d[k].value for k in ("hot_plate", "gap1", "imp_plate", "gap2", "cold_plate"))
rib = d["rib"].value
z1, z2, z3, z4 = t1, t1 + g1, t1 + g1 + t2, t1 + g1 + t2 + g2
T = z4 + t3
pitch = d["pitch"].value


def box(x, y, z0, z1_, w, h):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).rect(w, h).extrude(z1_ - z0)


body = box(0, 0, 0, T, W, H)
void1 = box(0, 0, z1, z2, W - 2 * 6.0, H - 2 * 6.0)
void2 = box(0, 0, z3, z4, W - 2 * 6.0, H - 2 * 6.0)
# rings round the opening keep both plena closed: the opening wall
body = body.cut(void1).cut(void2)
# ribs: a grid of walls in both gaps (stiffening and flow guides)
for z0, z1_ in ((z1, z2), (z3, z4)):
    for xr in (-W / 4, W / 4):
        body = body.union(box(xr, 0, z0 - 0.2, z1_ + 0.2, rib, H - 12.0 + 1.0))
collar = cq.Workplane("XY").circle(ro + 8.0).circle(ro).extrude(T + 6.0)
body = body.union(collar)
body = body.cut(cq.Workplane("XY").workplane(offset=-1).circle(ro).extrude(T + 8.0))
# feed slots in the cold plate (two rows) and holes in the other layers
pts_e, pts_i = [], []
nx, ny = int((W - 30) // pitch), int((H - 30) // pitch)
for i in range(nx):
    for j in range(ny):
        x = -(nx - 1) * pitch / 2 + i * pitch
        y = -(ny - 1) * pitch / 2 + j * pitch + pitch / 2     # rows offset so none sits on y = 0
        if math.hypot(x, y) < ro + 14.0 or abs(abs(x) - W / 4) < 3.0:
            continue
        pts_e.append((x, y))
        if (i + j) % 2 == 0:
            pts_i.append((x + pitch / 2, y))
pts_i = [p for p in pts_i if math.hypot(*p) > ro + 14.0 and abs(abs(p[0]) - W / 4) > 3.0 and abs(p[0]) < W / 2 - 15]
eff = cq.Workplane("XY").workplane(offset=-0.5).pushPoints(pts_e).circle(d["eff_hole"].value / 2).extrude(t1 + 1.0)
imp = cq.Workplane("XY").workplane(offset=z2 - 0.5).pushPoints(pts_i).circle(d["imp_hole"].value / 2).extrude(t2 + 1.0)
body = body.cut(eff).cut(imp)
slots = cq.Workplane("XY").workplane(offset=z4 - 0.5).pushPoints([(-W / 2 + 24.0, 0.0), (W / 2 - 24.0, 0.0)]).rect(8.0, 50.0).extrude(t3 + 1.0)
body = body.cut(slots)
body = body.translate((0, 0, -T / 2))

part = Part(
    slug="alstom-ansaldo-gt26-am-reheat-burner-front-panel",
    name="Alstom/Ansaldo GT26 reheat (SEV) burner front panel printed in one piece",
    catalog_id="alstom-ansaldo-gt26-am-reheat-burner-front-panel",
    material="Ni-based (alloy not stated)",
    process="metal AM (LPBF est.)",
    grade="D",
    grade_reason="Only the abstract of GT2016-57458 was readable: three brazed layers become one AM part. Size, "
                 "layer thicknesses, hole sizes and shape are typical values for an effusion-impingement panel.",
    sources=S,
    dims=d,
    plausible=["260 x 190 mm flat panel (the real one is curved or sector-shaped)", "three layers: 3 mm hot plate with 0.8 mm "
               "effusion holes, 2.5 mm impingement plate with 1.5 mm holes, 3 mm cold plate with feed slots, 4 and 6 mm "
               "gaps with two ribs", "90 mm burner opening with a collar", "alloy and process"],
    pins_down=["the conventional front panel is three metal layers brazed together; the AM panel is one piece (S1)",
               "avoids heavy machining and assembly steps (S1)", "AM qualification process and lifetime assessment; heavy-duty "
               "engine test program, 2016 (S1)"],
    still_guessed=["every dimension", "the cooling layout between the layers", "the alloy", "the outline"],
    min_wall=rib, min_hole=d["eff_hole"].value, section_axis="y", section_at=pitch / 2, view=(1.0, -1.1, 0.9),
    role="Front panel of the reheat (SEV) burner in the sequential second combustor of the GT26 gas turbine: it faces "
         "the hot gas around the burner outlet and is cooled by air that passes through its layers. Alstom replaced "
         "the three brazed layers with one printed panel and ran it in a heavy-duty engine test program (S1).",
    method="""
1. S1's abstract gives the three-layer brazed construction and its one-piece AM replacement; nothing else is public.
2. A 260 x 190 mm panel, 18.5 mm thick (24.5 mm with the collar) in three layers (hot plate with 0.8 mm effusion holes, impingement plate with
   1.5 mm holes, cold plate with two feed slots) with a 90 mm burner opening; all sizes are plausible.
""",
    section_suggestion="a 108 x 47 mm piece cut across the full thickness (18.5 mm) is too tall for T3 (11 mm); print "
                       "the hot plate and impingement plate as a 11 mm-tall slab, or the whole panel at about 0.25x on T3",
    print_note="""
The panel is 18.5 mm thick (24.5 mm with the collar), over FT-1's 11 mm build height; a full-size 108 x 47 mm piece of the hot plate and gap
(about 10 mm) fits the T3 plate. The 0.8 mm effusion holes are at FT-1's limit.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.25)
