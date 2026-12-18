"""ExxonMobil Baton Rouge refinery anti-wicking device, redesigned in Ti-6Al-4V and printed by wire-laser DED on a Meltio M600
(case study, 2026): it keeps oil from wicking up thermocouple wires into an instrument cabinet. Reconstruction for issue 578
(grade D): the sources describe a main body with a 75 degree overhang limit, lateral clamping wings, and a lid with hollow
perimeters that hold a silicone sealant, printed four at a time non-planar on a fixture; no dimensions. The model is a
plausible device of that description: a tapered body with a sealed wire chamber, a gland boss below for the thermocouple
and one above toward the cabinet, two clamping wings with slots, and a separate lid with a sealant channel around its
edge. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Meltio case study highlights DED success at ExxonMobil refinery", "Metal AM magazine", "2026",
           "https://www.metal-am.com/meltio-case-study-highlights-ded-success-at-exxonmobil-refinery/", "copyrighted, cited only",
           "Ti-6Al-4V anti-wicking device on a Meltio M600, four per build, unit cost down 42%, lead time from six weeks to under 60 h "
           "(catalog row; the page refused the runner this time)"),
    Source("S2", "ExxonMobil refinery reduces part costs by 42% with titanium 3D printing", "Digital Engineering 24/7", "2026",
           "https://www.digitalengineering247.com/article/exxonmobil-refinery-reduces-part-costs-by-42-with-titanium-3d-printing/additive-manufacturing",
           "copyrighted, cited only",
           "stops oil wicking up thermocouple wires into the instrument cabinet; main body redesigned to a 75 degree overhang limit; lateral "
           "clamping wings; lid with hollow perimeters that hold a silicone sealant; leak-proof under vibration; titanium wire on a Meltio "
           "M600, about 90 min of inerting, 7 min minimum layer time, four per batch on a 316LSi fixture, non-planar; 4-6 weeks to 58.8 h, "
           "cost down 42%"),
]
d = {
    "body_l": Dim(70.0, "est.: body length across the wings' axis", "+-20"),
    "body_w": Dim(44.0, "est.", "+-12"),
    "body_h": Dim(42.0, "est.", "+-12"),
    "wall": Dim(3.0, "est.: wire-laser DED wall (one or two beads)", "+-1"),
    "taper": Dim(75.0, "S2 (redesigned to a 75 degree overhang limit); applied to the body's side walls", "+-0", unit="deg"),
    "wing_l": Dim(22.0, "est.: each clamping wing beyond the body", "+-8"),
    "wing_t": Dim(5.0, "est.", "+-2"),
    "slot_w": Dim(7.0, "est.: clamp bolt slot (M6)", "+-2"),
    "gland_od": Dim(18.0, "est.: thermocouple-side and cabinet-side gland bosses", "+-5"),
    "gland_id": Dim(9.0, "est.", "+-3"),
    "lid_t": Dim(5.0, "est.", "+-2"),
    "seal_w": Dim(3.0, "est.: sealant channel in the lid's perimeter (S2: hollow perimeters for silicone)", "+-1"),
}
v = {k: float(x.value) for k, x in d.items()}
L, W, H, WT = v["body_l"], v["body_w"], v["body_h"], v["wall"]
dx = H / math.tan(math.radians(v["taper"]))  # side walls lean in by this much over the height
outer = cq.Workplane("XY").rect(L, W).workplane(offset=H).rect(L - 2 * dx, W - 2 * dx).loft()
inner = cq.Workplane("XY").workplane(offset=WT).rect(L - 2 * WT, W - 2 * WT).workplane(offset=H - WT + 1).rect(L - 2 * WT - 2 * dx, W - 2 * WT - 2 * dx).loft()
body = outer.cut(inner)
# lateral clamping wings at the base, with bolt slots
for s in (-1, 1):
    wing = cq.Workplane("XY").box(v["wing_l"] + 2, W * 0.7, v["wing_t"]).translate((s * (L / 2 + v["wing_l"] / 2 - 1), 0, v["wing_t"] / 2))
    wing = wing.cut(cq.Workplane("XY").slot2D(v["wing_l"] * 0.55, v["slot_w"]).extrude(v["wing_t"] + 2).translate((s * (L / 2 + v["wing_l"] / 2 + 1), 0, -1)))
    body = body.union(wing)
# gland bosses: thermocouple entry through the floor, cabinet exit through one end wall
gb = cq.Workplane("XY").workplane(offset=-12).circle(v["gland_od"] / 2).extrude(12 + WT)
body = body.union(gb).cut(cq.Workplane("XY").workplane(offset=-13).circle(v["gland_id"] / 2).extrude(14 + WT))
ze = H * 0.45
xe = L / 2 - dx * ze / H
side = cq.Workplane("YZ").workplane(offset=xe - WT - 1).center(0, ze).circle(v["gland_od"] / 2).extrude(WT + 13)
body = body.union(side).cut(cq.Workplane("YZ").workplane(offset=xe - WT - 2).center(0, ze).circle(v["gland_id"] / 2).extrude(WT + 16))
# lid, drawn 12 mm above the body: plate with a downward lip and a sealant channel around its perimeter
lt, sw = v["lid_t"], v["seal_w"]
Lt, Wt = L - 2 * dx, W - 2 * dx
z0 = H + 12
lid = cq.Workplane("XY").workplane(offset=z0).rect(Lt + 4, Wt + 4).extrude(lt)
lid = lid.union(cq.Workplane("XY").workplane(offset=z0 - 4).rect(Lt - 2 * WT - 0.6, Wt - 2 * WT - 0.6).rect(Lt - 4 * WT, Wt - 4 * WT).extrude(4.5))
lid = lid.cut(cq.Workplane("XY").workplane(offset=z0 - 0.01).rect(Lt + 4 - 2 * 1.5, Wt + 4 - 2 * 1.5).rect(Lt + 4 - 2 * (1.5 + sw), Wt + 4 - 2 * (1.5 + sw)).extrude(lt * 0.6))

part = Part(
    slug="exxonmobil-baton-rouge-meltio-ti64-anti-wicking-device",
    name="ExxonMobil Baton Rouge anti-wicking device for thermocouple wiring, Ti-6Al-4V by wire-laser DED (Meltio M600): body and lid",
    catalog_id="exxonmobil-baton-rouge-meltio-ti64-anti-wicking-device",
    material="Ti-6Al-4V",
    process="Wire-laser DED (Meltio M600), non-planar",
    grade="D",
    grade_reason="S1 and S2 describe the device's parts (a body with a 75 degree overhang limit, lateral clamping wings, a lid with hollow "
                 "perimeters for sealant), its function and the print, with a photo and no dimensions. The 75 degree wall angle is the only "
                 "sourced geometric value; every size is plausible.",
    sources=S,
    dims=d,
    plausible=["70 x 44 x 42 mm body, 3 mm walls", "22 mm clamping wings with M6 slots", "18 mm gland bosses below (thermocouple) and at "
               "one end (cabinet)", "5 mm lid with a 3 mm sealant channel around its edge, drawn 12 mm above the body"],
    pins_down=["keeps oil from wicking up thermocouple wires into the instrument cabinet; leak-proof under vibration (S2)",
               "main body with a 75 degree overhang limit, lateral clamping wings, a lid with hollow perimeters for silicone sealant (S2)",
               "Ti-6Al-4V wire on a Meltio M600, four per batch, non-planar; 58.8 h instead of 4-6 weeks; cost down 42% (S1, S2)"],
    still_guessed=["every dimension", "the internal layout of the wire chamber", "where the wires enter and leave"],
    min_wall=v["wall"],
    min_hole=v["gland_id"],
    section_axis="y",
    section_at=0.4,
    view=(1.0, -1.3, 0.9),
    role="Barrier on a thermocouple run in a refinery: process oil that wicks along the thermocouple wires stops here instead of reaching "
         "the instrument cabinet. The printed titanium version replaced a machined one at 42% lower cost and in 58.8 h (S1, S2).",
    method="""
1. S2 describes the device's parts and function; S1 and S2 give the print and the savings. Only the 75 degree overhang limit is a number.
2. The body is a tapered box whose side walls lean in at 75 degrees from horizontal, with a 3 mm wall, two clamping wings with slots at its base, a gland boss through the floor and one through an end wall.
3. The lid is a plate with a locating lip and a sealant channel around its edge, drawn above the body.
""",
    section_suggestion="the whole body (114 x 44 x 42 mm) is too tall for FT-1; a full-size 11 mm slab across the body and both wings on T3",
    print_note="""
The device is about 114 x 44 x 54 mm with the lid. FT-1's LPBF is a different process from the Meltio wire-laser DED, but the
75 degree self-supporting walls and the lid's sealant channel are printable shapes: a full-size 11 mm slab through the body and
wings fits T3. The lab's titanium work would make a Ti-6Al-4V version possible.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(cq.Compound.makeCompound([body.val(), lid.val()])), HERE, tol=0.03, angtol=0.15)
