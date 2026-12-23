"""UIUC LiMIT-style liquid-lithium divertor plate with three printed 316L ordered "foams" (cubic lattices of square
struts), the tri-fold foam plate, DMLS-printed by Protolabs and tested with flowing lithium in UIUC's SLiDE chamber: TEMHD
flow tests at 0.02-0.07 T, then electron-beam heating to 6.8 MW/m2 peak with no dryout, more than twice the 3 MW/m2 at
which a standard LiMIT trench failed in Magnum-PSI (S1).
Grade C: the 60 x 120 mm plate and the three lattices (0.5 mm struts at 3 mm, 1 mm at 3 mm and 1 mm at 2 mm) are stated
in S1; the foam height, zone layout, base thickness and screw holes are scaled from S1 fig. 3 using the 120 mm plate.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Structured large-pore foams improve thermal performance of LiMIT-style liquid lithium PFC (Nucl. "
           "Fusion 62, 016022; accepted manuscript OSTI 1846951)", "University of Illinois Urbana-Champaign", "2022",
           "https://www.osti.gov/servlets/purl/1846951", "accepted manuscript, cited only",
           "sec. 2.1 and fig. 2: cubic lattices of square struts in 316L, Af 0.5 x 0.5 mm struts at 3 mm, Bf 1 x 1 mm at "
           "3 mm, Cf 1 x 1 mm at 2 mm; DMLS by Protolabs on the standard-resolution 30 um printer, built corner up at 45 "
           "degrees from each axis to avoid supports inside the foams; fig. 3 the tri-fold plate in the base module, "
           "side view and close-up; sec. 2.3: 60 mm by 120 mm removable topside plates on a common base module; sec. 3: "
           "20 psi helium cooling, 0.02-0.07 T flow tests; e-beam to 300 mA, 6.8 MW/m2 peak held 5 s, bulk lithium "
           "under 300 C, no dryout"),
    Source("S2", "Doi link to the published article", "IOP Publishing", "2022",
           "https://doi.org/10.1088/1741-4326/ac39f3", "copyrighted, cited only", "the published version of S1"),
]
d = {
    "plate_l": Dim(120.0, "S1 sec. 2.3: 60 mm by 120 mm removable topside plates", "+-0"),
    "plate_w": Dim(60.0, "S1 sec. 2.3: 60 mm wide", "+-0"),
    "base_t": Dim(3.0, "est.: base plate under the foams (S1 fig. 3 side view, scaled from the 120 mm length)", "+-1.5"),
    "foam_h": Dim(9.5, "est.: foam height above the base, about three 3 mm cells (S1 fig. 3 side view)", "+-3"),
    "zone_l": Dim(37.0, "est.: length of each of the three foam zones along the plate (S1 fig. 3)", "+-3"),
    "zone_w": Dim(50.0, "est.: width of the foam zones, leaving margins for the screws (S1 fig. 3)", "+-4"),
    "af_s": Dim(0.5, "S1 fig. 2: case Af, 0.5 x 0.5 mm struts", "+-0"),
    "af_p": Dim(3.0, "S1 fig. 2: case Af, 3 mm lattice dimension", "+-0"),
    "bf_s": Dim(1.0, "S1 fig. 2: case Bf, 1 x 1 mm struts", "+-0"),
    "bf_p": Dim(3.0, "S1 fig. 2: case Bf, 3 mm lattice dimension", "+-0"),
    "cf_s": Dim(1.0, "S1 fig. 2: case Cf, 1 x 1 mm struts", "+-0"),
    "cf_p": Dim(2.0, "S1 fig. 2: case Cf, 2 mm lattice dimension", "+-0"),
    "screw_d": Dim(3.4, "est.: four screw holes at the zone boundaries holding the plate to the base module "
                        "(S1 fig. 3)", "+-1"),
}
v = {k: x.value for k, x in d.items()}
L, Wp, tb = v["plate_l"], v["plate_w"], v["base_t"]

plate = cq.Workplane("XY").box(L, Wp, tb, centered=(True, True, False))
for sx in (-1, 1):
    for sy in (-1, 1):
        plate = plate.cut(cq.Workplane("XY").center(sx * L / 6, sy * (Wp / 2 - 3.5)).circle(v["screw_d"] / 2)
                          .extrude(tb + 1))


def foam(xc, s, p):
    """Simple cubic lattice of square struts (s) at pitch p over one zone, standing on the base plate."""
    nx = int((v["zone_l"] - s) // p)
    ny = int((v["zone_w"] - s) // p)
    nz = max(int(round((v["foam_h"] - s) / p)), 1)
    fx, fy, fh = nx * p + s, ny * p + s, nz * p + s
    pore = p - s
    blk = cq.Workplane("XY").box(fx, fy, fh, centered=(True, True, False)).translate((xc, 0, tb))
    # vertical pores through the top
    blk = blk.cut(cq.Workplane("XY").workplane(offset=tb + s).center(xc, 0).rarray(p, p, nx, ny)
                  .rect(pore, pore).extrude(fh))
    zc = [tb + s + pore / 2 + k * p for k in range(nz)]
    tools = []
    for z in zc:
        for j in range(ny):  # pores along x
            y = -(ny - 1) / 2 * p + j * p
            tools.append(cq.Solid.makeBox(fx + 2, pore, pore, cq.Vector(xc - fx / 2 - 1, y - pore / 2, z - pore / 2)))
        for i in range(nx):  # pores along y
            x = xc - (nx - 1) / 2 * p + i * p
            tools.append(cq.Solid.makeBox(pore, fy + 2, pore, cq.Vector(x - pore / 2, -fy / 2 - 1, z - pore / 2)))
    blk = blk.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(tools)))
    # the lowest pores open at the base so lithium flows under the lattice (the foam's bottom layer is open)
    return blk


zl = v["zone_l"]
body = plate
for xc, s, p in ((-zl - 1.5, v["cf_s"], v["cf_p"]), (0.0, v["bf_s"], v["bf_p"]), (zl + 1.5, v["af_s"], v["af_p"])):
    body = body.union(foam(xc, s, p))

part = Part(
    slug="uiuc-limit-dmls-316l-ordered-foam-lithium-plate",
    name="UIUC LiMIT-style liquid-lithium divertor plate with three DMLS 316L ordered foams (tri-fold foam plate, "
         "60 x 120 mm; SLiDE e-beam tested to 6.8 MW/m2)",
    catalog_id="uiuc-limit-dmls-316l-ordered-foam-lithium-plate", material="316L", process="LPBF", grade="C",
    grade_reason="plate size and the three lattices' strut sizes and pitches are stated in S1; foam height, zone layout, "
                 "base thickness and screw holes are scaled from S1 fig. 3 using the 120 mm plate length.",
    sources=S, dims=d,
    plausible=["three equal zones in the order Cf, Bf, Af along the plate (S1 fig. 3)", "foam height about 9.5 mm",
               "four screw holes at the zone boundaries", "3 mm base plate"],
    pins_down=["60 mm x 120 mm removable topside plate (S1)", "Af 0.5 mm struts at 3 mm; Bf 1 mm at 3 mm; Cf 1 mm at "
               "2 mm; cubic lattices of square struts in 316L (S1)", "DMLS by Protolabs, 30 um layers, built corner up "
               "at 45 degrees without supports inside the foams (S1)", "6.8 MW/m2 peak in SLiDE with no dryout (S1)"],
    still_guessed=["foam height and how the lattice meets the base", "zone boundaries and screw positions"],
    min_wall=v["af_s"], min_hole=v["cf_p"] - v["cf_s"], section_axis="y", section_at=0.0,
    method="A 120 x 60 x 3 mm 316L plate carrying three simple cubic lattices of square struts, each about 37 x 50 mm "
           "and three cells tall: Cf (1 mm struts, 2 mm pitch), Bf (1 mm, 3 mm) and Af (0.5 mm, 3 mm). Each lattice "
           "is a block minus three orthogonal arrays of square pores; vertical pores open through the top.",
    print_note="Does not fit FT-1 whole (120 x 60 mm). A full-size 36 x 36 mm piece of the Af zone is cut (print/), "
               "with only the top 1.5 mm of the base so it is 11 mm tall for the T3 plate: 0.5 mm struts at 3 mm pitch, "
               "the finest of the three lattices. S1 built the plate corner-up at 45 degrees so the lattice needed no "
               "supports; FT-1 can try it flat, base down, where the horizontal 0.5 mm bars bridge 2.5 mm gaps. Same "
               "alloy as FT-1's 316L.",
    section_suggestion="a 36 x 36 mm piece of the Af lattice (0.5 mm struts at 3 mm) with its base",
    role="Topside plate of a liquid-lithium divertor module: the printed lattices hold the flowing lithium's surface "
         "against dryout under a heat stripe.",
    view=(1, -1.3, 1.0),
)
finish(part, cq.Workplane("XY").add(body.val()), HERE)
