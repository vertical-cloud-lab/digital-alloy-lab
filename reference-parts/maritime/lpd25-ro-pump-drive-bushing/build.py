"""Printed insert for a reverse osmosis (RO) pump drive pulley aboard USS Somerset (LPD 25), made on a hybrid additive/subtractive
metal machine brought aboard by a Marine expeditionary repair team during RIMPAC 2024, after a component of the RO pump shattered.
Grade D: DVIDS photos (public domain) show a short hollow cylinder with layered walls standing on its baseplate and the part being
fitted into the center bore of a large toothed pulley, but give no scale, so this is a bushing of that form with estimated size.
Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "3D printer solves engineering challenges onboard USS Somerset", "US Navy via DVIDS", "2024-07-19",
           "https://www.dvidshub.net/news/476635/3d-printer-solves-engineering-challenges-onboard-uss-somerset", "US-gov public domain",
           "a critical component of the reverse osmosis pump shattered; metal hybrid machine; no dimensions"),
    Source("S2", "Sailor and Marine adjust final fitting of 3D printed component aboard USS Somerset (DVIDS image 8537212)", "US Navy via DVIDS", "2024-07-16",
           "https://www.dvidshub.net/image/8537212/sailor-and-marine-adjust-final-fitting-3d-printed-component-aboard-uss-somerset", "US-gov public domain",
           "the printed part fitted into the center bore of a large toothed pulley, with a smaller toothed pulley on the deck; also images 8537198 and 8537207"),
]
d = {
    "od": Dim(90.0, "S2 photos: cylinder fits the pulley's center bore; the large pulley is about 400 mm across (est.), the bore about a quarter of that", "+-25 mm"),
    "id": Dim(60.0, "est.: shaft bore, about two thirds of the OD", "+-15 mm"),
    "len": Dim(80.0, "S2/8537198: about as tall as it is wide", "+-20 mm"),
    "flange_od": Dim(115.0, "est.: retaining flange on one end (typical for a pulley bushing)", "+-20 mm"),
    "flange_t": Dim(8.0, "est.", "+-3 mm"),
    "key_w": Dim(8.0, "est.: standard key for a 60 mm shaft is 18 mm; a small 8 mm key is used for the smaller drive", "+-3 mm"),
    "key_d": Dim(3.5, "est.", "+-1 mm"),
    "bolts": Dim(4, "est.: flange screws", "+-2", unit="-"),
}
v = lambda k: float(d[k].value)
body = cq.Workplane("XY").circle(v("od") / 2).extrude(v("len"))
body = body.union(cq.Workplane("XY").circle(v("flange_od") / 2).extrude(v("flange_t")))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("id") / 2).extrude(v("len") + 2))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(v("id") / 2 + v("key_d") / 2 - 0.5, 0).rect(v("key_d") + 1, v("key_w")).extrude(v("len") + 2))
import math
pts = [(0.5 * (v("od") + v("flange_od")) / 2 * math.cos(math.pi / 4 + i * math.pi / 2), 0.5 * (v("od") + v("flange_od")) / 2 * math.sin(math.pi / 4 + i * math.pi / 2)) for i in range(4)]
body = body.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(pts).circle(2.7).extrude(v("flange_t") + 2))
SHAPE = cq.Workplane("XY").add(body.val())
part = Part(
    slug="lpd25-ro-pump-drive-bushing", sources=S, dims=d,
    name="Reverse osmosis pump drive bushing, USS Somerset (LPD 25): flanged hollow cylinder printed and machined aboard (size est.)",
    catalog_id="lpd25-ro-pump-drive-bushing",
    material="316L",
    process="Metal hybrid additive/subtractive machine (wire deposition, est.), cut from its baseplate and machined aboard (S1, S2)",
    grade="D",
    grade_reason="S2's photos show the form (a short hollow cylinder that fits into a toothed pulley's center bore) but no dimension or reference to scale it; "
                 "every size is an estimate and the flange and key are plausible. Secondary reports say stainless steel; no primary source does.",
    plausible=["60 mm bore with a small keyway", "a retaining flange with four screw holes", "316L (secondary reports: stainless steel)"],
    pins_down=["a shattered RO pump drive component was replaced by a metal part printed on a hybrid machine and machined aboard (S1)",
               "the printed part is a short cylinder that fits into the center bore of a toothed pulley (S2)"],
    still_guessed=["every dimension", "whether it is hollow with a keyway and flange", "alloy"],
    min_wall=15.0, min_hole=5.4,
    section_axis="y", section_at=0.4, view=(1, -1, 0.8),
    role="Bushing or insert between a shaft and the large toothed drive pulley of a reverse osmosis pump that makes the crew's drinking water (S1, S2).",
    method="S2's photos show a short cylinder as tall as it is wide and, fitted by two people, a part going into the center of a large toothed belt pulley. A flanged "
           "bushing stands in, with a bore, a keyway and four flange screw holes; the size follows the cylinder's look against the people in the photos.",
    section_suggestion="the whole bushing (115 x 115 x 80 mm) is too big for FT-1; a full-size 40 x 40 x 11 mm sector of the wall and flange, with the keyway, fits T3 or D40",
    print_note="115 x 115 x 80 mm: no. Print a quarter-section wall and flange coupon at full size, or the whole bushing at about 0.19x on D40.",
    notes="A placeholder; the size should be refined if the sailors' drawing or a better photo is published.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.1, angtol=0.2)
