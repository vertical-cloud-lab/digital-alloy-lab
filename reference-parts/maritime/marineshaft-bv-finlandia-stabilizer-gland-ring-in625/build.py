"""New gland ring for the sealing box of a stabilizer fin of the ferry M/S Finlandia, made by MarineShaft and laser clad
with Inconel 625 for corrosion resistance, in a four-working-day repair approved by Bureau Veritas (news item of February
2026). Grade D: the source (S1) gives no size, so a typical bolted gland ring is drawn. Issue 574. Run with the CadQuery
env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Urgent repair of corroded stabiliser fin completed in four days", "Cyprus Shipping News (MarineShaft's case note)",
           "2026-02-10", "https://cyprusshippingnews.com/2026/02/10/urgent-repair-of-corroded-stabiliser-fin-completed-in-four-days/",
           "copyrighted, cited only",
           "ferry M/S Finlandia: corrosion on the stabilizer fin's seal liner journal; the fin shaft machined and a stainless-steel sleeve "
           "shrink-fitted; 'Manufacture of a new gland ring for the sealing box housing'; 'Laser cladding of the machined gland ring "
           "using Inconel 625 to ensure optimal corrosion resistance'; new composite hinge sleeves; 'within just four working days the "
           "stabiliser fin was fully repaired and returned to the customer with class approval from Bureau Veritas'"),
]
d = {
    "bore": Dim(560.0, "est.: around the fin shaft's sleeved seal liner journal (not stated)", "+-35 %"),
    "od": Dim(760.0, "est.: bore plus a 100 mm flange each side", "+-30 %"),
    "t": Dim(70.0, "est.", "+-40 %"),
    "spigot_od": Dim(620.0, "est.: spigot that presses the packing in the sealing box", "+-30 %"),
    "spigot_h": Dim(40.0, "est.", "+-50 %"),
    "n_bolts": Dim(12, "est.", "8 to 16", unit="count"),
    "bolt_d": Dim(26.0, "est.: M24 clearance holes", "+-20 %"),
    "bolt_circle": Dim(700.0, "est.", "+-30 %"),
    "layer_t": Dim(0.8, "est.: 0.8 mm per layer, MarineShaft's figure in other case notes", "+-0.3 mm"),
}
v = lambda k: float(d[k].value)
ring = cq.Workplane("XY").circle(v("od") / 2).circle(v("bore") / 2).extrude(v("t"))
spigot = cq.Workplane("XY").workplane(offset=-v("spigot_h")).circle(v("spigot_od") / 2).circle(v("bore") / 2).extrude(v("spigot_h") + 1.0)
pts = [(v("bolt_circle") / 2 * math.cos(2 * math.pi * (i + 0.5) / v("n_bolts")),
        v("bolt_circle") / 2 * math.sin(2 * math.pi * (i + 0.5) / v("n_bolts"))) for i in range(int(v("n_bolts")))]
SHAPE = ring.union(spigot).cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(pts).circle(v("bolt_d") / 2).extrude(v("t") + 2))

part = Part(
    slug="marineshaft-bv-finlandia-stabilizer-gland-ring-in625", sources=S, dims=d,
    name="Gland ring for a stabilizer fin's sealing box, ferry M/S Finlandia, laser clad with Inconel 625 (Bureau Veritas, 2026)",
    catalog_id="marineshaft-bv-finlandia-stabilizer-gland-ring-in625",
    material="HSLA steel",
    process="Machined new, then powder laser cladding (DED) of Inconel 625 for corrosion resistance; final machining",
    grade="D",
    grade_reason="S1 names the part and the cladding but gives no size, so a typical bolted gland ring is drawn (a plausible shape).",
    plausible=["560 mm bore, 760 mm across and 70 mm thick, with a 40 mm spigot (not stated)", "twelve M24 bolt holes",
               "the clad faces not marked (S1 does not say which faces were clad)", "base steel drawn as HSLA steel; not stated"],
    pins_down=["a new gland ring for the sealing box housing of M/S Finlandia's stabilizer fin (S1)",
               "laser clad with Inconel 625 for corrosion resistance (S1)", "the whole repair approved by Bureau Veritas, four working days (S1)"],
    still_guessed=["every size of the ring", "the base metal", "which faces carry the cladding and how many layers"],
    min_wall=40.0, min_hole=26.0,
    section_axis="y", section_at=0.0, view=(0.6, -1.0, 0.7),
    role="Gland ring (packing follower) of the sealing box where the stabilizer fin's shaft passes into the hull; it presses the seal "
         "packing around the shaft's seal liner journal (S1 names the part).",
    method="A flat ring with a spigot and a bolt circle, at typical proportions for a large ferry's fin shaft. The Inconel 625 cladding "
           "(S1) was machined to size, so it lies within the drawn surfaces and is not marked.",
    section_suggestion="a full-size 11 mm radial slab through the ring and spigot (about 100 x 110 x 11 mm, so cut it to 100 x 49) fits T3",
    print_note="Far above FT-1 at full size (760 mm). A full-size radial slab of the ring, trimmed to 110 x 49 x 11 mm, fits T3; the "
               "part itself is a new machined ring with laser cladding.",
    notes="The same repair shrink-fitted a stainless steel sleeve onto the fin shaft and fitted composite hinge sleeves (not additive).",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.3, angtol=0.3)
