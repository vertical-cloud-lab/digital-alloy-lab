"""Schlumberger (SLB) printed housing for internal sensor arrays, at about 30% of the mass it would have had if forged, in a
design that could not be forged (2016 report). Reconstruction for issue 578 (grade D): S1 gives the function and the
mass ratio, nothing else. The model is a plausible downhole sensor-array housing: a thin cylindrical shell with spoked
internal ribs around a central wiring tube, end caps with lightening holes, and two rows of sensor windows, sized so its
mass is about 30% of the solid envelope's. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "3D Printing in the Oil Field Kicks Into Production Mode", "Journal of Petroleum Technology (SPE)", "2016-07-31",
           "https://jpt.spe.org/3d-printing-oil-field-kicks-production-mode", "copyrighted, cited only",
           "Schlumberger housing for internal sensor arrays: 30% of the mass it would have had if forged, and forging 'is not possible'"),
]
d = {
    "od": Dim(70.0, "est.: housing inside a downhole tool", "+-25"),
    "length": Dim(140.0, "est.", "+-50"),
    "shell_t": Dim(3.5, "est.: chosen with the ribs and caps so the mass is about 30% of the solid envelope (S1's ratio)", "+-1.5"),
    "cap_t": Dim(5.0, "est.", "+-2"),
    "tube_od": Dim(26.0, "est.: central wiring tube", "+-6"),
    "tube_id": Dim(20.0, "est.", "+-6"),
    "n_ribs": Dim(4, "est.", "+-2", unit="count"),
    "rib_t": Dim(2.5, "est.", "+-1"),
    "n_windows": Dim(6, "est.: sensor windows per row (two rows)", "+-3", unit="count"),
    "win_w": Dim(12.0, "est.", "+-4"),
    "win_h": Dim(8.0, "est.", "+-3"),
    "cap_holes": Dim(6, "est.: lightening holes per end cap", "+-3", unit="count"),
    "cap_hole_d": Dim(8.0, "est.", "+-3"),
}
v = {k: float(x.value) for k, x in d.items()}
R, LEN, ST, CT = v["od"] / 2, v["length"], v["shell_t"], v["cap_t"]
shell = cq.Workplane("XY").circle(R).circle(R - ST).extrude(LEN)
caps = [cq.Workplane("XY").workplane(offset=z0).circle(R - ST + 0.5).circle(v["tube_id"] / 2).extrude(CT) for z0 in (0.0, LEN - CT)]
tube = cq.Workplane("XY").circle(v["tube_od"] / 2).circle(v["tube_id"] / 2).extrude(LEN)
body = shell.union(tube)
for c in caps:
    body = body.union(c)
nr = int(v["n_ribs"])
for k in range(nr):
    rib = cq.Workplane("XY").box(R - ST - v["tube_od"] / 2 + 1.0, v["rib_t"], LEN - 2 * CT + 1.0) \
        .translate(((R - ST + v["tube_od"] / 2) / 2, 0, LEN / 2)).rotate((0, 0, 0), (0, 0, 1), 45 + 360 * k / nr)
    body = body.union(rib)
# two rows of sensor windows through the shell, between the ribs
nw = int(v["n_windows"])
for zc in (0.32 * LEN, 0.68 * LEN):
    for k in range(nw):
        a = 360.0 * (k + 0.5) / nw
        w = cq.Workplane("XY").box(ST + 4, v["win_w"], v["win_h"]).translate((R - ST / 2, 0, zc)).rotate((0, 0, 0), (0, 0, 1), a)
        body = body.cut(w)
# lightening holes in the end caps
rc = (R - ST + v["tube_od"] / 2) / 2
for z0 in (-1.0, LEN - CT - 1.0):
    for k in range(int(v["cap_holes"])):
        a = math.radians(360.0 * k / int(v["cap_holes"]))
        body = body.cut(cq.Workplane().add(cq.Solid.makeCylinder(v["cap_hole_d"] / 2, CT + 2, cq.Vector(rc * math.cos(a), rc * math.sin(a), z0))))

vol = body.val().Volume()
env = math.pi * R * R * LEN
print(f"mass ratio to the solid envelope: {vol / env:.0%}")
d["mass_ratio_model"] = Dim(round(vol / env, 2), "computed: model volume / solid envelope volume (S1: about 0.30 of forged)", "", unit="ratio")

part = Part(
    slug="schlumberger-sensor-array-housing",
    name="Schlumberger (SLB) printed sensor-array housing (about 30% of the forged mass)",
    catalog_id="schlumberger-sensor-array-housing",
    material="Steel (grade not stated)",
    process="Metal AM (type not stated; LPBF, est.)",
    grade="D",
    grade_reason="S1 gives the function and the mass ratio (30% of forged), with no dimension or picture. The envelope, shell, ribs, "
                 "windows and caps are plausible, sized so the model is about 30% of its solid envelope.",
    sources=S,
    dims=d,
    plausible=["70 mm x 140 mm cylindrical housing, 3.5 mm shell", "four 2.5 mm internal ribs around a 26 mm wiring tube", "two rows of six 12 x 8 mm "
               "sensor windows", "5 mm end caps with six 8 mm lightening holes each"],
    pins_down=["a printed housing for internal sensor arrays at about 30% of the forged mass, in a design that cannot be forged (S1)"],
    still_guessed=["every dimension", "the internal layout", "the alloy", "what tool it is in"],
    min_wall=v["rib_t"],
    min_hole=v["cap_hole_d"],
    section_axis="y",
    section_at=0.5,
    view=(0.6, -1.0, 0.8),
    role="Structural housing that carries an array of sensors inside a downhole tool. Printing let SLB build a closed, ribbed shape at about "
         "30% of a forged part's mass (S1).",
    method="""
1. S1 gives the function and the mass ratio only.
2. The model is a 70 x 140 mm, 3.5 mm thin shell with four internal ribs around a central wiring tube, end caps with lightening holes and two rows of sensor windows. Its mass is about 30% of its solid envelope (`mass_ratio_model` in the dimension table), standing in for S1's 30% of forged.
""",
    section_suggestion="a full-size 11 mm ring cut across the housing at a window row (70 mm across) on T3; or a 0.2x scale model on D40",
    print_note="""
The housing is 70 x 140 mm. A full-size 11 mm ring sliced across a window row fits T3 and shows the 3.5 mm shell, the 2.5 mm ribs and
the central tube; a 0.2x model fits D40 whole. The point is the closed, ribbed interior: on a full part the powder must come
out through the windows and cap holes.
""",
)

if __name__ == "__main__":
    # lay the housing along x so its whole length fits the render
    finish(part, cq.Workplane("XY").add(body.val().rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 90)), HERE, tol=0.04, angtol=0.15)
