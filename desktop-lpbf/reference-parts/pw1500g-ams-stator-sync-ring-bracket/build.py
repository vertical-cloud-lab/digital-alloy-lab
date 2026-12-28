"""Pratt & Whitney PW1500G (A220) stator sync-ring bracket, LPBF. D-grade envelope. Reconstruction for issue 430. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

EST = "est.: plausible for this part type, not published"

S = [
    Source("S1", "Pratt & Whitney to deliver first entry-into-service jet engine parts produced by additive manufacturing",
           "Metal AM / press", "2015-04",
           "https://www.metal-am.com/pratt-whitney-to-deliver-first-entry-into-service-jet-engine-parts-produced-by-additive-manufacturing/",
           "copyrighted, cited only", "the part: PW1500G compressor stator sync-ring bracket (AMS); up to 15 months of lead time saved"),
]
d = {
    "base_l": Dim(38.0, EST, "+-12 mm"), "base_w": Dim(22.0, EST, "+-8 mm"), "base_t": Dim(3.0, EST, "+-1 mm"),
    "clevis_h": Dim(20.0, EST, "+-8 mm"), "clevis_gap": Dim(7.0, EST, "unknown"), "clevis_t": Dim(3.0, EST, "unknown"),
    "pin_hole": Dim(4.5, EST, "unknown"), "bolt_hole": Dim(4.0, EST, "unknown"),
}
L, W, T = d["base_l"].value, d["base_w"].value, d["base_t"].value
H, g, ct = d["clevis_h"].value, d["clevis_gap"].value, d["clevis_t"].value
base = cq.Workplane("XY").rect(L, W).extrude(T).edges("|Z").fillet(4)
base = base.cut(cq.Workplane("XY").pushPoints([(-L / 2 + 6, 0), (L / 2 - 6, 0)]).circle(d["bolt_hole"].value / 2).extrude(T))
ears = None
for sgn in (1, -1):
    ear = (cq.Workplane("XZ").workplane(offset=-sgn * (g / 2 + ct / 2) - ct / 2 * 0).center(0, T)
           .polyline([(-8, 0), (8, 0), (6, H - 5), (0, H), (-6, H - 5)]).close().extrude(ct))
    ear = ear.translate((0, sgn * (g / 2) + (ct if sgn < 0 else 0) * 0, 0))
    ears = ear if ears is None else ears.union(ear)
shape = base.union(ears)
shape = shape.cut(cq.Workplane("XZ").workplane(offset=-W).center(0, T + H - 6).circle(d["pin_hole"].value / 2).extrude(2 * W))
part = Part(
    slug="pw1500g-ams-stator-sync-ring-bracket", name="PW1500G stator sync-ring bracket (envelope reconstruction)",
    catalog_id="pw1500g-ams-stator-sync-ring-bracket", material="not named", process="LPBF", grade="D",
    grade_reason="the press names only the part and the lead-time saving; a small clevis bracket on a base is the plausible shape.",
    sources=S, dims=d,
    plausible=["bolted base with a clevis (two ears and a pin hole)", "all dimensions"],
    pins_down=["a compressor stator-vane sync-ring bracket for the PW1500G, in service by 2015"],
    still_guessed=["all dimensions", "alloy", "whether it is a clevis or a tab"],
    min_wall=ct, min_hole=d["bolt_hole"].value, section_axis="y", view=(1, -1, 0.8),
    role="Bracket that carries the sync ring of the variable stator vanes in the PW1500G (Airbus A220) compressor; "
         "one of the first AM parts to enter service on a Pratt & Whitney engine (S1).",
    method="No dimensions are public. A 38 x 22 mm base with two bolt holes and a two-ear clevis with a 4.5 mm pin hole is "
           "drawn as a plausible small bracket (grade D).",
    section_suggestion="the base with the lower 10 mm of the clevis ears at full size on T3, or the whole bracket at 0.65x on D40",
    print_note="The whole bracket is 38 x 22 x 23 mm: taller than the 15 mm D40 builds, so it prints whole at about 0.67x on "
               "D40. At full size, print the base with the lower 10 mm of the ears (3 mm ears, 4 mm bolt holes) on T3.",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.05, angtol=0.2)
