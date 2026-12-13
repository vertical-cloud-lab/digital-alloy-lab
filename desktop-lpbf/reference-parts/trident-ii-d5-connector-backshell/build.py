"""Trident II D5 connector backshell (Lockheed Martin, first AM part flown on the missile, 2016). D-grade
reconstruction: only "about an inch across" and "aluminum" are published; the shape is a straight circular-connector
backshell sized to a MIL-DTL-38999 Series III size-13 connector (assumed). Issue 430."""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4

S = [
    Source("S1", "Big Time Savings on Small Part: First 3-D printed component flies on U.S. Navy's Trident II D5 missile",
           "Lockheed Martin", "2016-03-18",
           "https://news.lockheedmartin.com/2016-03-18-Big-Time-Savings-on-Small-Part-First-3-D-printed-Component-Flies-on-U-S-Navys-Trident-II-D5-Missile",
           "copyrighted, cited only", "text: 'about an inch across', aluminum alloy, protects cable connectors in the missile"),
    Source("S2", "MIL-DTL-38999 Series III circular connector, shell size 13 (generic envelope)", "US DoD / connector industry",
           "n/a", "https://quicksearch.dla.mil/", "standard (dimensions used as order-of-magnitude only; no drawing copied)",
           "rear accessory thread about 0.8125-20 UNEF and shell OD about 21 mm for size 13 (assumption, not from S1)"),
]
d = {
    "overall_dia": Dim(25.4, "S1 'about an inch across' (stated)", "+-3 mm", note="taken as the largest diameter"),
    "thread_major": Dim(20.6, "assumed connector series: 38999 size 13 rear thread 0.8125-20 UNEF (S2, assumption)", "+-1 mm"),
    "ring_len": Dim(9.0, "est.: coupling ring depth", "+-2 mm"),
    "body_len": Dim(30.0, "est.: straight backshell", "+-6 mm"),
    "neck_od": Dim(15.0, "est.", "+-2 mm"),
    "cable_bore": Dim(7.0, "est.: 7 mm wire bundle", "+-1.5 mm"),
    "wall": Dim(1.2, "est.: thinnest wall of a printed aluminum shell", "unknown"),
    "clamp_od": Dim(19.0, "est.: strain-relief clamp saddle", "+-3 mm"),
    "clamp_len": Dim(7.0, "est.", "+-2 mm"),
    "screw_hole": Dim(2.2, "est.: M2.5 clearance for the saddle screws", "unknown"),
}
v = lambda k: d[k].value
L = v("body_len")
# coupling end (z=0) to cable end (z=L): ring, tapered body, neck, clamp saddle
prof = [(v("thread_major") / 2, 0), (v("overall_dia") / 2, 0), (v("overall_dia") / 2, v("ring_len")),
        (v("neck_od") / 2 + 3, v("ring_len") + 4), (v("neck_od") / 2, v("ring_len") + 10),
        (v("neck_od") / 2, L - v("clamp_len")), (v("clamp_od") / 2, L - v("clamp_len")), (v("clamp_od") / 2, L),
        (v("cable_bore") / 2, L), (v("cable_bore") / 2, v("ring_len") + 4), (v("thread_major") / 2 - v("wall"), v("ring_len") + 2),
        (v("thread_major") / 2 - v("wall"), 0)]
body = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))
# saddle screw lugs: two small holes across the clamp, along Y
for zz in (L - v("clamp_len") / 2,):
    body = body.cut(cq.Workplane("XZ").workplane(offset=-v("clamp_od")).center(0, zz).circle(v("screw_hole") / 2).extrude(2 * v("clamp_od")))
part = Part(
    slug="trident-ii-d5-connector-backshell", name="Trident II D5 connector backshell (assumed 38999 size 13 straight backshell)",
    catalog_id="trident-ii-d5-connector-backshell", material="Aluminum alloy (AlSi10Mg stand-in)", process="Metal powder-bed AM",
    grade="D", grade_reason="only the 'about an inch across' size and the aluminum alloy are published (S1); everything else is a "
                            "plausible standard backshell shape.",
    sources=S, dims=d,
    plausible=["every feature: coupling ring, tapered body, neck, saddle clamp and its screw hole", "the connector series (38999 size 13)"],
    pins_down=["the part is about 25 mm across, so it fits FT-1's D40 or T3 plates at full size"],
    still_guessed=["the real shape, thread, keying, cable bore, wall thickness and length"],
    min_wall=v("wall"), min_hole=v("screw_hole"), section_axis="y", view=(1, -1, 0.8),
    role="Protects cable connectors inside the Trident II D5 missile; in 2016 the first additively manufactured part to fly on it (S1).",
    method="""
1. S1 states only 'about an inch across' and aluminum. The largest diameter is set to 25.4 mm.
2. A straight circular-connector backshell is revolved from a half profile: a coupling ring at the connector end, a taper
   to a neck, a cable-clamp saddle and a 7 mm cable bore, with one cross hole for a saddle screw. The thread is not
   modeled (a plain bore at the 0.8125-20 UNEF major diameter, assumed).
3. All proportions are estimates; treat this as a size-correct stand-in.
""",
    section_suggestion="the backshell split along its axis, one 12.7 mm-tall half at full size, flat on the D40 plate (15 mm builds)",
    print_note="""
The whole part is 25.5 mm across and 30 mm long, so no axis-aligned orientation fits FT-1's 15 mm (D40) or 11 mm (T3)
build height at full size (best whole-part scale 0.59 on D40). Two useful prints:
- **Half backshell at full size:** cut along the axis, each half is 25.5 x 30 x 12.7 mm and lies flat on the D40 plate
  (15 mm builds), with the 1.2 mm wall and the bore open to the build plate. Prints both halves to check the ring, taper and
  saddle at true size, then join them.
- **Whole part at 0.59 scale** (15 mm across) as a geometry check; the 1.2 mm walls drop to 0.7 mm, still above the
  0.4 mm threshold.
Best full-size candidate in the defense set. Use AlSi10Mg.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.15)
