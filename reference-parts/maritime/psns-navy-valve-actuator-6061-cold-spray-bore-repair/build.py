"""Aluminum 6061 hydraulic valve body of a Navy valve actuator whose internal sealing bore (about 100 mm across and nearly
200 mm deep) was rebuilt by high-pressure cold spray of 6061 powder (South Dakota School of Mines and Technology, VRC Metal
Systems, Puget Sound Naval Shipyard, the Army Research Laboratory and others; ITSC 2015, J. Therm. Spray Technol. 2016).
The repair passed bench-top service tests, was qualified as an approved repair and is in service. An additive repair of an
existing part, not a new printed one. Grade D: only the bore and the alloy are stated; the body's form is a typical
block. The ship and system are not named; treated as non-nuclear (an estimate). Issue 574 (Edison wave 5 lead).
Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Navy valve actuator repair using cold spray (Widener, Hrabe, Stamey, Hoiland, Carter, Champagne)",
           "ASM International Thermal Spray Conference (ITSC 2015), abstract", "2015",
           "https://asm.confex.com/asm/itsc15/webprogram/Paper39053.html", "copyrighted, cited only",
           "aluminum 6061 hydraulic valve body; internal sealing bores about 100 mm across and nearly 200 mm deep; gas-atomized 6061 powder, VRC Gen III high-pressure cold spray; adhesion 75.7 MPa average against a 69 MPa minimum (ASTM C633, glue failures); returned to service. Authors from SDSMT, VRC Metal Systems, Puget Sound Naval Shipyard, Mid-America Aviation and ARL"),
    Source("S2", "Application of high-pressure cold spray for an internal bore repair of a Navy valve actuator (Widener, Carter, Ozdemir, Hrabe, Hoiland, Stamey, Champagne, Eden)",
           "Journal of Thermal Spray Technology 25(1-2):193-201", "2016",
           "https://doi.org/10.1007/s11666-015-0366-4", "copyrighted, cited only (abstract as indexed by a web search; paper not read)",
           "sprayed with a 45 degree nozzle 65 mm long; average adhesion 71.4 MPa; passed all bench-top service tests, qualified as an approved repair, now in service"),
]
d = {
    "bore_d": Dim(100.0, "S1, S2: internal bore about 100 mm in diameter (stated)", "+-5 mm"),
    "bore_depth": Dim(195.0, "S1, S2: nearly 200 mm deep (stated)", "+-10 mm"),
    "L": Dim(250.0, "est.: body length along the bore (the bore is nearly 200 mm deep)", "+-50 mm"),
    "W": Dim(170.0, "est.: body width around a 100 mm bore", "+-40 mm"),
    "H": Dim(170.0, "est.: body height", "+-40 mm"),
    "repair_l": Dim(90.0, "est.: length of the sealing surface that was rebuilt (S1, S2 do not say)", "+-50 mm"),
    "repair_t": Dim(1.0, "est.: cold-spray build-up on the bore wall before machining back", "+-0.5 mm"),
    "port_d": Dim(20.0, "est.: hydraulic ports into the bore", "+-8 mm"),
    "flange_t": Dim(20.0, "est.: mounting flange at the bore's mouth", "+-8 mm"),
}
v = lambda k: float(d[k].value)
L, W, H = v("L"), v("W"), v("H")
body = cq.Workplane("XY").box(W, H, L, centered=(True, True, False)).edges("|Z").fillet(12.0)
fl = cq.Workplane("XY").workplane(offset=L - v("flange_t")).rect(W + 50, H + 50).extrude(v("flange_t")).edges("|Z").fillet(15.0)
body = body.union(fl)
# blind bore from the top (z = L) down to its stated depth
body = body.cut(cq.Workplane("XY").workplane(offset=L - v("bore_depth")).circle(v("bore_d") / 2).extrude(v("bore_depth") + 1))
# the repaired sealing band, shown as sprayed (proud of the finished bore by repair_t) partway down the bore
z0 = L - v("bore_depth") + 0.35 * v("bore_depth")
band = (cq.Workplane("XY").workplane(offset=z0).circle(v("bore_d") / 2 + 0.5).circle(v("bore_d") / 2 - v("repair_t"))
        .extrude(v("repair_l")))
body = body.union(band)
# hydraulic ports into the bore (est.)
for z in (L - v("bore_depth") + 25, L - 60):
    body = body.cut(cq.Workplane("YZ").workplane(offset=W / 2 + 1).center(0, z).circle(v("port_d") / 2).extrude(-(W / 2 - v("bore_d") / 2 + 4)))
# flange bolt holes
for sx in (-1, 1):
    for sy in (-1, 1):
        body = body.cut(cq.Workplane("XY").workplane(offset=L - v("flange_t") - 1).center(sx * (W / 2 + 10), sy * (H / 2 + 10))
                        .circle(6.5).extrude(v("flange_t") + 2))
SHAPE = cq.Workplane("XY").add(body.val())
part = Part(
    slug="psns-navy-valve-actuator-6061-cold-spray-bore-repair", sources=S, dims=d,
    name="Navy valve actuator: aluminum 6061 hydraulic valve body with its internal sealing bore rebuilt by cold spray (repair, not a new part)",
    catalog_id="psns-navy-valve-actuator-6061-cold-spray-bore-repair",
    material="Al 6061",
    process="High-pressure cold spray of gas-atomized 6061 powder (VRC Gen III) inside the bore, then machined (S1, S2)",
    grade="D",
    grade_reason="Only the bore (about 100 mm across, nearly 200 mm deep) and the alloy are stated (S1, S2); the body's outer form, "
                 "ports and the length of the repaired surface are not published.",
    plausible=["a 250 x 170 x 170 mm block with a mounting flange at the bore's mouth (est.)", "two 20 mm ports (est.)",
               "a 90 mm repaired band, shown 1 mm proud as sprayed (the real repair is machined to size)"],
    pins_down=["aluminum 6061 hydraulic valve body; bore about 100 mm across and nearly 200 mm deep (S1, S2)",
               "6061 powder by high-pressure cold spray through a 45 degree nozzle (S1, S2)",
               "adhesion 75.7 MPa average against a 69 MPa minimum (S1); passed bench-top service tests, qualified as an approved repair, in service (S2)"],
    still_guessed=["the body's outer form and size", "ports", "where in the bore the repair is and how long", "the ship and system (treated as non-nuclear, est.)"],
    min_wall=35.0, min_hole=13.0,
    section_axis="y", section_at=0.0, view=(1, -1, 0.7),
    role="Hydraulic valve actuator on a Navy ship (ship and system not named); its worn sealing bore was rebuilt by cold spray instead of replacing the body (S1, S2).",
    method="A typical block-type valve body: a blind 100 mm bore 195 mm deep from a flanged face, two ports into the bore, and the "
           "rebuilt sealing band shown as sprayed. Only the bore and alloy come from the sources.",
    section_suggestion="a 39 mm disk of body wall with a 1 mm sprayed layer on the curved bore face fits D40; it is a cold spray coupon, not an LPBF part",
    print_note="250 x 220 x 220 mm: no. Cold spray is not an LPBF process; on FT-1 the useful piece is a full-size wall coupon in AlSi10Mg to compare with sprayed 6061.",
    notes="One of the first cold spray repairs qualified for a Navy ship part, a few years before Norfolk Naval Shipyard's own repairs (the "
          "USS Wyoming and USS Seawolf actuators in this catalog). Puget Sound Naval Shipyard co-authored it. Kept on the same basis as those: "
          "the sources say a hydraulic valve actuator and nothing that places it in a reactor or propulsion plant; drop it if it turns out to be.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.1, angtol=0.3)
