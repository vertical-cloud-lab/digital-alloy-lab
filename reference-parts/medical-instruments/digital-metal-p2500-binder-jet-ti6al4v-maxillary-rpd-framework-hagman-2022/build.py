"""Binder-jetted Ti-6Al-4V maxillary removable partial denture framework (Digital Metal P2500), from the brief report
of Hagman and Svanborg 2022. Reconstruction for digital-alloy-lab issue 580 (medical instruments, dental and other
devices). S1 states which teeth the framework meets and that it has no rests or clasps, and the two framework masses;
it states no dimension. The model is sized toward S1's 7.43 g Ti mass but reaches about 4.5 g: the real framework is bulkier than this simplified one.
Run with the CadQuery env: python build.py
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
    Source("S1", "Additive Manufacturing of a Removable Partial Prosthesis in Titanium Using Binder Jetting Technology: "
           "A Brief Research Report (Front Manuf Technol 2:863593)", "Hagman C, Svanborg P", "2022-04-25",
           "https://doi.org/10.3389/fmtec.2022.863593", "CC BY 4.0 (cited only; no figure reproduced)",
           "Methods and Table 2: framework designed in 3Shape on a scanned partially edentulous maxilla, without occlusal "
           "rests or active clasps; a dental strap on teeth 11-13 and 21-24, an anterior palatal strap, a reciprocal arm "
           "on 16-17, minor connectors; built in Ti by a Digital Metal P2500 (binder jetting) and in CoCr by SLM; masses "
           "7.43 g (Ti) and 15.66 g (CoCr). No dimension is stated"),
    Source("S2", "Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (mean tooth sizes, via _lib/dental.py)",
           "Nelson SJ", "2015", "https://www.elsevier.com/books/wheelers-dental-anatomy-physiology-and-occlusion/"
           "nelson/978-1-4557-2848-1", "copyrighted, cited only", "mean maxillary tooth widths used to place the teeth"),
]
d = {
    "mass_ti": Dim(7.43, "S1 (stated): Ti framework 7.43 g", "+-0.01 g", unit="g"),
    "density_ti": Dim(4.43, "handbook Ti-6Al-4V density (sintered binder-jet parts are a few percent less dense)", "+-0.2", unit="g/cm3"),
    "arch_width": Dim(60.0, "est.: mean maxillary arch width (S2)", "+-4 mm"),
    "arch_depth": Dim(42.0, "est.: mean maxillary arch depth (S2)", "+-4 mm"),
    "arch_exp": Dim(2.6, "est.: arch curve exponent", "+-0.4", unit=""),
    "strap_width": Dim(18.0, "est.: dental plus anterior palatal strap width from the teeth into the palate, taken wide to "
                             "approach S1's 7.43 g Ti mass (the model still reaches only about 4.5 g)", "+-4 mm"),
    "strap_t": Dim(1.8, "est.: strap thickness (binder-jet Ti frameworks are drawn thicker than SLM ones, about 1.5-2 mm, to survive depowdering and sintering)", "+-0.2 mm"),
    "recip_h": Dim(3.5, "est.: reciprocal arm height on the lingual of 16-17", "+-1 mm"),
    "recip_t": Dim(1.0, "est.: reciprocal arm thickness", "+-0.2 mm"),
    "mesh_w": Dim(7.0, "est.: retention grid width over the edentulous ridge", "+-1 mm"),
    "mesh_bar": Dim(1.5, "est.: grid strut width", "+-0.3 mm"),
    "mesh_t": Dim(1.0, "est.: grid strut thickness", "+-0.2 mm"),
    "mesh_pitch": Dim(3.5, "est.: grid rung spacing", "+-0.5 mm"),
    "minor_w": Dim(2.0, "est.: minor connector diameter", "+-0.3 mm"),
}
v = lambda k: float(d[k].value)
W, DP, P = v("arch_width"), v("arch_depth"), v("arch_exp")
T = v("strap_t")


def inward(x, y, dist):
    t = 2 * x / W
    e = 1e-4
    xa, ya = D.arch_point(t - e, W, DP, P)
    xb, yb = D.arch_point(t + e, W, DP, P)
    L = math.hypot(xb - xa, yb - ya)
    return x + dist * (yb - ya) / L, y - dist * (xb - xa) / L


teeth = {}
for side, name, x, y, ang, md, bl, h, t in D.place_teeth_on_arch(D.MAX_TEETH, W, DP, P):
    teeth[("L" if side > 0 else "R") + " " + name] = (x, y, ang, md, bl, h, t)
tt = lambda k: teeth[k][6]
# FDI 11-13 = R central incisor..canine, 21-24 = L central incisor..first premolar, 16-17 = R molars
t_a, t_b = tt("R canine"), tt("L first premolar")
w = v("strap_width")
# strap section: starts on the lingual of the teeth (u = 0.3 clear of the enamel) and rises into the palate
pts_c = [(0.3, 2.0), (1.5, 3.6), (3.5, 5.6), (6.0, 7.4), (8.5, 8.6), (11.0, 9.4), (14.0, 10.0), (17.0, 10.4), (20.0, 10.6)]
cl = [(u, z) for u, z in pts_c if u < w - 0.5] + [(w, 10.0 if w > 13.5 else 9.4)]
top = [(u, z + T / 2) for u, z in cl]
bot = [(u, z - T / 2) for u, z in cl]
prof = bot + top[::-1]
bar_pts = D.arch_points(W, DP, n=41, t0=t_a - 0.03, t1=t_b + 0.03, inset=3.6, p=P)
fw = D.sweep_profile_along(bar_pts, prof, 0.0)

# retention grids over the two edentulous ridges: right 14-15 and left 25-27, just below the strap's lower edge (est.)
mesh_z = 1.4
saddles = [("R", tt("R canine") - 0.0, tt("R first molar")), ("L", tt("L first premolar"), tt("L second molar"))]
for side, ta, tb in saddles:
    s = 1 if side == "L" else -1
    t0, t1 = (ta - 0.04, tb) if side == "L" else (tb, ta + 0.04)
    mp = D.arch_points(W, DP, n=12, t0=t0, t1=t1, p=P)
    mesh = D.mesh_strip(mp, mesh_z, v("mesh_w"), v("mesh_bar"), v("mesh_t"), v("mesh_pitch"))
    fw = fw.union(mesh)
    # minor connector: from the strap end across the lingual side to the grid
    end = bar_pts[-1] if side == "L" else bar_pts[0]
    near = mp[0] if side == "L" else mp[-1]
    link = D.tapered_arm([(end[0], end[1]), inward(*near, 3.25)], 2.0, v("minor_w"), v("minor_w"))
    fw = fw.union(link)

# reciprocal arm: a lingual plate on 16-17, joined to the right grid
tR1, tR2 = tt("R first molar"), tt("R second molar")
rp = D.arch_points(W, DP, n=14, t0=tR2 - 0.01, t1=tR1 + 0.12, inset=3.8, p=P)
rh, rt = v("recip_h"), v("recip_t")
recip = D.sweep_profile_along(rp, [(0, 0), (rt, 0), (rt, rh), (0, rh)], 1.6)
fw = fw.union(recip)
link2 = D.tapered_arm([rp[-1], inward(*rp[-1], -2.0)], 2.0, v("minor_w"), v("minor_w"))
fw = fw.union(link2)

vol = fw.val().Volume()
mass_model = vol / 1000 * v("density_ti")

part = Part(
    slug="digital-metal-p2500-binder-jet-ti6al4v-maxillary-rpd-framework-hagman-2022",
    name="Binder-jetted Ti-6Al-4V maxillary removable partial denture framework (Digital Metal P2500; "
         "proof-of-concept study)",
    catalog_id="digital-metal-p2500-binder-jet-ti6al4v-maxillary-rpd-framework-hagman-2022", material="Ti-6Al-4V",
    process="binder jet",
    grade="D",
    grade_reason="S1 states no dimension. It does say which teeth the framework meets (dental strap on 11-13 and 21-24, "
                 "reciprocal arm on 16-17, an anterior palatal strap, no rests or clasps) and its masses (Ti 7.43 g), "
                 "which fixes the metal volume near 1.7 cm3. The strap widths, thicknesses, grids and the arch are "
                 "estimated on a mean-size maxilla, and the model's mass (about 4.5 g) falls short of S1's 7.43 g, so it is a lean version of the real framework: D.",
    sources=S, dims=d,
    plausible=["a single horseshoe strap (dental strap plus anterior palatal strap) from 13 to 24, 18 mm wide, 1.8 mm thick",
               "the vault curve of the strap and the grid positions over the 14-15 and 25-27 ridges",
               "the minor connectors and the reciprocal arm shape and height",
               "the framework has no rests or clasps, as S1 says; the real strap outline is not scaled from Fig. 1"],
    pins_down=["the framework meets teeth 11-13, 21-24 and 16-17 with straps and a reciprocal arm, no rests or clasps (S1)",
               f"a Ti volume near {7.43 / 4.43 * 1000:.0f} mm3 from the stated 7.43 g (this model has {vol:.0f} mm3, "
               f"{mass_model:.2f} g at 4.43 g/cm3, so it is about 40 % light; the real framework is bulkier)",
               "built by binder jetting on a Digital Metal P2500 (S1)"],
    still_guessed=["the strap outline and widths", "the saddle grids", "sintering shrinkage compensation and build "
                   "orientation (not reported)"],
    min_wall=min(T, v("recip_t")), min_hole=None, section_axis="x", section_at=-12.0, view=(0.2, -1.2, 1.5),
    role="The metal skeleton of an upper partial denture: straps on the lingual of the front teeth and the palate, a "
         "reciprocal arm on the molars, and grids that carry the acrylic saddles. S1 made one in Ti by binder jetting "
         "and one in CoCr by SLM from the same design; the Ti one did not fit without adjustment (gaps at the dental "
         "strap and reciprocal arm, over 0.5 mm of movement).",
    method="""
1. S1 gives the design in words and photographs only: teeth 11-13 and 21-24 carry a dental strap, 16-17 a reciprocal arm,
   the palate an anterior strap, and there are no rests or clasps. The teeth 14-15 and 25-27 are missing, so they get
   retention grids.
2. The straps are one 1.8 mm band swept along the arch from the right canine to the left first premolar, rising from
   the lingual surface of the teeth into the palate. Its width (18 mm) is taken wide to approach S1's 7.43 g in Ti; the model reaches about
   4.5 g, which is stated as a shortfall rather than tuned away.
3. A 1.5 x 1.0 mm grid of struts covers each edentulous ridge, joined to the strap by a 2 mm minor connector.
4. A 3.5 mm tall, 1.0 mm thick plate on the lingual of the right molars (16-17) is the reciprocal arm, joined to the right grid.
""",
    section_suggestion="the whole framework is 62 x 36 x 10 mm, so it fits the T3 plate at full size",
    print_note="""
The framework is a thin (1.8 mm) horseshoe 62 mm across and 10 mm tall; it fits the T3 plate (112 x 51 x 11 mm) at
full size if laid flat. The 1.8 mm straps and 1.0 mm grid struts are above FT-1's 0.40 mm line. S1's Ti part was
binder jetted, which FT-1 cannot do; print it by LPBF in Ti-6Al-4V (or 316L, 17-4PH as stand-ins).
""",
)
if __name__ == "__main__":
    print("model volume mm3", round(vol), "mass at 4.43 g/cm3", round(mass_model, 2))
    finish(part, fw, HERE, tol=0.03, angtol=0.15)
