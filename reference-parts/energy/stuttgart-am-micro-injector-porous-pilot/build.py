"""University of Stuttgart AM micro-injector / static mixer with a porous pilot plate (flashback arrestor), IN718 LPBF.
Reconstruction for issue 578 (grade D): the paper (S1, CC BY) states 400 um microchannels, 200 um micropores and porosity
0.32 in the porous region; the body size, layout and pore pattern are plausible. A few hundred features are drawn, not the
thousands of the real part. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "AM enabled injection systems for enhanced fuel flexibility", "E3S Web of Conferences 663:01012", "2025",
           "https://doi.org/10.1051/e3sconf/202566301012", "CC BY 4.0",
           "IN718 micro-injector with static mixer and a porous pilot plate; 400 um microchannels, 200 um micropores, porosity 0.32 in the porous region; LPBF (75 W, 1,000 mm/s, 20 um layers, 30 um spot); 80% H2 / 20% CH4 with air at equivalence ratio 0.55 (1,647 K adiabatic flame temperature); read through the Edison literature answer"),
    Source("S2", "Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers",
           "this repository, edison/hydrogen-fuelcells-csp-hx/answer.md", "2026-12-17",
           "edison/hydrogen-fuelcells-csp-hx/answer.md", "search summary (ours)", "summary"),
]
d = {
    "chan_dia": Dim(0.4, "S1 (stated: 400 um microchannels)", "+-0.05"),
    "pore_dia": Dim(0.2, "S1 (stated: 200 um micropores)", "+-0.03"),
    "porosity": Dim(0.32, "S1 (stated, porous region)", "+-0.03", unit="-"),
    "pore_pitch": Dim(0.336, "derived: hex pattern of 0.2 mm pores giving porosity 0.32", "+-0.02"),
    "body_dia": Dim(24.0, "est.: lab-scale injector insert", "+-8"),
    "body_h": Dim(12.0, "est.", "+-4"),
    "chan_pitch": Dim(1.1, "est.: plausible hex pitch for 400 um channels", "+-0.3"),
    "chan_field_r": Dim(9.0, "est.", "+-3"),
    "pilot_dia": Dim(6.0, "est.", "+-2"),
    "pilot_t": Dim(2.5, "est.: porous plate thickness", "+-1"),
}
R, H = d["body_dia"].value / 2, d["body_h"].value
dc, dp = d["chan_dia"].value, d["pore_dia"].value
pc, pp = d["chan_pitch"].value, d["pore_pitch"].value
rf, rpil, tp = d["chan_field_r"].value, d["pilot_dia"].value / 2, d["pilot_t"].value


def hexpts(rmax, pitch, rmin=0.0):
    pts, n = [], int(rmax / pitch) + 2
    for j in range(-n, n + 1):
        for i in range(-n, n + 1):
            x = pitch * (i + 0.5 * (j % 2))
            y = pitch * math.sqrt(3) / 2 * j
            if rmin <= math.hypot(x, y) <= rmax:
                pts.append((x, y))
    return pts


body = cq.Workplane("XY").circle(R).extrude(H)
# swirler-free static-mixer ring: a thin step flange at the bottom
body = body.union(cq.Workplane("XY").circle(R + 2.0).circle(R - 1).extrude(2.0).translate((0, 0, -0.0)))
# pilot plenum from below, closed by the porous plate at the top
plenum_h = H - tp
body = body.cut(cq.Workplane("XY").circle(rpil + 0.8).extrude(plenum_h).translate((0, 0, -0.01)))
# main microchannels through the full height, outside the pilot region
ch = [cq.Solid.makeCylinder(dc / 2, H + 2, cq.Vector(x, y, -1)) for x, y in hexpts(rf, pc, rpil + 1.6)]
body = body.cut(cq.Workplane().add(cq.Compound.makeCompound(ch)))
# porous pilot plate: hex pores through the top plate
pores = [cq.Solid.makeCylinder(dp / 2, tp + 1.0, cq.Vector(x, y, plenum_h - 0.5)) for x, y in hexpts(rpil - 0.2, pp)]
body = body.cut(cq.Workplane().add(cq.Compound.makeCompound(pores)))

part = Part(
    slug="stuttgart-am-micro-injector-porous-pilot",
    name="Stuttgart AM micro-injector with porous pilot plate (IN718 LPBF, 400 um channels, 200 um pores)",
    catalog_id="stuttgart-am-micro-injector-porous-pilot",
    material="IN718",
    process="LPBF (75 W, 1,000 mm/s, 20 um layers, 30 um spot)",
    grade="D",
    grade_reason="S1 states the feature sizes (400 um channels, 200 um pores, porosity 0.32) and the process parameters, but no overall size or layout is read from a figure. The body, channel field and pilot plate are plausible shapes built around the stated feature sizes, with a few hundred features instead of thousands.",
    sources=S,
    dims=d,
    plausible=["24 mm body with a 28 mm flange, 12 mm tall", "about 250 microchannels of 0.4 mm on a hex 1.1 mm pitch (the real part has far more and a space-filling mixer geometry)", "6 mm porous pilot plate 2.5 mm thick above a plenum, about 340 hex pores of 0.2 mm", "thin flange ring"],
    pins_down=["400 um microchannels and 200 um micropores, porosity 0.32 in the porous region (S1)", "IN718 by LPBF at 75 W, 1,000 mm/s, 20 um layers, 30 um spot (S1)", "80% H2 / 20% CH4 and air, equivalence ratio 0.55, 1,647 K adiabatic flame temperature (S1)"],
    still_guessed=["overall size and shape", "channel layout and count", "pilot plate size, thickness and pore pattern", "the static mixer's geometry"],
    min_wall=round(pp - dp, 3),
    min_hole=dp,
    section_axis="y",
    section_at=0.0,
    view=(0.8, -1.2, 0.9),
    role="Fuel-injection insert for hydrogen-rich gas-turbine burners: a field of microchannels mixes fuel and air and a porous pilot plate keeps the flame from flashing back (S1).",
    method="""
1. S1 gives 400 um channels, 200 um pores and porosity 0.32; no overall dimensions are read.
2. A 24 mm x 12 mm body carries about 250 straight 0.4 mm channels on a 1.1 mm hex pitch, leaving a central 6 mm pilot
   region.
3. The pilot region is a plenum from below closed by a 2.5 mm porous plate with 0.2 mm hex pores at 0.336 mm pitch,
   which gives a 0.32 porosity (ligaments of 0.14 mm, below FT-1's resolution threshold).
""",
    section_suggestion="the whole insert (28 mm flange, 12 mm tall) fits the D40 circle at full size, so print it whole",
    print_note="""
At 28 mm x 12 mm the whole insert fits FT-1's D40 plate at full size. The
0.2 mm pores with 0.14 mm ligaments are below FT-1's wall threshold and the 0.4 mm channels are at its hole threshold:
this is a direct FT-1 resolution benchmark (S1's own LPBF used a 30 um spot). Print with the axis vertical; expect
the pores to close or stay powder-filled at FT-1's 76 um spot.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.02, angtol=0.2)
