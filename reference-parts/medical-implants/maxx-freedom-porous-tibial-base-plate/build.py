"""Maxx Orthopedics Freedom Total Knee System Porous Tibial Base Plate (Ti-6Al-4V ELI per ASTM F3001, EBM plus CNC
machining, FDA 510(k) K241597).
Reconstruction for issue 579 (grade D). The summary (S1) and GUDID (S3) give eight asymmetric sizes, left and right,
but no dimensions, so size 4 is drawn as a typical mid-size asymmetric tray: the medial plateau deeper front to back
than the lateral one, a PCL notch, an insert locking rim, and a central keel with two fins (the Freedom cones take
the baseplate's fins through 12 mm slots, S2). The porous distal face is drawn solid: no lattice numbers are published.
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
    "S1": "EBM printing plus machining, Ti-6Al-4V ELI per ASTM F3001, eight asymmetric sizes left and right, porous distal face",
    "S2": "the baseplate has fins/keel that pass through the Freedom cones' 12 mm relief slots; same vendor",
    "S3": "catalog numbers: Porous Tibial Base Plate, left and right, sizes 1-8 (no dimensions)",
})
d = {
    "ML": Dim(70.0, "est.: mediolateral width of size 4 of 8 (adult trays run about 60-82 mm); no size table is published", "+-6"),
    "AP_med": Dim(47.0, "est.: depth of the medial plateau (the deeper side of an asymmetric tray)", "+-5"),
    "AP_lat": Dim(42.0, "est.: depth of the lateral plateau, about 10 % shorter than the medial one on asymmetric trays", "+-4"),
    "t_plate": Dim(4.0, "est.: plate thickness including the porous distal face", "+-1"),
    "porous_layer": Dim(1.0, "est.: lattice depth on the distal face (recorded only; drawn solid)", "+-0.5"),
    "rim_h": Dim(3.0, "est.: peripheral rim that locks the tibial liner", "+-1"),
    "rim_w": Dim(1.5, "est.: rim wall", "+-0.5"),
    "notch_w": Dim(15.0, "est.: posterior notch for the PCL", "+-4"),
    "notch_d": Dim(8.0, "est.: notch depth", "+-3"),
    "keel_d": Dim(15.0, "est.: keel diameter at the plate", "+-3"),
    "keel_len": Dim(32.0, "est.: keel length below the plate", "+-8"),
    "wing_span": Dim(38.0, "est.: span of the two fins at the plate (fins narrower than the cones' 12 mm slots, S2)", "+-8"),
    "wing_t": Dim(2.5, "est.: fin thickness", "+-1"),
}
D = {k: float(v.value) for k, v in d.items()}


def asym_outline(ML, AP_med, AP_lat, notch_w, notch_d, n=96):
    """Asymmetric tray outline: medial at -x, lateral at +x, anterior +y. The anterior half is shared; the posterior
    depth runs from the medial to the lateral value, so the medial plateau reaches further back. PCL notch at -y."""
    a_ant = 0.45 * AP_lat
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x = ML / 2 * math.cos(t)
        st = math.sin(t)
        if st >= 0:
            y = a_ant * st ** 0.85
        else:
            # posterior depth: the medial value on the medial half, the lateral value on the lateral half, blended
            # smoothly across the PCL notch; |sin|^0.7 fills out the plateau corners
            p = (AP_lat - a_ant) + (AP_med - AP_lat) * 0.5 * (1 - math.tanh(x / 5.0))
            y = -p * abs(st) ** 0.7
            if abs(x) < notch_w / 2:
                y += notch_d * (1 - (2 * x / notch_w) ** 2)
        pts.append((x, y))
    return pts


pts = asym_outline(D["ML"], D["AP_med"], D["AP_lat"], D["notch_w"], D["notch_d"])
plate = cq.Workplane("XY").polyline(pts).close().extrude(-D["t_plate"])
rim = cq.Workplane("XY").polyline(pts).close().extrude(D["rim_h"])
rim = rim.cut(cq.Workplane("XY").polyline(pts).close().offset2D(-D["rim_w"], kind="intersection")
              .extrude(D["rim_h"] + 1).translate((0, 0, -0.5)))
tray = plate.union(rim)
keel = cq.Solid.makeCone(D["keel_d"] / 2, D["keel_d"] * 0.32, D["keel_len"], cq.Vector(0, 0, -D["t_plate"]), cq.Vector(0, 0, -1))
tray = tray.union(medlib.wp(keel))
fin = (cq.Workplane("XZ").polyline([(-D["wing_span"] / 2, 0), (D["wing_span"] / 2, 0), (D["keel_d"] * 0.6, -D["keel_len"] * 0.55),
                                    (-D["keel_d"] * 0.6, -D["keel_len"] * 0.55)]).close().extrude(D["wing_t"] / 2, both=True)
       .translate((0, 0, -D["t_plate"] + 0.01)))
tray = tray.union(fin)

part = Part(
    slug=SLUG,
    name="Maxx Freedom Porous Tibial Base Plate, size 4 (about 70 x 47 mm asymmetric, EBM Ti-6Al-4V ELI; estimated envelope)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="EBM plus CNC machining", grade="D",
    grade_reason="only the size count and the asymmetry are published (S1, S3); the size-4 envelope is a typical asymmetric tray and the keel a plausible one",
    sources=S, dims=d,
    plausible=["asymmetric outline 70 mm wide, medial plateau 47 mm deep, lateral 42 mm", "4 mm plate, 3 mm locking rim",
               "central keel with two fins", "the porous distal face is drawn solid"],
    pins_down=["eight asymmetric sizes, left and right (S1, S3)", "EBM Ti-6Al-4V ELI with a porous distal face, machined after printing (S1, S2)",
               "the baseplate carries fins/keel (S2)"],
    still_guessed=["every dimension", "keel and fin geometry", "lattice type, pore size and porosity", "the liner locking detail"],
    min_wall=1.5, min_hole=None, section_axis="x",
    method="Asymmetric outline (shared anterior half, posterior depth graded from the medial to the lateral plateau, PCL notch) extruded as the plate, an even-width locking rim from a 2D offset, and a tapered keel with two fins, all in plain CadQuery.",
    print_note="{fit} Worth printing at full size: the plate with its rim and the root of the keel, cut flat a few mm below the plate and laid rim up, which shows the asymmetry.",
    section_suggestion="the tray cut 4 mm below the plate (plate, rim and keel root, about 70 x 46 x 11 mm) fits T3 at full size",
    role="The tibial component of the Freedom total knee, cemented or cementless: it sits on the cut proximal tibia, bone grows into its porous distal face and keel, and it locks the polyethylene liner the femoral component rides on.",
    view=(1, -1.3, -0.8),
)
medlib.finish_implant(part, tray, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
