"""Servogear electric motor flange (propulsion system), LPBF AlSi, a Wilhelmsen AM use case (NAMC 2023). Grade C:
the envelope (about 268 x 266 x 113 mm) is stated on the slide; bore, ring flange, corner posts and the wavy-slotted
lightweight side walls are scaled from the slide's CAD render. Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "On-demand manufacturing of spare parts: Wilhelmsen's approach to solving supply chain issues for customers using AM (NAMC 2023)",
           "Wilhelmsen (slides hosted by SINTEF)", "2023",
           "https://www.sintef.no/contentassets/2b8ec8146d3c4de2a6b0ad8143aa6444/namc-2023---wilhelmsen---on-demand-manufacturing-of-spare-parts.pdf",
           "copyrighted, cited only",
           "slide 8: 'Flange for Electric Motor (Servogear)', propulsion system, L-PBF, AlSi, size approx. 268 x 266 x 113 mm, with a "
           "CAD render (325 x 382 px) used for the bore, ring flange, corner posts and side-wall pattern"),
]
d = {
    "W": Dim(268.0, "S1 slide 8 (stated: approx. 268)", "+-2 mm"),
    "Hh": Dim(266.0, "S1 slide 8 (stated: approx. 266)", "+-2 mm"),
    "L": Dim(113.0, "S1 slide 8 (stated: approx. 113)", "+-2 mm"),
    "bore": Dim(210.0, "S1 render: bore about 0.78 of the width", "+-12 mm"),
    "tube_wall": Dim(6.0, "est.: inner tube wall of an LPBF aluminum adapter", "+-2 mm"),
    "ring_od": Dim(250.0, "S1 render: front ring flange nearly as wide as the body (about 0.93 of the width)", "+-10 mm"),
    "ring_t": Dim(12.0, "S1 render: front ring about a tenth of the depth", "+-4 mm"),
    "register": Dim(3.0, "S1 render: raised register ring on the front face (height est.)", "+-2 mm"),
    "back_t": Dim(10.0, "est.: back mounting plate (back face not shown)", "+-4 mm"),
    "post_d": Dim(24.0, "S1 render: rounded corner posts about 0.09 of the width", "+-6 mm"),
    "bolt": Dim(11.0, "S1 render: four corner bolt holes (M10 clearance est.)", "+-2 mm"),
    "skin_t": Dim(3.0, "est.: side skin of the lightweight walls", "+-1 mm"),
    "slots": Dim(7, "S1 render: about seven wavy bands per side", "+-2", unit="per side"),
    "slot_w": Dim(6.0, "S1 render: slot about as wide as the strip between slots", "+-2 mm"),
    "wave": Dim(4.0, "S1 render: wave amplitude about 4 mm, wavelength about 40 mm", "+-2 mm"),
}
v = lambda k: float(d[k].value)
W, Hh, L = v("W"), v("Hh"), v("L")
rb = v("bore") / 2
pr = v("post_d") / 2
cx, cz = W / 2 - pr, Hh / 2 - pr
# Y is the motor axis (front face at y = 0, back at y = L); X width, Z height
tube = cq.Workplane("XZ").circle(rb + v("tube_wall")).extrude(-L)
ring = cq.Workplane("XZ").circle(v("ring_od") / 2).extrude(-v("ring_t"))
reg = cq.Workplane("XZ").workplane(offset=0.0).circle(v("ring_od") / 2 - 6).circle(rb + 4).extrude(v("register"))
back = cq.Workplane("XZ").workplane(offset=-(L - v("back_t"))).rect(W, Hh).extrude(-v("back_t"))
posts = cq.Workplane("XZ").pushPoints([(sx * cx, sz * cz) for sx in (-1, 1) for sz in (-1, 1)]).circle(pr).extrude(-L)
s = tube.union(ring).union(reg).union(back).union(posts)
# lugs from the ring to the corner posts on the front face
for sx in (-1, 1):
    for sz in (-1, 1):
        ang = math.degrees(math.atan2(sz * cz, sx * cx))
        lug = (cq.Workplane("XZ").center(0, 0).rect(2 * math.hypot(cx, cz), 22).extrude(-v("ring_t"))
               .rotate((0, 0, 0), (0, 1, 0), -ang)
               .intersect(cq.Workplane("XZ").center(sx * cx / 2, sz * cz / 2).rect(abs(cx), abs(cz)).extrude(-v("ring_t"))))
        s = s.union(lug)
# side skins between the posts, from behind the ring to the back plate, with wavy slots
t = v("skin_t")
y0, y1 = v("ring_t") + 2, L - v("back_t") - 2
skins = [("x", +1), ("x", -1), ("z", +1), ("z", -1)]
for ax, sg in skins:
    if ax == "x":
        sk = cq.Workplane("XY").box(t, L - 0.5, 2 * cz, centered=True).translate((sg * (W / 2 - t / 2), L / 2, 0))
    else:
        sk = cq.Workplane("XY").box(2 * cx, L - 0.5, t, centered=True).translate((0, L / 2, sg * (Hh / 2 - t / 2)))
    s = s.union(sk)
    # mid-side web from the tube to the skin
    if ax == "x":
        web = cq.Workplane("XY").box(W / 2 - rb - 2, L - 0.5, 4.0, centered=True).translate((sg * (rb + (W / 2 - rb) / 2), L / 2, 0))
    else:
        web = cq.Workplane("XY").box(4.0, L - 0.5, Hh / 2 - rb - 2, centered=True).translate((0, L / 2, sg * (rb + (Hh / 2 - rb) / 2)))
    s = s.union(web)
n = int(v("slots"))
for ax, sg in skins:
    span = 2 * (cz if ax == "x" else cx) - 2 * pr
    for i in range(n):
        u0 = -span / 2 + span * (i + 0.5) / n
        pts = []
        for k in range(21):
            yy = y0 + (y1 - y0) * k / 20
            pts.append((yy, u0 + v("wave") * math.sin(2 * math.pi * (yy - y0) / 40.0)))
        # thick polyline of the slot centerline, in the (y, u) plane of that side
        left = [(p[0], p[1] + v("slot_w") / 2) for p in pts]
        right = [(p[0], p[1] - v("slot_w") / 2) for p in pts]
        poly = left + right[::-1]
        if ax == "x":
            cut = cq.Workplane("YZ").workplane(offset=sg * (W / 2 + 1)).polyline(poly).close().extrude(-sg * (t + 2))
        else:
            cut = (cq.Workplane("XY").workplane(offset=sg * (Hh / 2 + 1)).polyline([(q[1], q[0]) for q in poly]).close()
                   .extrude(-sg * (t + 2)))
        s = s.cut(cut)
s = s.cut(cq.Workplane("XZ").workplane(offset=v("register") + 1).circle(rb).extrude(-(L + v("register") + 2)))
s = s.cut(cq.Workplane("XZ").workplane(offset=1).pushPoints([(sx * cx, sz * cz) for sx in (-1, 1) for sz in (-1, 1)])
          .circle(v("bolt") / 2).extrude(-(L + 2)))
SHAPE = s

part = Part(
    slug="wilhelmsen-servogear-electric-motor-flange", sources=S, dims=d,
    name="Servogear electric motor flange (propulsion system), LPBF AlSi, Wilhelmsen AM use case",
    catalog_id="wilhelmsen-servogear-electric-motor-flange",
    material="AlSi10Mg",
    process="LPBF, machined faces and bore",
    grade="C",
    grade_reason="envelope stated on the slide (about 268 x 266 x 113 mm, S1); bore, ring flange, corner posts and the "
                 "wavy-slotted side walls scaled from the slide's CAD render.",
    plausible=["back face as a plain square mounting plate (not shown in the render)",
               "side walls as a 3 mm skin with seven wavy slots and one web per side; the real walls are a wavy lattice",
               "AlSi10Mg for the stated 'AlSi'"],
    pins_down=["about 268 x 266 x 113 mm, AlSi, L-PBF, motor flange in a Servogear propulsion system (S1)",
               "square body with a large through bore, a front ring flange with four corner bolt lugs, rounded corner posts "
               "and lightweight patterned side walls (S1 render)"],
    still_guessed=["bore, spigot and bolt sizes", "inner lattice of the side walls", "back face layout"],
    min_wall=3.0, min_hole=6.0,
    section_axis="x", section_at=0.0, view=(-0.9, -1.0, 0.7),
    role="Adapter flange that mounts an electric motor in a Servogear propulsion drive (the CPP/drive maker); printed as "
         "a Wilhelmsen on-demand spare.",
    method="S1 slide 8 states the size (about 268 x 266 x 113 mm) and shows a CAD render, 325 x 382 px. Scaled from the "
           "stated width, the bore is about 0.78 of the width (210 mm), the raised front ring about 0.93 (250 mm), the "
           "corner posts about 24 mm. The model is an inner tube, a 12 mm front ring with a raised register, a 10 mm back "
           "plate, four corner posts with bolt holes and lugs to the ring, and 3 mm side skins with seven wavy slots each "
           "(amplitude 4 mm, wavelength 40 mm) over one web per side, standing in for the render's wavy lattice walls.",
    section_suggestion="a full-size 11 mm slab of one corner (post, lug, ring and two skins, about 100 x 47 mm) fits T3; the whole flange only at 0.04x",
    notes="The same slide lists two other Wilhelmsen use cases in this catalog: the Servogear tool for differential "
          "pressure and the Kawasaki spring base.",
    print_note="An LPBF aluminum part in reality, 268 mm across, so too big for FT-1 whole. A full-size 11 mm corner slab "
               "on T3 carries the post, a bolt hole, the ring edge and the thin skins (3 mm) and slots (6 mm), which test "
               "thin-wall AlSi10Mg on FT-1.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.1, angtol=0.2)
