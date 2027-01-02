"""TU Eindhoven / DIFFER 3D-printed tungsten liquid-metal divertor target, "tree-type" design (S1 fig. 1, left): a
round top-hat of printed W, 24.5 mm across and 17 mm tall, whose closed wall and floor hold a branching inner structure.
Tapered voids run from a 4 mm reservoir at the bottom up to 0.1 mm wicking channels at the plasma-facing surface; filled
with lithium and tested in Magnum-PSI. Grade C: the radius (12.25 mm), the height (17 mm), the 2 mm structure at the top,
the 4 mm reservoir and the 0.1 mm channels are dimensioned in S1 fig. 1; the void layout is traced from that photo's two
cut faces and scaled by those dimensions; wall, floor and brim are estimated from it. S3 states the same 24.5 mm
diameter and 17 mm height for the DIFFER target it tested in QSPA Kh-50.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [Source("S1", "Using 3D-printed tungsten to optimize liquid metal divertor targets for flow and thermal stresses "
            "(Nucl. Fusion 59, 054001; preprint WPEDU-PR(18)21367)", "TU Eindhoven, DIFFER", "2019",
            "https://scipub.euro-fusion.org/wp-content/uploads/eurofusion/WPEDUPR18_21367_submitted.pdf",
            "copyrighted, cited only", "fig. 1: photo of EDM quarter sections, dimensioned: 12.25 mm radius, 17 mm "
            "height, 2 mm structure at the top, 4 mm reservoir, 0.1 +- 0.01 mm channels; sec. 2.2: top-hat shape set "
            "by the Magnum-PSI holder, circular wall and closed bottom, a 3 mm pressure hole near the bottom, 4 mm "
            "pores at the bottom, 1.6 g of Li stored"),
     Source("S3", "Performance of Li- and Sn-filled CPS targets under the transient plasma loads in QSPA (IAEA FEC 2025 "
            "synopsis)", "NSC KIPT Kharkiv, DIFFER", "2025",
            "https://conferences.iaea.org/event/392/contributions/36438/attachments/20411/34468/Garkusha_EX-M-FEC2025.pdf",
            "copyrighted, cited only", "the DIFFER Sn-filled printed CPS target is 'a cylindrical sample with a diameter "
            "of 24.5 mm and a height of 17 mm'; QSPA Kh-50 exposures of 0.25 to 3 MJ/m2 in 0.25 ms pulses")]
d = {
    "radius": Dim(12.25, "S1 fig. 1: 12.25 mm from the axis to the outer wall on the cut face; S3: a cylinder 24.5 mm "
                  "in diameter", "+-0.1"),
    "height": Dim(17.0, "S1 fig. 1: 17 mm from the bottom of the brim to the plasma-facing surface; S3: 17 mm tall",
                  "+-0.3"),
    "wall": Dim(1.95, "S1 fig. 1 photo: the cut wall is about 2 mm thick on both faces (scaled from 12.25 mm)", "+-0.5"),
    "floor": Dim(3.0, "S1 fig. 1 photo: the reservoir floor sits about 3 mm above the bottom (scaled from 17 mm)",
                 "+-0.7"),
    "brim_h": Dim(3.0, "S1 fig. 1 photo: brim about 3 mm thick (scaled from 17 mm)", "+-0.5"),
    "brim_out": Dim(1.5, "S1 fig. 1 photo: brim stands out about 1.5 mm beyond the wall (scaled from 12.25 mm)", "+-0.5"),
    "slot_top": Dim(0.1, "S1 fig. 1: channel width 0.1 +- 0.01 mm at the plasma-facing surface", "+-0.01"),
    "pitch_top": Dim(2.1, "S1 fig. 1: 2 mm between channels at the top; traced channels at r = 2.0, 4.25, 6.5, 8.5, "
                     "10.15 mm", "+-0.2"),
    "reservoir": Dim(4.6, "S1 fig. 1 and sec. 2.2: 4 mm pores at the bottom; traced 4.0 to 8.6 mm from the axis", "+-0.5"),
    "split_z": Dim(7.4, "S1 fig. 1 photo: the trunk splits about 7.4 mm above the bottom (scaled from 17 mm)", "+-0.7"),
    "twig_z": Dim(13.4, "S1 fig. 1 photo: the branches split again about 13.4 mm up (scaled from 17 mm)", "+-0.7"),
    "vent": Dim(3.0, "S1 sec. 2.2: a 3 mm hole near the bottom of the wall equalizes the reservoir pressure", "+-0"),
}
R, H = d["radius"].value, d["height"].value
r_in = R - d["wall"].value
zf, zs, zt = d["floor"].value, d["split_z"].value, d["twig_z"].value
TOP = H + 0.3  # cut tools overshoot the plasma-facing surface

# Void profiles in (r, z), traced from the two cut faces of S1 fig. 1 (both faces show voids at the same radii). Each
# narrows to 0.1 mm at z = H and runs straight up from there.
def chan(r_lo_bot, r_hi_bot, z_bot, pts_l, pts_r, r_top):
    w = d["slot_top"].value / 2
    right = [(r_hi_bot, z_bot)] + pts_r + [(r_top + w, H), (r_top + w, TOP)]
    left = [(r_top - w, TOP), (r_top - w, H)] + pts_l[::-1] + [(r_lo_bot, z_bot)]
    return right + left

VOIDS = [
    # short voids between the twigs of one branch (closed at the bottom where the branch splits)
    chan(1.5, 1.5, zt, [(1.0, 14.3)], [(2.0, 14.3)], 2.0),
    chan(5.75, 5.75, zt, [(5.25, 14.3)], [(6.25, 14.3)], 6.5),
    chan(9.4, 9.4, zt, [(8.8, 14.3)], [(10.0, 14.3)], 10.15),
    # long void where the trunk splits into the inner and middle branches
    chan(3.1, 3.1, zs, [(2.3, 8.6), (2.9, 12.5), (3.3, 14.3)], [(4.0, 8.4), (4.05, 12.5)], 4.25),
    # reservoir at the bottom (4 mm), narrowing into the long void outside the middle branch
    chan(4.0, 8.6, zf, [(4.0, 5.0), (4.75, 6.7), (6.4, 8.4), (6.6, 10.5), (7.0, 12.5), (7.4, 14.3)],
         [(8.6, 5.5), (8.0, 8.2), (8.1, 12.5), (8.25, 14.3)], 8.5),
]

def slot_family(normal_axis):
    """The traced profiles on both sides of the axis, as slots that run through the part along normal_axis."""
    out = None
    for poly in VOIDS:
        for sgn in (1, -1):
            pts = [(sgn * r, z) for r, z in poly]
            wp = cq.Workplane("XZ") if normal_axis == "y" else cq.Workplane("YZ")
            s = wp.polyline(pts).close().extrude(R + 2, both=True)
            out = s if out is None else out.union(s)
    return out

body = cq.Workplane("XY").circle(R).extrude(H)
brim = cq.Workplane("XY").circle(R + d["brim_out"].value).extrude(d["brim_h"].value)
target = body.union(brim)
# slots in both directions, so the section along x and the one along y both show the traced profile (S1 fig. 1) and
# every void reaches the reservoir through a crossing slot
voids = slot_family("y").union(slot_family("x"))
inside = cq.Workplane("XY").workplane(offset=zf).circle(r_in).extrude(TOP - zf)
target = target.cut(voids.intersect(inside))
# 3 mm pressure hole through the wall near the bottom, into the reservoir (on the section plane, as in the photo)
zv = zf + d["vent"].value / 2 + 0.1
target = target.cut(cq.Workplane("YZ").workplane(offset=-(R + 1)).center(0, zv).circle(d["vent"].value / 2)
                    .extrude(d["wall"].value + 1.6))

part = Part(
    slug="tue-differ-printed-tungsten-liquid-metal-target",
    name="TU/e - DIFFER 3D-printed tungsten liquid-metal divertor target (tree-type, lithium-filled in Magnum-PSI)",
    catalog_id="tue-differ-printed-tungsten-liquid-metal-target", material="W", process="LPBF (3D-printed tungsten)",
    grade="C",
    grade_reason="the radius (12.25 mm), height (17 mm), 2 mm top structure, 4 mm reservoir and 0.1 mm channels are "
                 "dimensioned in S1 fig. 1 (S3 also gives the 24.5 mm diameter and 17 mm height), and S1 states the "
                 "round top-hat, closed wall and bottom and 3 mm pressure hole; the void layout is traced from the photo's cut faces and scaled, and wall, floor and brim are "
                 "estimated from it.",
    sources=S, dims=d,
    plausible=["voids drawn as crossing slots that give the traced profile on both cut planes",
               "about 2 mm wall, 3 mm floor and 3 mm brim", "the hole's height and direction"],
    pins_down=["a round printed W target 24.5 mm across and 17 mm tall (S1 fig. 1, S3), a top-hat shaped by the "
               "Magnum-PSI holder (S1)",
               "a closed circular wall and bottom around the void structure, with a 3 mm pressure hole near the "
               "bottom (S1)",
               "a tree that branches twice, from a 4 mm reservoir at the bottom to 0.1 +- 0.01 mm channels about "
               "2 mm apart at the plasma-facing surface (S1 fig. 1)",
               "filled with Li (1.6 g) and tested in Magnum-PSI at about 11 MW/m2 (S1)"],
    still_guessed=["whether the branches are posts on a square grid (as drawn), rings or another arrangement: both cut "
                   "faces of S1 fig. 1 show voids at the same radii, which fits more than one",
                   "the brim's outline and its fit in the Magnum-PSI holder (S3 gives only the 24.5 mm diameter)",
                   "the printed dot texture on the plasma-facing surface (about 125 um pitch, 100 um tall; not drawn)"],
    min_wall=0.4, min_hole=d["slot_top"].value, section_axis="y",
    method="Round body and brim; voids traced in (r, z) from both cut faces of S1 fig. 1 against its 12.25 and 17 mm "
           "dimensions (five per side: three short ones between twigs, the long one where the trunk splits, and the "
           "4 mm reservoir, which narrows upward into a second long one), each narrowing to its stated 0.1 mm at "
           "the top; cut as slots in x and in y and kept inside the 2 mm wall and above the 3 mm floor, plus the 3 mm "
           "pressure hole.",
    print_note="27.5 mm across and 17 mm tall. Above the floor the voids split the inside into posts, so a slice of "
               "the top would come off the plate as loose posts. Instead print an 11 mm slab through the middle, "
               "brim and floor included, laid on its cut face on the T3 plate: every layer then holds the whole void "
               "profile, from the 4 mm reservoir to the 0.1 mm gaps, inside the closed wall, so one print shows how "
               "narrow a gap FT-1 keeps open. The 0.1 mm gaps themselves are below FT-1's resolution (they need a "
               "~25 um process).",
    section_suggestion="an 11 mm slab through the middle, brim and floor included, laid on its cut face on T3",
    role="Printed tungsten capillary structure that holds liquid lithium or tin as a self-replenishing divertor surface.",
    view=(1, -1, 0.9),
)
finish(part, target, HERE)
