"""Sichuan University / SWIP: a 3D-printed tungsten liquid-lithium divertor target plate, exposed to high-density
plasma in the SCU-PSI linear device. Printing sets the size of the internal capillary structure, which wicks lithium
from a reservoir behind the plate to the plasma-facing surface; the evaporating lithium forms a vapor cloud that
shields the target. Designed for 10 MW/m2 steady state; lithium reached the surface within 1 s at 600 C, and the
printed target removed heat better than a tungsten-mesh and a multichannel capillary porous system.
Grade D: only the abstract is open (S1), with no dimension or figure; the plate is a typical button target sized to
SCU-PSI's 40 mm plasma spot (S2), and the capillary network is a plausible stand-in.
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
    Source("S1", "Design of a 3D-printed liquid lithium divertor target plate and its interaction with high-density "
           "plasma (Plasma Science and Technology, 2024)", "Sichuan University with the Southwestern Institute of "
           "Physics", "2024-04", "https://doi.org/10.1088/2058-6272/ad3c6b",
           "abstract read (IOP article page); full text not open",
           "printed tungsten target whose internal capillary size is set by printing; FE design for 10 MW/m2 steady "
           "state; wicking simulated and measured at 600 C (Li at the surface within 1 s, 0.062 g/s); plasma exposure "
           "in SCU-PSI, with the target temperature leveling off as the discharge current rose (vapor shielding); "
           "better heat removal than a W mesh and a multichannel capillary porous system"),
    Source("S2", "Study of plasma interaction with liquid lithium multichannel capillary porous systems in SCU-PSI "
           "(Processes 10 (2022) 1852)", "Sichuan University", "2022-09", "https://doi.org/10.3390/pr10091852",
           "CC BY 4.0", "the same lab's SCU-PSI device (argon plasma up to about 1e20 m-3 over a spot about 4 cm "
           "across) and its sample stack (target over a Mo lithium crucible, held by a Mo cover)"),
]
d = {
    "dia": Dim(25.0, "est.: a button target inside SCU-PSI's plasma spot, about 40 mm across (S2)", "+-10"),
    "thick": Dim(6.0, "est.: a thin plate over a lithium reservoir, as in the same lab's sample stack (S2)", "+-3"),
    "rim_w": Dim(2.0, "est.: step for the Mo cover ring that holds the target (S2's mounting)", "+-1"),
    "rim_h": Dim(1.5, "est.: depth of that step", "+-1"),
    "cap_d": Dim(0.3, "est.: capillary diameter; S1 gives none (the same lab's laser-made CPS used 0.12 mm holes, S2)",
                 "0.1-0.5"),
    "pitch": Dim(1.2, "est.: capillary pitch", "+-0.5"),
    "feed_d": Dim(0.5, "est.: cross-feed channels joining the capillaries at mid-depth", "+-0.3"),
    "feed_pitch": Dim(3.6, "est.: one cross-feed every third capillary row", "+-1"),
}
v = {k: x.value for k, x in d.items()}
R, T = v["dia"] / 2, v["thick"]
body = cq.Workplane("XY").circle(R).extrude(T)
# rim step at the top edge for the cover ring
body = body.cut(cq.Workplane("XY").workplane(offset=T - v["rim_h"]).circle(R + 1).circle(R - v["rim_w"]).extrude(v["rim_h"] + 1))
# vertical capillaries through the plate, on a square grid inside the face the cover leaves open
p = v["pitch"]
n = int((R - v["rim_w"]) / p)
pts = [(i * p, j * p) for i in range(-n, n + 1) for j in range(-n, n + 1)
       if math.hypot(i * p, j * p) <= R - v["rim_w"] - 0.6]
body = body.cut(cq.Workplane("XY").workplane(offset=-0.5).pushPoints(pts).circle(v["cap_d"] / 2).extrude(T + 1))
# cross-feed channels at mid-depth, along x and y, stopping short of the outer wall
fp = v["feed_pitch"]
m = int((R - v["rim_w"]) / fp)
for k in range(-m, m + 1):
    off = k * fp
    half = math.sqrt(max((R - 1.5) ** 2 - off ** 2, 0.0))
    if half < 2:
        continue
    for axis in ("x", "y"):
        if axis == "x":
            ch = cq.Workplane("YZ").circle(v["feed_d"] / 2).extrude(half, both=True).translate((0, off, T / 2))
        else:
            ch = cq.Workplane("XZ").circle(v["feed_d"] / 2).extrude(half, both=True).translate((off, 0, T / 2))
        body = body.cut(ch)

part = Part(
    slug="scu-psi-3d-printed-tungsten-liquid-lithium-divertor-target",
    name="SCU-PSI 3D-printed tungsten liquid-lithium divertor target plate (stand-in)",
    catalog_id="scu-psi-3d-printed-tungsten-liquid-lithium-divertor-target", material="W", process="LPBF",
    grade="D",
    grade_reason="Only S1's abstract is open, with no dimension or figure: the plate is a typical button target sized "
                 "to SCU-PSI's 40 mm plasma spot (S2), and the capillary network is a plausible stand-in.",
    sources=S, dims=d,
    plausible=["the 25 mm by 6 mm plate and its rim step", f"{len(pts)} vertical 0.3 mm capillaries on a 1.2 mm grid",
               "0.5 mm cross-feed channels at mid-depth", "the printing process (the abstract says only '3D printing')"],
    pins_down=["a printed tungsten target with an internal capillary structure that wicks liquid lithium to the "
               "plasma-facing surface (S1)", "designed for 10 MW/m2 steady state (S1)",
               "lithium at the surface within 1 s at 600 C; 0.062 g/s average wicking rate (S1)",
               "exposed in SCU-PSI (argon plasma, a spot about 40 mm across) (S1, S2)"],
    still_guessed=["every dimension", "the capillary structure's form and size", "how the target is held and fed"],
    min_wall=v["pitch"] - v["cap_d"], min_hole=v["cap_d"], section_axis="y", section_at=0.0,
    method="A 25 mm disc, 6 mm thick, with a 2 x 1.5 mm step at its top edge for a cover ring; vertical 0.3 mm "
           "capillaries on a 1.2 mm grid over the open face, joined at mid-depth by 0.5 mm cross channels every "
           "3.6 mm in x and y.",
    print_note="The whole stand-in (25 x 25 x 6 mm) fits T3 or D40 at full size, but its 0.3 mm capillaries are below "
               "FT-1's resolution (holes under 0.4 mm, est.) and would close: printed whole it is a test of where "
               "capillaries stop clearing, not a working wick. Tungsten itself is outside FT-1's powders.",
    section_suggestion="the whole stand-in fits at full size; its 0.3 mm capillaries are below FT-1's resolution",
    role="A liquid-lithium target that feeds lithium through printed tungsten capillaries to a surface that shields "
         "itself with lithium vapor.",
    view=(1.0, -1.1, 0.9),
)
finish(part, body, HERE)
