"""WAAM waterbushing for the high-pressure, high-temperature (HPHT) EIG well in the Elgin-Franklin field (Vallourec with RAMLAB,
for TotalEnergies; deployed February 2021). Grade C: the part stands upright and whole in Vallourec's photo on the rig (788 x 592 px,
credit Total/Vallourec); its outline (lifting head, neck, cone, body) is scaled from the stated 1.2 m height (247 px, 4.85 mm/px).
The inside is not visible: a blind bore from the bottom is fitted to the stated 220 kg. Issue 574.
Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish, volume_mm3  # noqa: E402

S = [
    Source("S1", "Wire arc additive manufacturing review (Materials 18:3353)", "MDPI Materials", "2025-07",
           "https://doi.org/10.3390/ma18143353", "CC BY 4.0",
           "WAAM waterbushing, about 1.2 m high, 220 kg, EIG well, February 2021, more than 150 tests: height and mass"),
    Source("S2", "Edison Scientific search summary (this repo)", "Edison Scientific", "2026-12-17",
           "edison/more-parts-asia-offshore-repair/answer.md", "search summary (this repo)", "table row 4 and paragraph"),
    Source("S3", "World's first 3D-printed waterbushing deployed by TotalEnergies and Vallourec (success story)", "Vallourec", "2021-05",
           "https://www.vallourec.com/app/uploads/sites/2/2023/09/TotalEnergies_AdditiveManufacturing_success_story.pdf",
           "copyrighted, cited only",
           "'1.2 meters high and weighs 220kg'; first pressure-containing WAAM component; EIG HP/HT well, Elgin-Franklin; the usual "
           "waterbushing is machined from forged bar; delivered in just over a year"),
    Source("S4", "Vallourec 3D prints the energy sector's first oil rig safety component (photo 'The 3D-printed water bushing on board the "
           "EIG Elgin-Franklin rig')", "3D Printing Industry (photo via Vallourec/Total)", "2021-05",
           "https://3dprintingindustry.com/news/vallourec-3d-prints-the-energy-sectors-first-oil-rig-safety-component-189516/",
           "copyrighted, cited only",
           "photo (788 x 592 px; the same file is the lead image of Vallourec's own news page) of the finished part standing upright, whole, "
           "side-on on a deck plate: a red lifting head with a through hole, a straight neck, a cone and a wider body, black with a "
           "pink band at the foot"),
]
# Photo reading (S4, a 4x enlargement of the crop x 230-350, y 280-550; "px" are enlarged-crop pixels). The part runs from the top of
# the red head (y 55) to the foot of the pink band (y 1045): 990 px = 1,200 mm (S1, S3), so 1.212 mm/px. The camera looks slightly
# down at the part (the deck plate's far edge is at the part's mid-height), so heights are good to about +-8 %.
K = 1200.0 / 990
d = {
    "H": Dim(1200.0, "S1, S3 (stated: 1.2 m high); the whole part spans 990 px in the enlarged crop, 1.212 mm/px", "+-5 %"),
    "mass": Dim(220.0, "S1, S3 (stated: 220 kg)", "stated", unit="kg"),
    "body_od": Dim(round(223 * K), "S4 photo: body 223 px across (x 112 to 335) at 1.212 mm/px", "+-25 mm"),
    "body_h": Dim(round(380 * K), "S4 photo: straight body from the foot (y 1045) to the shoulder (y 665), 380 px", "+-40 mm"),
    "cone_h": Dim(round(155 * K), "S4 photo: cone from the shoulder (y 665) up to the neck (y 510), 155 px", "+-30 mm"),
    "neck_od": Dim(round(115 * K), "S4 photo: neck 115 px across (x 160 to 275)", "+-12 mm"),
    "neck_h": Dim(round(320 * K), "S4 photo: neck from y 510 to y 190, 320 px", "+-40 mm"),
    "head_od": Dim(round(115 * K), "S4 photo: red head as wide as the neck, 115 px", "+-12 mm"),
    "head_h": Dim(round(135 * K), "S4 photo: red head from y 190 to the top (y 55), 135 px", "+-20 mm"),
    "eye_d": Dim(36.0, "S4 photo: lifting hole through the head, about 30 px across (a chain shackle passes through it)", "+-12 mm"),
    "bore_d": Dim(180.0, "est.: blind bore from the foot (the inside is not visible); wall about 45 mm in the body", "+-40 mm"),
    "bore_depth": Dim(0.0, "S1 mass: depth solved so the steel solid weighs 220 kg", "+-30 %", note="filled in at build time"),
}
v = lambda k: float(d[k].value)
RHO = 7.85e-6
H = v("body_h") + v("cone_h") + v("neck_h") + v("head_h")
d["H"].value = round(H)
z1 = v("body_h"); z2 = z1 + v("cone_h"); z3 = z2 + v("neck_h")
prof = (cq.Workplane("XZ").moveTo(0, 0).lineTo(v("body_od") / 2, 0).lineTo(v("body_od") / 2, z1)
        .lineTo(v("neck_od") / 2, z2).lineTo(v("neck_od") / 2, z3).lineTo(v("head_od") / 2, H)
        .lineTo(0, H).close())
solid = prof.revolve(360, (0, 0, 0), (0, 1, 0))
solid = solid.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(v("eye_d") / 2, 400, cq.Vector(-200, 0, H - v("head_h") / 2), cq.Vector(1, 0, 0))))
import math
vol_solid = volume_mm3(solid)
depth = round((vol_solid - v("mass") / RHO) / (math.pi / 4 * v("bore_d") ** 2), 0)
d["bore_depth"].value = depth
s = solid.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("bore_d") / 2).extrude(depth + 1))
SHAPE = s

part = Part(
    slug="totalenergies-vallourec-ramlab-elgin-waam-waterbushing", sources=S, dims=d,
    name="WAAM waterbushing for the HPHT EIG well, Elgin-Franklin field (Vallourec, RAMLAB, TotalEnergies)",
    catalog_id="totalenergies-vallourec-ramlab-elgin-waam-waterbushing",
    material="HSLA steel",
    process="WAAM (wire-arc DED), heat treated, machined",
    grade="C",
    grade_reason="the outline (red lifting head with a through hole, neck, cone, body) is scaled from Vallourec's photo of the whole part (S4) at "
                 "1.212 mm/px, from the stated 1.2 m height (S1, S3) against the part's 990 px in the enlarged crop (+-8 %); the inside "
                 "(a blind bore fitted to the stated 220 kg), the steel grade and the through-hole size are estimates.",
    plausible=["a blind bore from the foot, 180 mm across, its depth solved from the 220 kg", "steel grade (not published; low-alloy steel drawn)",
               "the pink band at the foot is a coating or a protector, not a feature (not modeled)"],
    pins_down=["WAAM, about 1.2 m high, 220 kg, pressure-containing, deployed on the EIG HPHT well in February 2021 (S1, S3)",
               "more than 150 tests, heat treatment verified (S1)",
               "a bottle shape: a lifting head, a straight neck about 140 mm across, a cone, and a body about 270 mm across (S4 photo)"],
    still_guessed=["the inside (bore, threads, seal profile)", "steel grade", "the head's exact shape"],
    min_wall=20.0, min_hole=30.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 1.3),
    role="Pressure-containing drilling component used to counter hydrocarbon kicks in a live HPHT well; the first pressure-containing WAAM part on a live offshore well (S1).",
    method="S4's photo shows the part whole and upright. In a 4x crop (x 230-350, y 280-550) it spans 990 px from the top of the red head to the "
           "foot, which with 1.2 m (S1, S3) is 1.212 mm/px; the head (135 px, 115 px wide, with a lifting hole), neck (320 px long, 115 px "
           "wide), cone (155 px) and body (380 px long, 223 px wide) are scaled from it and revolved. The inside is not shown: a blind bore "
           "from the foot, 180 mm across, has its depth solved in `build.py` so the steel solid weighs 220 kg (see `bore_depth`).",
    section_suggestion="a 1:12 model of the whole part (100 mm tall, 22 mm across) on D40; a full-size ring slice of the body (270 mm OD) is wider than T3",
    print_note="At full size 1.2 m and 220 kg, far beyond FT-1. A 1:25 model (48 mm tall, 11 mm across) on D40 shows the bottle form; "
               "a coupon of the WAAM steel would test the deposition, not the part.",
    notes="The pink band at the foot of S4's photo is not modeled. Material is a guess (S1: steel, grade not published); the density used is that of a low-alloy steel. Possibly overlaps the energy thread (issue 578).",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.2, angtol=0.2)
