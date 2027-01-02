"""MicroPort EVOLUTION AM BIOFOAM Tibial System (one-piece additively manufactured Ti-6Al-4V tibial base with an
integrated keel, FDA 510(k) K253728).
Reconstruction for issue 579 (grade D). The summary (S1) gives 11 sizes (1-8, 2+, 6+, 8+), left and right, with and
without screw holes, and says the printed tray-plus-keel has the same geometry as the predicate's tibial base with its
modular keel assembled, but publishes no dimensions, and no GUDID record was found. Size 4 without screw holes is drawn
as a typical mid-size tray: an outline with a PCL notch, an insert locking rim, a tapered central keel with two fins
and four short fixation spikes (S1 mentions fixation spike locations; their layout is a guess). The BIOFOAM porous
underside is drawn solid: no lattice numbers are published in S1.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)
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
    "S1": "additive manufacturing of Ti-6Al-4V, one-piece tray with integrated keel, 11 sizes left and right, with and without screw holes, fixation spikes, no dimensions",
})
d = {
    "ML": Dim(70.0, "est.: mediolateral width of size 4 of 11 (adult trays run about 60-82 mm); no size table is published", "+-6"),
    "AP_med": Dim(46.0, "est.: depth of the medial plateau", "+-5"),
    "AP_lat": Dim(44.0, "est.: depth of the lateral plateau; S1 does not say whether the tray is symmetric, so the two sides differ only slightly", "+-5"),
    "t_plate": Dim(4.0, "est.: plate thickness including the BIOFOAM porous underside", "+-1"),
    "porous_layer": Dim(1.5, "est.: BIOFOAM porous depth on the underside (recorded only; drawn solid)", "+-0.7"),
    "rim_h": Dim(3.0, "est.: peripheral rim that locks the tibial insert", "+-1"),
    "rim_w": Dim(1.5, "est.: rim wall", "+-0.5"),
    "notch_w": Dim(16.0, "est.: posterior notch for the PCL", "+-4"),
    "notch_d": Dim(8.0, "est.: notch depth", "+-3"),
    "keel_d": Dim(16.0, "est.: keel diameter at the plate", "+-3"),
    "keel_len": Dim(35.0, "est.: integrated keel length below the plate", "+-8"),
    "wing_span": Dim(40.0, "est.: span of the two keel fins at the plate", "+-8"),
    "wing_t": Dim(2.5, "est.: fin thickness", "+-1"),
    "spike_d": Dim(4.0, "est.: fixation spike diameter at the plate (S1 names spikes, not their size)", "+-1.5"),
    "spike_len": Dim(7.0, "est.: fixation spike length", "+-3"),
    "spike_x": Dim(20.0, "est.: spike offset from the midline, one per plateau", "+-5"),
    "spike_y": Dim(10.0, "est.: spike offset front and back of the keel axis", "+-5"),
}
D = {k: float(v.value) for k, v in d.items()}


def tray_outline(ML, AP_med, AP_lat, notch_w, notch_d, n=96):
    """Tray outline: medial at -x, lateral at +x, anterior +y. The anterior half is shared; the posterior depth runs
    from the medial to the lateral value, blended across the PCL notch at -y."""
    a_ant = 0.45 * AP_lat
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x = ML / 2 * math.cos(t)
        st = math.sin(t)
        if st >= 0:
            y = a_ant * st ** 0.85
        else:
            p = (AP_lat - a_ant) + (AP_med - AP_lat) * 0.5 * (1 - math.tanh(x / 5.0))
            y = -p * abs(st) ** 0.7
            if abs(x) < notch_w / 2:
                y += notch_d * (1 - (2 * x / notch_w) ** 2)
        pts.append((x, y))
    return pts


pts = tray_outline(D["ML"], D["AP_med"], D["AP_lat"], D["notch_w"], D["notch_d"])
plate = cq.Workplane("XY").polyline(pts).close().extrude(-D["t_plate"])
rim = cq.Workplane("XY").polyline(pts).close().extrude(D["rim_h"])
rim = rim.cut(cq.Workplane("XY").polyline(pts).close().offset2D(-D["rim_w"], kind="intersection")
              .extrude(D["rim_h"] + 1).translate((0, 0, -0.5)))
tray = plate.union(rim)
# keel axis sits a little behind the tray's area center, as on most trays
ky = -0.12 * D["AP_med"]
keel = cq.Solid.makeCone(D["keel_d"] / 2, D["keel_d"] * 0.32, D["keel_len"], cq.Vector(0, ky, -D["t_plate"]), cq.Vector(0, 0, -1))
tray = tray.union(medlib.wp(keel))
fin = (cq.Workplane("XZ").polyline([(-D["wing_span"] / 2, 0), (D["wing_span"] / 2, 0), (D["keel_d"] * 0.6, -D["keel_len"] * 0.55),
                                    (-D["keel_d"] * 0.6, -D["keel_len"] * 0.55)]).close().extrude(D["wing_t"] / 2, both=True)
       .translate((0, ky, -D["t_plate"] + 0.01)))
tray = tray.union(fin)
for sx in (-1, 1):
    for sy in (-1, 1):
        sp = cq.Solid.makeCone(D["spike_d"] / 2, 0.4, D["spike_len"],
                               cq.Vector(sx * D["spike_x"], ky + sy * D["spike_y"] + 4.0, -D["t_plate"] + 0.01), cq.Vector(0, 0, -1))
        tray = tray.union(medlib.wp(sp))

part = Part(
    slug=SLUG,
    name="MicroPort EVOLUTION AM BIOFOAM tibial base, size 4 without screw holes (one piece with keel, printed Ti-6Al-4V; estimated envelope)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="additive manufacturing (process not named)", grade="D",
    grade_reason="S1 gives only the size range and the one-piece tray-plus-keel layout; the size-4 envelope, keel and spikes are typical values",
    sources=S, dims=d,
    plausible=["tray 70 mm wide and about 46 mm deep, PCL notch", "4 mm plate, 3 mm locking rim",
               "integrated tapered keel with two fins and four short spikes", "the BIOFOAM porous underside is drawn solid"],
    pins_down=["11 sizes (1-8, 2+, 6+, 8+), left and right, with and without screw holes (S1)",
               "one printed piece: tray plus integrated keel, same geometry as the predicate's assembled base and keel (S1)",
               "Ti-6Al-4V, additively manufactured, with fixation spikes (S1)"],
    still_guessed=["every dimension", "keel, fin and spike geometry", "whether the outline is symmetric", "BIOFOAM pore size and porosity", "the insert locking detail"],
    min_wall=1.5, min_hole=None, section_axis="x",
    method="Tray outline (shared anterior half, posterior depth graded across the PCL notch) extruded as the plate, an even-width locking rim from a 2D offset, a tapered keel with two fins and four conical spikes, all in plain CadQuery.",
    print_note="{fit} Print the full-size piece in `print/` on T3, rim up: the whole 70 x 45 mm tray with its locking rim, cut flat 3.9 mm below its underside so it keeps the roots of the keel, fins and spikes (70 x 45 x 10.9 mm). It shows the plate and where the integrated keel meets it; the porous underside is drawn solid.",
    section_suggestion="the tray cut 3.9 mm below its underside (plate, rim and the roots of the keel and spikes, 70 x 45 x 10.9 mm) fits T3 at full size",
    role="The tibial component of the EVOLUTION total knee for cementless use: it sits on the cut proximal tibia, bone grows into its porous underside, keel and spikes, and it locks the polyethylene insert the femoral component rides on.",
    view=(1, -1.3, -0.8),
)
medlib.finish_implant(part, tray, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
