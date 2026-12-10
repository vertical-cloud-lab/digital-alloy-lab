"""GPU DEM (Chrono DEM-Engine) for the doser line (issue #347): the cases the 4-vCPU runner can't hold.

Written for BYU's ORC L40S nodes (see README.md here). NOT yet run: the GitHub runner has no GPU, and DEM-Engine has no
CPU backend (powder-doser's sim/dem/engines/gpu_engines_on_cpu.md). Start every case with --smoke, which runs 1 % of it.

Cases
  strip     real-size AlSi10Mg (20-63 um, three bins) in a 4 mm wide strip, the WHOLE 112 mm FT-1T3 stroke: the cord
            pushes the heap the line gives one 4 mm stretch of the blade (13.1 mg/mm x 4 mm at D 1.3) over a rough
            substrate at the layer's gap. Answers what the runner's 4.5 mm strips can't: does the heap last to the far
            end, and how do packing and thickness change along the stroke as it shrinks? ~0.9 M particles.
  push4     the plate-scale heap push (heap_push.py) at a coarse-graining of 4 instead of 11: the line's own profile
            (line_figures.py's out/dem/<case>_profile.npz) pushed 120 mm at 40 mm/s by the 57 mm cord. Checks the lateral mixing the
            plate map uses against particle size. ~0.25 M parcels.
  doser4    the micro line tube (10 mm bore, 2-start) at CG 4, pre-filled over 6 turns, spinning at 120 rpm while
            it traverses a fixed deck at 20 mm/s (13.1 mg/mm at the 133 mg/rev the runner's CG-11 twin gives once
            the funnel has filled): the line's mass per mm, CV and pulses at 2.75x finer parcels. ~0.2 M parcels.

Contact model: Hertz-Mindlin with rolling resistance (DEM-Engine's default model, "Crr"), no cohesion (the runner's
line cases are dry too; DEM-Engine needs a custom force-model string for SJKR-type cohesion). E is softened to 10 MPa
here (the runner used 0.2-0.5 MPa); dt is 0.15 x the Rayleigh time of the smallest particle.

    python deme_doser.py strip --gap-um 80 --out ~/dal_hpc/doser-line/strip_g80 [--smoke]
    python deme_doser.py push4 --profile line_profile.npz --out ~/dal_hpc/doser-line/push4
    python deme_doser.py doser4 --out ~/dal_hpc/doser-line/doser4
"""
import argparse
import json
import math
import os
import time

import numpy as np

RHO = 2680.0
NU = 0.3
E_GPU = 1.0e7
D50, SIG = 36.0e-6, 0.36
EDGES = (20e-6, 30e-6, 43e-6, 63e-6)


def psd_bins():
    from math import erf, log, sqrt
    phi = lambda z: 0.5 * (1 + erf(z / sqrt(2)))  # noqa: E731
    fr, dm = [], []
    for lo, hi in zip(EDGES[:-1], EDGES[1:]):
        d = np.linspace(lo, hi, 401)
        w = np.exp(-0.5 * (np.log(d / D50) / SIG) ** 2) / d
        fr.append(phi(log(hi / D50) / SIG) - phi(log(lo / D50) / SIG))
        dm.append(float((w * d ** 3).sum() / (w * d ** 2).sum()))
    fr = np.array(fr) / sum(fr)
    return fr, np.array(dm)


def rayleigh(r, E):
    G = E / (2 * (1 + NU))
    return math.pi * r * math.sqrt(RHO / G) / (0.1631 * NU + 0.8766)


def write_obj_cylinder_y(path, x0, z0, r, ylo, yhi, n=48):
    """Ø2r cylinder along y as a Wavefront OBJ (meters), for the cord."""
    th = np.linspace(0, 2 * np.pi, n, endpoint=False)
    with open(path, "w") as f:
        for y in (ylo, yhi):
            for t in th:
                f.write(f"v {x0 + r * math.cos(t):.7e} {y:.7e} {z0 + r * math.sin(t):.7e}\n")
        f.write(f"v {x0:.7e} {ylo:.7e} {z0:.7e}\nv {x0:.7e} {yhi:.7e} {z0:.7e}\n")
        c0, c1 = 2 * n + 1, 2 * n + 2
        for i in range(n):
            a, b = i + 1, (i + 1) % n + 1
            f.write(f"f {a} {b} {b + n}\nf {a} {b + n} {a + n}\n")
            f.write(f"f {c0} {b} {a}\nf {c1} {a + n} {b + n}\n")


def solver_common(DEME, out, dt):
    S = DEME.DEMSolver()
    S.SetVerbosity("INFO")
    S.SetOutputFormat("CSV")
    S.SetOutputContent(["ABSV"])
    S.SetMeshOutputFormat("VTK")
    S.SetGravitationalAcceleration([0, 0, -9.81])
    S.SetInitTimeStep(dt)
    S.SetCDUpdateFreq(15)
    os.makedirs(out, exist_ok=True)
    return S


def sample_box(DEME, center, half, spacing):
    smp = DEME.HCPSampler(spacing)
    return smp.SampleBox(list(center), list(half))


def run_frames(S, out, t_total, n_frames, tag):
    dtf = t_total / n_frames
    t0 = time.time()
    for k in range(n_frames + 1):
        S.WriteSphereFile(os.path.join(out, f"{tag}_{k:04d}.csv"))
        if k < n_frames:
            S.DoDynamics(dtf)
    return time.time() - t0


def strip(a, DEME):
    """Real size, 4 mm wide (frictionless side walls), 112 mm stroke of the cord at v over a rough substrate."""
    fr, d = psd_bins()
    r = d / 2
    W = 4.0e-3
    stroke = (0.004 if a.smoke else 0.112)
    gap = a.gap_um * 1e-6
    mg_per_mm = a.mg_per_mm
    heap_mass = mg_per_mm * 1e-6 * W * 1e3                      # kg: the line's mass over this 4 mm of blade
    if a.smoke:
        heap_mass *= stroke / 0.112
    dt = 0.15 * rayleigh(r.min(), E_GPU)
    S = solver_common(DEME, a.out, dt)
    mp = S.LoadMaterial({"E": E_GPU, "nu": NU, "CoR": 0.6, "mu": 0.5, "Crr": 0.1})
    mc = S.LoadMaterial({"E": E_GPU, "nu": 0.49, "CoR": 0.3, "mu": 0.8, "Crr": 0.1})     # silicone cord
    L = stroke + 0.02
    S.InstructBoxDomainDimension((-0.006, L), (0.0, W), (-0.0002, 0.006))
    S.AddBCPlane([0, 0, 0], [0, 0, 1], mp)                     # the last layer (smooth; bumps below)
    S.AddBCPlane([0, 0, 0], [0, 1, 0], S.LoadMaterial({"E": E_GPU, "nu": NU, "CoR": 0.6, "mu": 0.0, "Crr": 0.0}))
    S.AddBCPlane([0, W, 0], [0, -1, 0], S.LoadMaterial({"E": E_GPU, "nu": NU, "CoR": 0.6, "mu": 0.0, "Crr": 0.0}))
    # fixed 30 um bumps at 35 % cover, as dem_spread.py's substrate
    rng = np.random.default_rng(1)
    nb = int(0.35 * L * W / (math.pi * (13.2e-6) ** 2))
    bump_t = S.LoadSphereType(RHO * 4 / 3 * math.pi * 15e-6 ** 3, 15e-6, mp)
    bxyz = np.stack([rng.uniform(-0.004, L, nb), rng.uniform(0, W, nb), np.full(nb, -5e-6)], -1)
    bumps = S.AddClumps(bump_t, bxyz.tolist())
    bumps.SetFamily(1)
    S.SetFamilyFixed(1)
    S.DisableContactBetweenFamilies(1, 1)
    # the heap in front of the cord: loose HCP fill of the three sizes, as many layers as the mass needs
    types = [S.LoadSphereType(RHO * 4 / 3 * math.pi * ri ** 3, ri, mp) for ri in r]
    spacing = 2.05 * r.max()
    vol_each = 4 / 3 * math.pi * (r ** 3)
    n_total = int(heap_mass / RHO / np.sum(fr * 1.0) / np.average(vol_each, weights=fr / vol_each))
    hx = 1.5e-3
    hz = max(0.6e-3, n_total * spacing ** 3 / 0.74 / (2 * hx * W) / 2)
    xyz = np.array(sample_box(DEME, (0.0035, W / 2, gap + hz + 0.1e-3), (hx, W / 2 - spacing, hz), spacing))
    xyz = xyz[:n_total]
    pn = fr / vol_each
    pn /= pn.sum()
    pick = rng.choice(3, size=len(xyz), p=pn)
    for k in range(3):
        S.AddClumps(types[k], xyz[pick == k].tolist())
    write_obj_cylinder_y(os.path.join(a.out, "cord.obj"), 0.0005, gap + 1.5e-3, 1.5e-3, -0.0005, W + 0.0005)
    cord = S.AddWavefrontMeshObject(os.path.join(a.out, "cord.obj"), mc)
    cord.SetFamily(10)
    S.SetFamilyFixed(10)
    S.Initialize()
    S.DoDynamics(0.01)                                          # settle
    S.ChangeFamily(10, 11)
    S.SetFamilyPrescribedLinVel(11, str(a.v * 1e-3), "0", "0")
    wall = run_frames(S, a.out, stroke / (a.v * 1e-3), 40, "strip")
    json.dump(dict(case="strip", gap_um=a.gap_um, v_mm_s=a.v, mg_per_mm=mg_per_mm, n_particles=int(len(xyz)),
                   dt=dt, wall_s=wall, smoke=a.smoke), open(os.path.join(a.out, "meta.json"), "w"), indent=1)


def push4(a, DEME):
    """Coarse-grained (CG 4) heap push of a measured line profile over the 112 mm stroke, gap 0."""
    fr, d = psd_bins()
    cg = 4.0
    r = d * cg / 2
    z = np.load(a.profile)
    if "y_mm" in z:                                              # line_figures.py's <case>_profile.npz (1 mm bins)
        yc, mg = z["y_mm"], z["mg_per_mm"]
    else:                                                        # a raw line_profile.npz from a doser_dem.py work dir
        e, mg = z["edges"], z["mg"]
        yc = 0.5 * (e[:-1] + e[1:])
    yc = yc - 0.5 * (yc[mg > 0.3 * mg.max()].min() + yc[mg > 0.3 * mg.max()].max())
    stroke = 0.006 if a.smoke else 0.120     # the line at x -62 to the overflow slot at +58, as heap_push.py
    dt = 0.15 * rayleigh(r.min(), E_GPU)
    S = solver_common(DEME, a.out, dt)
    mp = S.LoadMaterial({"E": E_GPU, "nu": NU, "CoR": 0.6, "mu": 0.5, "Crr": 0.1})
    mc = S.LoadMaterial({"E": E_GPU, "nu": 0.49, "CoR": 0.3, "mu": 0.8, "Crr": 0.1})
    S.InstructBoxDomainDimension((-0.01, stroke + 0.03), (-0.048, 0.048), (-0.0005, 0.012))
    S.AddBCPlane([0, 0, 0], [0, 0, 1], mp)
    types = [S.LoadSphereType(RHO * 4 / 3 * math.pi * ri ** 3, ri, mp) for ri in r]
    vol_each = 4 / 3 * math.pi * r ** 3
    pn = fr / vol_each
    pn /= pn.sum()
    m_avg = RHO * float(np.sum(pn * vol_each))
    rng = np.random.default_rng(2)
    pts, kinds = [], []
    for y, m in zip(yc, mg):                                     # 1 mm bins of the measured line
        n = int(round(m * 1e-6 / m_avg))
        for _ in range(n):
            h = rng.triangular(0, 0, 1) * 2.5e-3
            x = rng.uniform(-1, 1) * (2.5e-3 - h) * 1.6
            pts.append((x, y * 1e-3 + rng.uniform(-0.5e-3, 0.5e-3), h + r.max()))
            kinds.append(rng.choice(3, p=pn))
    pts, kinds = np.array(pts), np.array(kinds)
    for k in range(3):
        S.AddClumps(types[k], pts[kinds == k].tolist())
    write_obj_cylinder_y(os.path.join(a.out, "cord.obj"), -0.0065, 1.5e-3, 1.5e-3, -0.0285, 0.0285)
    cord = S.AddWavefrontMeshObject(os.path.join(a.out, "cord.obj"), mc)
    cord.SetFamily(10)
    S.SetFamilyFixed(10)
    S.Initialize()
    S.DoDynamics(0.05)
    S.ChangeFamily(10, 11)
    S.SetFamilyPrescribedLinVel(11, str(a.v * 1e-3), "0", "0")
    wall = run_frames(S, a.out, stroke / (a.v * 1e-3), 24, "push")
    json.dump(dict(case="push4", n_particles=len(pts), cg=cg, dt=dt, wall_s=wall, smoke=a.smoke),
              open(os.path.join(a.out, "meta.json"), "w"), indent=1)


def doser4(a, DEME):
    """The micro line tube at CG 4: needs the tube's OBJ, written from the runner's generator (see README)."""
    fr, d = psd_bins()
    cg = 4.0
    r = d * cg / 2
    dt = 0.15 * rayleigh(r.min(), E_GPU)
    S = solver_common(DEME, a.out, dt)
    mp = S.LoadMaterial({"E": E_GPU, "nu": NU, "CoR": 0.6, "mu": 0.5, "Crr": 0.1})
    mw = S.LoadMaterial({"E": E_GPU, "nu": NU, "CoR": 0.6, "mu": 0.4, "Crr": 0.1})
    v = a.v * 1e-3
    T = (0.5 if a.smoke else 62e-3 / v)
    S.InstructBoxDomainDimension((-0.03, 0.03), (-0.015, 0.015 + v * T + 0.01), (-0.01, 0.06))
    tilt = math.radians(22.5)
    S.AddBCPlane([0, 0, -a.deck_mm * 1e-3], [0, 0, 1], mp)    # the deck, world frame (tube tilted, gravity -z)
    auger = S.AddWavefrontMeshObject(a.tube_obj, mw)           # tube in world coordinates, exit center at the origin
    auger.SetFamily(10)
    w = 2 * math.pi * a.rpm / 60
    ax = (math.cos(tilt), 0.0, math.sin(tilt))
    S.SetFamilyPrescribedLinVel(10, "0", str(v), "0")
    S.SetFamilyPrescribedAngVel(10, str(w * ax[0]), str(w * ax[1]), str(w * ax[2]))
    types = [S.LoadSphereType(RHO * 4 / 3 * math.pi * ri ** 3, ri, mp) for ri in r]
    fill = np.load(a.fill)                                       # pre-fill points (m), world frame, from the runner
    rng = np.random.default_rng(3)
    vol_each = 4 / 3 * math.pi * r ** 3
    pn = fr / vol_each
    pn /= pn.sum()
    pick = rng.choice(3, size=len(fill), p=pn)
    for k in range(3):
        S.AddClumps(types[k], fill[pick == k].tolist())
    S.Initialize()
    wall = run_frames(S, a.out, T, 60, "doser")
    json.dump(dict(case="doser4", cg=cg, dt=dt, wall_s=wall, smoke=a.smoke, rpm=a.rpm, v_mm_s=a.v),
              open(os.path.join(a.out, "meta.json"), "w"), indent=1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("case", choices=["strip", "push4", "doser4"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--gap-um", type=float, default=80.0)
    ap.add_argument("--mg-per-mm", type=float, default=13.1)
    ap.add_argument("--v", type=float, default=None,
                    help="mm/s: cord speed (strip, push4; default 40, ftctl's spread_speed) or gantry speed (doser4; default 20)")
    ap.add_argument("--profile", help="<case>_profile.npz from line_figures.py, or a raw line_profile.npz (push4)")
    ap.add_argument("--tube-obj", help="the tube's OBJ in world coordinates (doser4)")
    ap.add_argument("--fill", help="npy of pre-fill points, meters (doser4)")
    ap.add_argument("--rpm", type=float, default=120.0)
    ap.add_argument("--deck-mm", type=float, default=5.0)
    a = ap.parse_args()
    if a.v is None:
        a.v = 20.0 if a.case == "doser4" else 40.0
    import DEME  # noqa: E402  (pip install "DEME[cuda12]"; fails on a machine with no NVIDIA driver)
    {"strip": strip, "push4": push4, "doser4": doser4}[a.case](a, DEME)
