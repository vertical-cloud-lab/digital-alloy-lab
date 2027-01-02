"""Full-digital Manni Telescopic Herbst (MTH) laser-melted metal frameworks: upper molar bands with a transpalatal
arch, and lower premolar bands with a lingual substructure. From Boggio et al. 2025 (Frontiers in Dental Medicine).
Reconstruction for digital-alloy-lab issue 580. Run with the CadQuery env: python build.py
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
    Source("S1", "Full-Digital Manni Telescopic Herbst: structural innovation and digital manufacturing (Front Dent "
           "Med 6:1639784)", "Boggio A, Cozzani M, Anelli D, Gastaldi G, Manni A", "2025",
           "https://doi.org/10.3389/fdmed.2025.1639784", "CC BY 4.0 (cited only; no figure reproduced)",
           "Methods text: upper bands on the first molars, 0.5 mm shell, 0.05 mm cement offset, extended distally "
           "into occlusal rests on the second molars; transpalatal arch a 1.5 mm bar 1 mm from the palatal mucosa; "
           "lower bands on the first and second premolars with the same shell and offset, laser-melted CoCr or "
           "titanium substructure; hinges (American Orthodontics) 18, 21, 24 or 27 mm, laser-welded on; splint "
           "about 1.5 mm in the molar region (acrylic, not metal). Figs. 2-3 show the designs without a scale"),
    Source("S2", "Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)",
           "Nelson SJ", "2015", "https://doi.org/10.1016/C2012-0-01325-2", "copyrighted, cited only",
           "mean crown sizes (MAX_TEETH, MAND_TEETH in _lib/dental.py) used to place and size the bands"),
]
d = {
    "band_t": Dim(0.5, "S1 text (stated): band shell thickness 0.5 mm", "+-0.02 mm"),
    "bond_gap": Dim(0.05, "S1 text (stated): 0.05 mm cement offset", "exact"),
    "tpa_dia": Dim(1.5, "S1 text (stated): transpalatal arch, a 1.5 mm diameter bar", "exact"),
    "tpa_clear": Dim(1.0, "S1 text (stated): 1 mm clearance from the palatal mucosa", "exact"),
    "vault_z": Dim(15.0, "est.: palatal mucosa at the midline about 15 mm above the occlusal plane at the first "
                         "molars", "+-3 mm"),
    "up_band_h": Dim(4.5, "est.: occluso-gingival height of an upper molar band", "+-1.0 mm"),
    "up_band_z0": Dim(0.5, "est.: band's occlusal edge 0.5 mm above the occlusal plane", "+-0.5 mm"),
    "rest_w": Dim(2.5, "est.: width of the occlusal rest on the second molar (S1: 'occlusal rests', no size)",
                  "+-1 mm"),
    "rest_t": Dim(0.8, "est.: rest thickness (an occlusal rest is thin so as not to raise the bite)", "+-0.3 mm"),
    "lo_band_h": Dim(4.0, "est.: occluso-gingival height of a lower premolar band", "+-1.0 mm"),
    "lo_band_z0": Dim(0.5, "est.: lower band's occlusal edge 0.5 mm from the occlusal plane", "+-0.5 mm"),
    "lo_bar_w": Dim(1.5, "est.: lower lingual substructure bar width; the splint is about 1.5 mm in the molar "
                         "region (S1) and the metal sits inside it", "+-0.4 mm"),
    "lo_bar_gap": Dim(1.0, "est.: lower substructure stands 1 mm off the lingual tooth surfaces", "+-0.5 mm"),
    "up_w": Dim(60.0, "est.: mean adult maxillary arch width (S2)", "+-4 mm"),
    "up_d": Dim(42.0, "est.: mean adult maxillary arch depth (S2)", "+-4 mm"),
    "lo_w": Dim(56.0, "est.: mean adult mandibular arch width (S2)", "+-4 mm"),
    "lo_d": Dim(38.0, "est.: mean adult mandibular arch depth (S2)", "+-4 mm"),
    "arch_p": Dim(2.6, "est.: arch-form exponent", "+-0.3", unit="-"),
    "band_clear": Dim(0.3, "est.: each lower premolar band is narrowed so neighboring bands clear each other by 0.3 mm", "+-0.2 mm"),
    "jaw_gap": Dim(10.0, "est.: the lower frame is drawn 10 mm below the upper one so the two do not overlap in "
                         "the picture (they are separate printed pieces)", "n/a"),
    "hinge_len_range": Dim(27.0, "S1 text (stated): hinges 18, 21, 24, 27 mm (bought, welded on, not drawn)",
                           "exact"),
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

g, bt = v("bond_gap"), v("band_t")
tw = v("tpa_dia")
# ---- upper frame
teeth, inward = make_arch(v("up_w"), v("up_d"), v("arch_p"))
W = v("up_w")
z0, bh = v("up_band_z0"), v("up_band_h")
zm = z0 + bh / 2
up = None
zt = v("vault_z") - v("tpa_clear") - tw / 2
pal = {}
for s in (1, -1):
    x, y, a, md, bl, _ = teeth[(s, "first molar")]
    up = ring_on_tooth(x, y, a, md, bl, g, bt, z0, bh) if up is None else up.union(
        ring_on_tooth(x, y, a, md, bl, g, bt, z0, bh))
    # occlusal rest from the band's distal edge over the second molar's occlusal surface
    x7, y7, a7, md7, bl7, _ = teeth[(s, "second molar")]
    ta = math.radians(a)
    tx, ty = math.cos(ta), math.sin(ta)
    e0 = (x + tx * (md / 2 + g + bt / 2 - 0.3), y + ty * (md / 2 + g + bt / 2 - 0.3))
    e1 = (x7, y7)
    L = math.hypot(e1[0] - e0[0], e1[1] - e0[1])
    ang = math.degrees(math.atan2(e1[1] - e0[1], e1[0] - e0[0]))
    rest = (cq.Workplane("XY").box(L, v("rest_w"), v("rest_t"), centered=(False, True, False))
            .rotate((0, 0, 0), (0, 0, 1), ang).translate((e0[0], e0[1], 0.0)))
    up = up.union(rest)
    pal[s] = inward(x, y, bl / 2 + g + bt + tw / 2 - 0.3)
# transpalatal arch: a bar arching over the palate from one band's palatal face to the other
xa, ya = pal[1]
pts = []
for i in range(11):
    u = 1 - i / 5.0  # 1 .. -1
    z = zm + (zt - zm) * (1 - u * u) ** 0.6
    pts.append((xa * u, ya, z))
up = up.union(wire3d(pts, tw))
up = one_solid(up)
# ---- lower frame
lo_teeth, lo_inward = {}, None
Wl, Dl, P = v("lo_w"), v("lo_d"), v("arch_p")
lt = {(s, n): (x, y, a, md, bl, h) for s, n, x, y, a, md, bl, h, t in
      dental.place_teeth_on_arch(dental.MAND_TEETH, Wl, Dl, P)}
lz0, lbh = v("lo_band_z0"), v("lo_band_h")
lo = None
for s in (1, -1):
    for n in ("first premolar", "second premolar"):
        x, y, a, md, bl, _ = lt[(s, n)]
        b = ring_on_tooth(x, y, a, md - 2 * (g + bt) - 2 * v("band_clear"), bl, g, bt, lz0, lbh)  # trimmed so neighbors clear
        lo = b if lo is None else lo.union(b)
t_end = 2 * abs(lt[(1, "second premolar")][0]) / Wl
inset = 7.0 / 2 + g + bt + v("lo_bar_gap") + v("lo_bar_w") / 2 - 0.4
pts2 = [(px, py, lz0 + lbh / 2) for px, py in dental.arch_points(Wl, Dl, n=17, t0=-t_end, t1=t_end, inset=inset, p=P)]
lo = lo.union(wire3d(pts2, v("lo_bar_w")))
# short arms from the bar's ends to the premolar bands' lingual faces
for s in (1, -1):
    for n in ("first premolar", "second premolar"):
        x, y, a, md, bl, _ = lt[(s, n)]
        tx = 2 * x / Wl
        xa_, ya_ = dental.arch_point(tx - 1e-4, Wl, Dl, P)
        xb_, yb_ = dental.arch_point(tx + 1e-4, Wl, Dl, P)
        Lh = math.hypot(xb_ - xa_, yb_ - ya_)
        nx, ny = (yb_ - ya_) / Lh, -(xb_ - xa_) / Lh
        p_in = (x + nx * inset, y + ny * inset, lz0 + lbh / 2)
        p_b = (x + nx * (bl / 2 + g + bt - 0.3), y + ny * (bl / 2 + g + bt - 0.3), lz0 + lbh / 2)
        lo = lo.union(wire3d([p_in, p_b], v("lo_bar_w")))
lo = one_solid(lo).translate((0, 0, -v("jaw_gap") - lbh))
shape = cq.Workplane("XY").add(cq.Compound.makeCompound([up.val(), lo.val()]))

part = Part(
    slug="manni-telescopic-herbst-full-digital-slm-framework",
    name="Full-digital Manni Telescopic Herbst: laser-melted upper molar-band / transpalatal-arch frame and lower "
         "premolar-band substructure (Boggio et al. 2025)",
    catalog_id="manni-telescopic-herbst-full-digital-slm-framework", material="CoCr", process="SLM (LPBF)",
    grade="D",
    grade_reason="S1 states the band shell (0.5 mm), the cement offset (0.05 mm), the transpalatal arch (1.5 mm bar, "
                 "1 mm off the mucosa) and which teeth carry bands, but has no drawing with a scale: the arches, band "
                 "heights, occlusal-rest size, vault height and the lower substructure's outline are estimates. "
                 "Hinges are bought parts, not drawn. D, with stated cross-sections.",
    sources=S, dims=d,
    plausible=["occlusal rests as flat 2.5 x 0.8 mm tabs from the molar band to the second molar's center",
               "the lower substructure as a 1.5 mm round lingual bar on four premolar bands (the real one is a "
               "shaped mesh/plate under the acrylic splint)",
               "the transpalatal arch as a smooth arch, with a vault 15 mm above the occlusal plane",
               "the two frames drawn 10 mm apart in height, each on its own arch"],
    pins_down=["0.5 mm band shells with 0.05 mm cement offset, a 1.5 mm transpalatal bar 1 mm off the palate, bands "
               "on upper first molars and lower first and second premolars (S1)"],
    still_guessed=["the patient's arches and palatal vault", "band heights and outlines", "the lower substructure's "
                   "true shape, the hinge housings and the splint (acrylic)"],
    min_wall=v("band_t"), min_hole=None, section_axis="y", section_at=teeth[(1, "first molar")][1],
    view=(0.9, -1.2, 1.1),
    role="A fixed functional (Herbst-type) appliance for Class II malocclusion: telescoping hinges welded to upper "
         "molar bands and a lower premolar frame push the mandible forward, while a full-coverage lower splint "
         "limits incisor proclination. S1 prints both metal frameworks by laser melting from intraoral scans.",
    method="""
1. S1's text fixes the cross-sections: 0.5 mm band shells with 0.05 mm offset, a 1.5 mm transpalatal bar 1 mm from
   the mucosa, rests on the second molars, and lower bands on the first and second premolars.
2. Mean crowns (S2) are placed on 60 x 42 mm (upper) and 56 x 38 mm (lower) arches.
3. Upper: first-molar bands, a flat rest from each over the second molar, and a 1.5 mm bar arching from one band's
   palatal face to the other's, its crown 1 mm (plus the bar radius) below an estimated 15 mm vault.
4. Lower: four premolar bands joined by a 1.5 mm lingual bar 1 mm off the teeth with short arms to each band.
5. The hinges (18-27 mm) and the acrylic splint are not drawn.
""",
    section_suggestion="one upper first-molar band with its rest and the first 12 mm of the transpalatal bar, at full "
                       "size on the D40 plate",
    print_note="""
The upper frame is about 64 x 15 x 14 mm and the lower about 50 mm across, so neither fits the T3 plate's
11 mm height at full size standing up; print the upper frame lying on its back at full size on T3, or one
first-molar band with its rest and bar start on the D40 plate. The 0.5 mm band shells are just above FT-1's 0.40 mm
near-limit line; the 1.5 mm bars are well above it and need supports. CoCr is the real alloy; 316L or 17-4PH are
FT-1 stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.15)
