"""University of Southampton / SSTL additively manufactured high-temperature resistojet (STAR family): a monolithic
heat exchanger of concentric thin-walled tubes that is also the resistive heater, ending in a nozzle; Inconel 625 or
tantalum. The thruster's dimensions are not retrievable here, so this is a plausible reconstruction built on the
published architecture and on dimensions of the related concentric-tube J3 resistojet. Issue 430.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Endurance testing of engineering model additive-manufactured high temperature resistojets made from "
                 "Inconel 625 and tantalum (Materials & Design 2022)", "University of Southampton and SSTL", "2022-10",
           "https://eprints.soton.ac.uk/477282/", "CC BY 4.0 per the eprint page (full text not retrievable here: bot check)",
           "abstract: eight engineering-model thrusters, five Inconel 625 at 30 W, three tantalum at 60 W; 6000 and 10000 "
           "heating cycles (4000 required)"),
    Source("S2", "Multiphysics Model Validation of Resistojets with Concentric Tubular Heat Exchanger (EUCASS 2017)",
           "University of Southampton and SSTL", "2017", "https://www.eucass.eu/doi/EUCASS2017-378.pdf",
           "copyrighted by the authors, published by EUCASS (cited only)",
           "concentric tubular heat exchanger resistojet concept; the J3 resistojet's nozzle (throat 1.31 mm, inlet tube 2.10 mm, 18 deg half angle, "
           "area ratio 100) and tube thicknesses (0.70, 0.165, 0.125, 0.40 mm; struts 1 mm; nozzle skirt 0.7 mm) - used as scale analogs only"),
    Source("S3", "Endurance testing of the additively manufactured STAR resistojet (search summaries of the prototype)",
           "University of Southampton", "2019", "https://eprints.soton.ac.uk/417912/", "cited only; page returned 403",
           "a prototype with maximum diameter 16.5 mm (a figure quoted in a search summary, not verified)"),
]
d = {
    "od_max": Dim(16.5, "S3 search summary (maximum diameter 16.5 mm); unverified", "+-2"),
    "n_tubes": Dim(5, "S1 context: concentric thin-walled cylinders (five in a Robinson et al. table, via search summary)", "+-1", unit="count"),
    "tube_wall": Dim(0.40, "S2 analog (J3 outer heater tube 0.40 mm); LPBF minimum thin wall", "+-0.15"),
    "gap": Dim(1.0, "plausible radial flow gap (S2's J3 uses 2 mm cold-flow tubes)", "+-0.4"),
    "hx_len": Dim(20.0, "plausible; a quoted 8 mm 'length' in a search summary is not reconciled", "+-10"),
    "base_od": Dim(22.0, "plausible mounting flange", "+-4"),
    "base_thk": Dim(3.0, "plausible", "+-1"),
    "throat_d": Dim(0.60, "plausible for 30 W argon (J3's 1.31 mm is for 3 kW hydrogen)", "+-0.3"),
    "exit_half": Dim(18.0, "S2 (J3 conical nozzle, 18 deg half angle) as analog", "+-4", unit="deg"),
    "area_ratio": Dim(100.0, "S2 (J3 area ratio 100) as analog", "+-40", unit="-"),
    "strut": Dim(1.0, "S2 (J3 struts 1 mm) as analog", "+-0.3"),
}
n = int(d["n_tubes"].value)
tw, gap, L = d["tube_wall"].value, d["gap"].value, d["hx_len"].value
R0 = d["od_max"].value / 2
bt, bo = d["base_thk"].value, d["base_od"].value / 2
rt = d["throat_d"].value / 2
ah = math.radians(d["exit_half"].value)
re = rt * math.sqrt(d["area_ratio"].value)
nl = (re - rt) / math.tan(ah)


def ring(r_out, r_in, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).circle(r_out).circle(r_in).extrude(z1 - z0)


solid = ring(bo, 0.01, 0, bt)  # base disk (bored later)
radii = []
r = R0
for i in range(n):
    radii.append((r, r - tw))
    r -= tw + gap
r_flow = radii[-1][1]  # bore of the innermost tube
gap_top = 1.2
for i, (ro, ri) in enumerate(radii):
    if i % 2 == 0:  # even tubes rise from the base and stop short of the top cap
        solid = solid.union(ring(ro, ri, bt, bt + L - gap_top))
    else:  # odd tubes hang from the top plate and stop short of the base
        solid = solid.union(ring(ro, ri, bt + gap_top, bt + L))
# top plate carrying the odd tubes and the nozzle block; a ring plate joining tubes 1 and 3 and the nozzle
top = cq.Workplane("XY").workplane(offset=bt + L).circle(radii[1][0]).circle(0.01).extrude(1.5)
solid = solid.union(top)
# radial struts at mid-height tie each tube to its neighbor (as J3's struts do)
sw = d["strut"].value
for i in range(n - 1):
    r_a = radii[i][1] + 0.05
    r_b = radii[i + 1][0] - 0.05 + tw
    for ang in (0, 120, 240):
        s = (cq.Workplane("XY").box(abs(radii[i][1] - radii[i + 1][0]) + 2 * tw, sw, 2.0, centered=(False, True, True))
             .translate(((radii[i + 1][0] + radii[i][1]) / 2 - (abs(radii[i][1] - radii[i + 1][0]) + 2 * tw) / 2, 0, bt + L / 2))
             .rotate((0, 0, 0), (0, 0, 1), ang))
        solid = solid.union(s)
# nozzle: from the top plate up (converging from the inner tube bore to the throat, then a cone to the exit)
zt0 = bt + L + 1.5
noz_out = [(0, zt0), (radii[1][0] * 0.0 + max(re, rt) + 0.7, zt0), (re + 0.7, zt0 + 3.0 + nl), (0, zt0 + 3.0 + nl)]
nozzle_solid = (cq.Workplane("XZ").polyline([(0, zt0), (rt + 2.2, zt0), (re + 0.7, zt0 + 1.5 + nl), (0, zt0 + 1.5 + nl)])
                .close().revolve(360, (0, 0, 0), (0, 1, 0)))
solid = solid.union(nozzle_solid)
# flow bores: a bore along the axis from the base into the nozzle (inner flow path), throat and conical skirt
bore = (cq.Workplane("XZ").polyline([(0, -1), (r_flow, -1), (r_flow, zt0), (rt, zt0 + 0.8), (re, zt0 + 0.8 + nl), (0, zt0 + 0.8 + nl)])
        .close().revolve(360, (0, 0, 0), (0, 1, 0)))
solid = solid.cut(bore)
# the inlet and electrical interface: four holes in the base flange
solid = solid.cut(cq.Workplane("XY").polarArray(bo - 2.0, 45, 360, 4).circle(0.9).extrude(bt))

part = Part(
    slug="southampton-sstl-printed-resistojet",
    name="Southampton / SSTL additively manufactured high-temperature resistojet (concentric-tube heater, plausible)",
    catalog_id="southampton-sstl-printed-resistojet",
    material="IN625", process="LPBF", grade="D",
    grade_reason="the architecture (monolithic concentric thin-walled tubes acting as heater and regenerative heat "
                 "exchanger ending in a nozzle) is published (S1, S2); dimensions are taken from the analogous J3 "
                 "resistojet (S2) and an unverified 16.5 mm maximum diameter (S3).",
    sources=S, dims=d,
    plausible=["tube count, radii, gaps, length, strut layout, base flange, throat size, nozzle, flow routing (alternating tube ends)"],
    pins_down=["monolithic concentric-tube heat exchanger with integrated nozzle, Inconel 625 and tantalum, 30 W / 60 W (S1, S2)"],
    still_guessed=["every dimension of the actual STAR/HTR thruster; electrical interface; support part added after the retrofit"],
    min_wall=tw, min_hole=gap, section_axis="y", view=(1.2, -1.0, 0.6),
    role="Electrothermal (resistojet) thruster for small satellites: electricity heats the propellant gas directly in a "
         "printed concentric-tube heat exchanger, which also recovers heat; the gas leaves through a nozzle at about 80-100 s.",
    method=f"""
1. Architecture from S1 and S2: concentric thin-walled tubes in one printed piece forming the heater and regenerative heat
   exchanger, ending in a conical nozzle; here {n} tubes of {tw} mm wall on a {gap} mm pitch gap, 16.5 mm outside diameter
   (S3, unverified), flow zig-zagging because alternate tubes are open at opposite ends.
2. The nozzle borrows J3's 18 deg half angle and area ratio 100 (S2) with a 0.6 mm throat; the bore expands to a
   {2 * re:.1f} mm exit.
3. A 3 mm base flange, struts between tubes at three angles (1 mm, as in J3).
""",
    section_suggestion="the whole heat exchanger and flange (22 mm across, about 36 mm tall) as a 15 mm tall half: the lower 15 mm at full size on the D25 sleeve",
    print_note=f"""
The assembly is 22 mm across the flange and about {bt + L + 1.5 + 1.5 + nl:.0f} mm tall; the D25 sleeve (20.8 mm usable,
15 mm builds) takes the lower 15 mm at full size: base and tubes. The 0.4 mm tube walls with 1 mm gaps are at FT-1's
resolution limit (0.4 mm walls, 1 mm channels): a good test of thin concentric walls, powder removal from 1 mm annular
gaps, and strut bridging. The nozzle (0.6 mm throat) is below FT-1's resolution, so print the heat exchanger
only. Inconel 625 is not yet an FT-1 alloy; 316L is a stand-in (the Southampton group also built a 316L version).""",
)
if __name__ == "__main__":
    finish(part, solid, HERE, tol=0.05, angtol=0.2)
