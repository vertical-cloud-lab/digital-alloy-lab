"""Lancaster University SLM 316L bipolar plate for a two-cell PEM fuel-cell stack: a single-serpentine hydrogen flow
field on one face and straight air channels on the other, 5 cm2 active area.
Reconstruction for issue 578 (grade C): the paper (S1, read in the open repository copy S2) states the 5 mm plate
thickness, the 5 cm2 active area, the single serpentine of 1 mm square channels, the air side's 1 mm ribs at 1 mm
spacing and the gasket rebates for 0.5 mm EPDM. The plate outline, the serpentine's passes, the two manifold holes,
the two locating-pin holes and the gasket rebate are measured from the paper's CAD figure of the serpentine design
(S2 Fig. 3), scaled so that the flow field is the stated 5 cm2; the photos of the printed plate (S2 Fig. 5) agree.
Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "An investigation into the use of additive manufacture for the production of metallic bipolar plates "
           "for polymer electrolyte fuel cell stacks", "Journal of Applied Electrochemistry (Lancaster University)",
           "2015", "https://doi.org/10.1007/s10800-015-0832-1", "copyrighted, cited only",
           "the published paper"),
    Source("S2", "Same paper, submitted version in Lancaster EPrints (eprint 73705)", "Lancaster University", "2015",
           "https://eprints.lancs.ac.uk/id/eprint/73705/", "CC BY (repository copy); figures measured, not copied",
           "plate thickness 5 mm; 5 cm2 active area on a 25 cm2 MEA; single serpentine, channel section 1 mm square; air "
           "side 1 mm ribs at 1 mm spacing; gasket rebates for 0.5 mm EPDM; nylon locating pins; two-cell stack "
           "clamped by four M5 studs; Realizer SLM 100, 316L, about 50 um layers; Fig. 3 CAD of the serpentine flow "
           "domain with manifolds, location features and gasket rebates; Fig. 5 photos of both faces of the SLM plate"),
]
s_px = math.sqrt(500.0) / 90.0  # mm per pixel of S2 Fig. 3: the 90 px square field is the stated 5 cm2 (22.36 mm)
d = {
    "plate_w": Dim(46.0, "S2 Fig. 3 (plate outline 184-186 px square at 0.2485 mm/px, the scale that makes the 90 px "
                         "field the stated 5 cm2; Fig. 5 photos agree)", "+-1"),
    "plate_t": Dim(5.0, "S2 (stated: milling set the overall plate thickness of 5 mm; the SLM plates share the CAD)", "0"),
    "active_area": Dim(5.0, "S2 (stated: 5 cm2 active area cell)", "0", unit="cm2"),
    "field": Dim(22.4, "S2 (the stated 5 cm2 as a square; Fig. 3 shows a square field, 90 px each way)", "+-0.5"),
    "chan_w": Dim(1.0, "S2 (stated: single serpentine with channel section 1 mm square)", "0"),
    "chan_d": Dim(1.0, "S2 (stated, as chan_w)", "0"),
    "n_pass": Dim(11, "S2 Fig. 3 (11 passes, walls every 4 px; Fig. 5 photo shows the same)", "+-1", unit="count"),
    "pitch": Dim(2.0, "S2 Fig. 3 (8 px = 1.99 mm); the caption's 2.41 cm2 rib contact area over the 5 cm2 field also "
                      "implies ribs of about 1 mm", "+-0.1"),
    "air_rib": Dim(1.0, "S2 (stated: 1 mm width rib current collection at a spacing of 1 mm on the air side)", "0"),
    "n_air": Dim(11, "S2 Fig. 5 (11 straight grooves on the air side, about 7.1 px apart, centered on the plate)", "+-1",
                 unit="count"),
    "air_d": Dim(1.0, "plausible: the air channels' depth is not stated (taken equal to the fuel side's)", "unknown"),
    "man_d": Dim(5.65, "S2 Fig. 3 (manifold holes 22.5-23 px across)", "+-0.3"),
    "man_x": Dim(9.8, "S2 Fig. 3 (manifold centers 39.5 px left and right of the plate center, at opposite corners of "
                      "the field)", "+-0.3"),
    "man_y": Dim(15.2, "S2 Fig. 3 (manifold centers 61 px above and below the plate center)", "+-0.3"),
    "pin_d": Dim(4.8, "S2 Fig. 3 (locating-pin holes 18-20 px across)", "+-0.4"),
    "pin_y": Dim(17.4, "S2 Fig. 3 (pin holes on the vertical center line, 70 px above and below the center)", "+-0.3"),
    "rebate_sq": Dim(29.8, "S2 Fig. 3 (gasket-rebate outline 120 px square around the field)", "+-0.5"),
    "rebate_lobe_r": Dim(7.4, "S2 Fig. 3 (lobes of 30.5 px radius around each manifold; the lobe almost meets the pin "
                              "hole and the plate edge)", "+-0.3"),
    "rebate_d": Dim(0.4, "plausible: S2 says only that the rebates' depth lets the 0.5 mm EPDM gaskets compress", "unknown"),
}
W, T = d["plate_w"].value, d["plate_t"].value
F, cw, cd = d["field"].value, d["chan_w"].value, d["chan_d"].value
n, p = int(d["n_pass"].value), d["pitch"].value
mx, my, rd = d["man_x"].value, d["man_y"].value, d["rebate_d"].value


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


plate = cq.Workplane("XY").box(W, W, T, centered=(True, True, False))
# fuel face (+z): gasket rebate = a square around the field plus a lobe around each manifold
q = d["rebate_sq"].value / 2
reb = cq.Workplane("XY").add(box(-q, q, -q, q, T - rd, T + 0.5))
for cx, cy in ((-mx, my), (mx, -my)):
    reb = reb.union(cq.Workplane("XY").center(cx, cy).circle(d["rebate_lobe_r"].value).extrude(rd + 0.5)
                    .translate((0, 0, T - rd)))
plate = plate.cut(reb)
# single serpentine, 1 mm square channels below the rebate floor; pass 0 at the top runs from the inlet manifold
zf = T - rd
h = F / 2
yc = [(n - 1) / 2 * p - i * p for i in range(n)]
cut = []
for i, y in enumerate(yc):
    x0 = -mx - cw / 2 if i == 0 else -h
    x1 = mx + cw / 2 if i == n - 1 else h
    cut.append(box(x0, x1, y - cw / 2, y + cw / 2, zf - cd, T + 0.5))
for i in range(n - 1):  # U-turns alternate right (0-1, 2-3, ...) and left (1-2, 3-4, ...)
    xr = (h - cw, h) if i % 2 == 0 else (-h, -h + cw)
    cut.append(box(xr[0], xr[1], yc[i + 1] - cw / 2, yc[i] + cw / 2, zf - cd, T + 0.5))
cut.append(box(-mx - cw / 2, -mx + cw / 2, yc[0], my, zf - cd, T + 0.5))  # inlet lead from the upper manifold
cut.append(box(mx - cw / 2, mx + cw / 2, -my, yc[-1], zf - cd, T + 0.5))  # outlet lead to the lower manifold
serp = cq.Workplane("XY").add(cut[0])  # the boxes overlap, so fuse them before cutting (a compound cut fails silently)
for b in cut[1:]:
    serp = serp.union(cq.Workplane("XY").add(b))
plate = plate.cut(serp)
# air face (z = 0): straight grooves across the whole plate, open at both edges
na, ar, ad = int(d["n_air"].value), d["air_rib"].value, d["air_d"].value
air = [box(-W / 2 - 1, W / 2 + 1, y - ar / 2, y + ar / 2, -0.5, ad)
       for y in [(na - 1) / 2 * 2 * ar - i * 2 * ar for i in range(na)]]
plate = plate.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(air)))
# through holes: two manifolds at opposite corners of the field, two locating pins on the center line
for (cx, cy), dia in (((-mx, my), d["man_d"].value), ((mx, -my), d["man_d"].value),
                      ((0, d["pin_y"].value), d["pin_d"].value), ((0, -d["pin_y"].value), d["pin_d"].value)):
    plate = plate.cut(cq.Workplane("XY").center(cx, cy).circle(dia / 2).extrude(T + 1).translate((0, 0, -0.5)))
d["model_mass"] = Dim(round(plate.val().Volume() * 7.99e-3, 1), "computed: the model in 316L at 7.99 g/cm3 (the paper "
                      "states no mass)", "-", unit="g")

part = Part(
    slug="lancaster-slm-316l-pemfc-bipolar-plate",
    name="Lancaster University SLM 316L PEM fuel-cell bipolar plate, single serpentine and air channels, 5 cm2",
    catalog_id="lancaster-slm-316l-pemfc-bipolar-plate",
    material="316L",
    process="LPBF (Realizer SLM 100)",
    grade="C",
    grade_reason="S2 states the 5 mm thickness, the 5 cm2 active area, the 1 mm square serpentine channel and the air "
                 "side's 1 mm ribs at 1 mm spacing. The plate outline, the passes, the manifold and pin holes and the "
                 "gasket rebate are measured from the paper's CAD figure (Fig. 3), scaled so the field is the stated "
                 "5 cm2; the 2 mm pass pitch read off the same figure agrees within 1 %. No dimensioned drawing.",
    sources=S,
    dims=d,
    plausible=["0.4 mm gasket-rebate depth (the paper says only that the rebate lets 0.5 mm EPDM compress)",
               "1 mm deep air channels with square corners (the photos show rounded grooves)",
               "the air-side rebates around the manifold holes, seen in the Fig. 5 photo, are not modeled",
               "square field, passes and U-turns with sharp corners"],
    pins_down=["plate 5 mm thick; 5 cm2 active area on a 25 cm2 MEA; single serpentine with a 1 mm square channel; air "
               "side ribs 1 mm wide at 1 mm spacing; rebates for 0.5 mm EPDM gaskets (S2)",
               "about 46 mm square with 11 passes at 2 mm pitch, two 5.65 mm manifold holes at opposite corners of the "
               "field, two 4.8 mm locating-pin holes and a lobed gasket rebate (S2 Fig. 3, scaled to the 5 cm2 field)",
               "316L on a Realizer SLM 100 with about 50 um layers; in a two-cell stack the SLM plates matched or slightly "
               "beat milled 316L plates of the same design in contact resistance and performance (S2)"],
    still_guessed=["the rebate and air-channel depths", "the air-side manifold rebates", "corner radii"],
    min_wall=round(p - cw, 2),
    min_hole=d["pin_d"].value,
    section_axis="x",
    section_at=0.0,
    view=(0.6, -1.2, 1.1),
    role="Bipolar plate between the two cells of a 5 cm2 PEM fuel-cell test stack: hydrogen runs through the serpentine "
         "on one face, air through straight channels on the other, and the plate carries current from cell to cell. "
         "The paper printed it by SLM to test plate designs without press tooling; it matched or slightly beat milled "
         "plates of the same design (S2).",
    method="""
1. S2 states the plate thickness (5 mm, set by the milled version that shares the CAD), the 5 cm2 active area, the
   single serpentine with a 1 mm square channel, the air side's 1 mm ribs at 1 mm spacing, and gasket rebates for
   0.5 mm EPDM.
2. S2 Fig. 3 is the CAD of the serpentine flow domain with its manifolds, location features and gasket rebates. Its
   square flow field is 90 px each way, so 0.2485 mm/px makes it the stated 5 cm2; at that scale the plate is about
   46 mm square, the passes repeat every 1.99 mm (11 passes), the manifold holes are 5.65 mm at opposite corners of
   the field, the locating-pin holes 4.8 mm on the center line, and the rebate a 29.8 mm square with a 7.4 mm lobe
   around each manifold.
3. S2 Fig. 5 photographs both faces of the SLM plate: the same serpentine and holes on the fuel side and 11 straight
   grooves on the air side. The model cuts the channels 1 mm below a 0.4 mm rebate floor (plausible) and the air
   grooves 1 mm deep (plausible) through the full width. Its mass is in the dimension table.
""",
    section_suggestion="print/whole-plate-46mm: the whole plate, full size on T3 (46 x 46 x 5 mm)",
    print_note="""
The plate is 46 x 46 x 5 mm, inside T3's usable 108 x 47 mm, so print it whole at full size, fuel face up. 1 mm
channels and ribs on both faces and a 0.4 mm rebate are within FT-1's resolution, and 316L is the original's alloy and
an FT-1 powder. Printed flat, the air grooves face the bed as 1 mm bridges; on edge, which the paper finds easiest for
thin plates, it would stand 46 mm tall, beyond T3's 11 mm.
""",
)
if __name__ == "__main__":
    print(f"model mass {d['model_mass'].value} g", file=sys.stderr)
    finish(part, cq.Workplane("XY").add(plate.val()), HERE, tol=0.03, angtol=0.2)
