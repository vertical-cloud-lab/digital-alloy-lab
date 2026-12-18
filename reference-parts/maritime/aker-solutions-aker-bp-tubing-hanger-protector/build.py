"""Tubing hanger protector for a subsea well (Aker Solutions for Aker BP), LPBF from recycled steel powder, 13 kg of powder per
protector against 227 kg for the forged one. Grade D: no dimension is published; drawn as a thin-walled cap with a lifting eye
and control-line windows, sized so its mass is about 13 kg. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "The resource savings in a 3D printing partnership", "Aker Solutions", "2023-09-06",
           "https://www.akersolutions.com/news/news-archive/2023/the-resource-savings-in-a-3d-printing-partnership", "copyrighted, cited only",
           "13 kg of steel powder per protector against 227 kg for the forged route; recycled powder from workshop waste; photo of the protector"),
    Source("S2", "Norwegian oil leader 3D prints critical subsea part", "3DPrint.com", "2023-09-22",
           "https://3dprint.com/303280/norwegian-oil-leader-3d-prints-critical-subsea-part/", "copyrighted, cited only",
           "LPBF; the protector shields the tubing hanger's hydraulic and electrical controls during tubing installation; photo"),
]
d = {
    "mass": Dim(13.0, "S1 text: 13 kg of powder per protector (taken as the part's mass)", "stated", unit="kg"),
    "OD": Dim(260.0, "est.: a cap over the tubing hanger neck, sized so the shell and ribs come to 13 kg; not published", "+-35 %"),
    "H": Dim(150.0, "est.: cap height", "+-35 %"),
    "wall": Dim(9.0, "est.: shell wall for a printed steel cap", "+-35 %"),
    "top_t": Dim(10.0, "est.: top plate thickness", "+-35 %"),
    "bore": Dim(120.0, "est.: central opening for the running tool and tubing", "+-35 %"),
    "eye_d": Dim(30.0, "est.: lifting eye hole diameter", "+-35 %"),
    "win_w": Dim(50.0, "est.: window width for the hydraulic and electrical control-line connections", "+-35 %"),
    "win_h": Dim(60.0, "est.: window height", "+-35 %"),
}
v = lambda k: float(d[k].value)
OD, H, w, tt = v("OD"), v("H"), v("wall"), v("top_t")
shell = cq.Workplane("XY").circle(OD / 2).circle(OD / 2 - w).extrude(H)
top = cq.Workplane("XY").workplane(offset=H - tt).circle(OD / 2).circle(v("bore") / 2).extrude(tt)
s = shell.union(top)
# six ribs under the top plate, a bottom rim, and two lifting lugs
for k in range(6):
    s = s.union(cq.Workplane("XY").workplane(offset=H - 50).center(OD / 4 + v("bore") / 8, 0).rect(OD / 2 - v("bore") / 2, 6).extrude(50 - tt + 1)
                .rotate((0, 0, 0), (0, 0, 1), 60 * k + 30))
s = s.union(cq.Workplane("XY").circle(OD / 2 + 6).circle(OD / 2 - w).extrude(12))
for sx in (-1, 1):
    # each lug plate is 34 mm wide and starts 1 mm inside the top plate: a 30 mm plate was tangent to the 30 mm eye and
    # only rested on the top plate, and both contacts left non-manifold edges in the STL
    lug = cq.Workplane("XZ").center(sx * (v("bore") / 2 + 35), H + 17.5).rect(34, 37).extrude(8, both=True)
    lug = lug.union(cq.Workplane("XZ").workplane(offset=-4).center(sx * (v("bore") / 2 + 35), H + 34).circle(18).extrude(8))
    lug = lug.cut(cq.Workplane("XZ").workplane(offset=-10).center(sx * (v("bore") / 2 + 35), H + 34).circle(v("eye_d") / 2).extrude(20))
    s = s.union(lug.translate((0, 0, 0)))
for ang in (0, 120, 240):
    win = cq.Workplane("XY").box(w * 4, v("win_w"), v("win_h"), centered=(False, True, False)).translate((OD / 2 - 2 * w, 0, 25)).rotate((0, 0, 0), (0, 0, 1), ang)
    s = s.cut(win)
SHAPE = s

part = Part(
    slug="aker-solutions-aker-bp-tubing-hanger-protector", sources=S, dims=d,
    name="Tubing hanger protector for a subsea well (Aker Solutions for Aker BP, LPBF)",
    catalog_id="aker-solutions-aker-bp-tubing-hanger-protector",
    material="316L",
    process="LPBF from recycled steel powder",
    grade="D",
    grade_reason="S1 gives the powder mass (13 kg against 227 kg forged) and the function; no dimension was published, so a thin-walled cap sized to about 13 kg is drawn.",
    plausible=["cylindrical thin-walled cap with a top plate, six ribs, a bottom rim and two lifting lugs", "three windows for the control-line connections",
               "stainless steel as the alloy (S1: steel powder from scrap; conventional protectors are stainless)"],
    pins_down=["LPBF protector using 13 kg of steel powder versus 227 kg for the forged route; shields the tubing hanger's hydraulic and electrical controls during tubing installation (S1, S2)"],
    still_guessed=["all dimensions", "the real interface to the hanger", "alloy"],
    min_wall=6.0, min_hole=30.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.6),
    role="A temporary cap that protects the control interfaces of a subsea tubing hanger while the tubing is run (S1, S2).",
    method="A 260 mm, 150 mm tall cap in plain CadQuery: 9 mm shell, top plate with a 120 mm opening, six ribs, a bottom rim, two lifting lugs and "
           "three windows. Sized only by the 13 kg mass of S1; the printed photo was not scaled.",
    section_suggestion="a full-size 11 mm ring segment of the shell and top plate (wall 9 mm, rim) fits T3 for testing thin steel walls; the whole cap at 0.07x fits D40",
    print_note="The cap is 260 mm across, too large for FT-1; print a 40 x 11 mm slice of the wall and rim on T3, or the whole at 0.07x on D40.",
    notes="Overlaps the downhole and well-tools thread.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.15)
