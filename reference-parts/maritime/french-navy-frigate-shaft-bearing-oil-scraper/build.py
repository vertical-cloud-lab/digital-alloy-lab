"""Oil scraper of a propeller shaft-line bearing of a French Navy ship, LPBF aluminum alloy by AddUp, reverse engineered
from a scan and a manual drawing of the cast-and-machined original (2023). Grade D: the case study shows a drawing and a
photo but gives no dimensions (only the +-0.4 mm tolerance); the scraper is drawn as a typical oil scraper: a curved
blade riding a shaft collar or splash plate, a thin scraping lip, an oil guide scoop and two mounting lugs. Issue 574.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "French Navy oil scraper case study", "AddUp", "2023", "https://addupsolutions.com/applications/french-navy-scraper",
           "copyrighted, cited only", "aluminum LPBF scraper for propeller shaft-line bearings, replacing an out-of-stock cast-and-machined part; +-0.4 mm; first test because it carries no critical stress"),
    Source("S2", "Oil scraper case study (PDF)", "AddUp", "2023-10", "https://addupsolutions.com/wp-content/uploads/2023/10/Oil-Scraper-Case-Study_French.pdf",
           "copyrighted, cited only", "scan and manual drawing used to reverse engineer the part"),
]
d = {
    "r_in": Dim(75.0, "est.: scrapes a shaft collar or slinger ring of about 150 mm; no size in S1/S2", "+-40 %"),
    "arc": Dim(150.0, "est.: scraper wraps about 150 deg of the collar", "+-40 deg", unit="deg"),
    "width": Dim(36.0, "est.: axial width of the scraper", "+-40 %"),
    "wall": Dim(5.0, "est.: radial thickness of the curved body", "+-2 mm"),
    "lip_t": Dim(1.5, "est.: scraping lip thickness", "+-0.5 mm"),
    "scoop_h": Dim(22.0, "est.: oil guide scoop standing off the body", "+-8 mm"),
    "lug_w": Dim(22.0, "est.: mounting lug width", "+-6 mm"),
    "lug_hole": Dim(8.5, "est.: M8 clearance hole in each lug", "+-1 mm"),
    "tol": Dim(0.4, "S1 text: tolerance +-0.4 mm", "stated"),
}
v = lambda k: float(d[k].value)
ri, wi, a, w = v("r_in"), v("width"), math.radians(v("arc")), v("wall")
ro = ri + w
a0 = -a / 2


def arc_sector(r1, r2, z0, z1, t0, t1):
    n = 24
    outer = [(r2 * math.cos(t0 + (t1 - t0) * i / n), r2 * math.sin(t0 + (t1 - t0) * i / n)) for i in range(n + 1)]
    inner = [(r1 * math.cos(t1 - (t1 - t0) * i / n), r1 * math.sin(t1 - (t1 - t0) * i / n)) for i in range(n + 1)]
    return cq.Workplane("XY").workplane(offset=z0).polyline(outer + inner).close().extrude(z1 - z0)


body = arc_sector(ri, ro, 0, wi, a0 - math.pi / 2, a0 + a - math.pi / 2)
# scraping lip: a thin blade at one end of the arc, tangent to the collar, wiping the collar surface
t0 = a0 - math.pi / 2
lip = (cq.Workplane("XY").add(arc_sector(ri, ri + v("lip_t") * 3, 0, wi, t0 - math.radians(14), t0 + 0.02).val()))
body = body.union(lip)
# oil guide scoop: a curved wall standing on the outside along the other end, closed by end plates
t1 = a0 - math.pi / 2 + a
scoop = arc_sector(ro - 0.01, ro + v("scoop_h"), 0, v("lip_t") * 2.6, t1 - math.radians(40), t1)
body = body.union(scoop)
rib = arc_sector(ro + v("scoop_h") - v("lip_t") * 2, ro + v("scoop_h"), 0, wi, t1 - math.radians(40), t1)
body = body.union(rib)
# two mounting lugs at the ends, with holes parallel to the shaft
for tt, sgn in ((t0 + math.radians(20), 1), (t1 - math.radians(45), -1)):
    cx, cy = (ro + 9) * math.cos(tt), (ro + 9) * math.sin(tt)
    lug = cq.Workplane("XY").center(cx, cy).circle(v("lug_w") / 2 + 4).extrude(wi * 0.55)
    # lug rests on the body via a short web to the arc
    web = cq.Workplane("XY").add(arc_sector(ro - 0.5, ro + 9, 0, wi * 0.55, tt - 0.12, tt + 0.12).val())
    lug = lug.union(web).cut(cq.Workplane("XY").workplane(offset=-1).center(cx, cy).circle(v("lug_hole") / 2).extrude(wi))
    body = body.union(lug)
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug="french-navy-frigate-shaft-bearing-oil-scraper", sources=S, dims=d,
    name="Oil scraper for propeller shaft-line bearings of a French Navy ship, LPBF aluminum alloy (AddUp)",
    catalog_id="french-navy-frigate-shaft-bearing-oil-scraper",
    material="AlSi10Mg",
    process="LPBF (AddUp), aluminum alloy; reverse engineered from a scan and a manual drawing",
    grade="D",
    grade_reason="S1 and S2 show a drawing and a photo of the part but no dimensions are in the text (only +-0.4 mm); the scraper is drawn as a "
                 "typical oil scraper of 150 mm collar radius, so form class is right but size is a guess.",
    plausible=["every dimension (radius, arc, width, wall, lip, scoop)", "AlSi10Mg as the alloy (S1 says aluminum alloy only)",
               "two lugs with M8 holes", "the scoop and its end rib"],
    pins_down=["an oil scraper for the shaft-line bearings, replacing a cast-and-machined original that was out of stock (S1)",
               "LPBF in an aluminum alloy; tolerance +-0.4 mm; reverse engineered from a scan and a drawing (S1, S2)",
               "wears on the splash plate and the bearing housing (S1)"],
    still_guessed=["all dimensions and the actual outline", "alloy grade", "the lug layout"],
    min_wall=1.5, min_hole=8.5,
    section_axis="z", section_at=10.0, view=(1.0, -1.0, 0.9),
    role="Keeps the shaft-line bearing continuously lubricated by scraping oil off a rotating collar and guiding it to the bearing; it rubs on the splash plate and housing (S1).",
    method="Plain CadQuery: a 150 deg curved body of 75 mm radius and 5 mm wall, 36 mm wide; a thin scraping lip at one end; a curved scoop and its end "
           "rib on the outside of the other end; two mounting lugs with M8 holes. The sources give the function and the tolerance, not "
           "the outline, so every dimension is an estimate of a part of this class.",
    section_suggestion="the whole scraper is about 160 x 120 x 36 mm; a full-size 11 mm slice through the arc and lip (36 x 60 x 11 mm) fits T3",
    print_note="About 160 mm wide, over T3's 112 mm. At about 0.31x on T3 it prints whole, flat on its side; or print a full-size 11 mm slice through the arc and lip. "
               "It is the part the source chose as a first test, since it carries no critical load.",
    notes="Size is a guess; the first test was selected because the part carries no critical mechanical stress for ship safety (S1).",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
