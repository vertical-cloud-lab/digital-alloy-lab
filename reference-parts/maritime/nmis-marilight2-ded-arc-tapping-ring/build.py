"""Topology-optimized tapping ring made by wire-arc directed energy deposition (DED-Arc) at the National Manufacturing
Institute Scotland (NMIS) for MariLight 2 (led by Malin Marine Consultants, funded by the UK Department for Transport's
Clean Maritime Demonstration Competition, 2024-2025). A tapping ring reinforces an opening cut in a vessel's deck or
tank and gives a secure access point. The printed ring passed hydrostatic and leak tests witnessed by Lloyd's Register,
which then certified it; the project aimed to have it in service by 2027. Grade D: no dimension or alloy is published.
The layout (a flat ring with four inward lobes around the opening) is read from the project photo of a DED-Arc ring
(S2), which shows nothing of known size; the size is a rough estimate from the hands beside it. Issue 574.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "MariLight 2: advancing sustainable maritime through large-scale additive manufacturing (LSAM), case study",
           "National Manufacturing Institute Scotland (NMIS)", "2025",
           "https://nmis.scot/what-we-do/case-studies/marilight2advancingsustainablemaritimethroughlarge-scaleadditivemanufacturinglsam/",
           "copyrighted, cited only",
           "DED-Arc tapping ring, topology-optimized by Altair; hydrostatic and leak tests at Malin's facility witnessed by "
           "Lloyd's Register, no leaks under sustained pressure, met the maritime acceptance criteria; aimed at service by 2027; "
           "funded by the Department for Transport's Clean Maritime Demonstration Competition (read through the lab's network)"),
    Source("S2", "MariLight 2.0 completes second phase, proving AM's maritime potential", "Metal AM magazine", "2025-08-28",
           "https://www.metal-am.com/marilight-2-0-completes-second-phase-proving-ams-maritime-potential/",
           "copyrighted, cited only (photos courtesy Malin Marine Consultants/NMIS)",
           "the tapping ring 'used to reinforce openings cut into vessel decks or tanks and provide secure access points'; "
           "photo of a flat DED-Arc ring with four inward lobes on a fixture table, with a person's hands beside it (read for "
           "layout and a rough size; nothing of known size)"),
    Source("S3", "Malin Marine Consultants and NMIS complete MariLight 2.0 with verified emissions and lead time reductions",
           "3D Printing Industry", "2025-09-02",
           "https://3dprintingindustry.com/news/malin-marine-consultants-and-nmis-complete-marilight-2-0-with-verified-emissions-and-lead-time-reductions-243943/",
           "copyrighted, cited only",
           "made by DED-Arc at the NMIS Digital Factory; Lloyd's Register witnessed the trials and certified the ring (as quoted)"),
]
d = {
    "od": Dim(380.0, "est.: the S2 photo; the ring spans about four hand widths (no object of known size)", "+-80 mm"),
    "t": Dim(15.0, "est.: the S2 photo shows a flat ring a few weld beads high", "+-8 mm"),
    "open_d": Dim(245.0, "est.: S2 photo, the opening between lobes is about 0.65 of the outside diameter", "+-50 mm"),
    "tip_gap": Dim(140.0, "est.: S2 photo, opposite lobe tips about 0.37 of the outside diameter apart", "+-40 mm"),
    "n_lobes": Dim(4, "S2 photo: four inward lobes at about 90 deg", "+-0", unit="lobes"),
    "lobe_w": Dim(95.0, "est.: S2 photo, a lobe is about a quarter of the outside diameter wide", "+-30 mm"),
    "tap_d": Dim(10.2, "est.: tap drill for an M12 stud in each lobe; the photo shows the ring before machining, with no holes", "+-3 mm"),
    "tap_depth": Dim(12.0, "est.: blind tapped hole, so the deck or tank stays tight", "+-4 mm"),
    "root_r": Dim(12.0, "est.: blend where a lobe meets the ring (topology-optimized shapes have no sharp roots)", "+-8 mm"),
}
v = lambda k: float(d[k].value)
OD, T = v("od"), v("t")
ring = cq.Workplane("XY").circle(OD / 2).extrude(T)
ring = ring.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("open_d") / 2).extrude(T + 2))
r_tip = v("tip_gap") / 2
L_slot = (v("open_d") / 2 - r_tip) + v("lobe_w") / 2 + 15.0  # the outer round end is buried in the ring band
for i in range(int(v("n_lobes"))):
    a = 2 * math.pi * i / v("n_lobes")
    rc = r_tip + L_slot / 2
    lobe = (cq.Workplane("XY").center(rc * math.cos(a), rc * math.sin(a))
            .slot2D(L_slot, v("lobe_w"), math.degrees(a)).extrude(T))
    ring = ring.union(lobe)
try:  # blend the lobe roots into the ring band
    ring = ring.edges("|Z").edges(cq.selectors.BoxSelector((-OD / 2 + 20, -OD / 2 + 20, -1), (OD / 2 - 20, OD / 2 - 20, T + 1))).fillet(v("root_r"))
except Exception:
    pass
for i in range(int(v("n_lobes"))):
    a = 2 * math.pi * i / v("n_lobes")
    rh = r_tip + v("lobe_w") / 2
    ring = ring.cut(cq.Workplane("XY").workplane(offset=T - v("tap_depth")).center(rh * math.cos(a), rh * math.sin(a))
                    .circle(v("tap_d") / 2).extrude(v("tap_depth") + 1))
SHAPE = cq.Workplane("XY").add(ring.val())
part = Part(
    slug="nmis-marilight2-ded-arc-tapping-ring", sources=S, dims=d,
    name="Topology-optimized tapping ring for a deck or tank opening, DED-Arc (NMIS, MariLight 2), tested and certified by Lloyd's Register",
    catalog_id="nmis-marilight2-ded-arc-tapping-ring",
    material="Low-carbon steel",
    process="DED-Arc (wire-arc directed energy deposition) at the NMIS Digital Factory (S1, S3)",
    grade="D",
    grade_reason="no dimension or alloy is published (S1-S3); the layout follows the project photo of a DED-Arc ring (S2), "
                 "which shows nothing of known size, so every dimension is an estimate.",
    plausible=["a flat ring 380 mm across and 15 mm thick (est.)", "a 245 mm opening with four inward lobes, tips 140 mm apart",
               "blind M12 tapped holes in the lobes for an access cover's studs (assumed from the name)",
               "ship structural steel (est.; the alloy is not published)"],
    pins_down=["a topology-optimized tapping ring that reinforces an opening in a vessel's deck or tank (S2)",
               "made by DED-Arc at NMIS (S1, S3); hydrostatic and leak tests witnessed by Lloyd's Register, no leaks, met "
               "the acceptance criteria (S1); certified by Lloyd's Register (S3)",
               "flat ring with four inward lobes (S2 photo)"],
    still_guessed=["every dimension", "the alloy", "whether and where the ring is tapped", "how it is welded in"],
    min_wall=15.0, min_hole=10.2,
    section_axis="x", section_at=0.0, view=(0.7, -1.0, 0.9),
    role="Reinforcing ring welded into an opening cut in a vessel's deck or tank, giving a secure access point (S2); "
         "MariLight 2 aimed to have it in service by 2027 (S1).",
    method="A flat ring with a round opening and four inward lobes, blended at their roots, as in the project photo (S2). "
           "The size is a rough estimate from the hands beside the ring, so the grade is D. Blind tapped holes in the lobes "
           "stand for the cover studs a tapping ring carries; the photo shows the ring as deposited, before machining.",
    section_suggestion="a full-size 11 mm slab through one lobe and the ring band (108 x 47 mm) fits T3 and shows the lobe root",
    print_note="About 380 x 380 x 15 mm: too big for FT-1. Whole at about 0.12x on T3; or a full-size 11 mm slab through a "
               "lobe and the ring band on T3. The real part is a DED-Arc steel build, so an FT-1 print tests the shape, not the process.",
    notes="One of the few printed hull-structure parts tested under a class society's eye: Lloyd's Register witnessed the "
          "hydrostatic and leak tests and then certified the ring (S1, S3). The project reports cuts of up to 10 % in emissions "
          "and 90 % in lead time and up to 13 % in vessel weight (S1, S2); those are project-level figures, not the ring's. "
          "BAE Systems and Caley Ocean Systems were partners (S1). The photo's caption does not say the ring shown is the "
          "tested part; it is the project's only DED-Arc component.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.1, angtol=0.3)
