"""MT-LB armored personnel carrier air-firing hatch retainer (a latch arm with a pivot eye, a bent end and a catch
tooth), printed in metal by laser powder bed fusion by the Finnish Defence Forces, examined and installed.
Reconstruction for issue 575 from Picture 3(c) of Rautio and Valtonen (2022), a render of the scanned retainer. No
dimension is published, so the size is a typical hatch latch's (grade D); the shape and proportions are read from the
picture. A hatch fitting, not a weapon part. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Supporting military maintenance and repair with additive manufacturing (J. Military Studies 11(1): "
           "23-36, Rautio and Valtonen)", "National Defence University (Finland) and Aalto University, in the "
           "Journal of Military Studies", "2022", "https://doi.org/10.2478/jms-2022-0003",
           "CC BY-NC-ND 4.0 (not committed)",
           "Picture 3(c) 'Air Firing Hatch Retainer' (a render of the scanned part: shape and proportions); the five "
           "parts printed on an SLM280 Twin and an EOS M290 in maraging steel 18Ni(300) or stainless steel ('361L', "
           "read as 316L), examined and installed"),
    Source("S2", "Simulation analysis of additive manufacturing support for military maintenance during operations "
           "(J. Defense Modeling and Simulation, Rautio, Vehvilainen and Lehtonen)", "National Defence University "
           "(Finland), in SAGE's JDMS", "2026-08-27", "https://doi.org/10.1177/15485129261473305",
           "CC BY (publisher refused the runner, HTTP 403; read through the Edison excerpts in S3)",
           "the MT-LB fleet and its printable spares"),
    Source("S3", "Edison literature search: gap check for missing parts (edison/gap-check-missing-parts/)",
           "Edison Scientific", "2026-12-17", "../edison/gap-check-missing-parts/answer.md", "search summary",
           "pointer to S1 and S2"),
]
d = {
    "length": Dim(180.0, "est.: overall length of a latch arm for a roof hatch; S1 gives no size", "+-35 %",
                  note="sets the scale; the rest are fractions of it read from S1 Picture 3(c)"),
    "eye_od": Dim(29.0, "S1 Picture 3(c): pivot eye about 0.16 of the length across", "+-20 %"),
    "eye_hole": Dim(13.6, "S1 Picture 3(c): pivot hole about 0.47 of the eye", "+-20 %"),
    "arm_w0": Dim(24.0, "S1 Picture 3(c): arm width next to the eye", "+-25 %"),
    "arm_w1": Dim(17.0, "S1 Picture 3(c): arm width at the bend", "+-25 %"),
    "bend_x": Dim(110.0, "S1 Picture 3(c): the arm runs straight for about 0.61 of the length, then bends down",
                  "+-10 %"),
    "bend_ang": Dim(27.0, "S1 Picture 3(c): the end bends down about 25-30 deg", "+-8 deg", unit="deg"),
    "thick": Dim(12.0, "est.: plate thickness (the oblique render shows the side face at about half the arm's "
                       "width)", "+-30 %"),
    "mid_hole": Dim(8.8, "S1 Picture 3(c): a hole in the straight arm at about 0.32 of the length", "+-25 %"),
    "bend_hole": Dim(6.8, "S1 Picture 3(c): a smaller hole just past the bend", "+-25 %"),
    "tooth": Dim(14.0, "S1 Picture 3(c): a catch tooth hanging from the bent end's lower edge, about 0.08 of the "
                       "length", "+-30 %"),
}
v = lambda k: float(d[k].value)
T = v("thick")
xe = v("eye_od") / 2 + 2.0  # eye center from the left end
ang = math.radians(-v("bend_ang"))
ux, uy = math.cos(ang), math.sin(ang)
bx, by = v("bend_x"), -3.0
Lb = (v("length") - bx) / math.cos(math.radians(v("bend_ang")))  # bent part's length to the tip


def prism(pts):
    return cq.Workplane("XY").polyline(pts).close().extrude(T)


body = cq.Workplane("XY").center(xe, 0).circle(v("eye_od") / 2).extrude(T)
w0, w1 = v("arm_w0"), v("arm_w1")
body = body.union(prism([(xe, w0 / 2), (bx, by + w1 / 2), (bx, by - w1 / 2), (xe, -w0 / 2)]))
body = body.union(cq.Workplane("XY").center(bx, by).circle(w1 / 2).extrude(T))
nx, ny = -uy, ux  # left normal of the bent part
tipw = 5.0
body = body.union(prism([(bx + nx * w1 / 2, by + ny * w1 / 2), (bx + ux * Lb + nx * tipw / 2, by + uy * Lb + ny * tipw / 2),
                         (bx + ux * Lb - nx * tipw / 2, by + uy * Lb - ny * tipw / 2), (bx - nx * w1 / 2, by - ny * w1 / 2)]))
# catch tooth on the bent part's lower edge, pointing straight down
s0 = 0.55 * Lb
wl = w1 + (tipw - w1) * s0 / Lb
cx, cy = bx + ux * s0 - nx * wl / 2, by + uy * s0 - ny * wl / 2
body = body.union(prism([(cx - 6.0 * ux + 1.5 * nx, cy - 6.0 * uy + 1.5 * ny), (cx + 6.0 * ux + 1.5 * nx, cy + 6.0 * uy + 1.5 * ny),
                         (cx + 2.0, cy - v("tooth"))]))
# holes
for (hx, hy, dd) in ((xe, 0.0, v("eye_hole")), (0.32 * v("length"), 0.0, v("mid_hole")),
                     (bx + ux * 22, by + uy * 22, v("bend_hole"))):
    body = body.cut(cq.Workplane("XY").center(hx, hy).circle(dd / 2).extrude(T + 2).translate((0, 0, -1)))
try:
    body = body.faces(">Z or <Z").edges().fillet(1.0)
except Exception:
    pass

part = Part(
    slug="fdf-mt-lb-air-firing-hatch-retainer-lpbf",
    name="MT-LB armored personnel carrier air-firing hatch retainer (latch arm), LPBF printed by the Finnish Defence "
         "Forces",
    catalog_id="fdf-mt-lb-air-firing-hatch-retainer-lpbf", material="Maraging 300",
    process="LPBF (SLM280 Twin or EOS M290)",
    grade="D",
    grade_reason="the shape is read from S1's Picture 3(c), a render of the scanned retainer: a flat latch arm with a "
                 "pivot eye, a second hole, a bent end with a small hole and a catch tooth. No dimension is published "
                 "and the picture has no scale, so the size is a typical hatch latch's (180 mm long, +-35 %). S1 "
                 "names two alloys for the five parts without saying which part used which; maraging steel is "
                 "assumed for the mass.",
    sources=S, dims=d,
    plausible=["the absolute size and thickness", "the tooth's exact shape and the chisel tip", "a plain flat plate "
               "(the scan shows small surface undulations)"],
    pins_down=["a flat latch arm: pivot eye, a hole at about a third of its length, a bend of about 27 deg, a small "
               "hole past the bend and a catch tooth under the bent end (S1 Picture 3(c))", "printed in metal by "
               "LPBF, examined and installed in an MT-LB (S1)"],
    still_guessed=["every dimension", "which alloy", "how it engages the hatch"],
    min_wall=3.0, min_hole=v("bend_hole"), section_axis="y", section_at=0.0, view=(0.6, -1.3, 1.2),
    role="Retainer (latch) of one of the MT-LB's air-firing hatches, the roof hatches the troops open to fire upward; "
         "it holds the hatch in place. A hatch fitting, not part of any weapon. One of five MT-LB spares the Finnish "
         "Defence Forces printed in metal, examined and installed in a 2018 feasibility study (S1).",
    method="""
1. S1 Picture 3(c) is a render of the scanned retainer seen from above at an angle: a flat arm with a round pivot
   eye at one end and a second hole about a third of the way along, running straight for about 60 % of its length,
   then bending down about 27 deg to a chisel tip, with a small hole just past the bend and a catch tooth hanging
   under the bent end.
2. No dimension is given anywhere, so the overall length is set at 180 mm, a typical latch arm for a roof hatch; the
   rest are fractions of it read from the picture, and the thickness is an estimate.
""",
    section_suggestion="the whole retainer at about 0.6x on the T3 plate, or the bent end with its tooth and hole "
                       "(about 75 x 47 x 11 mm) at full size",
    print_note="""
At about 185 x 60 x 12 mm (an estimated size) the retainer fits FT-1 whole only at about 0.6x on the T3 plate,
lying flat. At full size, the bent end with the catch tooth and the small hole (about 75 x 47 mm, cut to 11 mm thick)
fits the T3 plate; the tooth's root is where a latch takes its load. LPBF in maraging steel or 316L, so a 316L print
on FT-1 matches the process.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.02, angtol=0.15)
