"""MTU borescope boss for the PW1100G (A320neo) low-pressure turbine case, nickel alloy LPBF. D-grade envelope. Reconstruction for issue 430. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

EST = "est.: plausible for this part type, not published"

S = [
    Source("S1", "Advances in aerospace applications: MTU produces A320neo borescope bosses with AM", "Metal AM", "2016",
           "https://www.metal-am.com/articles/mtu-produces-airbus-a320neo-borescope-bosses-with-3d-printing/",
           "copyrighted, cited only", "first turbine with AM borescope bosses; nickel-based alloy"),
]
d = {
    "case_radius": Dim(450.0, "est.: LPT case of a PW1100G-class geared turbofan, about 0.9 m diameter", "+-100 mm"),
    "case_wall": Dim(3.0, EST, "+-1 mm"),
    "patch_arc": Dim(70.0, EST, "unknown", note="the boss sits on a short arc of the case"),
    "patch_len": Dim(60.0, EST, "unknown"),
    "boss_dia": Dim(34.0, EST, "+-8 mm"),
    "boss_h": Dim(20.0, EST, "+-6 mm"),
    "port_dia": Dim(11.0, "est.: borescope ports are commonly 8-12 mm", "+-3 mm"),
    "thread_relief": Dim(14.0, EST, "unknown"),
    "rib_count": Dim(4, EST, "unknown", unit="count"),
    "rib_t": Dim(1.5, EST, "unknown"),
}
Rc, tc = d["case_radius"].value, d["case_wall"].value
# curved case patch: a sector of a shell about the Z axis, facing +X at x = Rc; model axis kept local
patch = (cq.Workplane("XY").circle(Rc + tc).circle(Rc).extrude(d["patch_len"].value)
         .intersect(cq.Workplane("XY").box(2 * (Rc + tc), d["patch_arc"].value, d["patch_len"].value, centered=(True, True, False))
                    .translate((Rc, 0, 0)).intersect(cq.Workplane("XY").box(Rc, Rc, d["patch_len"].value, centered=(False, True, False)).translate((0, 0, 0)))))
boss = (cq.Workplane("YZ").workplane(offset=Rc + tc - 1).center(0, d["patch_len"].value / 2)
        .circle(d["boss_dia"].value / 2).extrude(d["boss_h"].value + 1))
shape = patch.union(boss)
nb = int(d["rib_count"].value)
for i in range(nb):
    a = 360.0 * i / nb + 45
    rib = (cq.Workplane("YZ").workplane(offset=Rc + tc - 1).center(0, d["patch_len"].value / 2)
           .rect(d["boss_dia"].value + 16, d["rib_t"].value).extrude(d["boss_h"].value * 0.6)
           .rotate((Rc, 0, d["patch_len"].value / 2), (Rc + 1, 0, d["patch_len"].value / 2), a))
    shape = shape.union(rib)
# borescope port through boss and shell, with a wider counterbore for the plug thread
shape = shape.cut(cq.Workplane("YZ").workplane(offset=Rc - 1).center(0, d["patch_len"].value / 2)
                  .circle(d["port_dia"].value / 2).extrude(tc + d["boss_h"].value + 3))
shape = shape.cut(cq.Workplane("YZ").workplane(offset=Rc + tc + 3).center(0, d["patch_len"].value / 2)
                  .circle(d["thread_relief"].value / 2).extrude(d["boss_h"].value))
shape = shape.translate((-Rc, 0, 0))
part = Part(
    slug="mtu-pw1100g-lpt-borescope-boss", name="MTU PW1100G LPT borescope boss (envelope reconstruction)",
    catalog_id="mtu-pw1100g-lpt-borescope-boss", material="nickel-based alloy (IN718 unverified)", process="LPBF", grade="D",
    grade_reason="the press article names only the part, its alloy family and that it sits on the PW1100G LPT; no dimensions "
                 "or photos with scale are public. A plausible boss on a curved case patch.",
    sources=S, dims=d,
    plausible=["boss diameter and height, port size, stiffening ribs, case radius and wall", "plug-thread relief"],
    pins_down=["a boss that carries a borescope port on the LPT case; AM nickel alloy"],
    still_guessed=["all dimensions", "alloy grade", "how the boss attaches to the case (welded or printed on)"],
    min_wall=d["rib_t"].value, min_hole=d["port_dia"].value, section_axis="y", view=(1, -1, 0.8),
    role="Boss on the PW1100G low-pressure turbine case that holds a borescope port for in-service inspection of the "
         "turbine blades; MTU made the first of its kind by AM for the A320neo (S1).",
    method="No dimensions are public. A 70 x 60 mm patch of a 450 mm-radius, 3 mm case carries a 34 mm boss with an "
           "11 mm port, a thread relief and four ribs, all est. for the part type (grade D).",
    section_suggestion="the whole boss and case patch fits the T3 plate at full size (about 70 x 60 mm, 23 mm tall; lay on its side or scale to 0.45)",
    print_note="The patch is 70 x 60 mm but the boss stands about 23 mm above the case, taller than the 11 mm builds, so the "
               "whole part needs about 0.45x on T3; a Ni alloy stand-in (IN718 is not an FT-1 alloy yet; use 316L) would "
               "print the boss lying on its side at full size if supported.",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.05, angtol=0.2)
