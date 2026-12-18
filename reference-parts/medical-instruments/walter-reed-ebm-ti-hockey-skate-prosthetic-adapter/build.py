"""EBM titanium hockey-skate adapter for a bilateral below-knee amputee (Liacouras et al. 2017, 3D Print Med 3:15).
Reconstruction for digital-alloy-lab issue 580. The paper shows the three-part assembly (freeform articulating
surfaces joined by posts, aligned with a CT scan of the skate's blade mount) but gives no dimensions, so every size here
is estimated (grade D). Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Using computed tomography and 3D printing to construct custom prosthetics attachments and devices "
           "(3D Print Med 3:15)", "Liacouras P, et al., Walter Reed National Military Medical Center", "2017",
           "https://doi.org/10.1186/s41205-017-0016-1", "CC BY 4.0 (cited only; no figure reproduced)",
           "Example 2 and fig. 3: the skate's blade mount was CT scanned (0.625 mm slices); CAD freeform articulating "
           "surfaces were aligned with it, posts added between the parts; a three-part assembly made from titanium alloy on "
           "an electron beam melting machine; used for bilateral below-knee amputee skating and stand-up hockey. "
           "No numeric dimensions"),
]
d = {
    "foot_l": Dim(110.0, "est.: length of the foam-foot cradle (an adult prosthetic foot is 230-270 mm; the cradle "
                         "covers the forefoot / arch only)", "+-30 %"),
    "foot_w": Dim(70.0, "est.: cradle width at the ball of the foot", "+-25 %"),
    "plate_t": Dim(4.0, "est.: EBM titanium plate thickness for a skating load", "+-1.5 mm"),
    "post_d": Dim(9.0, "est.: connecting post diameter ('posts' in S1)", "+-3 mm"),
    "post_h": Dim(30.0, "est.: gap between cradle and blade-mount plate", "+-15 mm"),
    "mount_l": Dim(120.0, "est.: blade-mount interface plate length, spanning the skate holder's two attachment points", "+-25 %"),
    "mount_w": Dim(32.0, "est.: interface plate width, about a skate blade holder's width", "+-25 %"),
    "bolt_d": Dim(5.0, "est.: M5 holder bolt holes (a typical skate-holder fastener is 5 mm or 1/4 in)", "+-1 mm"),
    "dish_r": Dim(180.0, "est.: radius of the cradle's freeform (here a spherical) articulating surface", "+-50 %"),
}
v = lambda k: float(d[k].value)
t, Lf, Wf = v("plate_t"), v("foot_l"), v("foot_w")
ph, pd_ = v("post_h"), v("post_d")
Lm, Wm = v("mount_l"), v("mount_w")
zc = t + ph  # underside of the cradle
# lower part: blade-mount interface plate, with four holder bolt holes
mount = cq.Workplane("XY").box(Lm, Wm, t, centered=(True, True, False)).edges("|Z").fillet(5.0)
for sx in (-1, 1):
    for sy in (-1, 1):
        mount = mount.cut(cq.Workplane("XY").center(sx * (Lm / 2 - 12), sy * (Wm / 2 - 8)).circle(v("bolt_d") / 2).extrude(t))
# middle part: four posts with feet
post_pts = [(sx * 30, sy * 10) for sx in (-1, 1) for sy in (-1, 1)]
posts = cq.Workplane("XY").workplane(offset=t).pushPoints(post_pts).circle(pd_ / 2).extrude(ph)
# upper part: foot cradle plate with a shallow dish
cradle = (cq.Workplane("XY").workplane(offset=zc).rect(Lf, Wf).extrude(t + 4).edges("|Z").fillet(18.0))
dish = cq.Workplane("XY").sphere(v("dish_r")).translate((0, 0, zc + t + 4 + v("dish_r") - 4))
cradle = cradle.cut(dish)
body = mount.union(posts).union(cradle)
part = Part(
    slug="walter-reed-ebm-ti-hockey-skate-prosthetic-adapter",
    name="EBM titanium hockey-skate prosthetic adapter (Walter Reed; foot cradle, four posts, blade-mount plate; assembly)",
    catalog_id="walter-reed-ebm-ti-hockey-skate-prosthetic-adapter", material="Ti-6Al-4V", process="EBM",
    grade="D",
    grade_reason="S1's fig. 3 shows a three-part titanium assembly (articulating surfaces, connecting posts, parts "
                 "fitted to the skate blade mount) but the paper gives no dimensions, and the CT-derived freeform "
                 "surfaces are patient-specific. Every size here is an estimate for an adult foot and a typical hockey blade holder.",
    sources=S, dims=d,
    plausible=["spherical dish instead of the freeform articulating surface", "four vertical posts",
               "a flat rectangular mount plate with four bolt holes", "the three-part split (cradle / posts / plate)",
               "all sizes"],
    pins_down=["a three-part Ti assembly with freeform articulating surfaces joined by posts, aligned to a CT scan of the "
               "skate's blade mount, built on an EBM machine (S1)"],
    still_guessed=["all dimensions", "the actual freeform surfaces (patient-specific)", "how the posts attach",
                   "the titanium grade (S1: 'titanium alloy')"],
    min_wall=t, min_hole=v("bolt_d"), section_axis="y", view=(1, -1.1, 0.8),
    role="A custom attachment that lets a bilateral below-knee amputee skate: it replaces the foam prosthetic foot's "
         "contact with a rigid cradle that mates with the skate's blade holder, so the skater gets control and energy transfer "
         "and feels the skate through the prosthesis. Walter Reed designed it from a CT scan of the blade mount and printed it in EBM titanium.",
    method="""
1. S1 gives the concept (CT of the blade mount, freeform articulating surfaces, posts between the parts, three-part
   titanium assembly) and no dimensions.
2. A 120 x 32 x 4 mm mount plate with four 5 mm bolt holes, four 9 mm posts 30 mm tall, and a 110 x 70 mm cradle with a
   180 mm radius dish stand in for the three parts.
""",
    section_suggestion="the cradle and posts on a 47 mm wide cut of the mount plate, 38 mm tall: or the mount plate alone at full size on T3",
    print_note="""
At about 120 x 70 x 42 mm it exceeds FT-1's beds in height. Print the mount plate (120 x 32 x 4 mm) flat on the T3 plate
at full size, or the cradle (110 x 70 x 8 mm) flat, as separate pieces as in S1. All feature sizes are far above FT-1's
0.4 mm line. Ti-6Al-4V EBM is the real route; FT-1 stand-ins are 316L or 17-4PH.
""",
)
if __name__ == "__main__":
    finish(part, body, HERE, tol=0.05, angtol=0.3)
