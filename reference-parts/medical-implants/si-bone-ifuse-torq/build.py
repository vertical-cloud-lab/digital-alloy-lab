"""SI-BONE iFuse TORQ threaded, cannulated, fenestrated SI joint / pelvic implant (3D-printed Ti-6Al-4V ELI per ASTM F3001,
FDA 510(k) K203247 and later). Reconstruction for issue 579 (grade B): the 10.0 mm diameter, 45 mm long fully threaded size
from Table 1 of S1; the thread depth, pitch, tip, drive and fenestrations are plausible. The helical thread is approximated
by stacked ring teeth (a revolved sawtooth), not a true helix. No porosity or pore size is published, so no lattice.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "Table 1: diameters 10.0, 11.5, 13.5 mm, lengths 30-90 mm; 3D-printed implants",
    "S2": "Ti-6Al-4V ELI per ASTM F3001",
    "S3": "TNT variant: 8.7 mm diameter, 3.2 mm guidewire",
})
d = {
    "major_d": Dim(10.0, "S1 Table 1 (stated; 10.0, 11.5 or 13.5 mm)", "exact"),
    "length": Dim(45.0, "S1 Table 1 (stated range 30-90 mm; 45 mm chosen as the shortest practical for FT-1)", "exact"),
    "thread_depth": Dim(1.1, "est.: pelvic cancellous-bone screw thread depth", "+-0.4"),
    "pitch": Dim(3.0, "est.: thread pitch is not published (S1)", "+-1"),
    "tip_len": Dim(6.0, "est.: tapered leading end", "+-2"),
    "cannula_d": Dim(3.4, "est.: S3 states a 3.2 mm guidewire; 0.2 mm clearance", "+-0.3"),
    "drive_af": Dim(6.0, "est.: hex drive recess at the trailing end", "+-1"),
    "drive_depth": Dim(8.0, "est.", "+-2"),
    "fen_d": Dim(3.0, "est.: radial fenestrations (S1 describes a fenestrated implant)", "+-1"),
    "fen_count": Dim(5, "est.", "+-2", unit="count"),
}
D = {k: float(v.value) for k, v in d.items()}
R = D["major_d"] / 2
r = R - D["thread_depth"]
L = D["length"]
tip, p = D["tip_len"], D["pitch"]
pts = [(0, 0), (r * 0.55, 0), (r, tip)]
z = tip
while z + p < L - 1.0:
    pts += [(r, z + 0.2 * p), (R, z + 0.35 * p), (R, z + 0.65 * p), (r, z + 0.8 * p)]
    z += p
pts += [(r, z + 0.2 * p), (R, z + 0.35 * p), (R, L - 0.5), (R - 0.5, L), (0, L)]
body = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
body = body.cut(cq.Workplane("XY").circle(D["cannula_d"] / 2).extrude(L + 2).translate((0, 0, -1)))
body = body.cut(cq.Workplane("XY").polygon(6, D["drive_af"] / math.cos(math.pi / 6)).extrude(D["drive_depth"] + 1)
                .translate((0, 0, L - D["drive_depth"])))
n = int(D["fen_count"])
zs0, zs1 = tip + 4, L - D["drive_depth"] - 3
for i in range(n):
    zc = zs0 + (zs1 - zs0) * (i + 0.5) / n
    ang = 90.0 * (i % 2)
    cyl = cq.Workplane("YZ").circle(D["fen_d"] / 2).extrude(R * 3, both=True).translate((0, 0, zc))
    body = body.cut(cyl.rotate((0, 0, 0), (0, 0, 1), ang))
part = Part(
    slug=SLUG, name="SI-BONE iFuse TORQ threaded implant, 10.0 x 45 mm (3D-printed Ti-6Al-4V ELI, K203247)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="powder bed fusion (3D printed; process not named in S1)", grade="B",
    grade_reason="diameter and length are stated in Table 1 of S1; thread form, tip, drive and fenestrations are plausible",
    sources=S, dims=d,
    plausible=["ring teeth in place of a helical thread", "tip taper", "hex drive", "cross fenestrations",
               "the porous surface is drawn solid in the envelope"],
    pins_down=["10.0 mm diameter and 30-90 mm lengths (S1)", "3.2 mm guidewire (S3, TNT variant)"],
    still_guessed=["thread pitch and depth", "flute geometry", "fenestration count and size", "porous layer"],
    min_wall=0.8, min_hole=3.0, section_axis="x",
    method="A sawtooth profile revolved about the axis gives ring teeth, a tip taper and a rounded trailing end; a "
           "cannula, hex recess and alternating cross fenestrations are cut.",
    print_note="Fits FT-1 at full size on a T3 plate only, lying down: it is 10 mm across, under T3's 11 mm build "
               "height, and 45 mm long. It cannot stand on a D40 or D25 plate (45 mm against their 15 mm build "
               "height), and lying down it is longer than those plates are across. Print the whole implant lying "
               "on its side on a T3 plate.",
    role="Threaded through the ilium and across the sacroiliac joint into the sacrum over a guidewire, it fixes and fuses "
         "the joint (or fixes a pelvic fracture) while bone grows into its porous surface and fenestrations.",
    view=(1, -1.3, 0.8),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
