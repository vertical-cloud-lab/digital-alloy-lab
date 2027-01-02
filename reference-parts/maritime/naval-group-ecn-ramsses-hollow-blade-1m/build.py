"""Hollow propeller blade demonstrator No. 1 (1/3 scale, about 1 m high, 6-dof robot) for a 7.5 m container-ship propeller; Naval Group and Ecole Centrale de Nantes (EU H2020 RAMSSES), WAAM in duplex stainless steel filler G 22 9 3 NL.
Grade D: the sources give the blade height (about 1 m), the scale (one third of a 7.5 m container-ship propeller), the process and the
design wall thickness (115 mm at the root, 30 mm at 0.7R, minimum 10 mm, 20 mm near the tip, at full scale), but no
drawing with dimensions; the blade is generated as a Wageningen-B-like blade of the scaled propeller on a flat-plate root and
hollowed with an inner cavity of that wall. Issue 574. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish, volume_mm3  # noqa: E402

# ---- hollow blade helpers (local to this part) ----
from marine_shapes import _section_wire, _interp, B_SERIES_CHORD, KA_TYPE_CHORD, blade_loft  # noqa: E402


def cavity_loft(D, Z, r0, r1, wall_fn, edge_fn, pitch_ratio, bar, skew_deg, t_root, t_tip, chord="b-series", rake_deg=0.0, r_hub=0.0):
    """Internal cavity of a blade made by blade_loft(D, Z, ...): same stations, sections inset by wall_fn(s) on the face
    and back and by edge_fn(s) at the leading and trailing edges; planar caps at r0 and r1 (radii, mm)."""
    R = D / 2.0
    P = pitch_ratio * D
    table = KA_TYPE_CHORD if chord == "ka" else B_SERIES_CHORD
    stations = [r0 / R] + [x for x in (0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95) if r0 / R + 0.04 < x < r1 / R - 0.04] + [r1 / R]
    wires = []
    for i, s in enumerate(stations):
        r = s * R
        k = _interp(table, max(s, 0.2))
        c = max(k * D * bar / Z, 0.22 * 2.187 * D * bar / Z)
        frac = (max(s, 0.2) - 0.2) / 0.8
        t = t_root + (t_tip - t_root) * frac
        phi = math.atan2(P, 2 * math.pi * r)
        skew = math.radians(skew_deg) * frac ** 2
        y_shift = r * skew
        x_shift = -math.tan(math.radians(rake_deg)) * (r - r_hub)
        w, e = wall_fn(s), edge_fn(s)
        t2 = max(t - 2 * w, 0.1 * t)
        w = (t - t2) / 2
        c2 = c - 2 * e
        xs = x_shift + w * math.cos(phi)
        ys = y_shift - w * math.sin(phi)
        planar = i in (0, len(stations) - 1)
        wires.append(_section_wire(r, c2, t2, phi, ys, xs, wrap=not planar, z_plane=None))
    return cq.Solid.makeLoft(wires, False)


S = [
    Source("S1", "Hollow propeller blade by WAAM, Naval Group and Centrale Nantes (RAMSSES)", "Centrale Nantes / GeM; Naval Group Research; J. Laser Manuf. Process. 2021",
           "2021", "https://arxiv.org/abs/2609.17104", "copyrighted, cited only",
           "Fig. 1 monobloc propeller with hollow blades, 7.5 m diameter; WAAM in one setup on an 8-dof cell; the 1 m blade is built with a 6-dof robot and the blade tilted after a third of its span"),
    Source("S2", "Design of hollow propeller blades (SIREHNA, Naval Group)", "SIREHNA; Naval Group, Smart Ship Technology / SMP 2019",
           "2019-05", "https://zenodo.org/records/2635190/files/paperSMP19_final.pdf", "copyrighted, cited only",
           "hollow-blade design rules at full scale: wall 115 mm at the root, 30 mm at 0.7R, minimum 10 mm, 20 mm near the tip; KCS reference propeller (5 blades, P/D about 1, EAR 0.8); Fig. 7 hollow blade on a flat-plate root"),
    Source("S3", "Naval Group and Centrale Nantes print the world's first hollow propeller blade", "Ecole Centrale de Nantes", "2019-04-15",
           "https://research.ec-nantes.fr/en/reinvent-engineering/naval-group-and-centrale-nantes-print-the-worlds-first-hollow-propeller-blade", "copyrighted, cited only",
           "demonstrator at 1/3 scale, about 1 m high, about 300 kg (blade No. 1)"),
]
SCALE = 1/3  # model scale of the 7.5 m propeller
d = {
    "D_full": Dim(7500.0, "S1 Fig. 1: 7.5 m diameter container-ship propeller (S2 uses a 7.9 m KCS)", "+-5 %"),
    "scale": Dim(SCALE, "S1/S3: one-third scale; 7500/3 = 2500 mm propeller", "stated"),
    "D": Dim(7500.0 * SCALE, "D_full x scale", "+-5 %"),
    "blades": Dim(5, "S2: KCS propeller has 5 blades", "stated", unit="count"),
    "height": Dim(1000.0, "S3: about 1 m high (our model: 0.985R - 0.2R = about 0.98 m)", "+-5 %"),
    "pitch_ratio": Dim(0.997, "est.: KCS reference propeller P/D (S2 names the KCS but not its pitch in the row)", "+-0.1"),
    "bar": Dim(0.8, "est.: KCS expanded area ratio 0.8", "+-0.1"),
    "skew": Dim(10.0, "est.: moderate skew of a container-ship propeller", "+-8", unit="deg"),
    "wall_root": Dim(115.0 * SCALE, "S2: design wall 115 mm at the root at full scale, scaled", "+-30 %"),
    "wall_07": Dim(30.0 * SCALE, "S2: 30 mm at 0.7R at full scale, scaled", "+-30 %"),
    "wall_tip": Dim(20.0 * SCALE, "S2: 20 mm near the tip at full scale, scaled (minimum 10 mm)", "+-30 %"),
    "plate_t": Dim(30.0, "S2 Fig. 7 shows a flat-plate root; thickness est.", "+-40 %"),
}
v = lambda k: float(d[k].value)
D, Z = v("D"), int(d["blades"].value)
R = D / 2
r_root = 0.2 * R
t_root, t_tip = 0.035 * D * 1.1, 0.004 * D
blade = cq.Workplane("XY").add(blade_loft(D, Z, r_root, v("pitch_ratio"), v("bar"), v("skew"), 0.0, t_root, t_tip))
bb = blade.val().BoundingBox()
# flat-plate root (S2 Fig. 7): a thick plate under the blade root, sized from the root section
slab = blade.intersect(cq.Workplane("XY").add(cq.Solid.makeBox(4 * D, 4 * D, 2.0, cq.Vector(-2 * D, -2 * D, r_root + 0.5))))
sb = slab.val().BoundingBox()
pw, pd, pt = (sb.xlen + 60.0 * SCALE * 3), (sb.ylen + 60.0 * SCALE * 3), v("plate_t")
cx, cy = (sb.xmin + sb.xmax) / 2, (sb.ymin + sb.ymax) / 2
plate = cq.Workplane("XY").workplane(offset=r_root - pt).center(cx, cy).rect(pw, pd).extrude(pt + 1.0).edges("|Z").fillet(min(pw, pd) * 0.12)
wall = lambda s: _interp([(0.2, v("wall_root")), (0.7, v("wall_07")), (0.9, v("wall_tip")), (1.0, v("wall_tip"))], s)
edge = lambda s: 0.5 * wall(s) + 0.03 * D
cav = cavity_loft(D, Z, r_root + 0.12 * R, 0.92 * R, wall, edge, v("pitch_ratio"), v("bar"), v("skew"), t_root, t_tip)
solid_blade = blade.union(plate)
body = solid_blade.cut(cq.Workplane("XY").add(cav))
SHAPE = cq.Workplane("XY").add(body.val())
V_cav = volume_mm3(cav) / 1e6  # dm3

part = Part(
    slug="naval-group-ecn-ramsses-hollow-blade-1m", sources=S, dims=d,
    name="Hollow propeller blade demonstrator No. 1 (1/3 scale, 1 m high), WAAM duplex stainless steel (Naval Group, Centrale Nantes, RAMSSES)",
    catalog_id="naval-group-ecn-ramsses-hollow-blade-1m",
    material="Duplex 2205",
    process="WAAM (wire-arc DED), duplex stainless filler G 22 9 3 NL, 1 m blade",
    grade="D",
    grade_reason="S1-S3 give the blade height, scale, process, filler and the design wall thickness at full scale, but no drawing with dimensions; the "
                 "outline is a Wageningen-B-like blade of the scaled 7.5 m propeller (5 blades, EAR 0.8), so the form class is right and the section details are guessed.",
    plausible=["the blade's chord, thickness, skew and pitch (a B-series-like blade, not Naval Group's design)", "a closed internal cavity of the stated wall thickness, with edge thickening",
               "flat root plate size and thickness", "Duplex 2205 as the closest density (filler G 22 9 3 NL is a 22Cr 9Ni 3Mo duplex)"],
    pins_down=["a hollow blade, about 1 m high, the one third of a 7.5 m container-ship propeller (S1, S3)", "WAAM with a duplex stainless filler; blade built on a flat plate in one setup (S1, S2)",
               "wall 115 mm at the root to 30 mm at 0.7R and 20 mm near the tip at full scale, minimum 10 mm (S2)"],
    still_guessed=["blade outline, pitch, skew and section thickness", "cavity shape (assumed centered, rounded edges)", "how the cavity opens at the root"],
    min_wall=10.0 * SCALE * 3, min_hole=40.0,
    section_axis="x", section_at=None, view=(1.0, -1.0, 0.6),
    role="Proof-of-concept blade for a monobloc propeller with hollow blades, lighter and quieter than a solid cast one; here printed as one blade (S1, S3).",
    method=f"blade_loft from the shared library gives the outer surface (D {D:.0f} mm, 5 blades, root at 0.2R so the span is about about 1 m, as in S1/S3). "
           f"A cavity is lofted through the same stations, inset by the S2 wall rule (115 mm root, 30 mm at 0.7R, 20 mm tip at full scale, here scaled by {SCALE:.3g}) on both faces and by "
           f"a larger amount at the edges, then cut from the blade and a flat root plate. Cavity volume about {V_cav:.0f} dm3.",
    section_suggestion="a full-size 11 mm tangential slice through the blade wall at 0.7R (about 100 x 40 mm) fits T3 and tests the 3-10 mm wall and edge",
    print_note="The blade is about about 1 m high; it does not fit FT-1. Print a section at 0.7R: the wall there is about 10 mm and the cavity fills the middle, "
               "showing how thin hollow walls print. Mass reduction from hollowing is S1's 34% (blade No. 1).",
    notes="The blade is stated at about 300 kg with 34 % less mass than solid (S1); compare with the model's mass in part.yaml. The model's cavity is closed; the real blades presumably open at the root plate to drain powder or for inspection (not stated).",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=1.0, angtol=0.3)
