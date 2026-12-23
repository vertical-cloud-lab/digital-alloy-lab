"""Saipem's first WAAM subsea flange: an 11 in API 6A 10,000 psi welding-neck flange in an ASTM A694 F65-equivalent steel,
printed by Vallourec and tested to DNVGL-ST-B203 (AMC 3). Grade B: the type, size and rating are stated (S1) and the
flange, hub and bolting dimensions are API 6A's Type 6BX 10,000 psi row for 11 in (S2). Issue 574.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
S = [
    Source("S1", "Wire Arc Additive Manufacturing for Subsea Components - The First of a Kind 3D Printed Subsea Flange "
           "(Arcangeletti et al., Saipem and Vallourec, OTC-32364-MS)", "Offshore Technology Conference", "2023-04-24",
           "https://doi.org/10.4043/32364-MS", "abstract read through OpenAlex (W4366777536); paper not read",
           "text: 11 in API 6A 10,000 psi welding neck, ASTM A694 F65-equivalent grade, DNVGL-ST-B203 AMC 3, pre-build piece, "
           "full-scale print, NDT, then destructive tests in critical areas"),
    Source("S2", "API Specification 6A, Type 6BX flanges for 10,000 psi rated working pressure, 11 in row", "American Petroleum Institute",
           "current edition", "https://www.api.org/products-and-services/standards", "standard, cited only",
           "OD 25.75 in, thickness 5.56 in, hub at base 16.88 in, bolt circle 22.25 in, 16 bolts in 1.88 in holes, ring BX-158 "
           "(values read from a reproduction of the table found by a web search; see S3 for the cross-check)"),
    Source("S3", "API flange datasheets, Type 6BX 69.0 MPa (10,000 psi), 1-13/16 to 9 in", "IKM", "2021-01-05",
           "https://www.ikm.no/getfile.php/13189030-1609850229/Import/new-equipment-catalog/WFlange%20API/472838.pdf",
           "copyrighted, cited only",
           "the 9 in sheet: 550 mm OD, 16 holes of 42 mm, BX-157; the 1-13/16, 2-9/16, 3-1/16 and 7-1/16 in sheets give 185, 230, "
           "270 and 480 mm and 8, 8, 8 and 12 holes, matching the same API table rows as S2's 11 in values"),
    Source("S4", "Technical data sheet: Style BX ring type joint gasket (TME BX)", "TME", "not dated",
           "https://cdn.shopify.com/s/files/1/0881/7528/files/TME_BX.pdf", "copyrighted, cited only",
           "a gasket maker's reproduction of API 6A's BX ring and groove table: BX-158 is the ring for 11 in at 10,000 and 15,000 "
           "psi, and its groove is 14.064 in outside diameter (G), 1.149 in wide (N) and 0.56 in deep (E), with 23 deg walls"),
]
d = {
    "bore": Dim(11.0 * IN, "S1: 11 in nominal size (API 6A bore equals the nominal size)", "+-2 %"),
    "od": Dim(25.75 * IN, "S2: flange OD, 11 in Type 6BX 10,000 psi", "+-1 %"),
    "t": Dim(5.56 * IN, "S2: total flange thickness", "+-2 %"),
    "hub_base_d": Dim(16.88 * IN, "S2: hub diameter at the flange back", "+-2 %"),
    "bc": Dim(22.25 * IN, "S2: bolt circle", "+-1 %"),
    "n_bolts": Dim(16.0, "S2: number of bolts", "stated", unit="count"),
    "hole_d": Dim(1.88 * IN, "S2: bolt hole diameter (1-3/4 in studs)", "+-2 %"),
    "neck_d": Dim(15.75 * IN, "S2 row, read as the welding neck's diameter at the weld end (est. interpretation of the column)", "+-5 %"),
    "hub_l": Dim(4.06 * IN, "S2 row, read as the hub length behind the flange (est. interpretation of the column)", "+-15 %"),
    "groove_od": Dim(14.064 * IN, "S4: BX-158 groove outside diameter G (S2 names the ring)", "+0.004/-0 in"),
    "groove_w": Dim(1.149 * IN, "S4: BX-158 groove width N at the face", "+0.004/-0 in"),
    "groove_h": Dim(0.56 * IN, "S4: BX-158 groove depth E", "+0.02/-0 in"),
    "groove_angle": Dim(23.0, "S4: angle of the groove walls (the drawing shows both walls at 23 deg)", "+-0.25", unit="deg"),
}
v = lambda k: float(d[k].value)
t, hl = v("t"), v("hub_l")
flange = cq.Workplane("XY").circle(v("od") / 2).extrude(t)
hub = cq.Workplane("XY").add(cq.Solid.makeCone(v("hub_base_d") / 2, v("neck_d") / 2, hl, cq.Vector(0, 0, t)))
s = flange.union(hub)
s = s.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("bore") / 2).extrude(t + hl + 2))
r_bc = v("bc") / 2
for k in range(int(v("n_bolts"))):
    a = 2 * math.pi * (k + 0.5) / v("n_bolts")
    s = s.cut(cq.Workplane("XY").workplane(offset=-1).center(r_bc * math.cos(a), r_bc * math.sin(a)).circle(v("hole_d") / 2).extrude(t + 2))
# BX-158 ring groove in the face (z = 0): G and N at the face, depth E, both walls at 23 deg from the axis
g_o, g_i, g_e = v("groove_od") / 2, v("groove_od") / 2 - v("groove_w"), v("groove_h")
g_t = g_e * math.tan(math.radians(v("groove_angle")))
groove = (cq.Workplane("XZ").polyline([(g_i, -1.0), (g_o, -1.0), (g_o, 0.0), (g_o - g_t, g_e), (g_i + g_t, g_e), (g_i, 0.0)])
          .close().revolve(360, (0, 0, 0), (0, 1, 0)))
s = s.cut(groove)
SHAPE = s

part = Part(
    slug="saipem-vallourec-waam-11in-api6a-subsea-flange", sources=S, dims=d,
    name="WAAM subsea welding-neck flange, 11 in API 6A 10,000 psi (Saipem, printed by Vallourec)",
    catalog_id="saipem-vallourec-waam-11in-api6a-subsea-flange",
    material="HSLA steel",
    process="WAAM (wire arc DED), then machined",
    grade="B",
    grade_reason="S1 states the type (welding neck), size (11 in) and rating (API 6A, 10,000 psi), and API 6A's Type 6BX table fixes "
                 "the flange, hub and bolting (S2, read from a reproduction of the table and cross-checked against IKM's datasheets "
                 "for the smaller sizes, S3). The BX-158 ring groove is from a gasket maker's reproduction of API 6A's groove table (S4). The neck's taper and "
                 "the length of the weld end are estimates.",
    plausible=["the hub drawn as a straight cone from the flange back to the neck diameter", "a flat face"],
    pins_down=["an 11 in API 6A 10,000 psi welding-neck flange in an ASTM A694 F65-equivalent grade, the largest part Vallourec had "
               "printed by WAAM (S1)", "made, inspected and tested to DNVGL-ST-B203 for AMC 3; a pre-build piece first, then the "
               "full-scale flange, NDT and destructive tests in its critical areas (S1)",
               "OD, thickness, hub, bolt circle, bolt count and hole size from API 6A (S2)",
               "the BX-158 ring groove: 357.2 mm outside diameter, 29.2 mm wide and 14.2 mm deep, with 23 deg walls (S4)"],
    still_guessed=["the hub taper and neck length", "the groove's corner radii", "the as-printed preform before machining"],
    min_wall=60.0, min_hole=47.8,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.8),
    role="Flanged pressure connection in a subsea pipeline system: a welding-neck flange that joins a pipe end to a 10,000 psi "
         "API 6A connection (S1).",
    method="A 654 mm flange disk, 141 mm thick, with sixteen 47.8 mm holes on a 565 mm circle and a BX-158 ring groove in its face (357.2 mm "
           "outside diameter, 29.2 mm wide, 14.2 mm deep, 23 deg walls), "
           "and a hub that tapers from 429 mm at the flange back to a 400 mm neck over 103 mm, all bored to 279 mm. The flange "
           "and bolting are API 6A's Type 6BX 10,000 psi row for 11 in (S2); S1 states the type, size, rating and alloy.",
    section_suggestion="the flange is 654 mm across; an 11 mm slab through the bore wall and a bolt hole at full size shows the "
                       "thick-section WAAM wall the qualification tested",
    print_note="Not a candidate for FT-1 at full size (a 654 mm forging-class part in pipeline steel); the 0.07x whole model shows "
               "the shape. Its value for the lab is the qualification route: DNVGL-ST-B203 AMC 3 testing of a printed pressure part.",
    notes="Saipem's 2021 R&D program; the same team's WAAM tee branch (OTC 2025) is cataloged separately. Destructive tests mean "
          "this flange was a qualification article, not a part put into service.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.2, angtol=0.2)
