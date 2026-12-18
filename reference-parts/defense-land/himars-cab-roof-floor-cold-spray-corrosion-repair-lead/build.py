"""M142 HIMARS crew cab roof, corrosion-repaired by hand-held cold spray at Letterkenny Army Depot in 2022 instead
of replacing the cab. Grade D for issue 575: a typical cab roof panel sized from the vehicle's published width, with
the armor package and the repaired area left out (neither is published). Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "(Breaking Defense report on Letterkenny Army Depot modernization and cold spray)",
           "Breaking Defense", "2022-09-06", "https://breakingdefense.com/?p=18038", "copyrighted",
           "text: replacing the HIMARS roof 'would've cost $750,000 and knocked the vehicle out of service for over a "
           "year'; 'The cold spray completed the roof in about a week for less than $2,000'; the deposit is harder "
           "than the armor; HIMARS and Patriot systems cold sprayed since March 2022. No part photo"),
    Source("S2", "Army depot demos additive manufacturing advancements", "US Army (army.mil / DVIDS)", "2023-02-17",
           "https://www.army.mil/article/264105", "US-gov public domain",
           "LEAD's cold spray demonstration (Feb 9, 2023); repairs cover several aluminum alloys and a high-hard "
           "steel; no part dimensions"),
    Source("S3", "OIB Modernization in Action: The Impact of Cold Spray", "US Army (army.mil)", "2025",
           "https://www.army.mil/article/291282/oib_modernization_in_action_the_impact_of_cold_spray",
           "US-gov public domain",
           "the HIMARS cabin floor repair; LEAD's program totals (13 parts repaired); ARL-developed military "
           "specifications standardize the cold spray process and powders"),
    Source("S4", "Fact Sheet: High Mobility Artillery Rocket System", "Singapore Ministry of Defence", "2011-09-05",
           "https://www.mindef.gov.sg/news-and-events/latest-releases/2011sep05-news-releases-00222/",
           "government fact sheet",
           "overall dimensions 6.94 x 2.44 x 3.18 m (L x W x H); Increased Crew Protection cabin for a crew of three"),
]
d = {
    "roof_w": Dim(2200.0, "est.: inside the vehicle's 2.44 m overall width (S4), less mirrors and the cab's side "
                          "slope", "+-10 %"),
    "roof_d": Dim(1500.0, "est.: a three-seat forward-control cab roof, fore to aft", "+-20 %"),
    "sheet_t": Dim(6.0, "est.: roof sheet thickness; the armor package is not published and not modeled", "+-50 %"),
    "flange_h": Dim(60.0, "est.: turned-down edge flange that joins the cab sides", "+-50 %"),
    "rib_w": Dim(80.0, "est.: two transverse channel stiffeners under the roof", "+-50 %"),
    "rib_h": Dim(40.0, "est.: stiffener depth", "+-50 %"),
    "corner_r": Dim(120.0, "est.: plan-view corner radius", "+-50 %"),
}
v = lambda k: float(d[k].value)
W, D, t, fh = v("roof_w"), v("roof_d"), v("sheet_t"), v("flange_h")
cr = v("corner_r")
# roof as a shallow tray: outer box minus inner box (open underneath), plan corners rounded
outer = cq.Workplane("XY").rect(W, D).extrude(fh).edges("|Z").fillet(cr)
inner = cq.Workplane("XY").workplane(offset=-1).rect(W - 2 * t, D - 2 * t).extrude(fh - t + 1).edges("|Z") \
    .fillet(cr - t)
body = outer.cut(inner)
# two transverse channel stiffeners under the roof sheet (est.)
for y in (-D / 6, D / 6):
    hat = (cq.Workplane("XY").workplane(offset=fh - t - v("rib_h")).center(0, y)
           .rect(W - 2 * t, v("rib_w")).extrude(v("rib_h")))
    hat_in = (cq.Workplane("XY").workplane(offset=fh - t - v("rib_h") - 1).center(0, y)
              .rect(W - 2 * t + 2, v("rib_w") - 2 * t).extrude(v("rib_h") - t + 1))
    body = body.union(hat).cut(hat_in)

part = Part(
    slug="himars-cab-roof-floor-cold-spray-corrosion-repair-lead",
    name="M142 HIMARS crew cab roof (corrosion repaired by cold spray at Letterkenny Army Depot), typical panel",
    catalog_id="himars-cab-roof-floor-cold-spray-corrosion-repair-lead", material="Al 5083",
    process="Hand-held cold spray corrosion repair on the existing cab (commercial systems, model not stated)",
    grade="D",
    grade_reason="no photo or dimension of the roof or the repair is published; the panel is a typical cab roof "
                 "sized inside the vehicle's published 2.44 m width (S4), with an estimated depth, sheet thickness "
                 "and stiffeners. The cab's armor and the corroded area are not published and not modeled. The "
                 "alloy is not stated: LEAD repairs several aluminum alloys and a high-hard steel (S2), and an "
                 "aluminum armor alloy (5083) is assumed for mass.",
    sources=S, dims=d,
    plausible=["the panel's depth, thickness, edge flange and stiffeners", "the alloy"],
    pins_down=["the HIMARS roof was repaired by cold spray in about a week for under $2,000, against $750,000 and "
               "more than a year out of service for a replacement (S1)",
               "the vehicle is 2.44 m wide overall (S4)",
               "sources disagree on roof (S1, S2) versus cabin floor (S3)"],
    still_guessed=["every dimension of the roof", "the alloy", "where the corrosion was"],
    min_wall=t, min_hole=0.0, section_axis="x", view=(1.0, -1.3, 0.9),
    role="Crew cab roof of the M142 HIMARS launcher's truck (a vehicle part, not part of the launcher). Corrosion "
         "would have meant replacing the cab; Letterkenny Army Depot instead filled and blended the corroded area "
         "with hand-held cold spray, returning the vehicle to service (S1, S2, 2022). Approval: LEAD engineering "
         "under AMCOM, with ARL-developed military specifications for the process and powders (S3).",
    method="""
1. The roof is drawn as a rounded-corner tray 2.2 x 1.5 m with a 6 mm sheet, a 60 mm turned-down edge flange and two
   transverse channel stiffeners underneath, all estimated inside the 2.44 m vehicle width (S4).
2. The repair itself changes no geometry (the corroded area is filled back to the original surface), so it is not
   drawn, and neither is the armor package, which is not published.
""",
    section_suggestion="a 100 x 45 mm coupon of roof sheet with one stiffener, at full thickness, as a cold spray "
                       "repair substrate",
    print_note="""
The roof is far too large for FT-1 and is not a printed part: the AM content here is the cold spray deposit. The
useful FT-1 piece is a small sheet-and-stiffener coupon in an aluminum alloy, used as a substrate for repair trials.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.2, angtol=0.3)
