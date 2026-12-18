"""MAN marine engine cooling-water manifold (elbow distributor), re-made by Replique in m4p Brz10 bronze by LPBF.
Grade B: the main dimensions are read off the part's engineering drawing shown in S1 (flange 95 mm with 72 mm bolt
spacing, Ø40/Ø25 bore with a 15 deg taper, R1/2 top port, 25 and 49 mm heights, Ø45/Ø37 hose spigot); flange plate
thickness, boss sizes and spigot length are scaled from S1's photo. Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Bronze manifolds a marine engine", "Formnext magazine (Mesago)", "2023-12-14",
           "https://formnext.mesago.com/frankfurt/en/industry-insights/fonmag/fonmag_articles/articles/Bronze-manifolds-a-marine-engine.html",
           "copyrighted, cited only",
           "image 'MAN-Kruemmer-Drawing' (the original part drawing with a CAD render): dimensions read off it; image 'MAN-Kruemmer' "
           "(printed manifolds on a table): flange plate, bolt bosses, top boss and spigot proportions; 10 + 10 units, m4p Brz10, SLM"),
]
d = {
    "fl_len": Dim(95.0, "S1 drawing (stated: 95)", "+-0.5 mm"),
    "bolt_pitch": Dim(72.0, "S1 drawing (basic dimension [72])", "exact"),
    "lobe_r": Dim(11.75, "S1 drawing: R12 and R11.5 at the two lobes (mean); consistent with 72 + 2 x 11.75 = 95.5", "+-0.3 mm"),
    "fl_center_d": Dim(60.0, "S1 drawing: '60' in the plan view, read as the flange's central diameter", "+-5 mm",
                       note="the plan view's R40 and R10 (blend radii) are not modeled"),
    "plate_t": Dim(10.0, "S1 photo: flange plate about a fifth of the 49 mm height", "+-3 mm"),
    "boss_h": Dim(16.0, "S1 photo: bolt-lobe bosses about 1.6 x the plate", "+-4 mm"),
    "bolt_hole": Dim(11.0, "est.: M10 clearance; the drawing's hole is about 0.45 of the lobe width", "+-1.5 mm"),
    "bore_face": Dim(40.0, "S1 drawing (stated: Ø40 at the mounting face)", "+-0.3 mm"),
    "bore": Dim(25.0, "S1 drawing (stated: Ø25)", "+-0.3 mm"),
    "taper": Dim(15.0, "S1 drawing (stated: 15 deg, read as the cone half-angle from Ø40 to Ø25)", "+-1", unit="deg"),
    "spigot_z": Dim(25.0, "S1 drawing: '25' in the section, read as the spigot axis height above the mounting face", "+-3 mm"),
    "height": Dim(49.0, "S1 drawing (stated: 49, mounting face to the top of the R1/2 boss)", "+-0.5 mm"),
    "thread_len": Dim(13.0, "S1 drawing (stated: 13, the R1/2 boss/thread length)", "+-0.5 mm"),
    "r12_tap": Dim(18.6, "standard: tap drill of an R1/2 (1/2 in BSPT) female thread; thread not drawn", "+-0.3 mm"),
    "top_boss_d": Dim(30.0, "S1 photo: machined top boss about 0.65 of the spigot OD", "+-3 mm"),
    "spigot_od": Dim(45.0, "S1 drawing (stated: Ø45)", "+-0.3 mm"),
    "spigot_id": Dim(37.0, "S1 drawing (stated: Ø37)", "+-0.3 mm"),
    "spigot_len": Dim(70.0, "S1 photo: spigot end about 1.5 spigot diameters from the body axis (perspective)", "+-8 mm"),
}
v = lambda k: float(d[k].value)
pt, bp, lr = v("plate_t"), v("bolt_pitch"), v("lobe_r")
# flange: central disc + bridge + two lobe bosses (bolt line along Y, spigot along +X)
plate = (cq.Workplane("XY").circle(v("fl_center_d") / 2).extrude(pt)
         .union(cq.Workplane("XY").rect(2 * lr, bp).extrude(pt)))
lobes = cq.Workplane("XY").pushPoints([(0, bp / 2), (0, -bp / 2)]).circle(lr).extrude(v("boss_h"))
s = plate.union(lobes)
# body: vertical neck to the spigot axis, a ball at the elbow, the horizontal spigot and the top boss
zs, ro = v("spigot_z"), v("spigot_od") / 2
s = s.union(cq.Workplane("XY").circle(ro).extrude(zs))
s = s.union(cq.Workplane("XY").sphere(ro).translate((0, 0, zs)))
s = s.union(cq.Workplane("YZ").center(0, zs).circle(ro).extrude(v("spigot_len")))
s = s.union(cq.Workplane("XY").workplane(offset=zs).circle(v("top_boss_d") / 2).extrude(v("height") - zs))
# bores: 15 deg cone from Ø40 at the face to Ø25, Ø25 up to the R1/2 port, the spigot bore, bolt holes
z_cone = (v("bore_face") - v("bore")) / 2 / math.tan(math.radians(v("taper")))
s = s.cut(cq.Workplane("XY").workplane(offset=-0.01).circle(v("bore_face") / 2).workplane(offset=z_cone).circle(v("bore") / 2).loft())
z_top = v("height") - v("thread_len")
s = s.cut(cq.Workplane("XY").workplane(offset=z_cone - 0.5).circle(v("bore") / 2).extrude(z_top - z_cone + 0.5))
s = s.cut(cq.Workplane("XY").workplane(offset=z_top - 0.5).circle(v("r12_tap") / 2).extrude(v("thread_len") + 1.5))
s = s.cut(cq.Workplane("YZ").workplane(offset=0.0).center(0, zs).circle(v("spigot_id") / 2).extrude(v("spigot_len") + 1))
s = s.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints([(0, bp / 2), (0, -bp / 2)]).circle(v("bolt_hole") / 2).extrude(v("boss_h") + 2))
SHAPE = s

part = Part(
    slug="man-truck-bus-replique-bronze-cooling-water-manifold", sources=S, dims=d,
    name="MAN marine engine cooling-water manifold (elbow distributor), LPBF bronze re-make by Replique",
    catalog_id="man-truck-bus-replique-bronze-cooling-water-manifold",
    material="CuSn10 bronze (m4p Brz10)",
    process="LPBF (SLM), threads and sealing face machined",
    grade="B",
    grade_reason="main dimensions read off the part's engineering drawing shown in S1 (95, [72], R12/R11.5, Ø40, Ø25, 15 deg, "
                 "R1/2, 13, 25, 49, Ø45, Ø37); plate thickness, boss sizes and spigot length scaled from S1's photo.",
    plausible=["flange outline as a Ø60 disc plus a bridge to the bolt lobes (the drawing's R10 blends and R40 arc not modeled)",
               "elbow drawn as a ball joining the vertical neck and the horizontal spigot; spigot perpendicular to the bolt line"],
    pins_down=["two-bolt flange 95 mm long with bolts 72 mm apart, Ø40 face bore tapering at 15 deg to Ø25 (S1 drawing)",
               "R1/2 port on top with 13 mm thread, 49 mm overall height, Ø45/Ø37 hose spigot (S1 drawing)",
               "m4p Brz10 bronze, LPBF, 10 + 10 units for MAN marine engines, 2023 (S1)"],
    still_guessed=["flange plate and boss thickness", "spigot length and exact direction", "bolt hole size"],
    min_wall=4.0, min_hole=11.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.8),
    role="Cooling-water distributor bolted to a MAN marine engine: water enters through the flange and leaves by a hose "
         "spigot; the top R1/2 port takes a plug or sensor. Re-made by LPBF when the cast part went out of stock.",
    method="S1's drawing image shows the original part drawing partly covered by a render. Legible: overall flange length "
           "95 and bolt spacing [72] (basic), lobe radii R12 and R11.5, a '60' in the plan view (read as the central "
           "diameter), the section with the Ø40 face bore, a 15 deg taper to Ø25, heights 25 and 49, an R1/2 thread 13 "
           "long, and the spigot's Ø45 and Ø37. The '25' is read as the spigot axis height and the 15 deg as the cone "
           "half-angle (so the cone reaches Ø25 at 28 mm). S1's photo shows the part standing on its flange with raised "
           "bosses at the bolt lobes, a machined top boss and the spigot leaving sideways; plate thickness (about 10 mm), "
           "boss height (16 mm), top boss (Ø30) and spigot length (70 mm from the axis) are scaled from it against the "
           "Ø45 spigot.",
    section_suggestion="the whole manifold (about 92 x 95 x 49 mm) exceeds T3's 11 mm height; print it at 0.22x whole, or a full-size 11 mm slab through the flange with both bolt lobes (95 x 47 mm) on T3",
    notes="The drawing's R1/2 is a British taper pipe thread (1/2 in BSPT), drawn here as its tap drill.",
    print_note="The real part is already an LPBF bronze part about 95 x 92 x 49 mm, so it would fit FT-1's T3 only in plan: "
               "its 49 mm height exceeds the 11 mm build height. Print the 95 x 24 mm flange-and-lobe slab (11 mm) at full "
               "size to test bolt-hole and sealing-face accuracy, or the whole manifold at about 0.22x on T3 or D40.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
