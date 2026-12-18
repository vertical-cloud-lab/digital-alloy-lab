"""Shorty Feet (Walter Reed National Military Medical Center; Liacouras et al. 2017, 3D Print Med 3:15, CC BY 4.0):
one-piece EBM titanium short prosthetic feet that let a bilateral amputee walk without full-length prostheses. Each is
designed in CAD, printed in one piece from titanium alloy, given a bonded sole and attached to its socket by a
pyramid. Reconstruction for digital-alloy-lab issue 580. The paper shows photos (fig. 1) without dimensions, so every
size is estimated: a short rocker foot with a hollow vented column up to a standard male pyramid (grade D).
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
    Source("S1", "Using computed tomography and 3D printing to construct custom prosthetics attachments and devices "
           "(3D Print Med 3:15)", "Liacouras P, et al., Walter Reed National Military Medical Center", "2017",
           "https://doi.org/10.1186/s41205-017-0016-1", "CC BY 4.0 (cited only; no figure reproduced)",
           "fig. 1 and its caption: Shorty Feet, designed in CAD and printed as one piece on an electron beam melting "
           "machine from titanium alloy; soles bonded to the bottom surface afterwards; attached to the sockets via "
           "pyramids; they let bilateral amputees walk without full prostheses. The paper reports safety factors "
           "above 2.5 for its titanium attachments. No dimensions"),
]
d = {
    "foot_l": Dim(170.0, "est.: a short rocker foot, shorter than an adult foot (fig. 1 shows a compact foot)",
                  "+-40 mm"),
    "foot_w": Dim(75.0, "est.: foot width", "+-20 mm"),
    "sole_t": Dim(4.0, "est.: titanium sole plate thickness under the bonded rubber sole", "+-1.5 mm"),
    "rocker_r": Dim(350.0, "est.: radius of the rocker bottom, so the toe and heel rise about 10 mm", "+-150 mm"),
    "col_base_a": Dim(100.0, "est.: column footprint on the sole plate, along the foot", "+-25 mm"),
    "col_base_b": Dim(58.0, "est.: column footprint across the foot", "+-15 mm"),
    "col_top_d": Dim(42.0, "est.: column top, matched to the pyramid adapter's base", "+-8 mm"),
    "col_h": Dim(42.0, "est.: column height from the sole plate to the pyramid base", "+-15 mm"),
    "col_x": Dim(-12.0, "est.: column set back toward the heel, under the residual limb", "+-15 mm"),
    "wall": Dim(3.0, "est.: column wall", "+-1 mm"),
    "vent_d": Dim(22.0, "est.: side openings in the column, which also let the EBM powder out", "+-8 mm"),
    "pyr_base_d": Dim(40.0, "est.: pyramid adapter base disc (common modular adapters are about 40 mm across)",
                      "+-5 mm"),
    "pyr_base_h": Dim(5.0, "est.: base disc height", "+-2 mm"),
    "pyr_small": Dim(14.0, "est.: male pyramid's square at its root", "+-3 mm"),
    "pyr_large": Dim(20.0, "est.: male pyramid's square at its free end (it widens away from the root so the "
                           "receiver's four set screws clamp it)", "+-3 mm"),
    "pyr_h": Dim(9.0, "est.: male pyramid height", "+-2 mm"),
}
v = lambda k: float(d[k].value)
L, W, t, Rr = v("foot_l"), v("foot_w"), v("sole_t"), v("rocker_r")

# sole plate: a rounded foot outline, curved as a rocker of constant thickness (lowest at x = 0)
outline = cq.Workplane("XY").box(L, W, 60.0, centered=(True, True, False)).translate((0, 0, -5))
outline = outline.edges("|Z").fillet(W * 0.45)
rock_out = cq.Workplane("XZ").center(0, Rr).circle(Rr).extrude(W / 2 + 5, both=True)
rock_in = cq.Workplane("XZ").center(0, Rr).circle(Rr - t).extrude(W / 2 + 5, both=True)
sole = outline.intersect(rock_out).cut(rock_in)
z_top = lambda x: Rr - math.sqrt((Rr - t) ** 2 - x ** 2)  # top of the sole plate at x

# column: lofted from an ellipse on the sole plate to a circle under the pyramid base, hollow with side vents
cx = v("col_x")
z0 = z_top(cx) - 1.0  # sink the column 1 mm into the plate
h = v("col_h")
a, b, r_top, wl = v("col_base_a"), v("col_base_b"), v("col_top_d") / 2, v("wall")
col = (cq.Workplane("XY").workplane(offset=z0).center(cx, 0).ellipse(a / 2, b / 2)
       .workplane(offset=h).circle(r_top).loft())
core = (cq.Workplane("XY").workplane(offset=z0 - 0.5).center(cx, 0).ellipse(a / 2 - wl, b / 2 - wl)
        .workplane(offset=h - wl + 0.5).circle(r_top - wl).loft())
col = col.cut(core)
for sy in (-1, 1):  # vents on both sides, across the foot
    col = col.cut(cq.Workplane("XZ").center(cx, z0 + h * 0.42).circle(v("vent_d") / 2).extrude(-sy * (b / 2 + 5)))
vent_ax = cq.Workplane("YZ").center(0, z0 + h * 0.42).circle(v("vent_d") * 0.4).extrude(a / 2 + 5, both=True)
col = col.cut(vent_ax.translate((cx, 0, 0)))  # and front and back

# pyramid adapter: base disc, then the male pyramid widening toward its free end
zb = z0 + h
disc = cq.Workplane("XY").workplane(offset=zb - 0.5).center(cx, 0).circle(v("pyr_base_d") / 2).extrude(
    v("pyr_base_h") + 0.5)
zp = zb + v("pyr_base_h")
pyr = (cq.Workplane("XY").workplane(offset=zp - 0.3).center(cx, 0).rect(v("pyr_small"), v("pyr_small"))
       .workplane(offset=v("pyr_h") + 0.3).rect(v("pyr_large"), v("pyr_large")).loft())
foot = sole.union(col).union(disc).union(pyr)
sols = foot.solids().vals()
assert len(sols) == 1, len(sols)
shape = cq.Workplane("XY").add(sols[0])
rise = Rr - math.sqrt(Rr ** 2 - (L / 2) ** 2)

part = Part(
    slug="walter-reed-ebm-ti-shorty-feet",
    name="Shorty Feet: one-piece EBM titanium short prosthetic foot (Walter Reed; typical shape, sizes estimated)",
    catalog_id="walter-reed-ebm-ti-shorty-feet", material="Ti-6Al-4V", process="EBM",
    grade="D",
    grade_reason="S1 states the concept (designed in CAD, one piece, EBM titanium alloy, bonded soles, attached to "
                 "the sockets by pyramids) and shows photos without a scale; no dimension is given. The rocker sole "
                 "plate, the vented column and the pyramid are a plausible short-foot layout with estimated sizes.",
    sources=S, dims=d,
    plausible=["a rocker sole plate of constant thickness", "a hollow lofted column with side vents",
               "a standard male pyramid on a 40 mm disc", "all sizes"],
    pins_down=["one-piece EBM titanium alloy foot, with a sole bonded to its bottom and a pyramid to attach it to "
               "the socket (S1)", "titanium attachments analyzed with safety factors above 2.5 (S1)"],
    still_guessed=["every dimension", "the real internal structure (solid, ribbed or hollow)", "the titanium grade "
                   "(S1: titanium alloy)"],
    min_wall=v("wall"), min_hole=None, section_axis="y", section_at=0.0, view=(1, -1.2, 0.7),
    role="A short prosthetic foot that bolts to a below-knee socket through a standard pyramid, so a bilateral "
         "amputee can stand and walk at a lower height without full-length prostheses (usually a step in gait "
         "training). Walter Reed's 3D printing lab designed it in CAD and printed it in one piece in titanium.",
    method=f"""
1. S1 gives the concept and photos, no sizes; every size here is estimated for a short adult rocker foot.
2. The sole plate is a {L:.0f} x {W:.0f} mm foot outline, {t:.0f} mm thick, curved to a {Rr:.0f} mm rocker radius, so
   the toe and heel rise {rise:.1f} mm.
3. A hollow column with a {v("wall"):.0f} mm wall lofts from a {a:.0f} x {b:.0f} mm ellipse on the plate, set
   {abs(cx):.0f} mm toward the heel, to a {2 * r_top:.0f} mm circle {h:.0f} mm up; four side openings vent it.
4. On top, a {v("pyr_base_d"):.0f} mm disc carries a male pyramid {v("pyr_h"):.0f} mm tall, widening from
   {v("pyr_small"):.0f} to {v("pyr_large"):.0f} mm square.
""",
    section_suggestion="the pyramid and the top of the column (about 42 x 42 x 15 mm, on D40 at 0.85 scale), or a "
                       "47 mm wide cut of the sole plate on T3",
    print_note="""
At about 170 x 75 x 59 mm the foot exceeds FT-1's beds. The pyramid adapter and the top of the column make a useful
piece (a standard modular interface whose angled faces take the receiver's set screws); a strip of the rocker sole
plate lies flat on T3. Ti-6Al-4V EBM is the real route; FT-1 stand-ins are 316L or 17-4PH.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.05, angtol=0.3)
