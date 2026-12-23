"""Type One Energy: 3D-printed stainless-steel support plates for a demonstration non-planar HTS stellarator coil
(ARPA-E DE-AR0001287). The final report (S3) shows two D-shaped ring plates (fig. 3.4), printed by wire DED in two
pieces each, welded and machined, clamping a 1.5-turn coil of 2.8 m of VIPER cable with bend radii down to 10 cm.
Grade D: size, warp, section and grooves are estimates sized from the cable length. Run with the CadQuery env:
python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Stellarator magnets using high temperature superconductors and advanced manufacturing (APS DPP 2022, JM09.10)",
           "Type One Energy and partners", "2022", "https://meetings-archive.aps.org/dpp/2022/jm09/10/",
           "copyrighted, cited only (read via search summary)", "printed non-planar stainless radial plates for a "
           "demonstration HTS coil"),
    Source("S2", "High temperature superconductor and 3D additive manufacturing for non-planar stellarator coils (APS DPP "
           "2020, CO08.10)", "Type One Energy and partners", "2020", "https://meetings-archive.aps.org/dpp/2020/co08/10/",
           "copyrighted, cited only (read via search summary)", "approach"),
    Source("S3", "Demonstration High Temperature Superconducting Non-Planar Stellarator Magnet with Advanced Manufactured "
           "Assemblies (final technical report, ARPA-E DE-AR0001287)", "Type One Energy Group with UW-Madison, MIT PSFC "
           "and CFS", "2025-05-02", "https://www.osti.gov/biblio/2565718", "US government-funded report (OSTI), cited only",
           "fig. 3.4: CAD of the two plates with the MINOAN coil, the four printed pieces, the finished plates; sec. 3.3: "
           "WAAM / laser-beam hot-wire DED, twelve M6x1 threads, +0.25 mm; MINOAN 1.5 turns, 2.8 m, Ic 2150 A at 77 K"),
]
d = {
    "cable_len": Dim(2800.0, "S3: MINOAN coil wound from 2.8 m of VIPER cable in 1.5 turns", "+-0"),
    "bend_r": Dim(100.0, "S3: bend radii as tight as 10 cm", "+-0"),
    "loop_len": Dim(1600.0, "est.: centerline length of one turn, (2.8 m - ~0.4 m of leads) / 1.5 turns", "+-250"),
    "half_h": Dim(300.0, "est.: half height of the D, set with half_w so one turn is about 1.6 m (S3 fig. 3.4 shape)", "+-80"),
    "half_w": Dim(260.0, "est.: depth of the D's curved side beyond the corner bends (S3 fig. 3.4 proportions)", "+-80"),
    "warp": Dim(40.0, "est.: out-of-plane amplitude of the non-planar loop (two waves per turn)", "+-30"),
    "ring_w": Dim(80.0, "est.: width of each plate's ring (S3 fig. 3.4b proportions)", "+-25"),
    "plate_t": Dim(25.0, "est.: thickness of each plate", "+-10"),
    "gap": Dim(0.5, "est.: gap between the plates once clamped", "+-0.5"),
    "groove_w": Dim(12.5, "est.: groove for a ~12 mm VIPER cable (S3 mentions an 11-mm-diameter fallback design)", "+-2"),
    "groove_d": Dim(6.5, "est.: groove depth in each plate (half the cable, plus clearance)", "+-2"),
    "groove_sp": Dim(16.0, "est.: spacing of the two grooves (1.5 turns put two passes side by side)", "+-4"),
    "n_holes": Dim(12, "S3: twelve M6x1 threads in the bottom plate, holes in the top plate", "+-0", unit="count"),
    "tap_d": Dim(5.0, "M6x1 tap drill (threads drawn plain)", "+-0"),
    "clear_d": Dim(6.4, "M6 clearance hole in the top plate", "+-0.2"),
}
import math  # noqa: E402

import numpy as np  # noqa: E402

r, a, b = d["bend_r"].value, d["half_w"].value, d["half_h"].value


def d_path(n=4000):
    """Centerline of the D (straight side on x = 0, corner bends of radius r, half-ellipse on the far side), dense."""
    pts = [(0.0, y) for y in np.linspace(-(b - r), b - r, 200)]
    pts += [(r + r * math.cos(t), (b - r) + r * math.sin(t)) for t in np.linspace(math.pi, math.pi / 2, 100)[1:]]
    pts += [(r + a * math.cos(t), b * math.sin(t)) for t in np.linspace(math.pi / 2, -math.pi / 2, 600)[1:]]
    pts += [(r + r * math.cos(t), -(b - r) + r * math.sin(t)) for t in np.linspace(-math.pi / 2, -math.pi, 100)[1:-1]]
    P = np.array(pts)
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1))]
    s_tot = seg[-1]
    s_new = np.linspace(0, s_tot, n, endpoint=False)
    x = np.interp(s_new, seg, np.r_[P[:, 0], P[0, 0]]); y = np.interp(s_new, seg, np.r_[P[:, 1], P[0, 1]])
    z = d["warp"].value * np.sin(2 * 2 * math.pi * s_new / s_tot)
    return np.c_[x, y, z], s_tot


PATH, LOOP = d_path()


def frame(i):
    p = PATH[i % len(PATH)]
    t = PATH[(i + 1) % len(PATH)] - PATH[(i - 1) % len(PATH)]
    t /= np.linalg.norm(t)
    nrm = np.cross(t, [0, 0, 1.0]); nrm /= np.linalg.norm(nrm)
    bi = np.cross(nrm, t)
    if bi[2] < 0:
        nrm, bi = -nrm, -bi
    return p, nrm, bi


W2, T, G = d["ring_w"].value / 2, d["plate_t"].value, d["gap"].value
gw, gd, gs = d["groove_w"].value, d["groove_d"].value, d["groove_sp"].value


def profile(upper):
    """Plate cross-section (u across the ring, v up), grooves on the face that meets the other plate."""
    g1, g2 = gs / 2 - gw / 2, gs / 2 + gw / 2
    lo = [(-W2, -T), (W2, -T), (W2, 0), (g2, 0), (g2, -gd), (g1, -gd), (g1, 0), (-g1, 0), (-g1, -gd), (-g2, -gd),
          (-g2, 0), (-W2, 0)]
    return [(u, G - v) for u, v in reversed(lo)] if upper else lo


def section(i, upper):
    p, nrm, bi = frame(i)
    return cq.Wire.makePolygon([cq.Vector(*(p + u * nrm + v * bi)) for u, v in profile(upper)], close=True)


NS = 96
idx = [int(k * len(PATH) / NS) for k in range(NS)]


def plate(upper):
    h = NS // 2  # two half lofts fused, so the closed loop has no coincident end caps
    first = cq.Solid.makeLoft([section(i, upper) for i in idx[:h + 1]], ruled=True)
    second = cq.Solid.makeLoft([section(i, upper) for i in idx[h:]] + [section(0, upper)], ruled=True)
    return first.fuse(second).clean()


# holes on the outer land, normal to the plates; plain Shape booleans (no Workplane parent chain kept in memory)
taps, clears = [], []
for k in range(int(d["n_holes"].value)):
    p, nrm, bi = frame(int((k + 0.5) * len(PATH) / d["n_holes"].value))
    c = p + ((W2 + gs / 2 + gw / 2) / 2) * nrm  # middle of the outer land
    taps.append(cq.Solid.makeCylinder(d["tap_d"].value / 2, T + 2, cq.Vector(*(c - (T + 1) * bi)), cq.Vector(*bi)))
    clears.append(cq.Solid.makeCylinder(d["clear_d"].value / 2, T + 2, cq.Vector(*(c - 1 * bi)), cq.Vector(*bi)))
lower = plate(False).cut(*taps)
upper = plate(True).cut(*clears)
body = cq.Workplane().add(cq.Compound.makeCompound([lower, upper]))
del taps, clears
part = Part(
    slug="type-one-hts-stellarator-coil-printed-radial-plates",
    name="Type One Energy printed stainless support plates (top and bottom) for a non-planar HTS stellarator coil",
    catalog_id="type-one-hts-stellarator-coil-printed-radial-plates", material="316L",
    process="Wire DED (WAAM / laser-beam hot-wire), two pieces per plate, welded and machined",
    grade="D", grade_reason="S3 gives the plates' role, process, the 2.8 m cable in 1.5 turns, the 10 cm bend radius, the "
                            "twelve M6 threads and the tolerances, and shows the D-shaped ring plates in fig. 3.4; the "
                            "overall size, warp, section and grooves are estimates.",
    sources=S, dims=d,
    plausible=["the D outline and its size", "the out-of-plane warp", "the ring section and the two grooves",
               "where the twelve holes sit"],
    pins_down=["two printed stainless plates clamp a 1.5-turn coil of 2.8 m of VIPER cable (S3)",
               "bend radii as tight as 10 cm (S3)", "twelve M6x1 threads in the bottom plate, holes in the top (S3)",
               "plates within +0.25 mm, coil position within +1 mm (S3)"],
    still_guessed=["the overall size and non-planar shape", "the plate section, groove size and spacing"],
    min_wall=gs - gw, min_hole=d["tap_d"].value, section_axis="y", section_at=0.0,
    method="Two D-shaped ring plates (straight side, 10 cm corner bends, half-ellipse far side) swept along a non-planar "
           "loop as ruled lofts through 96 sections, each with two grooves on the face that meets the other plate, and "
           "twelve holes on the outer land. The loop length is set so one turn is about 1.6 m of cable.",
    print_note="About 440 x 680 x 140 mm, far beyond FT-1. The features to test are the two cable grooves and the 3.5 mm "
               "land between them: an 11 mm slab across one plate's ring fits T3 at full size.",
    section_suggestion="an 11 mm slab across one plate's ring (both grooves), full size",
    role="Structural plate that holds and positions the superconducting tape of a stellarator coil.",
    view=(1, -1.3, 1.0),
)
finish(part, body, HERE)
