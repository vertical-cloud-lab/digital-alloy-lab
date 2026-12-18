"""Removable laser-melted CoCr Herbst sleep appliance (Great Lakes Dental Technologies), drawn as an upper and a lower
thin metal overlay with a lingual wall and buccal pivot bosses. The only source is a trade article with photos and no
dimensions, so this is a grade D typical-part model. Reconstruction for digital-alloy-lab issue 580.
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
import dental  # noqa: E402

S = [
    Source("S1", "Laser Sintering New Life into Your Sleep Appliances (Dental Sleep Practice)",
           "Great Lakes Dental Technologies (trade article)", "2020-12-14",
           "https://dentalsleeppractice.com/laser-sintering-new-life-into-your-sleep-appliances/",
           "copyrighted, cited only",
           "text only (photos not scaled): a Herbst sleep appliance laser-melted from chrome-cobalt as a removable "
           "metal framework with the Herbst pivot hardware attached; the nylon version can be under 1 mm thick; the "
           "article says the metal design is digital and needs support removal and polishing. No metal dimension"),
    Source("S2", "Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)",
           "Nelson SJ", "2015", "https://doi.org/10.1016/C2012-0-01325-2", "copyrighted, cited only",
           "mean crown sizes (MAX_TEETH, MAND_TEETH in _lib/dental.py) used to size the arches"),
]
d = {
    "plate_t": Dim(1.0, "est.: RPD-style CoCr framework thickness; S1 gives under 1 mm for the nylon version",
                   "+-0.5 mm"),
    "wall_t": Dim(1.0, "est.: lingual wall thickness, same as the plate", "+-0.5 mm"),
    "wall_h": Dim(6.0, "est.: lingual wall height above the occlusal plane (covers the lingual crown)", "+-2 mm"),
    "up_w": Dim(60.0, "est.: mean adult maxillary arch width (S2)", "+-4 mm"),
    "up_d": Dim(42.0, "est.: mean adult maxillary arch depth (S2)", "+-4 mm"),
    "lo_w": Dim(56.0, "est.: mean adult mandibular arch width (S2)", "+-4 mm"),
    "lo_d": Dim(38.0, "est.: mean adult mandibular arch depth (S2)", "+-4 mm"),
    "arch_p": Dim(2.6, "est.: arch-form exponent", "+-0.3", unit="-"),
    "up_in": Dim(4.8, "est.: lingual wall 4.8 mm lingual of the tooth centers in the upper arch (molar "
                      "buccolingual width 11 mm / 2 = 5.5, premolar 9 / 2 = 4.5)", "+-0.6 mm"),
    "lo_in": Dim(4.2, "est.: same for the lower arch (premolar 7.5-8, molar 10.5 mm wide)", "+-0.6 mm"),
    "buc_out": Dim(4.5, "est.: occlusal plate reaches 4.5 mm buccal of the tooth centers", "+-0.7 mm"),
    "boss_d": Dim(3.0, "est.: Herbst pivot boss diameter (bought pivot hardware attaches here; not stated)",
                  "+-0.8 mm"),
    "boss_l": Dim(3.0, "est.: boss length, buccal", "+-1 mm"),
    "jaw_gap": Dim(10.0, "est.: lower piece drawn 10 mm below the upper piece (two separate printed parts)", "n/a"),
}
v = lambda k: float(d[k].value)


def wire3d(pts, dia):
    """Round wire of diameter dia through 3D points: cylinders with a full ball at every joint and both ends."""
    r = dia / 2
    out = None
    for i in range(len(pts) - 1):
        a, b = cq.Vector(*pts[i]), cq.Vector(*pts[i + 1])
        seg = cq.Workplane("XY").add(cq.Solid.makeCylinder(r, (b - a).Length, a, (b - a).normalized()))
        out = seg if out is None else out.union(seg)
    for p in pts:
        out = out.union(cq.Workplane("XY").add(cq.Solid.makeSphere(r, cq.Vector(*p), angleDegrees1=-90,
                                                                   angleDegrees2=90)))
    return out


def ring_on_tooth(x, y, ang, md, bl, gap, t, z0, h):
    """Elliptical band around a crown of md x bl (md axis along the arch tangent ang), gap inside, t thick."""
    outer = cq.Workplane("XY").ellipse(md / 2 + gap + t, bl / 2 + gap + t).extrude(h)
    inner = cq.Workplane("XY").workplane(offset=-0.1).ellipse(md / 2 + gap, bl / 2 + gap).extrude(h + 0.2)
    return outer.cut(inner).rotate((0, 0, 0), (0, 0, 1), ang).translate((x, y, z0))


def make_arch(W, Dp, P):
    teeth = {(s, n): (x, y, a, md, bl, h) for s, n, x, y, a, md, bl, h, t in
             dental.place_teeth_on_arch(dental.MAX_TEETH, W, Dp, P)}

    def inward(x, y, dist):
        t = 2 * x / W
        e = 1e-4
        xa, ya = dental.arch_point(t - e, W, Dp, P)
        xb, yb = dental.arch_point(t + e, W, Dp, P)
        L = math.hypot(xb - xa, yb - ya)
        nx, ny = (yb - ya) / L, -(xb - xa) / L
        return x + dist * nx, y + dist * ny
    return teeth, inward


def one_solid(body):
    sols = body.solids().vals()
    assert len(sols) == 1, f"{len(sols)} separate solids"
    return cq.Workplane("XY").add(sols[0])



def overlay(W, Dp, P, teeth_list, last_tooth, lingual_in, boss_tooth):
    """Occlusal plate + lingual wall around an arch, from tooth `last_tooth` on one side to the other; buccal bosses."""
    t_end = 2 * abs(next(x for s, n, x, y, a, md, bl, h, t in dental.place_teeth_on_arch(teeth_list, W, Dp, P)
                         if s == 1 and n == last_tooth)) / W
    n = 25
    outer = dental.arch_points(W, Dp, n=n, t0=-t_end, t1=t_end, inset=-v("buc_out"), p=P)
    inner = dental.arch_points(W, Dp, n=n, t0=-t_end, t1=t_end, inset=lingual_in + v("wall_t"), p=P)
    poly = outer + inner[::-1]
    plate = cq.Workplane("XY").polyline(poly).close().extrude(v("plate_t")).translate((0, 0, -v("plate_t")))
    wall_pts = dental.arch_points(W, Dp, n=n, t0=-t_end, t1=t_end, inset=lingual_in, p=P)
    wall = dental.sweep_profile_along(wall_pts, [(0, -v("plate_t")), (v("wall_t"), -v("plate_t")),
                                                 (v("wall_t"), v("wall_h")), (0, v("wall_h"))])
    body = plate.union(cq.Workplane("XY").add(wall))
    tt, inward = make_arch(W, Dp, P) if teeth_list is dental.MAX_TEETH else (None, None)
    for s in (1, -1):
        x, y, a, md, bl, _ = {(s_, n_): (x_, y_, a_, md_, bl_, h_) for s_, n_, x_, y_, a_, md_, bl_, h_, t_ in
                              dental.place_teeth_on_arch(teeth_list, W, Dp, P)}[(s, boss_tooth)]
        tx = 2 * x / W
        xa, ya = dental.arch_point(tx - 1e-4, W, Dp, P)
        xb, yb = dental.arch_point(tx + 1e-4, W, Dp, P)
        L = math.hypot(xb - xa, yb - ya)
        nx, ny = (yb - ya) / L, -(xb - xa) / L  # inward
        base = cq.Vector(x - nx * (v("buc_out") - 1.2), y - ny * (v("buc_out") - 1.2), -v("plate_t") / 2)
        boss = cq.Workplane("XY").add(cq.Solid.makeCylinder(v("boss_d") / 2, v("boss_l") + 1.2, base,
                                                            cq.Vector(-nx, -ny, 0)))
        body = body.union(boss)
    return one_solid(body)


up = overlay(v("up_w"), v("up_d"), v("arch_p"), dental.MAX_TEETH, "first molar", v("up_in"), "first molar")
lo = overlay(v("lo_w"), v("lo_d"), v("arch_p"), dental.MAND_TEETH, "first molar", v("lo_in"), "first premolar")
lo = lo.mirror("XY").translate((0, 0, -v("jaw_gap")))  # lower teeth hang below their occlusal plane
shape = cq.Workplane("XY").add(cq.Compound.makeCompound([up.val(), lo.val()]))

part = Part(
    slug="great-lakes-dental-laser-melted-cocr-herbst-sleep-appliance",
    name="Laser-melted CoCr removable Herbst sleep appliance (Great Lakes Dental Technologies): upper and lower "
         "thin metal overlays with buccal pivot bosses",
    catalog_id="great-lakes-dental-laser-melted-cocr-herbst-sleep-appliance", material="CoCr", process="LPBF (laser melting)",
    grade="D",
    grade_reason="the source is a trade article with photos and no stated metal dimension (only that the nylon "
                 "version is under 1 mm). The model is a typical thin CoCr overlay: a 1 mm occlusal plate and "
                 "lingual wall on mean arches with a pivot boss on each side. Every dimension is estimated.",
    sources=S, dims=d,
    plausible=["occlusal plate and lingual wall as a single 1 mm overlay from first molar to first molar",
               "pivot bosses (3 mm round, buccal) in place of the bought Herbst hardware: upper at the first molar, "
               "lower at the first premolar",
               "the two pieces drawn 10 mm apart (the lower one mirrored so its wall hangs down)"],
    pins_down=["a removable Herbst sleep appliance made as laser-melted CoCr metal pieces with pivot hardware on "
               "(S1)"],
    still_guessed=["every dimension, the retention (clasps, undercuts), coverage extent, wall height, the "
                   "connection and position of the pivots"],
    min_wall=v("plate_t"), min_hole=None, section_axis="y", section_at=20.0, view=(0.9, -1.2, 1.1),
    role="A removable mandibular advancement device for obstructive sleep apnea: upper and lower arch pieces hold "
         "the lower jaw forward through Herbst telescoping pivots on the cheek side. Making the pieces in CoCr by "
         "laser melting keeps them thin so they take little tongue space and resist bruxism.",
    method="""
1. S1 gives no metal dimensions, so the shape is a typical removable overlay: an occlusal plate from 4.5 mm buccal
   to the lingual surface of the teeth, plus a 1 mm wall 6 mm tall on the lingual side.
2. Mean arches (S2: upper 60 x 42 mm, lower 56 x 38 mm, p = 2.6), plate and wall running from first molar to
   first molar, swept along the arch line.
3. A 3 mm round boss on each cheek side stands in for the Herbst pivot attachment.
""",
    section_suggestion="a 25 mm arc of one side with its boss at full size on the D40 plate",
    print_note="""
Each piece is about 60-66 mm across and 35 mm deep, so neither fits the D40 plate at full size; print a half arch (about 30 x 30 mm)
standing on the plate or each piece lying flat at about 0.6 scale on T3 (11 mm tall). The 1 mm plate and wall are
well above FT-1's limits. CoCr is the real alloy; 316L or 17-4PH are FT-1 stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.15)
