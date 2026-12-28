"""Safran Helicopter Engines Ardiden 3 combustor swirler (SLM, announced 2015). Reconstruction for issue 430. No
picture names the Ardiden 3 part; the shape follows the printed 'conventional combustor fuel injector' (a radial
swirler body) in Fig. 10 of the Safran ERF 2016 paper (S2, copyrighted, cited only), an identification we infer.
Scale is an estimate. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Safran Turbomeca Invests in AM for Helicopter Engines", "Digital Engineering 24/7", "2015-01-19",
           "https://www.digitalengineering247.com/article/safran-turbomeca-invests-in-am-for-helicopter-engines/additive-manufacturing",
           "copyrighted, cited only", "SLM 'will also be used to manufacture Ardiden 3 combustor swirlers' (via "
           "search excerpt); Bordes SLM machine qualified for series production"),
    Source("S2", "The Safran Helicopter Engine Spinning Flame Combustor Concept to Meet Customer Needs",
           "Safran Helicopter Engines, 42nd European Rotorcraft Forum, Lille", "2016",
           "https://dspace-erf.nlr.nl/server/api/core/bitstreams/af0d0c39-2cde-40ad-9cdf-3193f03e8251/content",
           "copyrighted, cited only",
           "Fig. 10 (left): AM fuel injector of a conventional (axial-flow-dome) combustor: a machined front plate "
           "and spigot on an as-built body ringed by two rows of rectangular radial swirl ports"),
    Source("S3", "Turbomeca Ardiden (EASA TCDS E.103 data as summarized)", "Wikipedia", "2026",
           "https://en.wikipedia.org/wiki/Turbomeca_Ardiden", "CC BY-SA 4.0 (text)",
           "engine: two centrifugal compressor stages, reverse-flow annular combustor, 1 HP + 2 PT stages, "
           "about 1,244-1,285 mm long, 215-227 kg"),
]
# S2 Fig. 10 (left part), measured on a 4x zoom: body 145 px across in the original photo against the injector
# tube beside it (105 px, about 28 mm with M5 flange bolts, see safran-arrano-fuel-injector-nozzle); the swirler
# sits nearer the camera, so its true size is taken as about 1.2 x the tube.
d = {
    "od": Dim(34.0, "S2 Fig. 10, about 1.2 x the 28 mm injector tube beside it (perspective-corrected est.)",
              "+-30 %"),
    "body_od": Dim(32.0, "S2 Fig. 10, the as-built swirler band sits just inside the machined plate", "+-30 %"),
    "length": Dim(26.0, "S2 Fig. 10, about 0.75 x the OD including the spigot", "+-30 %"),
    "plate_t": Dim(4.0, "S2 Fig. 10, machined front plate about 0.12 x OD", "+-1.5"),
    "spigot_od": Dim(14.0, "S2 Fig. 10, about 0.41 x OD", "+-3"),
    "spigot_id": Dim(10.5, "S2 Fig. 10, bore about 0.31 x OD", "+-2"),
    "spigot_len": Dim(6.0, "S2 Fig. 10", "+-2"),
    "cavity_dia": Dim(22.0, "plausible: mixing chamber inside the swirler band", "unknown"),
    "nozzle_hole": Dim(8.0, "plausible: back-plate hole for the fuel nozzle tip", "unknown"),
    "rows": Dim(2, "S2 Fig. 10, two staggered rows of ports", "", unit="count"),
    "ports_per_row": Dim(12, "S2 Fig. 10, 6-7 ports visible per half turn", "+-2", unit="count"),
    "port_w": Dim(3.0, "S2 Fig. 10, square ports about 0.09 x OD", "+-1"),
    "port_offset": Dim(6.0, "est.: tangential offset of each port from the radial line, giving swirl", "+-2"),
}
R = d["od"].value / 2
Rb = d["body_od"].value / 2
L = d["length"].value
tp = d["plate_t"].value
Ls = d["spigot_len"].value
zb = L - Ls - tp  # length of the swirler band

body = cq.Workplane("XY").circle(Rb).extrude(zb)
body = body.union(cq.Workplane("XY").workplane(offset=zb).circle(R).extrude(tp))
body = body.union(cq.Workplane("XY").workplane(offset=zb + tp).circle(d["spigot_od"].value / 2).extrude(Ls))
# internal mixing chamber, back-plate hole for the fuel nozzle, front bore through the plate and spigot
body = body.cut(cq.Workplane("XY").workplane(offset=2.0).circle(d["cavity_dia"].value / 2).extrude(zb - 2.0 - 1.0))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).circle(d["nozzle_hole"].value / 2).extrude(4))
body = body.cut(cq.Workplane("XY").workplane(offset=zb - 2).circle(d["spigot_id"].value / 2).extrude(tp + Ls + 3))
# two staggered rows of tangentially offset square ports (radial swirler)
n = int(d["ports_per_row"].value)
pw = d["port_w"].value
for row in range(int(d["rows"].value)):
    z = 2.0 + (zb - 3.0) * (row + 1) / (d["rows"].value + 1)
    for k in range(n):
        p = (cq.Workplane("XY").box(Rb, pw, pw)
             .translate((Rb / 2 + d["cavity_dia"].value / 4, d["port_offset"].value, z))
             .rotate((0, 0, 0), (0, 0, 1), 360.0 / n * (k + 0.5 * row)))
        body = body.cut(p)

part = Part(
    slug="safran-ardiden-3-combustor-swirler",
    name="Safran Ardiden 3 combustor swirler (SLM; shape after the conventional AM injector in Safran's ERF 2016 paper)",
    catalog_id="safran-ardiden-3-combustor-swirler",
    material="IN625",
    process="LPBF (SLM)",
    grade="D",
    grade_reason="no published image or dimension of the Ardiden 3 swirler; the shape follows the printed "
                 "conventional-combustor injector in S2 Fig. 10, which we infer is this kind of part, with all "
                 "sizes estimated (+-30 %).",
    sources=S,
    dims=d,
    plausible=["the identification of S2 Fig. 10's left part with the Ardiden 3 swirler", "absolute size",
               "internal mixing chamber, back-plate nozzle hole, port count and tangential offset",
               "material IN625 (S1: nickel superalloy powder for the Bordes SLM parts)"],
    pins_down=["the Ardiden 3 swirlers are made by SLM at Bordes (S1)", "the Ardiden 3 combustor is reverse-flow "
               "annular (S3), so it takes swirler-type injection systems in the dome (inferred)",
               "S2 Fig. 10's conventional AM injector: machined front plate and spigot, as-built body with two "
               "staggered rows of square radial swirl ports"],
    still_guessed=["everything dimensional", "number of swirlers per combustor", "the fuel nozzle seated in it"],
    min_wall=2.0,
    min_hole=d["port_w"].value,
    section_axis="y",
    view=(1.0, -1.2, 0.8),
    role="Air swirler of the Ardiden 3 (Ka-62, AC352) turboshaft's reverse-flow annular combustor: it sits round a "
         "fuel nozzle in the combustor dome and swirls the primary air through rows of radial ports to atomize the "
         "fuel and anchor the flame. Safran said in 2015 that its Bordes SLM line would make them (S1).",
    method="""
1. No Ardiden 3 swirler image or dimension is public. S2 Fig. 10 (left) shows a printed fuel injector for a
   conventional combustor: a machined front plate and spigot on an as-built body ringed by two staggered rows of
   square ports. We take it as the pattern for this swirler (inference, not stated by Safran).
2. Size from the injector beside it in the same photo (about 1.2 x its 28 mm tube, allowing for perspective):
   34 mm OD, 26 mm long (+-30 %).
3. Ports: 2 rows of 12, 3 mm square, offset 6 mm from the radial line so the air enters tangentially.
""",
    section_suggestion="the whole swirler (34 mm OD, 26 mm long) split in two 13 mm halves on the D40 plate, or 0.55x whole",
    print_note="""
At 34 mm across the swirler fits the D40 plate's diameter but is 26 mm long; print it in two 13 mm halves split
across the ports, or whole at 0.55x (ports 1.7 mm). Build with the axis vertical so the square ports grow as
short horizontal tunnels (3 mm roofs, bridgeable). The spigot bore and nozzle hole are simple vertical holes.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.2)
