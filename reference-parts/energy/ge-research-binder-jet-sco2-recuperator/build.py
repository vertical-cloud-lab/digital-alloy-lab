"""GE Research binder-jet 316L sCO2 recuperator core with curved trifurcating flow cells that split and merge every 1-3
channel diameters (1-2 mm channels). Reconstruction for issue 578 (grade D): the paper (S1, CC BY) states the channel size,
the cell concept, density 98-98.7% and the service conditions; the cell geometry and core size are estimates. A small crossflow
core of four layers is drawn. Run through the build wrapper only.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Binder jet additive manufacturing process and material characterization for high temperature recuperators",
           "Metals 13(3):617", "2023", "https://doi.org/10.3390/met13030617", "CC BY 4.0",
           "316L binder-jet recuperator core, 98-98.7% dense after sintering; curved trifurcating flow cells that split and merge every 1-3 channel diameters; 1-2 mm channels; about 590 C cyclic, above 90 bar; creep design point about 588 C and 68 MPa wall stress; cured, depowdered and sintered; read through the Edison literature answer"),
    Source("S2", "Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers",
           "this repository, edison/hydrogen-fuelcells-csp-hx/answer.md", "2026-12-17",
           "edison/hydrogen-fuelcells-csp-hx/answer.md", "search summary (ours)", "summary"),
]
d = {
    "chan_dia": Dim(1.5, "S1 (stated 1-2 mm channels; mid-range drawn)", "+-0.5"),
    "cell_len": Dim(4.5, "S1 (cells split and merge every 1-3 channel diameters; 3 diameters drawn)", "+-1.5"),
    "branch_off": Dim(2.0, "plausible: lateral offset of the two side branches", "+-0.6"),
    "lane_pitch": Dim(6.2, "est.", "+-1"),
    "layers": Dim(4, "est.: two hot (along x) and two cold (along y) layers in a small crossflow core", "+-2", unit="count"),
    "layer_pitch": Dim(3.4, "est.", "+-0.8"),
    "density": Dim(98.35, "S1 (stated 98-98.7% of full density)", "+-0.4", unit="%"),
}
V = cq.Vector
dc, cl, bo, lp_ = d["chan_dia"].value, d["cell_len"].value, d["branch_off"].value, d["lane_pitch"].value
nl, lyp = int(d["layers"].value), d["layer_pitch"].value
nh, nc = 4, 5                       # hot lanes (along x) and cold lanes (along y) per layer
Y = nh * lp_ + 1.0
X = nc * lp_ + 1.0
Z = nl * lyp + 1.6
core = cq.Workplane("XY").box(X, Y, Z, centered=False)


def seg(p, q, r):
    p, q = V(*p), V(*q)
    return cq.Solid.makeCylinder(r, (q - p).Length, p, q - p)


def lane(axis, c, z, length):
    """One trifurcating lane: straight trunk nodes, each cell has a centre branch and two curved (two-segment) side branches."""
    ncell = int(length / cl) + 2
    parts = []
    for i in range(ncell):
        s0, s1, sm = -cl + i * cl, i * cl, -cl + i * cl + cl / 2
        P = (lambda s, o: (s, c + o, z)) if axis == "x" else (lambda s, o: (c + o, s, z))
        parts.append(seg(P(s0, 0), P(s1, 0), dc / 2))
        for sgn in (1, -1):
            parts.append(seg(P(s0, 0), P(sm, sgn * bo), dc / 2))
            parts.append(seg(P(sm, sgn * bo), P(s1, 0), dc / 2))
        parts.append(cq.Solid.makeSphere(dc / 2, P(s1, 0)))
        parts.append(cq.Solid.makeSphere(dc / 2, P(sm, bo)))
        parts.append(cq.Solid.makeSphere(dc / 2, P(sm, -bo)))
    return parts[0].fuse(*parts[1:]).clean()


lanes = []
for k in range(nl):
    z = 0.8 + k * lyp + lyp / 2
    if k % 2 == 0:
        for j in range(nh):
            lanes.append(lane("x", 0.5 + lp_ / 2 + j * lp_, z, X))
    else:
        for j in range(nc):
            lanes.append(lane("y", 0.5 + lp_ / 2 + j * lp_, z, Y))
core = core.cut(cq.Workplane().add(cq.Compound.makeCompound(lanes)))

part = Part(
    slug="ge-research-binder-jet-sco2-recuperator",
    name="GE Research binder-jet 316L sCO2 recuperator core (trifurcating flow cells, 1-2 mm channels)",
    catalog_id="ge-research-binder-jet-sco2-recuperator",
    material="316L",
    process="Binder jetting (cured, depowdered, sintered)",
    grade="D",
    grade_reason="S1 (CC BY) states the channel size (1-2 mm), the trifurcating-cell concept (split and merge every 1-3 diameters), the alloy, the sintered density and the service conditions, but no core size or drawing was read. The four-layer crossflow core and the cell geometry are estimates built around those stated features.",
    sources=S,
    dims=d,
    plausible=["a 32 x 25 x 15 mm crossflow core of two hot and two cold layers", "1.5 mm channels in lanes of 4.5 mm cells, each with a straight branch and two curved side branches 2.0 mm off axis", "no headers, ports or shell"],
    pins_down=["trifurcating flow cells that split and merge every 1-3 channel diameters, 1-2 mm channels (S1)", "316L, 98-98.7% dense after sintering (S1)", "about 590 C cyclic service above 90 bar; creep design point about 588 C and 68 MPa (S1)", "binder jet, then cure, depowder and sinter (S1)"],
    still_guessed=["core size and layer count", "cell geometry and lane layout", "headers and ports", "sinter shrinkage compensation"],
    min_wall=round(lp_ - (2 * bo + dc), 2),
    min_hole=dc,
    section_axis="z",
    section_at=0.8 + lyp / 2,
    view=(0.8, -1.2, 0.9),
    role="Recuperator core of a supercritical-CO2 power cycle at about 590 C: the trifurcating cells keep the flow mixing in small channels, and the core is made by binder jetting (a cheap route for large cores) and sintering instead of LPBF (S1).",
    method="""
1. S1 gives 1-2 mm channels, cells that split and merge every 1-3 channel diameters, 316L at 98-98.7% density.
2. Each lane is a chain of 4.5 mm cells: a trunk node, a straight branch and two side branches (two segments each, offset
   2.0 mm), all 1.5 mm in diameter.
3. Four lanes of hot channels run along x in layers 1 and 3 and five lanes of cold channels along y in layers 2 and 4.
""",
    section_suggestion="the whole core is about 32 x 25 x 15 mm: print a 15 mm tall version on D40 at 0.8 scale, or a full-size 32 x 25 x 11 mm slice (three layers) on T3",
    print_note="""
At 32 x 25 x 15 mm the core fits T3 in plan but not in height (11 mm); print a three-layer slice at full size, or the
whole core on D40 (diagonal 40.6 mm: too large, so at 0.88x). 1.5 mm channels clear FT-1's powder-clearing threshold but
the 0.9 mm lane walls and the trifurcations are worth testing in 316L (an FT-1 alloy). This part is a binder-jet design:
LPBF is a stand-in.
""",
)
if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(core.val()), HERE, tol=0.03, angtol=0.2)
