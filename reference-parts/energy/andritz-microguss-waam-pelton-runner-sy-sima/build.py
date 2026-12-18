"""Andritz MicroGuss Pelton runner for Sy-Sima (Norway): 5,020 mm OD, 38 t, about one third of it deposited by wire-arc
welding, 885 m head, 300 rpm, 2 x 315 MW, made at Ravensburg (2019). Reconstruction for issue 578 (grade D): the OD,
head, speed and rating are stated; the bucket count, shape and disc are sized from standard Pelton proportions to
match the 38 t mass. Full size, so the render's scale bar shows a 5 m wheel. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Sy-Sima, Norway: world's largest MicroGuss Pelton runner", "ANDRITZ Hydro, Hydro News 33",
           "2019", "https://www.andritz.com/hydro-en/hydronews/hn33/sy-sima-norway", "copyrighted, cited only",
           "5,020 mm OD, 630 MW (2 x 315 MW), 885 m head, 300 rpm, made at Ravensburg, June 2019 (catalog row)"),
    Source("S2", "Cutting edge: manufacturing for a demanding market", "ANDRITZ Hydro, Hydro News Europe", "n.d.",
           "https://andritz.com/hydro-en/hydronews/hn-europe/manufacturing", "copyrighted, cited only",
           "MicroGuss as wire-arc additive welding; 38 t per runner, about one third by AM (via search summary; page timed "
           "out)"),
    Source("S3", "Welding Pelton runners", "Renewable Energy World", "n.d.", "https://www.renewableenergyworld.com/?p=728919718",
           "copyrighted, cited only", "MicroGuss since 1992; more than 370 runners in operation (via search summary)"),
]
d = {
    "od": Dim(5020.0, "S1 (stated): runner outer diameter 5,020 mm", "stated"),
    "mass": Dim(38000.0, "S2: 38 t per runner (about one third deposited by AM)", "stated", unit="kg"),
    "buckets": Dim(22, "est.: typical Pelton with a ~4.4 m pitch circle at 885 m", "+-4", unit="count"),
    "jet_dia": Dim(257.0, "est.: from 315 MW per unit, 885 m, 6 jets (Q about 39 m3/s, v about 127 m/s)", "+-25 %"),
    "bucket_width": Dim(780.0, "est.: about 3.2 x jet diameter (standard Pelton proportion)", "+-20 %"),
    "bucket_depth": Dim(460.0, "est.: radial depth of the bucket", "+-25 %"),
    "bucket_thick": Dim(400.0, "est.: tangential extent incl. the bucket back", "+-25 %"),
    "cup_radius": Dim(300.0, "est.", "+-25 %"),
    "disc_rim_r": Dim(2000.0, "est.: radius where the buckets meet the disc", "+-10 %"),
    "hub_r": Dim(350.0, "est.", "+-20 %"),
    "disc_web": Dim(110.0, "est.: web thickness", "+-30 %"),
}
Ro = d["od"].value / 2
NB = int(d["buckets"].value)
Wb, Db, Tb, Rc = (d[k].value for k in ("bucket_width", "bucket_depth", "bucket_thick", "cup_radius"))
Rr, Rhub, web = d["disc_rim_r"].value, d["hub_r"].value, d["disc_web"].value
V = cq.Vector

# disc: revolved profile (r, z), mirrored about z = 0
half = [(Rhub, 240.0), (Rhub + 300.0, 240.0), (1400.0, web / 2), (1750.0, web / 2), (Rr - 60.0, 170.0), (Rr + 60.0, 220.0)]
pts = [(r, z) for r, z in half] + [(r, -z) for r, z in reversed(half)]
disc = cq.Workplane("XZ").polyline(pts).close().revolve(360.0, (0, 0, 0), (0, 1, 0))
disc = disc.cut(cq.Workplane("XY").workplane(offset=-400).circle(Rhub - 80.0).extrude(800))

# one bucket: block with two cups, a splitter ridge and a tip notch, then replicated
xr0 = Ro - Db
b = cq.Workplane("XY").box(Db, Tb, Wb, centered=(False, True, True)).translate((xr0, 0, 0))
cup_x = xr0 + Db * 0.62
for sz in (1, -1):
    b = b.cut(cq.Workplane().add(cq.Solid.makeSphere(Rc, V(cup_x, Tb / 2 + 40.0, sz * 195.0), angleDegrees1=-90, angleDegrees2=90)))
b = b.union(cq.Workplane("XY").box(Db * 0.8, Tb * 0.7, 36.0, centered=(False, False, True)).translate((xr0 + Db * 0.2, -Tb * 0.2, 0)))
b = b.cut(cq.Workplane("XY").box(150.0, Tb, 190.0, centered=(False, True, True)).translate((Ro - 150.0 + 1.0, Tb / 2 - 10.0, 0)))   # tip notch
bv = b.val()
body = disc
body = body.union(cq.Workplane().add([bv.rotate(V(0, 0, 0), V(0, 0, 1), 360.0 * k / NB) for k in range(NB)]))

part = Part(
    slug="andritz-microguss-waam-pelton-runner-sy-sima",
    name="Andritz MicroGuss Pelton runner for Sy-Sima, 5,020 mm (WAAM buckets on a forged disc)",
    catalog_id="andritz-microguss-waam-pelton-runner-sy-sima",
    material="Steel (grade not stated)",
    process="WAAM (MicroGuss automated arc welding)",
    grade="D",
    grade_reason="Only the OD (5,020 mm), mass (38 t), head, speed and rating are published; the disc, 22 buckets and "
                 "their shape are sized from standard Pelton proportions to give the stated OD.",
    sources=S,
    dims=d,
    plausible=["22 buckets of 780 mm width with two cups, a splitter and a tip notch", "a forged disc with a 700 mm "
               "bore and a thin web", "bucket count (not stated)", "13Cr4Ni martensitic stainless steel (est.; "
               "7.85 g/cm3 handbook density used here)"],
    pins_down=["5,020 mm outer diameter, 630 MW (2 x 315 MW) at 885 m head, 300 rpm, made at Ravensburg 2019 (S1)",
               "MicroGuss as wire-arc additive welding; 38 t per runner; about one third by AM (S2)",
               "MicroGuss since 1992, more than 370 runners in operation (S3)"],
    still_guessed=["bucket count, size and shape", "disc profile", "the steel grade", "which volume is deposited"],
    min_wall=60.0, min_hole=None, section_axis="y", section_at=0.0, view=(1.0, -1.2, 0.7),
    role="Runner of a vertical Pelton turbine at the Sy-Sima power plant in Norway: water jets from the nozzles hit the "
         "buckets at 885 m head and spin the 38 t wheel at 300 rpm, driving two 315 MW generators. Andritz's MicroGuss "
         "process deposits the bucket material by automated wire-arc welding onto a forged disc, so about a third of the "
         "mass is AM (S1, S2).",
    method="""
1. S1 gives OD, rating, head and speed; S2 the 38 t mass and the AM share.
2. A revolved forged disc (350 mm hub radius, thin web, 2,000 mm rim radius) carries 22 buckets of 780 mm width on a
   5,020 mm OD. Each bucket is a block with two spherical cups (300 mm), a splitter ridge and a tip notch. The bucket
   count and shape follow standard Pelton proportions for the 257 mm jet that 315 MW at 885 m implies.
""",
    section_suggestion="a 100 mm arc slice of one bucket's lip, 11 mm thick, cut from the model at full size; the "
                       "bucket's splitter ridge and cup edge on the T3 plate",
    print_note="""
A 5 m wheel is far beyond FT-1. A full-size 11 mm slab of a bucket lip (splitter and notch edge) fits the T3 plate.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=1.0, angtol=0.3)
