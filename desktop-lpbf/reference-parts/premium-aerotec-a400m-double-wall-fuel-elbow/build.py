"""Premium Aerotec A400M double-walled titanium fuel pipe elbow (LPBF, Varel, serial production from 2016). Envelope
reconstruction for issue 430 (grade D): a 90 deg elbow with an inner fuel tube inside a sealed outer jacket; no
dimension is published, so it is sized as a 2 in fuel line.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Premium Aerotec starts series production of 3D-printed metal components (Varel)", "optics.org", "2016-03-30",
           "https://optics.org/news/7/3/45", "copyrighted, cited only",
           "double-walled pipe elbow for the A400M fuel system, previously welded cast parts, Concept Laser, January 2016"),
    Source("S2", "Premium Aerotec to additively produce first flight-critical metal parts for the Airbus A350", "VoxelMatters", "2018",
           "https://www.voxelmatters.com/premium-aerotec-additively-produce-first-flight-critical-metal-parts-airbus-a350/",
           "copyrighted, cited only", "titanium A400M parts; 2016 qualifications"),
]
d = {
    "inner_od": Dim(50.8, "est.: 2 in fuel line", "+-15 mm"),
    "inner_wall": Dim(1.2, "est.", "+-0.4 mm"),
    "outer_od": Dim(70.0, "est.: jacket leaving a 8 mm annulus", "+-15 mm"),
    "outer_wall": Dim(1.2, "est.", "+-0.4 mm"),
    "bend_r": Dim(105.0, "est.: 1.5 x jacket diameter", "+-30 mm"),
    "stub": Dim(25.0, "est.: inner tube stub beyond each jacket end", "+-10 mm"),
    "end_t": Dim(3.0, "est.: annular end closure joining the walls", "+-1 mm"),
    "port_dia": Dim(4.0, "est.: leak-detection drain port bore in the jacket", "+-1.5 mm"),
}
ri, ti = d["inner_od"].value / 2, d["inner_wall"].value
ro, to = d["outer_od"].value / 2, d["outer_wall"].value
R, st, et = d["bend_r"].value, d["stub"].value, d["end_t"].value
path = cq.Workplane("XZ").moveTo(0, 0).radiusArc((R, R), R)  # 90 deg arc from (0,0) heading +z to (R,R) heading +x


def swept(r):
    return cq.Workplane("XY").circle(r).sweep(path)


jacket = swept(ro).cut(swept(ro - to))
tube = swept(ri).cut(swept(ri - ti))
body = jacket.union(tube)
# end closures (annular) and inner-tube stubs with beads at both ends
cl0 = cq.Workplane("XY").circle(ro).circle(ri - ti).extrude(et)
st0 = cq.Workplane("XY").circle(ri).circle(ri - ti).extrude(st).translate((0, 0, -st))
bd0 = cq.Workplane("XY").circle(ri + 1.5).circle(ri - ti).extrude(3.0).translate((0, 0, -st + 4.0))
cl1 = cq.Workplane("YZ").circle(ro).circle(ri - ti).extrude(-et).translate((R, 0, R))
st1 = cq.Workplane("YZ").circle(ri).circle(ri - ti).extrude(st).translate((R, 0, R))
bd1 = cq.Workplane("YZ").circle(ri + 1.5).circle(ri - ti).extrude(3.0).translate((R + st - 7.0, 0, R))
for p in (cl0, st0, bd0, cl1, st1, bd1):
    body = body.union(p)
# leak-detection port boss on the jacket near one end
boss = cq.Workplane("YZ").circle(5.0).extrude(10.0).translate((ro - 2.0, 0, 18.0))
body = body.union(boss).cut(cq.Workplane("YZ").circle(d["port_dia"].value / 2).extrude(14.0).translate((ro - to - 1.0, 0, 18.0)))

part = Part(
    slug="premium-aerotec-a400m-double-wall-fuel-elbow",
    name="Premium Aerotec A400M double-walled titanium fuel pipe elbow (LPBF, serial production from 2016)",
    catalog_id="premium-aerotec-a400m-double-wall-fuel-elbow",
    material="Ti-6Al-4V",
    process="LPBF",
    grade="D",
    grade_reason="the sources name the part, the material family and the process line but give no dimension; the elbow "
                 "is sized as a 2 in double-walled fuel line.",
    sources=S,
    dims=d,
    plausible=["every dimension (2 in line, 90 deg, 1.5D bend)", "sealed annulus with end closures and a drain port",
               "inner-tube stubs with beads for hose or coupling joints", "Ti-6Al-4V: sources say titanium"],
    pins_down=["a double-walled elbow in the A400M fuel system, printed in titanium as one part instead of welded castings (S1, S2)"],
    still_guessed=["size, bend angle and end fittings", "internal spacers between the walls"],
    min_wall=ti, min_hole=d["port_dia"].value,
    section_axis="y", view=(1.0, -1.0, 0.6),
    role="A double-walled elbow in the fuel system of the Airbus A400M transport: an inner fuel line inside a sealed outer "
         "jacket. Premium Aerotec began serial production of the printed titanium part at Varel in January 2016, replacing "
         "an assembly of individual castings welded together (S1).",
    method="""
1. No dimension is published. The elbow is drawn as a 2 in (50.8 mm) inner tube in a 70 mm jacket, both 1.2 mm
   walls, swept through 90 deg on a 105 mm bend radius.
2. Annular end closures seal the space between the walls; 25 mm inner-tube stubs with beads take couplings; a small
   boss carries a 4 mm drain port (all plausible).
""",
    section_suggestion="a full-size 11 mm ring slice of the double wall (70 mm OD) on the T3 plate",
    print_note="""
The elbow (about 0.14 m each way, est.) is beyond FT-1 whole. A full-size 11 mm ring slice of the double wall
(70 mm across) fits the T3 plate and shows the 1.2 mm walls and the annulus; printing the inner wall needs no
supports when the axis is vertical.
""",
)

if __name__ == "__main__":
    finish(part, body, HERE, tol=0.03, angtol=0.2)
