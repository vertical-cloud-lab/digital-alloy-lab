"""NREL / Carnegie Mellon molten-chloride-salt to sCO2 primary heat-exchanger core (Haynes 282, LPBF on an EOS M290).
Reconstruction for issue 578 (grade D): S1 (via the Edison answer) gives the full module (about 24 x 24 x 20 cm, 167.5 kW),
the alloy and process, the operating points, and that subscale cores have five channel pairs. This model is one
SUBSCALE core with five salt layers and five sCO2 layers in counterflow; the channel sizes are plausible. Run through the
build wrapper only.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Additively manufactured high pressure high temperature heat exchangers for solar thermal applications (thesis/report)",
           "Carnegie Mellon University and NREL (as cited by the Edison answer)", "2024", "", "copyrighted, cited only",
           "Haynes 282 cores (Haynes 230 also studied) on an EOS M290; module about 24 x 24 x 20 cm (167.5 kW); subscale cores of five channel pairs; 720 C hot chloride-salt inlet, 500 C cold inlet; air-sCO2 tests at 100-200 bar transferred 3.0-8.4 kW; read through the Edison literature answer"),
    Source("S2", "Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers",
           "this repository, edison/hydrogen-fuelcells-csp-hx/answer.md", "2026-12-17",
           "edison/hydrogen-fuelcells-csp-hx/answer.md", "search summary (ours)", "summary"),
]
d = {
    "module_x": Dim(240.0, "S1 (stated module size, not modeled)", "+-10"),
    "module_y": Dim(240.0, "S1 (stated module size, not modeled)", "+-10"),
    "module_z": Dim(200.0, "S1 (stated module size, not modeled)", "+-10"),
    "channel_pairs": Dim(5, "S1 (stated: subscale cores have five channel pairs)", "0", unit="count"),
    "core_x": Dim(70.0, "est.: subscale core length", "+-25 %"),
    "core_y": Dim(40.0, "est.", "+-25 %"),
    "layer_pitch": Dim(2.6, "est.", "+-0.8"),
    "salt_h": Dim(1.6, "plausible: salt-side channel height", "+-0.6"),
    "salt_w": Dim(2.0, "plausible", "+-0.8"),
    "salt_pitch": Dim(3.0, "plausible", "+-0.8"),
    "co2_h": Dim(1.0, "plausible: sCO2 microchannel", "+-0.4"),
    "co2_w": Dim(1.0, "plausible", "+-0.4"),
    "co2_pitch": Dim(2.0, "plausible", "+-0.5"),
    "plenum_len": Dim(6.0, "plausible", "+-2"),
}
X, Y = d["core_x"].value, d["core_y"].value
nP = int(d["channel_pairs"].value)
lp = d["layer_pitch"].value
Z = 2 * nP * lp + 2.0
sh, sw, sp = d["salt_h"].value, d["salt_w"].value, d["salt_pitch"].value
ch_, cw_, cp_ = d["co2_h"].value, d["co2_w"].value, d["co2_pitch"].value
pl = d["plenum_len"].value
core = cq.Workplane("XY").box(X, Y, Z, centered=False)
z0 = 1.0


def box(x0, y0, z, dx, dy, dz):
    return cq.Solid.makeBox(dx, dy, dz, cq.Vector(x0, y0, z))


chan, plen = [], []
for k in range(2 * nP):
    z = z0 + k * lp + (lp - (sh if k % 2 == 0 else ch_)) / 2
    if k % 2 == 0:  # salt layer: channels run the full length, open at both x faces
        n = int((Y - 10.0) // sp)
        for j in range(n):
            y = 5.0 + j * sp + (sp - sw) / 2
            chan.append(box(-1.0, y, z, X + 2.0, sw, sh))
    else:  # sCO2 layer: microchannels between two plenums
        n = int((Y - 4.0) // cp_)
        for j in range(n):
            y = 2.0 + j * cp_ + (cp_ - cw_) / 2
            chan.append(box(4.0 + pl - 0.5 + 0.0, y, z, X - 2 * (4.0 + pl) + 1.0, cw_, ch_))
        plen.append(box(4.0, 2.0, z, pl, Y - 4.0, ch_))
        plen.append(box(X - 4.0 - pl, 2.0, z, pl, Y - 4.0, ch_))
core = core.cut(cq.Workplane().add(cq.Compound.makeCompound(chan)))
for p in plen:  # plenums cut one by one (overlapping tools in a compound can leave skins)
    core = core.cut(cq.Workplane().add(p))
# risers joining the sCO2 plenums: left one opens on the top face (in), right one on the bottom face (out)
core = core.cut(cq.Workplane().add(box(4.0, 1.5, z0 + 0.5, 4.0, 3.0, Z)))
core = core.cut(cq.Workplane().add(box(X - 8.0, Y - 4.5, -1.0, 4.0, 3.0, Z - 0.5)))

part = Part(
    slug="nrel-cmu-molten-salt-sco2-primary-hx-core",
    name="NREL/CMU molten-chloride-salt to sCO2 primary heat-exchanger subscale core (Haynes 282, LPBF), five channel pairs",
    catalog_id="nrel-cmu-molten-salt-sco2-primary-hx-core",
    material="Haynes 282",
    process="LPBF (EOS M290)",
    grade="D",
    grade_reason="S1 (through the Edison answer) states the module size (about 24 x 24 x 20 cm, 167.5 kW), the alloy and machine, the five channel pairs of the subscale cores and the test conditions, but no dimensioned drawing was read. The modeled subscale core's size, channel dimensions and header layout are plausible.",
    sources=S,
    dims=d,
    plausible=["subscale core 70 x 40 x 28 mm", "five salt layers (2.0 x 1.6 mm channels, 9 per layer) alternating with five sCO2 layers (1.0 x 1.0 mm, 18 per layer) at a 2.6 mm pitch", "counterflow along x, salt through the end faces, sCO2 through end plenums and two vertical risers", "no external headers, flanges or pressure shell"],
    pins_down=["module about 24 x 24 x 20 cm, 167.5 kW (S1; the dimensions in the file are for the module, not drawn)", "subscale cores of five channel pairs (S1)", "Haynes 282 by LPBF on an EOS M290 (S1)", "720 C salt hot inlet, 500 C cold inlet; sCO2 at 100-200 bar; 3.0-8.4 kW transferred in air-sCO2 tests (S1)"],
    still_guessed=["channel sizes and pitch", "core length and width", "header and plenum design", "whether channel cross-sections are rectangular, rounded or teardrop"],
    min_wall=round(cp_ - cw_, 2),
    min_hole=cw_,
    section_axis="y",
    section_at=21.0,
    view=(1.0, -1.1, 0.8),
    role="Primary heat exchanger of a concentrating-solar power plant: it moves heat from 720 C molten chloride salt from storage into the supercritical-CO2 power cycle. A 24 x 24 x 20 cm module is built from small cores like this one (S1).",
    method="""
1. S1 gives the full module (about 24 x 24 x 20 cm, 167.5 kW) and that the subscale cores tested had five channel pairs;
   only the subscale core is modeled, the module size is kept as a stated dimension.
2. Five salt layers (2.0 x 1.6 mm channels) alternate with five sCO2 layers (1.0 mm square channels) at a 2.6 mm pitch.
3. Salt flows along x through both end faces; sCO2 flows the other way via end plenums and two vertical risers
   (counterflow). The layer layout is plausible, not read from a drawing.
""",
    section_suggestion="a 47 x 40 x 11 mm slab (four layers) through the channel field, full size on the T3 plate",
    print_note="""
The subscale core (70 x 40 x 28 mm) does not fit T3 whole (47 mm width, 11 mm height); print a full-size slab of four
layers with the 1.0 mm sCO2 channels, which sit between FT-1's powder-clearing threshold (0.8 mm) and its limit. Haynes 282
is not an FT-1 alloy, so print the geometry in IN718 or 316L first.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(core.val()), HERE, tol=0.03, angtol=0.2)
