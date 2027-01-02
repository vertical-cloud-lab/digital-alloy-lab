"""Custom Ti-6Al-4V spinal covers for a T6-T7 stabilization in a 2.78 kg Maltese (Kimura et al. 2021, implant
design with Konno 3D Design). Reconstruction for digital-alloy-lab issue 580 (medical instruments, dental and other
devices). The paper states the plate thickness, pore size, rod diameter and the two vertebrae's sizes; the cover's
outline is redrawn from its Fig. 2 (implant CAD renders) on those stated numbers.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Case report: spinal stabilization surgery using a novel custom-made titanium fixation system for the "
           "spinal instability caused by vertebral malformation in a dog (Front Vet Sci 8:755572)",
           "Kimura S, Nakata K, Nakano Y, Nozue Y, Konno N, Sugawara T", "2021-11-10",
           "https://doi.org/10.3389/fvets.2021.755572", "CC BY 4.0 (cited only; no figure reproduced)",
           "text: covers 'designed to cover the surface of the lamina and the heads of the ribs', hooks on the cranial "
           "or caudal edge of the lamina and the rib heads, a pair per vertebra pinching the dorsal lamina, 1.5 mm "
           "Ti-6Al-4V (grade 23, Arcam powder) plate with 1 mm pores, 3.0 mm rods between the covers' rod holes locked "
           "by titanium nuts; T6 7.3 x 6.4 x 8.4 mm and T7 7.4 x 6.1 x 9.4 mm (h x w x l); implant 4.9 mm above the "
           "canal floor after surgery. Fig. 2B-D (CAD renders of covers, rods and nuts): the layout scaled below"),
]
d = {
    "plate_t": Dim(1.5, "S1 text (stated): 'a 1.5 mm-thick titanium plate'", "exact"),
    "pore_dia": Dim(1.0, "S1 text (stated): '1-mm pores for bone invasion'", "exact"),
    "rod_dia": Dim(3.0, "S1 text (stated): rods 'with a diameter of 3.0 mm'", "exact"),
    "rod_hole_dia": Dim(3.2, "est.: 3.0 mm rod (stated) plus 0.2 mm clearance; the rods are locked by nuts on "
                             "each side, so the hole is plain", "+-0.1 mm"),
    "T6_len": Dim(8.4, "S1 text (stated): T6 length 8.4 mm", "exact"),
    "T7_len": Dim(9.4, "S1 text (stated): T7 length 9.4 mm", "exact"),
    "disc_gap": Dim(1.0, "est.: T6-T7 disc space in a 2.8 kg dog", "+-0.5 mm"),
    "lamina_frac": Dim(0.8, "est.: the cover (lamina) runs over 0.8 of the vertebra's length, the rest being the "
                            "interarcuate spaces", "+-0.1", unit="-"),
    "canal_floor_to_cover": Dim(4.9, "S1 text (stated): implant 4.9 mm above the canal floor at caudal T6 after "
                                     "surgery; sets the cover's underside at the midline", "+-0.3 mm"),
    "canal_half_h": Dim(2.0, "est.: canal of a 2.8 kg dog about 4 mm tall; places the arch center", "+-0.7 mm"),
    "arch_half_w": Dim(9.0, "S1 fig. 2D, the covers span about 7 rod diameters across (scaled from the stated 3 mm "
                            "rod); mid-surface half width at the rib heads", "+-25 %"),
    "arch_a0": Dim(80.0, "est.: medial edge of each cover left just lateral to the spinous-process base (S1: the "
                         "pair encloses the spinous process)", "+-5 deg", unit="deg"),
    "arch_a1": Dim(-30.0, "S1 text: the covers reach down to the rib heads; the angle is est.", "+-10 deg", unit="deg"),
    "hook_depth": Dim(1.5, "est.: hook lip reaching 1.5 mm over the lamina edge and rib head (S1 states hooks, "
                           "no size)", "+-0.5 mm"),
    "hook_t": Dim(1.0, "est.: hook lip thickness along the spine", "+-0.3 mm"),
    "rod_y": Dim(6.0, "S1 fig. 2D, rods about 4 rod diameters apart, so 12 mm center to center (scaled from the "
                      "3.0 mm rod; the rib pitch gives 11 mm)", "+-20 %"),
    "rod_z": Dim(8.5, "S1 fig. 2B, rod axis about 1.5 rod diameters above the cover's top surface, measured from "
                      "the arch center", "+-25 %"),
    "block_len": Dim(3.5, "S1 fig. 2D, the rod block between the two nuts is about 1.2 rod diameters long", "+-25 %"),
    "block_w": Dim(6.0, "S1 fig. 2B/D, block about 2 rod diameters across (1.4 mm wall around the hole)", "+-25 %"),
    "post_w": Dim(3.0, "S1 fig. 2B, the post joining block and arm is about one rod diameter thick", "+-30 %"),
}
v = lambda k: float(d[k].value)
t, a = v("plate_t"), v("arch_half_w")
z_under = -v("canal_half_h") + v("canal_floor_to_cover")  # cover underside at the midline, from the arch center
b = z_under + t / 2  # mid-surface half height


def ell_pts(aa, bb, a0, a1, n=24):
    return [(aa * math.cos(math.radians(a0 + (a1 - a0) * i / n)), bb * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def band(r_out_a, r_out_b, r_in_a, r_in_b, a0, a1, length, x0):
    """Elliptical annular sector in the y-z plane, extruded along x from x0."""
    pts = ell_pts(r_out_a, r_out_b, a0, a1) + ell_pts(r_in_a, r_in_b, a1, a0)
    return cq.Workplane("YZ").workplane(offset=x0).polyline(pts).close().extrude(length)


def cover(length):
    """Left (+y) cover of one vertebra, centered on x = 0."""
    arm = band(a + t / 2, b + t / 2, a - t / 2, b - t / 2, v("arch_a0"), v("arch_a1"), length, -length / 2)
    hk, ht = v("hook_depth"), v("hook_t")
    for (h0, h1) in ((v("arch_a0"), 45.0), (-5.0, v("arch_a1"))):  # lamina-edge hooks and rib-head hooks
        for x0 in (-length / 2, length / 2 - ht):
            arm = arm.union(band(a - t / 2 + 0.05, b - t / 2 + 0.05, a - t / 2 - hk, b - t / 2 - hk, h0, h1, ht, x0))
    # post and rod block
    yr, zr, bw = v("rod_y"), v("rod_z"), v("block_w")
    z_arm = b * math.sqrt(max(0.0, 1 - (yr / a) ** 2))
    post_h = zr - bw / 2 - z_arm + 0.3
    arm = arm.union(cq.Workplane("XY").box(v("block_len"), v("post_w"), post_h, centered=(True, True, False))
                    .translate((0, yr, z_arm - 0.3)))
    arm = arm.union(cq.Workplane("XY").box(v("block_len"), bw, bw).translate((0, yr, zr)))
    arm = arm.cut(cq.Workplane("YZ").workplane(offset=-length).center(yr, zr).circle(v("rod_hole_dia") / 2)
                  .extrude(2 * length))
    # 1 mm pores through the arm along the local normal: 2 rows along the spine x 5 around the arch
    for ang in (68.0, 52.0, 36.0, 12.0, -12.0):
        th = math.radians(ang)
        p = (a * math.cos(th), b * math.sin(th))
        n_ = (b * math.cos(th), a * math.sin(th))
        nl = math.hypot(*n_)
        n_ = (n_[0] / nl, n_[1] / nl)
        if abs(p[0] - yr) < v("post_w") / 2 + 1.0 and ang > 20:
            continue  # leave the post's root solid
        for xr in (-length / 4.5, length / 4.5):
            base = cq.Vector(xr, p[0] - 2 * n_[0], p[1] - 2 * n_[1])
            arm = arm.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(v("pore_dia") / 2, 4.0, base,
                                                                         cq.Vector(0, n_[0], n_[1]))))
    return arm


x6 = -(v("T6_len") + v("disc_gap")) / 2
x7 = (v("T7_len") + v("disc_gap")) / 2
solids = []
for xc, L in ((x6, v("lamina_frac") * v("T6_len")), (x7, v("lamina_frac") * v("T7_len"))):
    left = cover(L).translate((xc, 0, 0))
    right = left.mirror("XZ")
    solids += [left.val(), right.val()]
shape = cq.Workplane("XY").add(cq.Compound.makeCompound(solids))

part = Part(
    slug="konno-3d-design-maltese-ti64-spinal-cover-fixation",
    name="Custom Ti-6Al-4V spinal covers for T6-T7 stabilization in a 2.78 kg Maltese (two pairs of hooked, porous "
         "lamina covers with rod blocks; rods and nuts not printed)",
    catalog_id="konno-3d-design-maltese-ti64-spinal-cover-fixation", material="Ti-6Al-4V ELI",
    process="metal powder-bed AM (EBM likely, not stated)",
    grade="D",
    grade_reason="stated in S1: the 1.5 mm plate, 1 mm pores, 3.0 mm rods, the T6 and T7 lengths that set each "
                 "cover's length, and the 4.9 mm implant-to-canal-floor distance that sets the underside. The layout "
                 "(a cover per side over the lamina and rib heads, hooks on the edges, a post and rod block) is from "
                 "S1's text and Fig. 2, and the rod spacing, rod height and block size are scaled from Fig. 2 by the "
                 "rod diameter (+-20-25 %). The arch shape, hook size, pore layout and the canal height are "
                 "estimated, so most of the outline is plausible rather than measured: grade D.",
    sources=S, dims=d,
    plausible=["the elliptical arch standing in for the patient's lamina and rib-head surface (the real covers were "
               "fitted to the CT surface of the malformed vertebrae)",
               "the pore layout (two rows of five 1 mm pores per cover; Fig. 2D shows a scatter of pores, count not "
               "stated)", "hook lips 1.5 mm deep and 1 mm thick on the cranial and caudal edges",
               "a square post and rod block"],
    pins_down=["four printed covers, a left and right one per vertebra, each 1.5 mm thick with 1 mm pores, carrying "
               "a block with a hole for a 3.0 mm rod; the rods join the T6 and T7 covers on each side and nuts on "
               "both sides of each block lock them (S1 text, Fig. 2)",
               "cover lengths from the stated 8.4 and 9.4 mm vertebrae; about 20 mm across and 13 mm tall per pair"],
    still_guessed=["the true outline, the hook count and shape, and where the covers meet the rib heads",
                   "the printer and process (Arcam powder suggests EBM; S1 does not say)",
                   "whether the rod holes are threaded"],
    min_wall=v("plate_t"), min_hole=v("pore_dia"), section_axis="x", section_at=x7, view=(1, -1.3, 0.9),
    role="A screw-free spinal fixation for a toy-breed dog whose malformed T6 and T7 vertebrae were too small for "
         "pedicle screws: each vertebra gets a pair of printed titanium covers that hook over its lamina and rib "
         "heads, and two pre-bent 3.0 mm rods with nuts join the T6 and T7 covers to hold the realigned spine (S1).",
    method="""
1. S1 states the covers' 1.5 mm plate, 1 mm pores and the 3.0 mm rods, the vertebrae (T6 8.4 mm and T7 9.4 mm
   long), and that the implant sat 4.9 mm above the canal floor after surgery. Each cover is drawn as a 1.5 mm band
   on an elliptical arch over the lamina and down to the rib heads, as long as 0.8 of its vertebra (est.).
2. The arch's underside at the midline sits 4.9 mm above an estimated canal floor (canal about 4 mm tall); its half
   width at the rib heads (9 mm) and the rod spacing (12 mm), rod height and block size are scaled from S1 Fig. 2B
   and 2D using the 3.0 mm rod as the scale.
3. Hook lips (1.5 mm deep, 1 mm thick) are added at the cranial and caudal edges over the lamina and at the rib
   heads; a post carries a square block with a 3.2 mm rod hole along the spine; two rows of 1 mm pores pass through
   each arm along the local normal.
4. The right cover mirrors the left; the T6 and T7 pairs sit one vertebra apart with a 1 mm disc. Rods and nuts
   (bought or machined, not printed) are left out.
""",
    section_suggestion="the whole set at full size: four covers, each pair about 20 x 7.5 x 13 mm, on the D40 plate",
    print_note="""
Each pair of covers is about 20 mm across, 7-8 mm long and 13 mm tall, so the whole set of four fits FT-1 at full
size on the D40 plate (15 mm build height) or, lying on the rod blocks' sides, on the T3 plate. Print each cover
standing on its rod block's flat face or with the arch's open side down and supports under the hooks. The 1.5 mm
plate is well above FT-1's limits, and the 1 mm pores sit just above the 0.8 mm hole line, so clearing powder from
them is a fair test. Ti-6Al-4V is the real alloy; 316L or 17-4PH stand in until titanium powder is run.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.01, angtol=0.1)
