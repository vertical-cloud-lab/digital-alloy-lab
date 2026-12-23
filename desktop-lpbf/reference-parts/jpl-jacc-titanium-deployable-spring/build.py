"""JPL Additive Compliant Canister (JACC): a printed titanium jack-in-the-box antenna-deployment spring with a
hinge, panel, compression spring and two torsion springs in one part; flown on Proteus Space's Mercury One
(PANDORASBox), deployed in orbit on 2026-02-03. Reconstruction for issue 430 in the deployed state, from the
stated 10 cm envelope, 3 cm stowed and 15 cm deployed heights and the on-orbit camera still. Every number is a
Dim with its source; run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "JPL 3D-Printed Part Springs Forward (PIA26706)", "NASA JPL; Fig. A credit Proteus Space",
           "2026-02-26", "https://www.jpl.nasa.gov/images/pia26706-jpl-3d-printed-part-springs-forward/",
           "Caltech/JPL caption (cited only); Fig. A image credit Proteus Space (cited only)",
           "about 10 cm on each side, 498 g, stows to just over 3 cm and extends to about 15 cm; titanium; hinge, panel, "
           "compression spring and two torsion springs in one part; three times fewer parts; Fig. A on-orbit still "
           "(square canister, hinged panel with a round hole, conical helical spring)"),
]
d = {
    "side": Dim(100.0, "S1 (stated about 4 in / 10 cm on each side)", "+-5 mm"),
    "stowed_h": Dim(30.0, "S1 (stated just over 1 in / 3 cm packed height)", "+-3 mm"),
    "deployed_h": Dim(150.0, "S1 (stated about 6 in / 15 cm extended)", "+-10 mm"),
    "mass": Dim(498.0, "S1 (stated 498 g, just over 1 lb)", "+-1 g", unit="g"),
    "coil_r_base": Dim(42.0, "S1 Fig. A, the lowest coil nearly fills the canister (est.); a conical spring that nests "
                             "flat explains the 3 cm stowed height", "+-6 mm"),
    "coil_r_top": Dim(20.0, "S1 Fig. A, the top coil about half the lowest (est.)", "+-6 mm"),
    "coil_turns": Dim(5, "S1 Fig. A, about five turns", "+-1", unit="count"),
    "coil_wire": Dim(3.0, "S1 Fig. A, wire about 1/30 of the base coil (est.)", "+-1 mm"),
    "base_thk": Dim(4.0, "plausible, not published", "unknown"),
    "wall": Dim(3.0, "plausible, not published", "unknown"),
    "panel_thk": Dim(2.5, "plausible, not published", "unknown"),
    "panel_hole": Dim(48.0, "S1 Fig. A, a round hole about half the panel's width (est.)", "+-10 mm"),
    "panel_open_deg": Dim(100.0, "S1 Fig. A, panel swung up past vertical (est.)", "+-15 deg", unit="deg"),
    "torsion_coil_r": Dim(4.6, "plausible: two small torsion springs on the hinge (S1), size not published", "unknown"),
    "torsion_wire": Dim(1.2, "plausible, not published", "unknown"),
}
A, HS = d["side"].value, d["stowed_h"].value
BT, WT = d["base_thk"].value, d["wall"].value
wall_h = HS - d["panel_thk"].value - 1.5

# canister: base plate and low walls
can = cq.Workplane("XY").rect(A, A).extrude(BT)
can = can.union(cq.Workplane("XY").rect(A, A).rect(A - 2 * WT, A - 2 * WT).extrude(wall_h))

# conical compression spring (nests flat when stowed): swept circle along a conical helix
r0, r1, Hd = d["coil_r_base"].value, d["coil_r_top"].value, d["deployed_h"].value
turns, wr = d["coil_turns"].value, d["coil_wire"].value / 2
h_coil = Hd - BT
alpha = math.degrees(math.atan((r1 - r0) / h_coil))
L_gen = h_coil / math.cos(math.radians(alpha))  # OCC's conical helix height runs along the generatrix
helix = cq.Wire.makeHelix(L_gen / turns, L_gen, r0, center=cq.Vector(0, 0, BT + wr - 0.4), angle=alpha)
spring = cq.Workplane("XZ").center(r0, BT + wr - 0.4).circle(wr).sweep(cq.Workplane("XY").add(helix), isFrenet=True)

# hinge barrel along Y at the left top edge, two torsion springs on it, and the opened panel
xh, zh = -A / 2, wall_h + 1.5
barrel = cq.Workplane("XZ").center(xh, zh).circle(3.2).extrude(-(A - 12) / 2, both=True)
tr, tw = d["torsion_coil_r"].value, d["torsion_wire"].value / 2
torsion = []
for yc in (-(A - 12) / 2 + 8, (A - 12) / 2 - 20):
    hz = cq.Wire.makeHelix(2.2 * tw * 1.4, 12.0, tr, center=cq.Vector(0, 0, 0))
    ts = cq.Workplane("XZ").center(tr, 0).circle(tw).sweep(cq.Workplane("XY").add(hz), isFrenet=True)
    ts = ts.rotate((0, 0, 0), (1, 0, 0), -90).translate((xh, yc, zh))  # coil axis along +Y
    torsion.append(ts)
pt, ph = d["panel_thk"].value, d["panel_hole"].value
panel = (cq.Workplane("XY").center(A / 2 - 2, 0).rect(A - 6, A - 12).extrude(pt)
         .cut(cq.Workplane("XY").center(A / 2, 0).circle(ph / 2).extrude(pt + 2)))
panel = panel.translate((0, 0, -pt / 2)).rotate((0, 0, 0), (0, 1, 0), -d["panel_open_deg"].value).translate((xh, 0, zh))

jacc = can.union(spring).union(barrel).union(panel)
for ts in torsion:
    jacc = jacc.union(ts)
# hinge knuckles tying the barrel to the canister wall
jacc = jacc.union(cq.Workplane("XY").center(xh + 2.5, 0).rect(5, A - 12).extrude(zh))

part = Part(
    slug="jpl-jacc-titanium-deployable-spring",
    name="JPL Additive Compliant Canister (JACC), printed titanium deployable spring (deployed state)",
    catalog_id="jpl-jacc-titanium-deployable-spring",
    material="Ti-6Al-4V",
    process="metal AM (titanium; process not stated, LPBF likely)",
    grade="C",
    grade_reason="the envelope is stated (10 cm square, 3 cm stowed, 15 cm deployed, 498 g; S1) and the layout is read "
                 "off the on-orbit still (S1 Fig. A); coil sizes, walls and the panel are estimates.",
    sources=S,
    dims=d,
    plausible=["canister base and wall thicknesses", "the panel's size and hole", "torsion spring size and position "
               "on the hinge", "Ti-6Al-4V (S1 says titanium)"],
    pins_down=["a 10 cm square canister that stows to just over 3 cm and pops a spring to about 15 cm (S1)",
               "one printed part holding a hinge, a panel, a compression spring and two torsion springs (S1)",
               "a conical helical spring of about five turns standing on the canister floor and a panel hinged at "
               "one edge (S1 Fig. A)"],
    still_guessed=["coil diameters, wire section and pitch", "how the release latch holds the panel shut",
                   "the printing process and alloy grade"],
    min_wall=d["torsion_wire"].value,
    min_hole=d["coil_wire"].value,
    section_axis="y",
    view=(1.0, -1.1, 0.6),
    role="A jack-in-the-box antenna deployer for small spacecraft: a printed titanium canister about 10 cm square whose "
         "built-in compression spring, hinge, panel and two torsion springs (one part, three times fewer parts than "
         "similar structures) push an antenna from 3 cm stowed to about 15 cm deployed. JPL flew it on Proteus "
         "Space's Mercury One (PANDORASBox), launched 2025-11-28 on Transporter-15, and it deployed on 2026-02-03 (S1).",
    method="""
1. Envelope from S1 (stated): 10 cm on a side, 3 cm stowed, 15 cm deployed, 498 g.
2. S1 Fig. A (on-orbit still): a square canister, a panel hinged at one edge and swung open past vertical, and a
   conical helical spring of about five turns. A conical spring whose coils nest inside each other compresses to
   about one wire thickness, which is how 15 cm of travel stows in 3 cm.
3. Coil radii (42 mm at the base, 20 mm at the top), 3 mm wire, walls and panel are estimates from the still.
""",
    section_suggestion="the canister floor with the spring's bottom coil (100 x 100 mm, cut to 11 mm tall) does not fit; print the spring and hinge at 0.45x on the T3 plate lying down, or a full-size 11 mm-tall 100 x 45 mm half of the canister with the hinge and torsion springs",
    print_note="""
Deployed, the part is about 100 x 120 x 150 mm; stowed it is 100 x 100 x 30 mm, still too tall and wide for FT-1
at full size. A full-size half-canister slice with the hinge barrel and one torsion spring (11 mm tall) fits the
T3 plate and tests the compliant features, though the 1.2 mm torsion wire is near FT-1's practical limit for a
free-standing coil. The conical spring alone could be printed at 0.25x on the D40 plate as a shape check.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(jacc.val()), HERE, tol=0.05, angtol=0.2)
