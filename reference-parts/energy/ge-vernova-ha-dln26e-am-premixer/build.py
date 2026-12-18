"""GE Vernova HA-class DLN 2.6e fuel-air premixer (micromixer), made by DMLM. Reconstruction for issue 578 (grade D):
the cited sources say it is a printed micromixer that replaced thousands of brazed joints and was chosen from more
than 30 printed concepts; no dimension is public, so this is a typical micromixer (a hex array of short mixing
tubes fed from one fuel plenum). Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Additive manufacture and the gas turbine combustor: challenges and opportunities to enable low-carbon "
           "fuel flexibility", "Cardiff University review (as cited by the Edison answer; not read for this "
           "reconstruction)", "2021", "", "copyrighted, cited only",
           "HA fuel-air mixing nozzle and DLN 2.6e premixers printed by DMLM; thousands of brazed joints removed; "
           "30+ printed concepts rig tested; about 50 vol% H2 tested"),
    Source("S2", "Edison literature search: industrial and power-generation gas turbines", "this repository, "
           "edison/gas-turbines-power/answer.md", "2026-12-17", "edison/gas-turbines-power/answer.md",
           "search summary (ours)", "summary of S1 and press items"),
]
d = {
    "od": Dim(96.0, "est.: HA-class premixer module, a few inches across (typical of a can with 5-7 premixers)", "+-30 %"),
    "length": Dim(130.0, "est.: typical micromixer module (tubes 60-100 mm)", "+-30 %"),
    "tube_pitch": Dim(12.0, "plausible: hex array of micro-tubes", "+-4"),
    "tube_id": Dim(7.0, "plausible: micromixer tube of a few mm", "+-3"),
    "tube_wall": Dim(1.2, "plausible", "+-0.4"),
    "tubes": Dim(37, "plausible: 4 hex rings (1+6+12+18)", "+-20", unit="count"),
    "fuel_hole": Dim(1.0, "plausible: radial fuel holes in the tube wall", "unknown"),
    "plenum_len": Dim(30.0, "plausible", "+-10"),
    "plate": Dim(5.0, "plausible", "+-2"),
    "shell_wall": Dim(3.0, "plausible", "+-1"),
    "feed_bore": Dim(10.0, "plausible", "unknown"),
}
OD, L = d["od"].value, d["length"].value
p, ti, tw = d["tube_pitch"].value, d["tube_id"].value, d["tube_wall"].value
pl, sw, fh = d["plate"].value, d["shell_wall"].value, d["fuel_hole"].value
z_p0, z_p1 = 10.0, 10.0 + d["plenum_len"].value   # plenum between z_p0 and z_p1


def ring(r1, r2, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).circle(r2).circle(r1).extrude(z1 - z0)


def disc(r, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).circle(r).extrude(z1 - z0)


centers = []
for i in range(-4, 5):
    for j in range(-4, 5):
        if abs(i) + abs(j) <= 4 or abs(i + j) <= 4:
            x, y = p * (i + 0.5 * j), p * j * math.sqrt(3) / 2
            if math.hypot(i, j) and max(abs(i), abs(j), abs(i + j)) <= 3:
                centers.append((x, y))
centers = [c for c in centers]
body = ring(OD / 2 - sw, OD / 2, 0, L)
body = body.union(disc(OD / 2 - sw + 0.5, z_p0 - pl, z_p0)).union(disc(OD / 2 - sw + 0.5, z_p1, z_p1 + pl))
body = body.union(disc(OD / 2 - sw + 0.5, L - pl, L))
body = body.union(cq.Workplane("XY").workplane(offset=0).add(
    cq.Solid.makeCylinder(7.0, 8.0, cq.Vector(OD / 2 - 2.0, 0, z_p0 + 15.0), cq.Vector(1, 0, 0))))   # feed boss
tubes = cq.Workplane().add([cq.Solid.makeCylinder(ti / 2 + tw, L, cq.Vector(x, y, 0)) for x, y in centers])
body = body.union(tubes)
tools = [cq.Solid.makeCylinder(ti / 2, L + 2, cq.Vector(x, y, -1)) for x, y in centers]
zf = (z_p0 + z_p1) / 2
for x, y in centers:                    # radial fuel holes, along +-y so the y=0 section does not graze them
    tools.append(cq.Solid.makeCylinder(fh / 2, 2 * (ti / 2 + tw) + 1.0, cq.Vector(x, y - (ti / 2 + tw + 0.5), zf),
                                       cq.Vector(0, 1, 0)))
tools.append(cq.Solid.makeCylinder(d["feed_bore"].value / 2, 14.0, cq.Vector(OD / 2 + 4.0, 0, z_p0 + 15.0),
                                   cq.Vector(-1, 0, 0)))
for t in tools:
    body = body.cut(cq.Workplane().add(t))

part = Part(
    slug="ge-vernova-ha-dln26e-am-premixer",
    name="GE Vernova HA-class DLN 2.6e fuel-air premixer (micromixer), made by DMLM",
    catalog_id="ge-vernova-ha-dln26e-am-premixer",
    material="Ni-based (alloy not stated)",
    process="LPBF (DMLM)",
    grade="D",
    grade_reason="The sources only say the premixer is a printed micromixer that removed thousands of brazed joints "
                 "(S1); no dimension, tube count or drawing is public. Size and layout are a typical micromixer.",
    sources=S,
    dims=d,
    plausible=["96 mm OD, 130 mm long module", "37 mixing tubes of 7 mm bore on a 12 mm hex pitch", "one fuel plenum "
               "with 1 mm radial fuel holes in each tube wall, one radial feed", "all internal passages",
               "alloy (S1 does not name it; a Ni alloy such as Hastelloy X or IN625 is typical)"],
    pins_down=["printed by DMLM, in the commercial DLN 2.6e (S1)", "replaced brazed assemblies, thousands of joints (S1)",
               "more than 30 printed concepts rig tested; about 50 vol% H2 tested (S1)"],
    still_guessed=["every dimension", "tube count and layout", "fuel passages", "alloy"],
    min_wall=tw, min_hole=fh, section_axis="y", section_at=0.0, view=(1.0, -1.2, 0.7),
    role="Fuel-air premixer at the head end of the DLN 2.6e combustor of GE's 7HA and 9HA gas turbines: air passes "
         "through many small tubes and picks up fuel from a plenum, so the fuel and air mix within a short length and "
         "hydrogen blends can burn without flashback. GE prints it as one piece, which removed the thousands of brazed "
         "joints of the earlier assembly (S1).",
    method="""
1. S1 gives the function, the DMLM process, the brazed-joint saving and the concept count; GE's figures show a
   micromixer (a bundle of small tubes). No dimensions are public.
2. The module is a 96 mm shell with 37 tubes (7 mm bore, 1.2 mm wall, 12 mm hex pitch) between a plenum's two plates
   and an exit plate, with 1 mm radial fuel holes in each tube and a radial feed. All sizes are plausible.
""",
    section_suggestion="the plenum zone, a slab 11 mm tall (z 20-31) across the full 96 mm bundle, shows all 37 tubes and "
                       "their 1 mm fuel holes; the T3 plate holds 108 x 47 mm of it",
    print_note="""
At 96 x 130 mm the module is too big for FT-1. Slice 11 mm at the fuel-hole height: the tube bores (7 mm) are easy,
the 1 mm fuel holes are near the FT-1 hole limit.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.25)
