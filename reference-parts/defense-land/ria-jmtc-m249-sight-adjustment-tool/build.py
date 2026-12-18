"""M249 front-sight adjustment tool, printed in stainless steel at Rock Island Arsenal JMTC's Advanced Manufacturing
Center of Excellence: the Army's first additively manufactured part qualified and provisioned for unit ordering
(TACOM, July 2020). Reconstruction for issue 575 from the Army's close-up photo of the tool in an M240's front
sight. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Army completes first additive manufacturing provisioned part", "US Army (army.mil)", "2020-07-31",
           "https://www.army.mil/article/237746/army_completes_first_additive_manufacturing_provisioned_part",
           "US-gov public domain (photos not committed)",
           "text: 'manufactured in stainless steel' at RIA-JMTC's AM Center of Excellence; about 50 printed and sent "
           "to Fort Benning, qualified by TACOM Fleet Maintenance Expansion armorers; the five-step process "
           "(identify, certify, print, qualify, deliver). Photo 2 (close-up, 6000 x 4000 px): the T-handle tool "
           "inserted in an M240's front sight, from which the shape and proportions are read"),
]
# S1 photo 2: the hooded front-sight ring is about 160 px across outside and 105 px inside; taking the ring as
# 23 mm outside (est. from the M240's barrel at the front sight) gives about 0.144 mm/px at the tool.
d = {
    "handle_l": Dim(37.0, "S1 photo 2, T-handle bar about 260 px long (0.144 mm/px from the sight ring, est.)", "+-20 %"),
    "handle_h": Dim(10.0, "S1 photo 2, bar about 70 px tall", "+-20 %"),
    "handle_t": Dim(8.0, "S1 photo 2, bar depth read from its foreshortened top face (about 0.8 of its height)", "+-25 %"),
    "slot_l": Dim(6.5, "S1 photo 2, an oblong through-slot near each end of the bar (about 45 px long)", "+-30 %"),
    "slot_w": Dim(1.8, "S1 photo 2, slots about 12 px wide", "+-40 %"),
    "shaft_d": Dim(7.2, "S1 photo 2, shaft about 50 px across", "+-20 %"),
    "shaft_l": Dim(34.0, "S1 photo 2, about 130 px of shaft above the ring plus about 15 mm down through the hood "
                         "to the sight post (est.)", "+-25 %"),
    "tip_slot_w": Dim(1.6, "est.: a slot across the tip that grips the front-sight post's blade (the tip itself is "
                           "hidden in the hood in S1)", "+-0.5 mm"),
    "tip_slot_d": Dim(4.0, "est.: slot depth", "+-2 mm"),
}
v = lambda k: float(d[k].value)
hl, hh, ht = v("handle_l"), v("handle_h"), v("handle_t")
sd, sl = v("shaft_d"), v("shaft_l")
# z up along the shaft; the handle bar sits on top, along x
shaft = cq.Workplane("XY").circle(sd / 2).extrude(sl)
bar = cq.Workplane("XY").box(hl, ht, hh, centered=(True, True, False)).translate((0, 0, sl))
body = shaft.union(bar)
try:
    body = body.edges("|Y").edges(">Z").fillet(1.0)
except Exception:
    pass
for sx in (-1, 1):  # oblong slots through the bar near each end (seen from above in S1)
    slot = (cq.Workplane("XY").workplane(offset=sl - 1).center(sx * (hl / 2 - 6.0), 0)
            .slot2D(v("slot_l"), v("slot_w"), 0).extrude(hh + 2))
    body = body.cut(slot)
tip = cq.Workplane("XY").workplane(offset=-1).rect(v("tip_slot_w"), sd + 2).extrude(v("tip_slot_d") + 1)
body = body.cut(tip)

part = Part(
    slug="ria-jmtc-m249-sight-adjustment-tool",
    name="M249 front-sight adjustment tool (T-handle), printed stainless steel: the Army's first provisioned AM part",
    catalog_id="ria-jmtc-m249-sight-adjustment-tool", material="316L",
    process="Metal AM at RIA-JMTC (process not published; LPBF est.)",
    grade="C",
    grade_reason="shape and proportions read from the Army's 6000 x 4000 px close-up of the tool in an M240's front "
                 "sight (S1 photo 2): a rectangular T-handle bar with an oblong slot near each end on a round shaft. "
                 "The scale comes from the sight's hood ring, taken as 23 mm across (an estimate, +-15 %); the tip "
                 "that engages the sight post is hidden and is drawn as a plausible slot. Stainless grade not "
                 "published (316L assumed).",
    sources=S, dims=d,
    plausible=["the slotted tip (hidden inside the sight hood in S1)", "the slots running through the bar"],
    pins_down=["a T-handle: a rectangular bar with an oblong slot near each end and engraved markings, on a straight "
               "round shaft that reaches down through the front sight's hood ring (S1 photo 2)",
               "stainless steel, printed at RIA-JMTC; about 50 made for qualification at Fort Benning (S1)"],
    still_guessed=["absolute size (from the estimated hood ring)", "the tip geometry", "the stainless grade"],
    min_wall=v("tip_slot_w"), min_hole=v("slot_w"), section_axis="y", view=(1.0, -1.4, 0.7),
    role="Armorer's hand tool for adjusting the front sight post of the M249 squad automatic weapon (the photo shows "
         "it in an M240's front sight). The original was sold only inside a larger kit, so units improvised; TACOM "
         "had it printed in stainless steel at Rock Island, qualified by armorers at Fort Benning, and provisioned "
         "for ordering: the first Army AM part through the identify, certify, print, qualify and deliver process "
         "(S1, July 2020). It is a maintenance tool, not part of the weapon.",
    method="""
1. S1's close-up shows the tool inserted vertically in the hooded front sight: a rectangular T-handle bar (about
   260 x 70 px) with an oblong through-slot near each end and engraved markings, on a round shaft (about 50 px).
2. The hood ring (about 160 px outside, 105 px inside) is taken as 23 mm across (est.), giving 0.144 mm/px: a 37 x 10
   x 8 mm bar on a 7.2 mm shaft about 34 mm long.
3. The tip inside the hood is not visible; a slot across it that grips the sight post's blade is drawn as plausible.
""",
    section_suggestion="the whole tool at full size, lying flat on the T3 plate (about 37 x 42 x 10 mm)",
    print_note="""
At about 37 x 8 x 44 mm the whole tool fits FT-1 at full size lying on its side on the T3 plate (10 mm tall) or
standing on the D40 plate if the handle is turned diagonally (it needs 37 mm of the 35.8 mm circle, so lying flat is
the safe choice). The 1.8 mm handle slots and the 1.6 mm tip slot are well above FT-1's limits. The real tool is
printed stainless steel: FT-1's 316L is the matching alloy, which makes this a strong first steel print.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.01, angtol=0.1)
