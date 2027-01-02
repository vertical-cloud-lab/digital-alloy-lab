"""Directly SLM-printed needle-grasping jaw pair for a flexible robotic surgical instrument (Seneci, Gras, Wisanuvej, Shang,
Yang; IROS 2017). Only the abstract was read: gripping-surface feature designs were compared. Sizes are estimates for a
robot-scale (about 3.5 mm) jaw, with a cross-hatched gripping surface as the feature. Reconstruction for digital-alloy-lab
issue 580. Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "3D printing of improved needle grasping instrument for flexible robotic surgery",
           "Seneci CA, Gras G, Wisanuvej P, Shang J, Yang G-Z, IEEE/RSJ IROS 2017, pp. 2524-2530", "2017",
           "https://doi.org/10.1109/IROS.2017.8206072", "copyrighted, cited only",
           "abstract only: improved needle-grasping jaws for flexible robotic instruments, produced directly by selective laser "
           "melting; several gripping-surface feature designs compared"),
]
d = {
    "jaw_len": Dim(8.0, "est.: needle-driver jaw length for a 3-4 mm flexible-robot instrument", "+-2 mm"),
    "jaw_w": Dim(3.0, "est.: jaw width, fits inside a 3.5 mm instrument", "+-0.5 mm"),
    "jaw_t": Dim(1.4, "est.: jaw thickness each", "+-0.3 mm"),
    "hub_r": Dim(1.5, "est.: pivot boss radius equal to half the jaw width", "+-0.3 mm"),
    "pivot_d": Dim(0.8, "est.: pivot pin bore", "+-0.2 mm"),
    "groove_pitch": Dim(0.5, "est.: cross-hatch pitch on the gripping face (feature compared in S1)", "+-0.2 mm"),
    "groove_depth": Dim(0.2, "est.: cross-hatch depth, 0.2 mm above FT-1's finest 'below' line", "+-0.1 mm"),
    "cable_d": Dim(0.5, "est.: tendon through-hole at the hub", "+-0.1 mm"),
    "gap": Dim(0.15, "est.: clearance between closed jaws", "+-0.05 mm"),
}
v = lambda k: float(d[k].value)
L, W, T, R = v("jaw_len"), v("jaw_w"), v("jaw_t"), v("hub_r")
gp, gd, g = v("groove_pitch"), v("groove_depth"), v("gap") / 2


def jaw(sign):
    # plan in XY: hub at origin, blade toward +x with the gripping face at y = sign*g
    body = cq.Workplane("XY").box(L, T, W, centered=(False, False, True)).translate((0, g, 0))
    hub = cq.Workplane("XZ").circle(R).extrude(-T).translate((0, g, 0))  # boss along y
    j = body.union(hub)
    j = j.cut(cq.Workplane("XZ").circle(v("pivot_d") / 2).extrude(-T - 1).translate((0, g - 0.5, 0)))
    n = int((L - R) / gp)
    for i in range(n):  # transverse grooves
        j = j.cut(cq.Workplane("XY").box(gp * 0.45, gd * 2, W + 1, centered=(False, True, True)).translate((R + 0.3 + i * gp, g, 0)))
    m = int(W / gp)
    for i in range(m):  # longitudinal grooves (cross-hatch)
        j = j.cut(cq.Workplane("XY").box(L - R, gd * 2, gp * 0.45, centered=(False, True, True))
                  .translate((R + 0.3, g, (i - (m - 1) / 2) * gp)))
    j = j.edges("|Y").edges(">X").fillet(0.3) if False else j
    if sign < 0:
        j = j.mirror("XZ")
    return j


shape = jaw(1).union(jaw(-1))
assert shape.val().isValid()

part = Part(
    slug="imperial-hamlyn-slm-needle-driver-jaws-flexible-robot",
    name="SLM needle-grasping jaw pair with a cross-hatched gripping surface (Imperial College flexible robot)",
    catalog_id="imperial-hamlyn-slm-needle-driver-jaws-flexible-robot", material="316L", process="SLM (LPBF)",
    grade="D",
    grade_reason="Only the abstract was read; it names the process (direct SLM) and that gripping-surface features were compared. "
                 "No dimension, alloy or drawing is available: the jaw size, the cross-hatch pitch and depth and the pivot are "
                 "estimates for a typical 3-4 mm needle driver.",
    sources=S, dims=d,
    plausible=["all sizes", "cross-hatch as the gripping feature", "316L as the alloy", "a bare pivot bore without the hub details",
               "jaws drawn closed with 0.15 mm gap"],
    pins_down=["jaws printed directly by SLM, not machined, with a needle-gripping surface feature (S1)"],
    still_guessed=["all dimensions", "the actual feature designs compared", "alloy"],
    min_wall=0.5, min_hole=v("pivot_d"), section_axis="z", view=(1, -1.1, 0.8),
    role="The grasping tip of a needle driver on a flexible robotic surgical instrument; printing the jaws directly lets the "
         "gripping surface carry textured features that hold a suture needle.",
    method="""
1. S1's abstract names SLM jaws with gripping-surface features, nothing more, so a 8 x 3 x 1.4 mm jaw with a 1.5 mm hub is drawn (est.).
2. The inner face carries a 0.5 mm pitch cross-hatch 0.2 mm deep (est.); a 0.8 mm pivot bore passes through the hub.
3. The second jaw is the first mirrored across the closing plane, 0.15 mm apart.
""",
    section_suggestion="the whole jaw pair at full size (about 9.5 x 3.1 x 3 mm), a dozen on the D25 sleeve",
    print_note="""
The jaw pair is about 9.5 mm long and 3 mm wide, so many fit on any FT-1 bed. The 0.5 mm cross-hatch with 0.2 mm
depth sits at FT-1's resolution edge (0.4 mm walls near the limit), and the 0.8 mm pivot bore is at the hole line: a useful test of
fine textured surfaces. Print the jaws standing on their back (gripping face vertical) so the grooves are overhang-free.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.005, angtol=0.1)
