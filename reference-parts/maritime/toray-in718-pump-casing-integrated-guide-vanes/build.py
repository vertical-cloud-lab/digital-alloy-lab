"""Toray Precision Inconel 718 LPBF pump casing with guide vanes printed in one piece (about 150 mm diameter by 50 mm). Grade D (stated envelope, plausible shape):
the envelope is stated (S1); the inside (a ring of diffuser vanes, an eye, a volute outlet) is drawn plausibly. Issue 574.
Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Review of additive manufacturing in marine and offshore applications (Metals 16:596)", "MDPI Metals", "2026-05",
           "https://doi.org/10.3390/met16060596", "CC BY 4.0", "Inconel 718 LPBF pump casing with guide vanes, about 150 mm x 50 mm, surface Ra 3.2 to 1.1 um"),
    Source("S2", "Edison Scientific search summary (this repo)", "Edison Scientific", "2026-12-17",
           "edison/propulsors-pumps-valves/answer.md", "search summary (this repo)", "table row 14: replaces a multi-part casing and guide-vane assembly"),
]
d = {
    "D": Dim(150.0, "S1 text: about 150 mm diameter", "stated"),
    "H": Dim(50.0, "S1 text: 50 mm", "stated"),
    "wall": Dim(4.0, "est.: casing wall in LPBF Inconel 718", "+-40 %"),
    "eye_d": Dim(44.0, "est.: suction eye in the cover (about 0.3 of the casing diameter)", "+-30 %"),
    "shaft_d": Dim(18.0, "est.: shaft hole in the back plate", "+-30 %"),
    "n_vane": Dim(9.0, "est.: guide vanes in the diffuser ring", "+-3", unit="count"),
    "vane_t": Dim(2.5, "est.: guide vane thickness", "+-40 %"),
    "r_in": Dim(34.0, "est.: inner radius of the vane ring (leaves room for a 60 mm impeller)", "+-20 %"),
    "vane_ang": Dim(22.0, "est.: vane lean from radial, in the flow direction", "+-10", unit="deg"),
    "out_d": Dim(22.0, "est.: outlet bore, tangential, on the +X side", "+-30 %"),
}
v = lambda k: float(d[k].value)
R, H, w = v("D") / 2, v("H"), v("wall")
shell = cq.Workplane("XY").circle(R).extrude(H)
cavity = cq.Workplane("XY").workplane(offset=w).circle(R - w).extrude(H - 2 * w)
s = shell.cut(cavity)
# vane ring: straight vanes leaning by vane_ang, from r_in out to the wall, full cavity height
n = int(v("n_vane"))
r_out = R - w + 0.5
L = r_out - v("r_in")
for k in range(n):
    a = 360.0 * k / n
    vane = (cq.Workplane("XY").workplane(offset=w - 0.5).center(v("r_in") + L / 2, 0).rect(L, v("vane_t")).extrude(H - 2 * w + 1)
            .rotate((v("r_in") + L / 2, 0, 0), (v("r_in") + L / 2, 0, 1), v("vane_ang")))
    s = s.union(vane.rotate((0, 0, 0), (0, 0, 1), a))
# hub ring around the shaft hole, eye in the cover, outlet
s = s.union(cq.Workplane("XY").workplane(offset=w - 0.5).circle(v("shaft_d") / 2 + 4).extrude(H - 2 * w + 1))
s = s.cut(cq.Workplane("XY").workplane(offset=-1).circle(v("shaft_d") / 2).extrude(H))
s = s.cut(cq.Workplane("XY").workplane(offset=H - w - 1).circle(v("eye_d") / 2).extrude(w + 2))
s = s.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(v("out_d") / 2, R, cq.Vector(R * 0.6, 0, H / 2), cq.Vector(1, 0, 0))))
SHAPE = s

part = Part(
    slug="toray-in718-pump-casing-integrated-guide-vanes", sources=S, dims=d,
    name="Toray Precision Inconel 718 pump casing with integral guide vanes (LPBF)",
    catalog_id="toray-in718-pump-casing-integrated-guide-vanes",
    material="IN718",
    process="LPBF (Inconel 718)",
    grade="D",
    grade_reason='only the envelope is stated (S1: about 150 mm diameter x 50 mm, IN718, LPBF); the vanes, eye and outlet are a plausible diffuser casing, so grade D under the aerospace rules (a stated envelope and a plausible shape).',
    plausible=["nine straight guide vanes leaning 22 deg from radial", "4 mm casing wall", "44 mm cover eye, 18 mm shaft hole, one 22 mm outlet",
               "the impeller is not part of this casing and is not drawn"],
    pins_down=["about 150 mm diameter by 50 mm; Inconel 718 by LPBF; the guide vanes are printed in one piece with the casing; surface Ra 3.2 to 1.1 um (S1)"],
    still_guessed=["vane count, shape and thickness", "wall thickness", "outlet position and size"],
    min_wall=2.5, min_hole=18.0,
    section_axis="y", section_at=0.0, view=(1.0, -1.0, 0.9),
    role="Casing of a small centrifugal pump whose diffuser guide vanes are printed in the casing instead of being a separate multi-part assembly (S1, S2).",
    method="A 150 x 50 mm drum (4 mm wall) with a vane ring of nine leaning plates, a shaft hub, a cover eye and a lateral outlet bore. Only the "
           "envelope is published (S1).",
    section_suggestion="the whole casing at 0.25x fits D40; a full-size 11 mm sector slice through three vanes (about 70 x 50 mm; T3's depth limit is 47 mm) at 0.9x fits T3",
    print_note="The casing is 150 mm across and 50 mm tall. Print it at 0.25x on D40 (the 2.5 mm vanes become 0.6 mm), or print only an 11 mm "
               "slice of the vane ring at full size on T3 to test thin Inconel vanes.",
    notes="S2 says it replaces a multi-part casing and guide-vane assembly.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.03, angtol=0.15)
