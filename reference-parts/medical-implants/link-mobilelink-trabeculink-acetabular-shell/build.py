"""LINK MobileLink TrabecuLink acetabular shell, cluster-hole design (additively manufactured Ti6Al4V per ISO 5832-3,
FDA 510(k) K222066, 2023-04-14).
Reconstruction for issue 579, grade B: the 54 mm OD is a catalog size stated in GUDID (model 183-201/54, a "TrabecuLink
Shell, Cluster Hole" under K222066), and K261009 names the shell sizes as ODs; the TrabecuLink porosity, pore size and
structure depth are stated by LINK. The wall thickness, hole positions and insert seat are estimates.
Plausible: three clustered screw holes in the dome plus a polar hole for the closing screw (K182321 describes the
cluster-hole shell "with closing screws and a polar screw"), a conical clamping band with rim notches for the insert.
Run with the CadQuery env: python ../_lib/runbuild.py <slug>
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "additively manufactured Ti6Al4V (ISO 5832-3) with an integrated TrabecuLink porous surface; cluster-hole and multi-hole patterns; same sizes and interior geometry as the K182321 shells",
    "S2": "the cluster-hole shell has closing screws and a polar screw",
    "S3": "6.5 mm screws (K192559); inserts held by a snap mechanism and conical clamping, with notches at the rim",
    "S4": "shell sizes are ODs ('OD sizes 54-80mm')",
    "S5": "GUDID model 183-201/54, TrabecuLink Shell, Cluster Hole (the modeled size)",
    "S6": "TrabecuLink porosity 70 %, pore size 610-820 um, structure depth up to 1 mm; +/-15 deg screw angulation",
})
d = {
    "od": Dim(54.0, "S5 GUDID model 183-201/54 (stated catalog size; S4 states the sizes as ODs)", "+-0.5"),
    "wall": Dim(4.0, "est.: typical press-fit shell wall, including the porous layer (not published)", "+-1"),
    "porous_layer": Dim(1.0, "S6 (stated: TrabecuLink structure depth up to 1 mm)", "+0/-0.3"),
    "screw_d": Dim(6.5, "S1/S3 (stated: 6.5 mm MobileLink bone screws, K192559)", "exact"),
    "hole_d": Dim(7.5, "est.: clearance for a 6.5 mm screw with the stated +/-15 deg angulation (S6)", "+-0.5"),
    "n_cluster": Dim(3, "est.: three holes in the cluster (the count is not stated)", "+-1", unit="count"),
    "polar_hole_d": Dim(6.0, "est.: threaded polar hole for the closing screw (S2 names a polar screw)", "+-1"),
    "rim_band": Dim(6.0, "est.: conical clamping band for the insert (S3 names conical clamping)", "+-2"),
    "rim_taper": Dim(9.0, "est.: half-angle of the clamping cone", "+-3", unit="deg"),
    "n_notches": Dim(12, "est.: anti-rotation notches at the rim (S3 names rim notches; count not stated)", "+-6", unit="count"),
    "notch_w": Dim(3.0, "est.", "+-1"),
    "notch_d": Dim(1.0, "est.", "+-0.5"),
}
D = {k: float(v.value) for k, v in d.items()}

R, Ri = D["od"] / 2.0, D["od"] / 2.0 - D["wall"]
shape = medlib.acetabular_shell(D["od"], D["wall"], n_holes=0, apex_hole_d=D["polar_hole_d"], rim_band=D["rim_band"],
                                rim_taper_deg=D["rim_taper"], n_scallops=int(D["n_notches"]), scallop_w=D["notch_w"],
                                scallop_d=D["notch_d"])
# the cluster: a triangle of three holes in one quadrant of the dome (polar angle from the pole, azimuth), est.
CLUSTER = [(35.0, 80.0), (35.0, 120.0), (57.0, 100.0)]
for pol, az in CLUSTER[: int(D["n_cluster"])]:
    p, a = math.radians(pol), math.radians(az)
    u = np.array([math.sin(p) * math.cos(a), math.sin(p) * math.sin(a), -math.cos(p)])
    shape = shape.cut(medlib.wp(medlib.cyl_between(u * (Ri - 3), u * (R + 3), D["hole_d"] / 2)))

lat = medlib.Lattice(
    "dodecahedron",
    {"pore_um": (715, "S6: midpoint of the stated 610-820 um"), "porosity_pct": (70, "S6 (stated)"),
     "porous_layer_mm": (1.0, "S6 (stated: structure depth up to 1 mm)")},
    "LINK does not publish the TrabecuLink cell type; a regular dodecahedral cell is a stand-in (est.)",
    coupon={"shape": "cylinder", "dia": 8.0, "height": D["wall"], "base": D["wall"] - D["porous_layer"]},
)
part = Part(
    slug=SLUG,
    name="LINK MobileLink TrabecuLink cluster-hole acetabular shell, 54 mm OD (AM Ti6Al4V, K222066)",
    catalog_id=SLUG, material="Ti-6Al-4V", process="powder bed fusion (AM; process not named in K222066)", grade="B",
    grade_reason="the 54 mm OD is a stated GUDID catalog size (S5, sizes named as ODs in S4) and the porous layer depth, porosity and pore size are stated (S6); wall, holes and insert seat are estimates",
    sources=S, dims=d,
    plausible=["three clustered screw holes and a polar closing-screw hole (S2 names them; positions est.)",
               "conical clamping band and 12 rim notches for the insert (S3 names both; sizes est.)",
               "the 1 mm TrabecuLink layer is drawn solid in the envelope; the lattice coupon carries it"],
    pins_down=["54 mm OD (S5, S4)", "TrabecuLink structure up to 1 mm deep, 70 % porosity, 610-820 um pores (S6)",
               "6.5 mm screws (S1, S3)"],
    still_guessed=["wall thickness", "hole count, positions and diameters", "insert clamping geometry and notch count",
                   "the TrabecuLink cell type"],
    min_wall=0.29, min_hole=0.6, section_axis="y",  # the solved TrabecuLink stand-in strut and the smallest stated pore
    method="Hemispherical shell from the 54 mm OD with an estimated 4 mm wall (medlib.acetabular_shell), a polar hole, a conical clamping band with rim notches, and a cluster of three radial screw holes.",
    print_note="{fit} A full-size polar cap with the cluster holes, laid rim side down, shows the dome and hole pattern; print the lattice coupon (`print/lattice-coupon.stl`) at full scale for the 1 mm TrabecuLink layer on a dense base.",
    section_suggestion="the polar cap with the three cluster holes and the polar hole, cut to fit the D40 plate, at full size",
    role="The cementless acetabular component of a total hip: pressed into the reamed acetabulum and held by bone growing into its TrabecuLink surface, optionally with screws through the cluster holes; it carries the MobileLink polyethylene or dual mobility insert that the femoral head articulates in.",
    view=(1, -1, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
