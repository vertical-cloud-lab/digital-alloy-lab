"""CSIRO 3D-printed titanium racehorse shoe (2013, Moloney racing stable). Reconstruction for digital-alloy-lab
issue 580 (medical instruments, dental and other devices). No dimensions are published; this is a typical
thoroughbred front racing plate (grade D): U-shaped web, fullered ground surface with nail holes, a toe clip.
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
    Source("S1", "3D printed horseshoe to improve racing performance", "CSIRO", "2013-10",
           "https://csiro.au/en/news/All/News/2013/October/3D-printed-horseshoe-to-improve-racing-performance",
           "copyrighted, cited only", "four custom titanium shoes printed for a racehorse (read through press copies)"),
    Source("S2", "Racing powder: 3D printed titanium horse shoes", "3D Printing Industry", "2013",
           "https://3dprintingindustry.com/news/racing-powder-3d-printed-titanium-horse-shoes-19147/",
           "copyrighted, cited only",
           "aluminum shoes 'can weigh up to one kilogram'; titanium shoes could take up to half the weight off an "
           "aluminum shoe; titanium, 3D printed. No dimensions"),
    Source("S3", "Australian researchers create custom titanium horseshoes", "TheHorse.com", "2013",
           "https://thehorse.com/116991/australian-researchers-create-custom-titanium-horseshoes/",
           "copyrighted, cited only", "custom-fit shoes from a scan of the horse's hooves; four shoes"),
]
d = {
    "length": Dim(125.0, "est.: typical adult thoroughbred front racing plate (about 5 in), no stated size", "+-15 %"),
    "width": Dim(118.0, "est.: typical front racing plate width, a little under its length", "+-15 %"),
    "web_w": Dim(12.0, "est.: racing plate web is narrow (about 12 mm) to save weight", "+-30 %"),
    "toe_web": Dim(14.0, "est.: the toe is a little wider than the quarters", "+-30 %"),
    "thick": Dim(5.0, "est.: racing plate thickness, thinner than a training shoe", "+-40 %"),
    "heel_cut": Dim(50.0, "est.: branches end 50 mm behind the center (heels about 2/3 of the way back)", "+-15 %"),
    "fuller_w": Dim(3.0, "est.: fuller groove width", "+-1 mm"),
    "fuller_d": Dim(1.5, "est.: fuller depth", "+-0.5 mm"),
    "nail_hole": Dim(4.0, "est.: racing nail hole opening", "+-1 mm"),
    "clip_h": Dim(9.0, "est.: toe clip height", "+-3 mm"),
    "clip_w": Dim(16.0, "est.: toe clip width", "+-4 mm"),
    "clip_t": Dim(2.0, "est.: toe clip thickness", "+-0.8 mm"),
}
v = lambda k: float(d[k].value)
a, b = v("width") / 2, v("length") / 2
wb, wt, T = v("web_w"), v("toe_web"), v("thick")
# x across, y toe at +y, z up (ground surface at z = 0, foot surface at z = T)
c = 4.0  # the opening sits 4 mm toward the heel, so the toe web is wt and the quarters are wb
outer = cq.Workplane("XY").ellipse(a, b).extrude(T)
ia, ib = a - wb, b + c - wt
inner = cq.Workplane("XY").ellipse(ia, ib).extrude(T).translate((0, -c, 0))
shoe = outer.cut(inner)
y_end = -50.0  # the branches end here (heel); everything behind is trimmed flat
shoe = shoe.cut(cq.Workplane("XY").box(2 * a + 2, b + 1 + y_end, T + 2, centered=False)
                .translate((-a - 1, -b - 1, -1)))
# fuller groove on the ground surface along the middle of the web
ma, mb = a - wb / 2, b - wt / 2 - 2.0
fw, fd = v("fuller_w"), v("fuller_d")
ring = (cq.Workplane("XY").ellipse(ma + fw / 2, mb + fw / 2).extrude(fd)
        .cut(cq.Workplane("XY").ellipse(ma - fw / 2, mb - fw / 2).extrude(fd))).translate((0, -2, 0))
shoe = shoe.cut(ring.intersect(cq.Workplane("XY").box(2 * a, b + 1 - y_end, fd, centered=False)
                               .translate((-a, y_end, 0))))
# eight nail holes in the fuller, four a side
pts = []
for ang in (25, 55, 85, 115):
    th = math.radians(ang)
    pts += [(ma * math.sin(th), -2 + mb * math.cos(th)), (-ma * math.sin(th), -2 + mb * math.cos(th))]
shoe = shoe.cut(cq.Workplane("XY").pushPoints(pts).circle(v("nail_hole") / 2).extrude(T + 2).translate((0, 0, -1)))
# toe clip: a small plate rising from the foot surface at the toe's inner edge
cw, ch, ct = v("clip_w"), v("clip_h"), v("clip_t")
toe_in_y = ib - c
clip = cq.Workplane("XY").box(cw, ct, ch + 2, centered=(True, True, False)).translate((0, toe_in_y - ct / 2, T - 2))
shoe = shoe.union(clip)
shape = cq.Workplane("XY").add(shoe.val())

part = Part(
    slug="csiro-titanium-racehorse-shoe",
    name="CSIRO 3D-printed titanium racehorse shoe (typical thoroughbred racing plate, representative size)",
    catalog_id="csiro-titanium-racehorse-shoe", material="Ti-6Al-4V", process="LPBF (process not named)",
    grade="D",
    grade_reason="no dimensions are published (S1-S3 give only that four custom titanium shoes were printed, from "
                 "hoof scans, to weigh up to half an aluminum shoe). The outline is a typical thoroughbred front "
                 "racing plate; every number is estimated. The shoes were custom-fit to one horse, so the size here is "
                 "a mean, not that horse's.",
    sources=S, dims=d,
    plausible=["the 125 x 118 mm outline, 12 mm web, 5 mm thickness",
               "an eight-hole fullered ground surface and a toe clip (racing plate conventions)",
               "an elliptical outline; the real shoes follow scans of the horse's hooves",
               "Ti-6Al-4V (the alloy is not stated)"],
    pins_down=["a printed titanium horseshoe, one of four custom shoes (S1-S3); weight aim up to half of an aluminum shoe (S2)"],
    still_guessed=["all dimensions", "the alloy", "whether holes, clips and fullers were printed in"],
    min_wall=v("fuller_d"), min_hole=v("nail_hole"), section_axis="x", view=(1, -1.2, 1.1),
    role="A racing plate: it protects the hoof wall on a racehorse at speed. Titanium's strength-to-weight ratio let CSIRO "
         "and a racing stable print four lighter shoes (S2); any weight on the hoof costs the horse speed.",
    method="""
1. No dimensions are published, so the outline is a representative thoroughbred front racing plate: 125 mm long,
   118 mm wide, 12 mm web, 5 mm thick.
2. The web is an elliptical ring (outer minus inner ellipse) trimmed flat at the heels.
3. A 3 mm fuller groove 1.5 mm deep runs along the ground surface, with eight 4 mm nail holes and a 16 mm toe clip.
""",
    section_suggestion="a quarter of the shoe (toe to one quarter) at full size; the whole shoe is 118 x 112 mm",
    print_note="""
The whole shoe (about 118 x 112 mm) does not fit FT-1 at full size; print a quarter (toe clip and the first four nail
holes, about 60 x 60 mm on the T3 plate) or the whole shoe at 0.4 scale on the D40. The 5 mm web and 3 mm fuller
are well above FT-1's limits, so scaling to 0.4 still leaves 2 mm webs.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.05, angtol=0.1)
