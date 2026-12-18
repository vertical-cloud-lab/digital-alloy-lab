"""Toray Precision Inconel 718 LPBF pump casing with guide vanes printed in one piece (about 150 mm diameter by 50 mm). Grade C: the size is stated (S1, S3) and the volute scroll, eye, vane ring and flanged outlet are scaled from Toray's photos (S3). Issue 574.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Review of additive manufacturing in marine and offshore applications (Metals 16:596)", "MDPI Metals", "2026-05",
           "https://doi.org/10.3390/met16060596", "CC BY 4.0", "Inconel 718 LPBF pump casing with guide vanes, about 150 mm x 50 mm, surface Ra 3.2 to 1.1 um"),
    Source("S2", "Edison Scientific search summary (this repo)", "Edison Scientific", "2026-12-17",
           "edison/propulsors-pumps-valves/answer.md", "search summary (this repo)", "table row 14: replaces a multi-part casing and guide-vane assembly"),
    Source("S3", "Trial case study: Pump casing (Metal 3D printers)", "Toray Precision Co., Ltd.", "undated (accessed 2026-12)",
           "https://www.tpc.toray/en/technology/additive-print/add_002_012.html", "copyrighted, cited only",
           "four photos (620 x 430 px) of the printed Inconel 718 casing: a volute scroll with a flat top ring, a vaned diffuser seen through the eye, and a "
           "square-flanged tangential outlet with four small holes; text: sample ODphi150 mm, H50 mm, diffuser pump casing with guide vanes"),
]
d = {
    "D": Dim(150.0, "S3 (stated): sample size ODphi150 mm; in photo 2 (add_002_012_02.jpg) the scroll's silhouette is 385 px wide (x 205 to 590) = 150 mm, so 2.57 px/mm", "stated"),
    "H": Dim(50.0, "S3 (stated): H50 mm; check in photo 2: 56 mm from the top-face center to the lowest scroll edge at elevation about 32 deg (rounded edge, so the 50 mm holds)", "stated"),
    "wall": Dim(4.0, "est.: casing wall in LPBF Inconel 718 (not visible)", "+-40 %"),
    "r_min": Dim(55.0, "est.: scroll radius at the cutwater; the radius grows linearly to 75 mm over one turn (photo 2: the scroll widens toward the outlet)", "+-8 mm"),
    "top_od": Dim(116.0, "S3 photo 2, scaled: flat top ring outer ellipse 300 px / 2.57 px/mm", "+-8 mm"),
    "eye_d": Dim(80.0, "S3 photos 1 and 2, scaled: eye opening about 0.70 of the top ring OD (190/290 and 225/300 px)", "+-8 mm"),
    "hub_r": Dim(33.0, "S3 photo 3, scaled: inner disk (hub) radius, slightly inside the vane ring, about 0.41 of the eye diameter", "+-5 mm"),
    "r_vane_out": Dim(42.0, "S3 photo 3: vanes end just outside the eye edge, about 0.52 of the eye diameter", "+-5 mm"),
    "n_vane": Dim(22.0, "S3 photo 3: about 14 vane gaps over the visible 220 deg arc, so about 22 around", "+-4", unit="count"),
    "vane_t": Dim(1.5, "S3 photo 3: thin vanes (about 1.5 mm, est.)", "+-1 mm"),
    "vane_ang": Dim(30.0, "S3 photos 2 and 3: vanes lean from radial", "+-10", unit="deg"),
    "pipe_od": Dim(36.0, "S3 photo 2, scaled: outlet pipe about 92 px wide / 2.57 px/mm", "+-5 mm"),
    "pipe_id": Dim(28.0, "S3 photo 4: bore about 0.78 of the pipe's outside (est.)", "+-4 mm"),
    "flange_w": Dim(50.0, "S3 photo 2, scaled: square flange about 130 px / 2.57; capped at the stated 50 mm height", "+-5 mm"),
    "flange_t": Dim(7.0, "S3 photo 1, scaled: flange thickness about 18 px / 2.57", "+-2 mm"),
    "pipe_len": Dim(78.0, "S3 photos 1 and 2, scaled: flange face about 30 mm beyond the scroll edge (scroll edge at y = 46 mm at the pipe axis), measured from the cutwater plane y = 0", "+-8 mm"),
    "hole_d": Dim(3.0, "S3 photo 4: four small holes near the flange corners (est.)", "+-1 mm"),
}
v = lambda k: float(d[k].value)
R, H, w = v("D") / 2, v("H"), v("wall")
r0 = v("r_min")
# spiral outer wall: the radius grows from r_min at the cutwater (theta = 0) to R at 330 deg, then drops back over the last 30 deg;
# the outlet leaves tangent on the +X side, heading +Y
def rr(t, inset):
    th = t / 90 * 360
    f = th / 330 if th <= 330 else 1 - (th - 330) / 30
    return r0 + (R - r0) * f - inset
def pts(inset):
    return [(rr(t, inset) * math.cos(2 * math.pi * t / 90), rr(t, inset) * math.sin(2 * math.pi * t / 90)) for t in range(90)]
def scroll(inset, z0, h, rf):
    """Spiral prism of height h with quarter-circle rounded top and bottom edges of radius rf (ruled loft of closed splines)."""
    zs = [rf * u for u in (0, 0.04, 0.11, 0.2, 0.32, 0.46, 0.64, 0.82, 1.0)]
    ins = lambda z: rf - math.sqrt(max(rf * rf - (rf - z) ** 2, 0.0))
    lv = [(z, ins(z)) for z in zs] + [(h - z, ins(z)) for z in reversed(zs)]
    wp = None
    for k, (z, i) in enumerate(lv):
        off = z0 + z if k == 0 else z - lv[k - 1][0]
        wp = (cq.Workplane("XY") if k == 0 else wp).workplane(offset=off).spline(pts(inset + i), periodic=True, includeCurrent=False).close()
    return wp.loft(ruled=True, combine=True)
s = scroll(0.0, 0.0, H, 14.0)
# tangential outlet pipe along +Y with a square flange, centered on x = R - pipe_od/2
px = R - v("pipe_od") / 2
zc = H / 2
pipe = cq.Workplane("XZ").workplane(offset=0).center(px, zc).circle(v("pipe_od") / 2).extrude(-(v("pipe_len") + 5))
fl = (cq.Workplane("XZ").workplane(offset=-(v("pipe_len") + 5 - v("flange_t"))).center(px, zc).rect(v("flange_w"), v("flange_w")).extrude(-v("flange_t"))
      .edges("|Y").fillet(8.0))
s = s.union(pipe).union(fl)
# internal volute cavity (inset spiral) and outlet bore
cav = scroll(w, w, H - 2 * w, 9.0)
s = s.cut(cav)
s = s.cut(cq.Workplane("XZ").center(px, zc).circle(v("pipe_id") / 2).extrude(-(v("pipe_len") + 6)))
for sx_, sz_ in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
    s = s.cut(cq.Workplane("XZ").workplane(offset=-(v("pipe_len") - 3)).center(px + sx_ * (v("flange_w") / 2 - 5.5), zc + sz_ * (v("flange_w") / 2 - 5.5))
              .circle(v("hole_d") / 2).extrude(-12))
# flat top ring: cap at z = H - w - 2 .. H, outer radius top_od/2, eye opening, then the vane cascade and hub
z_top0 = H - w - 4
cap = cq.Workplane("XY").workplane(offset=z_top0).circle(v("top_od") / 2).extrude(H - z_top0)
s = s.union(cap)
s = s.cut(cq.Workplane("XY").workplane(offset=w).circle(v("eye_d") / 2).extrude(H))
# hub disk rising from the floor, vanes between hub and eye wall, all one piece with the casing
hub_top = H * 0.46
s = s.union(cq.Workplane("XY").workplane(offset=w - 0.5).circle(v("hub_r")).extrude(hub_top - w + 0.5))
n = int(v("n_vane"))
r_in, r_out = v("hub_r") - 1.0, v("r_vane_out")
Lv = r_out - r_in
for k in range(n):
    a = 360.0 * k / n
    vane = (cq.Workplane("XY").workplane(offset=hub_top - 1).center(r_in + Lv / 2, 0).rect(Lv, v("vane_t")).extrude(z_top0 - hub_top + 3)
            .rotate((r_in + Lv / 2, 0, 0), (r_in + Lv / 2, 0, 1), v("vane_ang")))
    s = s.union(vane.rotate((0, 0, 0), (0, 0, 1), a))
SHAPE = s

part = Part(
    slug="toray-in718-pump-casing-integrated-guide-vanes", sources=S, dims=d,
    name="Toray Precision Inconel 718 pump casing with integral guide vanes (LPBF)",
    catalog_id="toray-in718-pump-casing-integrated-guide-vanes",
    material="IN718",
    process="LPBF (Inconel 718)",
    grade="C",
    grade_reason="size stated by Toray Precision (S3: ODphi150 mm, H50 mm) and four photos of this casing on Toray's page: the volute scroll, flat top ring with an eye, ring of about 22 thin diffuser vanes and a square-flanged tangential outlet are scaled from photo 2 using the stated 150 mm scroll diameter (385 px, 2.57 px/mm). Wall, inside of the scroll and vane leaning are estimated.",
    plausible=["4 mm casing wall", "a linear spiral for the scroll (the true volute section is not visible)", "vane thickness and lean", "hub height"],
    pins_down=["about 150 mm diameter by 50 mm; Inconel 718 by LPBF; the guide vanes are printed in one piece with the casing; surface Ra 3.2 to 1.1 um (S1, S3)",
               "form from Toray's photos: volute scroll, flat top ring with an eye, ring of diffuser vanes, tangential outlet with a square four-hole flange (S3)"],
    still_guessed=["inside of the scroll (wall, section)", "vane thickness and exact count", "the hub height"],
    min_wall=2.5, min_hole=18.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.9),
    role="Casing of a small centrifugal pump whose diffuser guide vanes are printed in the casing instead of being a separate multi-part assembly (S1, S2).",
    method="Toray's photos (620 x 430 px, S3) show a volute casing. Scaled from the stated 150 mm scroll diameter (385 px silhouette in photo 2, 2.57 px/mm): a spiral scroll "
           "(radius 55 to 75 mm) 50 mm tall with rounded edges, a flat top ring (116 mm) with an 80 mm eye, 22 thin vanes between a hub disk and the eye, and a "
           "36 mm tangential outlet pipe ending in a 50 mm rounded-square flange with four holes.",
    section_suggestion="the whole casing at 0.25x fits D40; a full-size 11 mm sector slice through three vanes (about 70 x 50 mm; T3's depth limit is 47 mm) at 0.9x fits T3",
    print_note="The casing is 150 mm across and 50 mm tall. Print it at about 0.22x on T3 or 0.19x on D40 (the 2.5 mm vanes become about 0.5 mm), or print only an 11 mm "
               "slice of the vane ring at full size on T3 to test thin Inconel vanes.",
    notes="S2 says it replaces a multi-part casing and guide-vane assembly. Photo 1 shows the maker's name embossed on the outlet pipe.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.03, angtol=0.15)
