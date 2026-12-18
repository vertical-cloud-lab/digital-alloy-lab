"""Siemens Energy SGT-800 heat shield 1 (HS1), a stationary ring segment of the first turbine stage, redesigned for AM
(LPBF, EOS M400-4) with in-wall cooling channels. Reconstruction for issue 578 (grade D): the paper gives the role,
process and about 80 C lower average metal temperature; no dimension is published. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Development and validation under engine operation environment of additively manufactured hot "
           "turbine parts (Lindbaeck, Frankolin, Tuneskog, Karlsson, Wang)", "Siemens Energy, ASME Turbo Expo "
           "GT2023-103771", "2023", "https://doi.org/10.1115/gt2023-103771", "copyrighted, cited only",
           "HS1: stator-side hot-gas-path part between vane platforms and casing; about 80 C lower average metal temperature "
           "through in-wall channel placement, no significant cooling-air saving; "
           "read in full from the Chalmers research repository copy (research.chalmers.se/en/publication/538796): the cast aerodynamic shape was kept and only the cooling changed, the impingement plate giving way to in-wall channels whose pitch and size were set locally; built on EOS M400-4 machines; checked by cold flow, hot-air thermography, water test, cut-ups and test bars; thermo-crystal test at full load in the SGT-800 test rig at Finspang in June 2021 (three AM vane 1, four AM HS1 and three AM vane 2, 1,342 crystals in all); long-term validation in a customer engine planned; no dimension, drawing, scale, alloy or mass is given"),
]
d = {
    "r_hot": Dim(300.0, "est.: first-stage blade tip radius of a ~50 MW engine", "+-15 %"),
    "wall": Dim(11.0, "est.", "+-40 %"),
    "arc_deg": Dim(20.0, "est.: 18 segments per ring", "+-8", unit="deg"),
    "axial": Dim(64.0, "est.", "+-30 %"),
    "hook_h": Dim(8.0, "est.", "+-3"),
    "hook_w": Dim(4.0, "est.", "+-1.5"),
    "channels": Dim(15, "plausible: axial channels under the hot face (S1: in-wall channels, count not stated)",
                    "+-6", unit="count"),
    "ch_dia": Dim(1.0, "plausible", "unknown"),
    "ch_depth": Dim(2.2, "plausible: centerline depth under the hot face", "unknown"),
}
V = cq.Vector
r0 = d["r_hot"].value
t = d["wall"].value
arc = d["arc_deg"].value
Lz = d["axial"].value
hh, hw = d["hook_h"].value, d["hook_w"].value


def sector(r1, r2, a0, a1, z0, z1):
    ring = cq.Workplane("XY").workplane(offset=z0).circle(r2).circle(r1).extrude(z1 - z0)
    big = 3 * r2
    pts = [(0, 0)] + [(big * math.cos(math.radians(a)), big * math.sin(math.radians(a)))
                      for a in (a0, (a0 + a1) / 2, a1)]
    wedge = cq.Workplane("XY").workplane(offset=z0 - 1).polyline(pts).close().extrude(z1 - z0 + 2)
    return ring.intersect(wedge)


h = arc / 2
body = sector(r0, r0 + t, -h, h, 0.0, Lz)
for z in (1.0, Lz - 1.0 - hw):                                   # forward and aft hooks on the back
    body = body.union(sector(r0 + t - 0.5, r0 + t + hh, -h, h, z, z + hw))
tools = []
n = int(d["channels"].value)
rc = r0 + d["ch_depth"].value
for k in range(n):
    a = math.radians(-h * 0.8 + 2 * h * 0.8 * k / (n - 1))
    tools.append(cq.Solid.makeCylinder(d["ch_dia"].value / 2, Lz - 8.0, V(rc * math.cos(a), rc * math.sin(a), 4.0)))
for z in (2.5, Lz - 4.5):                                         # feed manifolds under the hooks
    tools.append(sector(rc - 1.0, rc + 1.0, -h * 0.85, h * 0.85, z, z + 2.0).val())
for a in (-h * 0.7, h * 0.7):                                    # coolant inlets from the back
    tools.append(cq.Solid.makeCylinder(1.5, t + hh, V(rc * math.cos(math.radians(a)), rc * math.sin(math.radians(a)), 3.5),
                                       V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)))
fused = cq.Workplane().add(tools[0])
for tl in tools[1:]:
    fused = fused.union(cq.Workplane().add(tl))
body = body.cut(fused)
body = body.translate((-r0, 0, 0))

part = Part(
    slug="siemens-sgt-800-am-heat-shield-1",
    name="Siemens SGT-800 AM Heat Shield 1 (first-stage ring segment, LPBF, in-wall cooling channels)",
    catalog_id="siemens-sgt-800-am-heat-shield-1",
    material="Ni-based (alloy not stated)",
    process="LPBF (EOS M400-4)",
    grade="D",
    grade_reason="Lindbaeck et al. (S1) give the role, the process and the 80 C temperature result but no dimension "
                 "or drawing read for this model; the segment's size, hooks and channel layout are estimates.",
    sources=S,
    dims=d,
    plausible=["300 mm hot-face radius, 20 deg arc, 64 mm axial length, 11 mm wall", "15 axial channels of 1.0 mm, "
               "2.2 mm under the hot face, fed by two manifolds and two back inlets", "two rectangular hooks on the "
               "back", "alloy (not published)"],
    pins_down=["HS1 sits between the vane platforms and the turbine casing as a stator-side hot-gas-path shield (S1)",
               "LPBF on an EOS M400-4 with in-wall channels; about 80 C lower average metal temperature than the "
               "cast part; cooling-air saving not significant (S1)",
               "full-load engine validation; hot-air thermography, water test and metallurgical cut-up (S1)"],
    still_guessed=["every dimension", "channel count, size and routing", "hook design and mounting", "the alloy"],
    min_wall=round(d["ch_depth"].value - d["ch_dia"].value / 2, 2),
    min_hole=d["ch_dia"].value,
    section_axis="z",
    section_at=30.0,
    view=(1.0, -1.1, 0.7),
    role="Stationary heat shield (ring segment) of the first turbine stage of the Siemens Energy SGT-800 (43 MW at its 1997 launch, up to 62 MW today, S1), "
         "between the vane platforms and the casing. The AM version with in-wall channels ran about 80 C cooler on "
         "average than the cast one (S1).",
    method="""
1. S1 gives the role, the LPBF process, the in-wall channels and the 80 C result; no dimensions.
2. A 20 deg segment of a 300 mm radius ring, 11 mm thick and 64 mm long, with two back hooks, 15 axial 1.0 mm
   channels 2.2 mm under the hot face, two manifolds and two inlets; all plausible.
""",
    section_suggestion="the whole segment's 70 x 64 mm footprint is too curved for one plate; an 11 mm wide tangential "
                       "strip through 8 channels (about 50 x 64 mm axial) full size on the T3 plate",
    print_note="""
The segment (about 105 x 64 x 20 mm in the model frame) is close to the T3 plate's 108 x 47 mm area but 64 mm axially
does not fit 47 mm, and the 20 mm height is beyond the 11 mm build. A full-size strip through the channels, or a
half-length segment, is the useful print; the 1.0 mm channels are near FT-1's clearing limit.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.03, angtol=0.2)
