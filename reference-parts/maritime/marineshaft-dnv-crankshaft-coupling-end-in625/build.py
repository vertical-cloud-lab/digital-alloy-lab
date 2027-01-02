"""Crankshaft of a marine engine (not named) whose damaged coupling end MarineShaft rebuilt with 16 layers of
Inconel 625 by laser cladding (0.8 mm each), with DNV's approval, replacing a temporary shrink-fitted ring (case
note of March 2024). Grade D: the sources (S1, S2) state the layer count and thickness, the material, the NDT and
the approval, but no dimension of the crankshaft, so a representative end of a medium-speed engine's crankshaft
(the coupling seat, the first main journal, the first web and half a crankpin) is drawn at typical sizes.
Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "MarineShaft expansion with the purchase of another and larger laser cladding system", "Cyprus Shipping News (MarineShaft's case note)",
           "2024-03-15", "https://cyprusshippingnews.com/2024/03/15/marineshaft-expansion-with-the-purchase-of-another-and-larger-laser-cladding-system/",
           "copyrighted, cited only",
           "crankshaft with damage to the coupling end, earlier repaired temporarily by shrink fitting a ring on it; surface skimmed, then 16 layers "
           "of Inconel 625 at 0.8 mm each by laser cladding; machined; final NDT by an independent third party; 'In just three days, MS repaired "
           "the crankshaft with approval from DNV'; class approvals for laser cladding on stainless steel, carbon steel, bronze and cast iron"),
    Source("S2", "Urgent repair of crankshaft coupling end and shaft seal liners (MarineShaft press release)", "Ship Technology (GlobalData)",
           "undated (page seen 2026-12-18)", "https://www.ship-technology.com/contractors/bearings/marineshaft/pressreleases/urgent-repair-of-crankshaft-coupling-end-and-shaft-seal-liners/",
           "copyrighted, cited only", "the same crankshaft case (16 layers of Inconel 625, third-party NDT, DNV approval, three days); read with a fetch tool because the page refuses the runner"),
]
d = {
    "n_layers": Dim(16, "S1, S2 stated: 16 layers of Inconel 625", "stated", unit="count"),
    "layer_t": Dim(0.8, "S1, S2 stated: each layer adds 0.8 mm", "stated"),
    "seat_d": Dim(240.0, "est.: coupling seat of a medium-speed engine's crankshaft (the engine is not named)", "+-40 %"),
    "seat_len": Dim(300.0, "est.: coupling seat length", "+-40 %"),
    "shoulder_d": Dim(280.0, "est.: shoulder between the seat and the main journal", "+-40 %"),
    "shoulder_len": Dim(40.0, "est.", "+-50 %"),
    "journal_d": Dim(300.0, "est.: first main journal", "+-40 %"),
    "journal_len": Dim(180.0, "est.", "+-40 %"),
    "web_t": Dim(110.0, "est.: crank web thickness", "+-40 %"),
    "throw": Dim(200.0, "est.: crank radius (half the stroke)", "+-40 %"),
    "web_r_main": Dim(210.0, "est.: web outline radius around the main journal", "+-30 %"),
    "web_r_pin": Dim(170.0, "est.: web outline radius around the crankpin", "+-30 %"),
    "pin_d": Dim(260.0, "est.: crankpin", "+-40 %"),
    "pin_len": Dim(100.0, "est.: half of the crankpin length (the model stops mid-pin)", "+-40 %"),
}
v = lambda k: float(d[k].value)
x = 0.0
seat = cq.Workplane("YZ").circle(v("seat_d") / 2).extrude(v("seat_len") + 0.5)
x += v("seat_len")
shoulder = cq.Workplane("YZ").workplane(offset=x).circle(v("shoulder_d") / 2).extrude(v("shoulder_len") + 0.5)
x += v("shoulder_len")
journal = cq.Workplane("YZ").workplane(offset=x).circle(v("journal_d") / 2).extrude(v("journal_len") + 0.5)
x += v("journal_len")
# web: the convex hull of a circle around the main axis and one around the crankpin (pin above the main axis, +Z)
rm, rp, th = v("web_r_main"), v("web_r_pin"), v("throw")
import math  # noqa: E402
a = math.asin((rm - rp) / th)  # the outer tangent lines' normals tilt up by a (toward the smaller circle)
pts_m = (rm * math.cos(a), rm * math.sin(a))
pts_p = (rp * math.cos(a), th + rp * math.sin(a))
web = (cq.Workplane("YZ").workplane(offset=x)
       .moveTo(pts_m[0], pts_m[1]).lineTo(pts_p[0], pts_p[1])
       .threePointArc((0, th + rp), (-pts_p[0], pts_p[1]))
       .lineTo(-pts_m[0], pts_m[1])
       .threePointArc((0, -rm), (pts_m[0], pts_m[1])).close().extrude(v("web_t") + 0.5))
x += v("web_t")
pin = cq.Workplane("YZ").workplane(offset=x).center(0, th).circle(v("pin_d") / 2).extrude(v("pin_len"))
body = seat.union(shoulder).union(journal).union(web).union(pin)
SHAPE = cq.Workplane("XY").add(body.val())
build_up = v("n_layers") * v("layer_t")

part = Part(
    slug="marineshaft-dnv-crankshaft-coupling-end-in625", sources=S, dims=d,
    name="Crankshaft of a marine engine (coupling end shown): damaged coupling seat rebuilt with 16 layers of Inconel 625 by laser cladding (DNV-approved, 2024)",
    catalog_id="marineshaft-dnv-crankshaft-coupling-end-in625",
    material="AISI 4340",
    process="Powder laser cladding (DED) of Inconel 625, 16 layers of 0.8 mm, on the skimmed coupling end; machined; third-party NDT",
    grade="D",
    grade_reason="S1 and S2 give the build (16 layers of 0.8 mm of Inconel 625), the NDT and DNV's approval but no dimension of the crankshaft "
                 "or the engine, so a representative crankshaft end at typical medium-speed sizes is drawn.",
    plausible=["every size: coupling seat Ø240 x 300 mm, main journal Ø300, web 110 mm thick, 200 mm throw, crankpin Ø260",
               "a plain cylindrical coupling seat (a ring had been shrink fitted on it, so it is drawn without a flange)",
               "only the coupling end is drawn, to mid-crankpin; the crankshaft's other throws are not",
               "crankshaft steel drawn as AISI 4340 (7.85 g/cm3); the grade is not stated"],
    pins_down=["damage to the coupling end, earlier patched by a shrink-fitted ring (S1)", f"16 layers of Inconel 625 at 0.8 mm each ({build_up:.1f} mm in all), machined (S1, S2)",
               "independent third-party NDT and DNV approval; three days (S1, S2)"],
    still_guessed=["the engine and every dimension", "how much of the 12.8 mm deposit was machined off", "the coupling's type"],
    min_wall=110.0, min_hole=None,
    section_axis="y", section_at=0.0, view=(0.8, -1.0, 0.6),
    role="Crankshaft of a ship's engine (not named); the coupling end that drives the flywheel or the shaft coupling was rebuilt by laser cladding (S1).",
    method=f"A representative crankshaft end: the cylindrical coupling seat, a shoulder, the first main journal, the first web (the hull of two "
           f"circles) and half a crankpin, all at typical medium-speed sizes, since no dimension is published. The repair deposited 16 layers of "
           f"0.8 mm ({build_up:.1f} mm, S1) on the skimmed seat and machined it back, so the clad metal lies inside the drawn seat and is not "
           f"marked.",
    section_suggestion="the crankshaft end is about 0.7 m long and 0.6 m across the web; a full-size 11 mm radial slab through the clad seat (about 13 mm of Inconel 625 over steel, 100 x 25 x 11 mm) fits T3",
    print_note="Far above FT-1 whole. The deposit is thick for a cladding (12.8 mm before machining), so a full-size coupon through it (about "
               "100 x 25 x 11 mm, Inconel 625 over a few millimeters of steel) fits T3 and would test a thick multi-layer Inconel 625 build "
               "over steel; the part itself is a laser-cladding repair, not powder bed.",
    notes="Every dimension is estimated; the crankshaft's engine, ship and owner are not named.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.3, angtol=0.3)
