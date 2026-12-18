"""DMLS Ti-6Al-4V mandibular removable partial denture framework with a lingual bar (EOS EOSINT M280), the framework of
Ciocca et al. 2023. Reconstruction for digital-alloy-lab issue 580 (medical instruments, dental and other devices).
S1 gives no framework dimensions, so this is a typical Kennedy class I lingual-bar framework on a mean-size arch:
lingual bar, an occlusal rest, a minor connector and a circumferential clasp on each second premolar, and retention
grids over the two edentulous ridges. Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402
import dental as D  # noqa: E402

S = [
    Source("S1", "Evaluation of trueness and precision of removable partial denture metal frameworks manufactured with "
           "digital technology and different materials (J Adv Prosthodont 15(2):55-62)",
           "Ciocca L, Maltauro M, Pierantozzi E, Breschi L, Montanari A, Anderlucci L, Meneghello R", "2023",
           "https://doi.org/10.4047/jap.2023.15.2.55", "CC BY-NC 4.0 (cited only; no figure reproduced)",
           "Methods: a lingual bar major connector with a Bonwill double clasp, I-bar, circumferential clasp, occlusal "
           "rests and retention grids; Ti-6Al-4V grade 23 on an EOSINT M280 (340 W, 1200 mm/s, 60 um layers). Fig. 1 "
           "shows the framework with eight scan areas. No framework dimensions are stated"),
    Source("S2", "Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (mean tooth sizes, via _lib/dental.py)",
           "Nelson SJ", "2015", "https://www.elsevier.com/books/wheelers-dental-anatomy-physiology-and-occlusion/"
           "nelson/978-1-4557-2848-1", "copyrighted, cited only", "mean mandibular tooth widths used to place the "
           "second premolars on the arch"),
]
d = {
    "arch_width": Dim(56.0, "est.: mean mandibular arch width across the second molars, 55-60 mm (S2 tooth sizes)", "+-4 mm"),
    "arch_depth": Dim(38.0, "est.: mean arch depth, incisors to the molar line", "+-4 mm"),
    "arch_exp": Dim(2.6, "est.: arch curve exponent, rounder than a parabola", "+-0.4", unit=""),
    "bar_h": Dim(4.5, "est.: lingual-bar height, typically 4-5 mm (catalog note; not stated in S1)", "+-0.7 mm"),
    "bar_t": Dim(2.2, "est.: lingual-bar half-pear thickness at its base, typically 2 mm", "+-0.4 mm"),
    "bar_inset": Dim(6.2, "est.: bar line 6.2 mm lingual to the tooth-center arch (about 1 mm clear of the teeth)", "+-1 mm"),
    "bar_z": Dim(-7.6, "est.: bar top about 3 mm below the gingival margin (tooth height 8 mm)", "+-1 mm"),
    "rest_w": Dim(2.6, "est.: occlusal rest, mesiodistal", "+-0.5 mm"),
    "rest_l": Dim(3.4, "est.: occlusal rest, buccolingual", "+-0.5 mm"),
    "rest_t": Dim(1.1, "est.: occlusal rest thickness", "+-0.2 mm"),
    "minor_w": Dim(1.8, "est.: minor connector diameter (round)", "+-0.3 mm"),
    "clasp_w0": Dim(1.4, "est.: circumferential clasp arm diameter at the shoulder", "+-0.2 mm"),
    "clasp_w1": Dim(0.8, "est.: clasp arm diameter at the retentive tip", "+-0.2 mm"),
    "mesh_w": Dim(6.5, "est.: retention grid width over the ridge", "+-1 mm"),
    "mesh_bar": Dim(1.3, "est.: grid strut width", "+-0.2 mm"),
    "mesh_t": Dim(0.9, "est.: grid strut thickness", "+-0.2 mm"),
    "mesh_pitch": Dim(3.2, "est.: grid rung spacing", "+-0.5 mm"),
}
v = lambda k: float(d[k].value)
W, DP, P = v("arch_width"), v("arch_depth"), v("arch_exp")


def inward(x, y, dist):
    t = 2 * x / W
    e = 1e-4
    xa, ya = D.arch_point(t - e, W, DP, P)
    xb, yb = D.arch_point(t + e, W, DP, P)
    tx, ty = xb - xa, yb - ya
    L = math.hypot(tx, ty)
    return x + dist * ty / L, y - dist * tx / L


teeth = {}
for side, name, x, y, ang, md, bl, h, t in D.place_teeth_on_arch(D.MAND_TEETH, W, DP, P):
    teeth[("L" if side > 0 else "R") + " " + name] = (x, y, ang, md, bl, h, name, t)
tL, tR = teeth["L second premolar"][7], teeth["R second premolar"][7]
bar_pts = D.arch_points(W, DP, n=31, t0=tR, t1=tL, inset=v("bar_inset"), p=P)
fw = D.sweep_profile_along(bar_pts, D.half_pear(v("bar_h"), v("bar_t")), v("bar_z"))
for side, end in (("L", bar_pts[-6]), ("R", bar_pts[5])):
    x, y, ang, md, bl, h, name, t = teeth[f"{side} second premolar"]
    s = 1 if side == "L" else -1
    tx, ty = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    if side == "R":
        tx, ty = -tx, -ty
    rx, ry = x + tx * md * 0.30, y + ty * md * 0.30
    rest = (cq.Workplane("XY").box(v("rest_w"), v("rest_l"), v("rest_t")).rotate((0, 0, 0), (0, 0, 1), ang)
            .translate((rx, ry, h - 1.0)))
    lx, ly = inward(rx, ry, bl / 2 + 0.6)
    mc = D.tapered_arm([(rx, ry), (lx, ly)], h - 1.2, v("minor_w"), v("minor_w"))
    post = cq.Workplane("XY").circle(1.25).extrude(h - 1.2 + 6.0).translate((lx, ly, -6.0))
    foot = D.tapered_arm([(lx, ly), end], -5.0, 2.0, 2.0)
    bx, by = inward(x, y, -(bl / 2 + 0.45))
    r = max(md, bl) / 2 + 0.35
    a_b = math.degrees(math.atan2(by - y, bx - x))
    a_d = math.degrees(math.atan2(ty, tx))
    span = ((a_b - a_d + 180) % 360) - 180
    arm = D.tapered_arm(D.arc_points(x, y, r, a_d, a_d + 2 * span * 0.95, 11), h * 0.42, v("clasp_w0"), v("clasp_w1"))
    pts_arm = D.arc_points(x, y, r, a_d, a_d + 2 * span * 0.95, 11)
    (ax, ay) = pts_arm[0]
    shoulder = D.tapered_arm([(rx, ry), (ax, ay)], h - 1.0, v("clasp_w0"), v("clasp_w0"))
    drop = cq.Workplane("XY").circle(v("clasp_w0") / 2).extrude(h - 1.0 - h * 0.42 + 0.3).translate((ax, ay, h * 0.42 - 0.3))
    m0, m1 = teeth[f"{side} first molar"][7], teeth[f"{side} second molar"][7] + 0.06 * s
    mp = D.arch_points(W, DP, n=12, t0=m0 - 0.05 * s, t1=m1, p=P)
    mesh = D.mesh_strip(mp, 0.6, v("mesh_w"), v("mesh_bar"), v("mesh_t"), v("mesh_pitch"))
    link = D.tapered_arm([(lx, ly), inward(*mp[0], 3.25)], 0.9, 1.6, 1.6)
    for piece in (rest, mc, post, foot, shoulder, drop, arm, mesh, link):
        fw = fw.union(piece)

part = Part(
    slug="eos-ti64-mandibular-lingual-bar-rpd-framework",
    name="DMLS Ti-6Al-4V mandibular lingual-bar removable partial denture framework (EOS EOSINT M280; trueness study)",
    catalog_id="eos-ti64-mandibular-lingual-bar-rpd-framework", material="Ti-6Al-4V ELI", process="DMLS (LPBF)",
    grade="D",
    grade_reason="S1 names the framework's parts (lingual bar, Bonwill clasp, I-bar, circumferential clasp, rests, "
                 "retention grids) and the build (EOSINT M280, 60 um layers) but states no dimension. The arch, bar "
                 "section, rests, clasps and grids are typical values on a mean-size mandible, all estimated. S1's "
                 "Fig. 1 could not be scaled. Drawn as a Kennedy class I design with the bar, a rest, a minor "
                 "connector and a circumferential clasp on each second premolar, and a grid over each ridge; the "
                 "Bonwill and I-bar clasps are not drawn.",
    sources=S, dims=d,
    plausible=["Kennedy class I layout (bilateral free-end saddles), second premolar abutments only",
               "4.5 x 2.2 mm half-pear lingual bar",
               "the clasps, rests and retention grids and their sizes",
               "the omitted Bonwill double clasp and I-bar of S1's framework"],
    pins_down=["a lingual bar major connector with rests, clasps and retention grids on a mandibular framework (S1)",
               "Ti-6Al-4V grade 23, EOSINT M280, 340 W, 1200 mm/s, 60 um layers (S1)"],
    still_guessed=["every dimension, the arch size and the abutment teeth", "the real clasp mix and saddle layout",
                   "build orientation and supports (not stated)"],
    min_wall=0.8, min_hole=None, section_axis="x", section_at=-21.5, view=(0.2, -1.2, 1.1),
    role="The metal skeleton of a removable partial denture: the lingual bar joins both sides of the lower arch, rests "
         "and clasps hold it on the remaining teeth, and the grids carry the acrylic saddles and denture teeth. S1 "
         "scanned DMLS titanium frameworks against the CAD to compare them with CoCr, polymer and cast frameworks "
         "(Ti DMLS mean deviation 42.3 um).",
    method="""
1. S1 names the parts of the framework but gives no dimensions, so the arch is a mean mandible from the tooth-size
   table (56 x 38 mm, rounded front) and each part takes a typical size.
2. The lingual bar is a 4.5 x 2.2 mm half-pear section swept along the arch 6.2 mm inside the tooth centers from one
   second premolar to the other.
3. On each second premolar: a 2.6 x 3.4 x 1.1 mm occlusal rest, a 1.8 mm minor connector down the lingual surface and
   a post to the bar, and a tapered circumferential clasp arm (1.4 to 0.8 mm) around the buccal surface.
4. Over each edentulous ridge (first and second molar), a 6.5 mm wide grid of 1.3 x 0.9 mm struts linked to the
   minor connector.
""",
    section_suggestion="one distal half (rest, minor connector, clasp and grid) at full size on the T3 plate, or the whole framework at 0.72x",
    print_note="""
The framework is 65 x 36 x 15 mm, taller than the T3 plate's 11 mm, so print the whole thing at 0.72x on T3, or one
distal half (rest, clasp, grid and the bar stub) at full size. The clasp tips (0.8 mm) and 0.9 mm grid struts are above
FT-1's 0.40 mm line. Dental labs print RPD frameworks tilted about 45 deg; Ti-6Al-4V is the real alloy, with 316L or
17-4PH as FT-1's stand-ins.
""",
)
if __name__ == "__main__":
    finish(part, fw, HERE, tol=0.02, angtol=0.15)
