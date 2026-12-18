"""KLS Martin IPS Distraction: a representative pair of patient-specific mandibular distraction footplates (additively or
subtractively made CP titanium or Ti-6Al-4V; FDA 510(k) K220050).
Reconstruction for issue 579 (grade D): S1 says the patient-specific footplates are attached (welded) to previously
cleared KLS Martin distractor bodies, are 0.6-10 mm thick, are made additively or subtractively from CP titanium or
Ti-6Al-4V, and take KLS Martin screws 1.0-2.3 mm in diameter; it gives no footplate outline. A typical mandibular
distraction case is modeled with the Ti-6Al-4V (printed) route: two separate footplates, one each side of the
osteotomy, each contoured to the bone (drawn on a 60 mm sphere), 25 x 11 mm and 1.5 mm thick with four 2.1 mm screw
holes, and a tab on the inner end where the distractor body is welded. The distractor body itself is a cleared stock
part and is not modeled. Every size except the stated ranges is an estimate. Solid plates; no lattice.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402
import cadquery as cq  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "patient-specific footplates attached to cleared distractor bodies; 0.6-10 mm thick; additive or subtractive, "
          "CP Ti (F67) or Ti-6Al-4V (F136); screws 1.0-2.3 mm; weld strength of the Ti alloy footplate to body tested",
})
d = {
    "plate_t": Dim(1.5, "est.: footplate thickness, inside S1's stated 0.6-10 mm range", "+-0.8"),
    "plate_len": Dim(25.0, "est.: footplate length along the distraction vector", "+-10"),
    "plate_w": Dim(11.0, "est.: footplate width", "+-4"),
    "corner_r": Dim(3.0, "est.: corner radius", "+-1.5"),
    "contour_R": Dim(60.0, "est.: radius of the bone surface the footplate is contoured to (patient specific)", "+-25"),
    "screw_d": Dim(2.0, "S1 (stated range 1.0-2.3 mm); 2.0 mm chosen", "chosen in 1.0-2.3"),
    "hole_d": Dim(2.1, "est.: clearance for the 2.0 mm screws", "+-0.2"),
    "holes": Dim(4, "est.: four screws per footplate", "+-2", unit="count"),
    "gap": Dim(7.0, "est.: space between the footplates' inner ends across the osteotomy at the start of distraction",
               "+-4"),
    "tab_len": Dim(8.0, "est.: tab where the distractor body is welded (S1)", "+-3"),
    "tab_w": Dim(5.0, "est.", "+-1.5"),
    "tab_h": Dim(3.0, "est.", "+-1"),
}
D = {k: float(v.value) for k, v in d.items()}
Lp, Wp, T = D["plate_len"], D["plate_w"], D["plate_t"]
HOLES = [(-9.5, -2.5), (-6.0, 2.5), (-2.5, -2.5), (1.0, 2.5)]  # local (x along the plate, inner end at +x), est.
assert len(HOLES) == int(D["holes"])


def outline(n=10):
    """Rounded rectangle Lp x Wp as a polyline (curved_plate takes points)."""
    r, hx, hy = D["corner_r"], Lp / 2, Wp / 2
    pts = []
    for cx, cy, a0 in ((hx - r, hy - r, 0), (-hx + r, hy - r, 90), (-hx + r, -hy + r, 180), (hx - r, -hy + r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90.0 * k / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def footplate():
    p = medlib.curved_plate(outline(), T, R=D["contour_R"], holes=HOLES, hole_d=D["hole_d"])
    x0 = Lp / 2 - D["tab_len"]
    sag = D["contour_R"] - math.sqrt(D["contour_R"] ** 2 - (Lp / 2) ** 2)  # how far the surface drops at the end
    tab = (cq.Workplane("XY").box(D["tab_len"], D["tab_w"], D["tab_h"] + sag + 0.5, centered=(False, True, False))
           .edges("|X and >Z").chamfer(0.8).translate((x0, 0, -sag - 0.5)))
    return p.union(tab)


# plate A on the -x side (inner end toward +x), plate B mirrored on the +x side; the distraction vector is x
a = footplate().translate((-(D["gap"] / 2 + Lp / 2), 0, 0))
b = footplate().mirror("YZ").translate((D["gap"] / 2 + Lp / 2, 0, 0))
shape = a.union(b)
gaps = [math.dist(HOLES[i], HOLES[j]) - D["hole_d"] for i in range(len(HOLES)) for j in range(i + 1, len(HOLES))]
gaps += [Wp / 2 - 2.5 - D["hole_d"] / 2, (Lp / 2 - D["tab_len"]) - (1.0 + D["hole_d"] / 2)]
assert min(gaps) >= 1.5, gaps
part = Part(
    slug=SLUG,
    name="KLS Martin IPS Distraction, representative pair of patient-specific mandibular distraction footplates (Ti-6Al-4V, "
         "printed route; K220050)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="additive manufacturing (one of S1's two routes; process not named)",
    grade="D",
    grade_reason="S1 states only the thickness range, materials and screw sizes; the footplates are patient specific and "
                 "their outline, size and holes are typical values",
    sources=S, dims=d,
    plausible=["two separate 25 x 11 mm footplates, 1.5 mm thick, 7 mm apart across the osteotomy", "contoured on a 60 mm "
               "sphere", "four 2.1 mm holes each, zigzagged", "a weld tab on each inner end for the distractor body"],
    pins_down=["patient-specific footplates attached to cleared KLS Martin distractor bodies (S1)", "0.6-10 mm thickness "
               "range (S1)", "CP Ti or Ti-6Al-4V, additive or subtractive (S1)", "screws 1.0-2.3 mm (S1)"],
    still_guessed=["every outline dimension and the contour (patient specific)", "hole count and pattern", "the weld "
                   "interface's shape", "which cases are printed rather than machined"],
    min_wall=1.5, min_hole=2.1, section_axis="y",
    method="Each footplate is medlib.curved_plate (a rounded-rectangle outline cut from a 1.5 mm spherical shell on a "
           "60 mm radius, with four screw holes) plus a chamfered weld tab on its inner end; the second plate is the "
           "first mirrored across the osteotomy (plain CadQuery). The build checks 1.5 mm of metal between holes and to "
           "the edges and tab.",
    print_note="{fit} Print the two footplates bone face down, tabs up; the shallow contour needs no support.",
    section_suggestion="both footplates fit FT-1 at full size",
    role="Anchors a stock distractor to the jaw for distraction osteogenesis: one footplate is screwed to the bone each "
         "side of the osteotomy, and the distractor body welded between them is turned daily to lengthen the bone.",
    view=(0.6, -1, 0.8),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
