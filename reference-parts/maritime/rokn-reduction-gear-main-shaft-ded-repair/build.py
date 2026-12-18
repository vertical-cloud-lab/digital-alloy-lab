"""Reduction gear main shaft of a Republic of Korea Navy surface ship, repaired by laser powder DED (KITECH with the
Navy maintenance depot, January 2020; in service 18 months by 2021). Grade D: the 1.8 m length is stated; the steps
of one end are read from the press photo of the deposition in proportion only (no scale in the photo), and the
rest of the shaft is a plausible gear shaft. Issue 574. Run with the CadQuery env: python build.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "KITECH and Navy successfully operate 'gearbox main shaft' repaired by 3D printing for 18 months",
           "The Asia Business Daily (Asia Economy)", "2021-08-18", "https://www.asiae.co.kr/en/article/2021081809525561798",
           "copyrighted, cited only",
           "reduction gear main shaft of the Navy's main ships, about 1.8 m long; DED repair of the defective area in January "
           "2020; repair in one month at 1/20 of the cost of a new shaft; photo 1 (745 x 419 px): deposition on a stepped "
           "section of the shaft; photo 2: an InssTek MX-3 DMT (laser powder DED) machine"),
    Source("S2", "KITECH press release on the 3D-printed repair of the Navy's reduction gear main shaft (Korean, HWP file)",
           "Korea Institute of Industrial Technology (KITECH)", "2021-08",
           "https://www.kitech.re.kr/api/v1/attachment/448b5896-ee7e-4a1f-a763-b3cbaf9be602/download",
           "copyrighted, cited only",
           "the original release behind S1: 1.8 m, a new shaft takes over six months, the repair a sixth of the time at a "
           "twentieth of the cost, 1.5 years at sea; its photos are the same two as S1's (no whole-shaft photo)"),
]
# Proportions (S1 photo 1, 745 px wide, side-on): the section being repaired is 160 px across; the end journal 105 px,
# a threaded section 120 px (55 px long), a seat 115 px (70 px), the repaired section 160 px (220 px long), a step of
# 140 px (130 px long) and a larger hub beyond, about 205 px. The photo has no scale: the repaired section is taken
# as 130 mm (est., L/D about 14 for a 1.8 m gear shaft), so 0.81 mm/px. Everything beyond the photo is plausible.
K = 130.0 / 160
d = {
    "length": Dim(1800.0, "S1 (stated: 1.8 meters in length)", "+-50 mm"),
    "d_repair": Dim(130.0, "est.: the repaired section (160 px), sets the scale of the photo", "+-35 mm"),
    "d_journal": Dim(round(105 * K), "S1 photo 1: end journal 105 px, in proportion", "+-30 %"),
    "d_thread": Dim(round(120 * K), "S1 photo 1: threaded section (locknut) 120 px", "+-30 %"),
    "l_thread": Dim(round(55 * K), "S1 photo 1: 55 px long", "+-30 %"),
    "d_seat": Dim(round(115 * K), "S1 photo 1: bearing seat 115 px", "+-30 %"),
    "l_seat": Dim(round(70 * K), "S1 photo 1: 70 px long", "+-30 %"),
    "l_repair": Dim(round(220 * K), "S1 photo 1: repaired section 220 px long; the deposit is the band at its left shoulder", "+-30 %"),
    "d_step": Dim(round(140 * K), "S1 photo 1: step 140 px", "+-30 %"),
    "l_step": Dim(round(130 * K), "S1 photo 1: 130 px long", "+-30 %"),
    "d_hub": Dim(round(205 * K), "S1 photo 1: larger hub at the right edge, about 205 px", "+-30 %"),
    "l_journal": Dim(250.0, "est.: coupling journal (the photo shows it running into the chuck)", "+-80 mm"),
    "key_w": Dim(25.0, "est.: keyway for an 86 mm coupling journal (DIN 6885 range)", "+-5 mm"),
    "key_d": Dim(9.0, "est.", "+-3 mm"),
    "band_w": Dim(25.0, "S1 photo 1: deposit band about 25 px wide at the shoulder", "+-10 mm"),
}
v = lambda k: float(d[k].value)
L = v("length")
# profile from the left (coupling) end; the gear seat fills the middle; the far end mirrors the near one
near = [(v("d_journal"), v("l_journal")), (v("d_thread"), v("l_thread")), (v("d_seat"), v("l_seat")),
        (v("d_repair"), v("l_repair")), (v("d_step"), v("l_step"))]
far = [(v("d_step"), v("l_step")), (v("d_repair"), v("l_repair")), (v("d_seat"), v("l_seat")), (v("d_journal"), 180.0)]
used = sum(l for _, l in near) + sum(l for _, l in far)
segments = near + [(v("d_hub"), L - used)] + far
pts, x = [(0.0, 0.0)], 0.0
for dia, l in segments:
    pts += [(x, dia / 2), (x + l, dia / 2)]
    x += l
pts += [(x, 0.0)]
shaft = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (1, 0, 0))
# chamfer-free; keyway on the coupling journal
kw = (cq.Workplane("XY").workplane(offset=v("d_journal") / 2 - v("key_d"))
      .center(20 + (v("l_journal") - 40) / 2, 0).slot2D(v("l_journal") - 40, v("key_w")).extrude(v("key_d") + 1))
shaft = shaft.cut(kw)
# locknut thread drawn as a plain diameter with a relief groove; a shallow mark where the deposit band sits is not
# modeled (the band was machined back to the shaft's diameter after deposition)
x_thread = v("l_journal")
groove = (cq.Workplane("YZ").workplane(offset=x_thread + v("l_thread") - 4).circle(v("d_thread") / 2 + 1)
          .circle(v("d_thread") / 2 - 2).extrude(4))
shaft = shaft.cut(groove)
SHAPE = cq.Workplane("XY").add(shaft.val())

x_band = v("l_journal") + v("l_thread") + v("l_seat")
part = Part(
    slug="rokn-reduction-gear-main-shaft-ded-repair", sources=S, dims=d,
    name="Reduction gear main shaft of a ROK Navy surface ship, repaired by laser powder DED (KITECH)",
    catalog_id="rokn-reduction-gear-main-shaft-ded-repair",
    material="AISI 4340",
    process="Laser powder DED repair (InssTek DMT, MX-3 shown) of the damaged area, then machined",
    grade="D",
    grade_reason="only the 1.8 m length is stated (S1); one end's steps are read from the photo in proportion, with an "
                 "estimated 130 mm diameter as the scale, and the rest is a plausible gear shaft.",
    plausible=["130 mm diameter at the repaired section (sets the scale)", "a 167 mm gear seat filling the middle; the far end mirroring the near one",
               "keyed coupling journal, locknut thread drawn plain", "4340-type alloy steel (the shaft's steel is not stated)"],
    pins_down=["about 1.8 m long, the reduction gear's main shaft, damaged by vibration and heavy loads; repaired by DED in "
               "one month at 1/20 of a new shaft's cost; 18 months at sea without defects (S1)",
               "the repaired section and the steps next to it: journal, thread, seat, repaired section, step, hub (S1 photo 1)"],
    still_guessed=["every diameter's absolute value (+-30 %)", "everything outside photo 1: gear seat, far end, keyways"],
    min_wall=None, min_hole=None,
    section_axis="y", section_at=0.0, view=(0.35, -1.0, 0.45),
    role="Main shaft of the reduction gear between a high-speed engine and the propeller shaft on one of the ROK Navy's "
         "major surface ships; it reduces speed and carries the torque (S1).",
    method="S1's first photo shows the DED head depositing on a stepped section of the shaft in a chuck. Read side-on (745 "
           "px wide): the section being repaired is 160 px across, the end journal 105 px, a threaded section 120 px "
           "(55 px long), a seat 115 px (70 px long), the repaired section 220 px long, a 140 px step (130 px long) and a "
           f"larger hub of about 205 px. With no scale in the photo, the repaired section is taken as 130 mm (0.81 mm/px). "
           f"The deposit is the band at the repaired section's left shoulder, about {x_band:.0f} mm from the coupling end in "
           "the model. Everything beyond the photo (the gear seat in the middle and a far end that mirrors the near one) "
           "is plausible, set to make the stated 1.8 m.",
    section_suggestion="a full-size 11 mm disc cut across the repaired section is 130 mm across, too big for T3; print a 108 x 47 x 11 mm chord slice through the deposit band and the substrate below it",
    print_note="A 1.8 m steel shaft is not an FT-1 part; the useful FT-1 test is the repair itself: deposit-on-substrate "
               "coupons (a 108 x 47 x 11 mm slice through the band and the shaft steel under it), or the whole shaft at "
               "0.06x on T3 laid flat.",
    notes="The researchers named in S1 are omitted. The source says the DED process stacks dissimilar materials on the "
          "defective area; the deposited alloy is not named.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.2, angtol=0.2)
