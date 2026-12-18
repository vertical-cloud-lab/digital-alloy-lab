"""Zimmer Biomet TiTHON Staple with OsseoTi Technology, 20 mm bridge with 15 mm legs (Ti-6Al-4V, OsseoTi porous
construct; FDA 510(k) K151615).
Reconstruction for issue 579 (grade B): the 510(k) summary (S1) states the bridge widths (15, 20, 25 mm) and leg lengths
(7, 10, 15, 20 mm); the middle 20 mm bridge with 15 mm legs is modeled. S1 does not say which part of the staple is
porous; the upper half of each leg is drawn as a thicker porous OsseoTi sleeve (est.) over a solid core, where it
meets bone below the cortex. The bridge and leg sections are estimates. OsseoTi is represented by a stochastic
(Voronoi) unit cell solved to the maker's general OsseoTi pore size and porosity (S2), which are not TiTHON specific.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "510(k) summary: bridge widths 15, 20, 25 mm and leg lengths 7, 10, 15, 20 mm; Ti-6Al-4V OsseoTi construct",
    "S2": "OsseoTi in general: 3D printed with solid and porous regions; pore size and porosity"})
d = {
    "bridge": Dim(20.0, "S1 (stated widths 15, 20, 25 mm); taken as the bridge's overall length", "exact"),
    "leg_len": Dim(15.0, "S1 (stated leg lengths 7, 10, 15, 20 mm); from the bridge underside to the tip", "exact"),
    "bridge_h": Dim(2.5, "est.: bridge height (research hints)", "+-0.8"),
    "bridge_w": Dim(3.0, "est.: bridge depth front to back", "+-1"),
    "leg_d": Dim(2.0, "est.: solid leg diameter (research hints)", "+-0.5"),
    "sleeve_d": Dim(2.8, "est.: diameter over the porous OsseoTi sleeve", "+-0.5"),
    "sleeve_len": Dim(7.0, "est.: porous sleeve length below the bridge (location not published)", "+-3"),
    "tip_len": Dim(2.5, "est.: conical tip", "+-1"),
}
D = {k: float(v.value) for k, v in d.items()}
B, hb, wb = D["bridge"], D["bridge_h"], D["bridge_w"]
xl = B / 2 - D["sleeve_d"] / 2 - 0.1  # leg axes
shape = cq.Workplane("XY").box(B, wb, hb, centered=(True, True, False)).edges("|Y").fillet(0.8)
for x in (-xl, xl):
    # the leg length runs from the bridge underside (z = 0) to the tip
    core = cq.Workplane("XY").circle(D["leg_d"] / 2).extrude(-(D["leg_len"] - D["tip_len"] + 0.31)).translate((x, 0, 0.3))
    tip = cq.Solid.makeCone(D["leg_d"] / 2, 0.35, D["tip_len"], cq.Vector(x, 0, -(D["leg_len"] - D["tip_len"])),
                            cq.Vector(0, 0, -1))
    sleeve = cq.Workplane("XY").circle(D["sleeve_d"] / 2).extrude(-D["sleeve_len"]).translate((x, 0, 0.3))
    shape = shape.union(core).union(medlib.wp(tip)).union(sleeve)
lat = medlib.Lattice(
    "voronoi",
    {"pore_um": (475, "S2 (OsseoTi in general, average pore size; not TiTHON specific)"),
     "porosity_pct": (70, "S2 (OsseoTi in general; not TiTHON specific)")},
    "OsseoTi is a stochastic structure from CT-derived trabecular geometry (S2); a periodic Voronoi foam stands in")
part = Part(
    slug=SLUG, name="Zimmer Biomet TiTHON staple with OsseoTi, 20 mm bridge, 15 mm legs (AM Ti-6Al-4V)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="additive manufacturing (OsseoTi; process not named in S1)",
    grade="B",
    grade_reason="bridge width and leg length are stated sizes (S1); the sections and the porous region's location "
                 "are estimates",
    sources=S, dims=d,
    plausible=["round legs with conical tips", "bridge section", "porous sleeves on the upper legs",
               "the porous region is drawn solid in the envelope; see the lattice section"],
    pins_down=["20 mm bridge, 15 mm legs (S1)", "OsseoTi pore size and porosity for OsseoTi in general (S2)"],
    still_guessed=["which part is porous", "bridge and leg sections", "whether 20 mm is the overall bridge length or "
                   "the leg spacing"],
    min_wall=0.3, min_hole=0.4, section_axis="y",
    method="Bridge box with rounded ends; each leg a cylinder with a conical tip and a thicker sleeve (the porous "
           "region) under the bridge.",
    print_note="{fit} Print the whole staple lying on its side, with both legs flat on the plate, and the lattice "
               "coupon beside it.",
    section_suggestion="The whole staple, lying on its side.",
    role="Bridges a small-bone fusion or osteotomy in the hand or foot: its two legs are driven into the bone on either "
         "side of the joint or cut and the bridge holds them together while the bone grows into the porous section.",
    view=(1, -1.6, 0.6),
)
medlib.finish_implant(part, shape, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
