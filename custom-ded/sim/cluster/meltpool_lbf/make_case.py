"""Write a laserbeamFoam (OpenFOAM-10 branch) bead-on-plate case for one meltpool_lbf row of ../cases.csv.

    python make_case.py M03 --tutorial ~/dal_hpc/laserbeamfoam/src/tutorials/laserbeamFoam/Plate2D --out /path/M03
    python make_case.py --list
    python make_case.py --absorptivity     # print the Drude-Fresnel absorptivity each row will get

The case starts from upstream's Plate2D tutorial (copied, so every dictionary the solver expects is present) and
replaces: the mesh (3D: 5 mm across the track, 5 mm tall with the plate from y = 1 to 4 mm as in the tutorial,
6 mm along the track, 75 um cells), the metal properties, the surface tension and vaporization data, one laser
at normal incidence (1.5 mm spot diameter, the design's spot) moving 10 mm/s along z for 0.3 s, the initial
temperature (673 K, the design's 400 C heater) and the run controls. No powder is added: it is a remelt track
that tests the pool size and shape the conduction model (../../meltpool) predicts for each alloy and laser.

Absorptivity: laserbeamFoam computes Fresnel absorption from a Drude permittivity (free-electron density and
electrical resistivity) at the laser wavelength. That cannot represent copper at 450 nm, where interband
absorption dominates, so the blue row (M01) gets an effective electron density fitted so the normal-incidence
absorptivity equals a target (0.55, estimate between the 0.46 polished and 0.65 oxidized values used in
../../stream-gas/run_stream.py); the Fresnel angle dependence is kept. IR rows use the nominal free-electron
density (one electron per atom, estimate for the alloys) and the liquid resistivity below.

Untested here: OpenFOAM-10 and the solver build are not available on the runner that wrote this. The edits
follow the tutorial's dictionaries at the pinned commit; run checkMesh and a 20-step test first (README).
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "wall"))
from props import MATS  # noqa: E402  (thermal data: frozen copy of ../../meltpool/materials.py)

CASES = os.path.join(HERE, "..", "cases.csv")
E, ME, EPS0, C0 = 1.602176634e-19, 9.1093837e-31, 8.8541878128e-12, 2.99792458e8

# Liquid-metal data for laserbeamFoam (estimates unless a source is given)
LIQ = {
    "Cu": dict(nu=5.0e-7, sigma=1.30, dsigmadT=-2.3e-4, Tvap=2835.0, Mm=63.546e-3, Lvap=4.73e6, rho_e=2.1e-7,
               n_e=8.47e28),  # sigma, dsigma/dT: typical pure-Cu values (estimate); Tvap, Lvap: handbook values
    "NAB": dict(nu=5.0e-7, sigma=1.10, dsigmadT=-2.0e-4, Tvap=2700.0, Mm=58.0e-3, Lvap=4.9e6, rho_e=4.0e-7,
                n_e=9.0e28),
    "CuNi70": dict(nu=5.0e-7, sigma=1.40, dsigmadT=-2.5e-4, Tvap=2900.0, Mm=62.0e-3, Lvap=5.0e6, rho_e=5.0e-7,
                   n_e=8.8e28),
}
H_CELL = 75e-6
LX, LY, LZ = 5e-3, 5e-3, 6e-3
PLATE = (1e-3, 4e-3)
T0 = 673.0
T_END = 0.3


def rows():
    return [r for r in csv.DictReader(open(CASES)) if r["job"] == "meltpool_lbf"]


def params(r):
    v = r["variant"].split()
    p = dict(mat=v[0], laser=v[1], wavelength=450e-9 if "450" in r["variant"] else 1080e-9, P=1000.0, v=10.0,
             spot=1.5)
    for k in ("param1", "param2", "param3"):
        if r.get(k) and "=" in r[k]:
            a, b = r[k].split("=", 1)
            p[a.strip()] = float(b)
    return p


def absorptivity(n_e, rho_e, lam):
    """Normal-incidence Fresnel absorptivity with the Drude permittivity laserbeamFoam uses (laserHeatSource.C)."""
    wp2 = n_e * E * E / (ME * EPS0)
    w = 2 * math.pi * C0 / lam
    g = wp2 * EPS0 * rho_e
    er = 1 - wp2 / (w * w + g * g)
    ei = (g / w) * wp2 / (w * w + g * g)
    m = math.hypot(er, ei)
    n, k = math.sqrt((m + er) / 2), math.sqrt((m - er) / 2)
    return 1 - ((n - 1) ** 2 + k * k) / ((n + 1) ** 2 + k * k)


def fit_n_e(target, rho_e, lam):
    lo, hi = 1e26, 1e31  # absorptivity falls with n_e in this range
    for _ in range(200):
        mid = math.sqrt(lo * hi)
        if absorptivity(mid, rho_e, lam) > target:
            lo = mid
        else:
            hi = mid
    return mid


def laser_inputs(p):
    q = LIQ[p["mat"]]
    if p["wavelength"] < 600e-9:
        n_e = fit_n_e(0.55, q["rho_e"], p["wavelength"])
        note = "effective n_e fitted to A = 0.55 at normal incidence (interband absorption, see docstring)"
    else:
        n_e = q["n_e"]
        note = "nominal free-electron density"
    return n_e, absorptivity(n_e, q["rho_e"], p["wavelength"]), note


def poly_fit(f, T0_, T1_):
    """Least-squares line a + b T over [T0_, T1_] for laserbeamFoam's poly_kappa / poly_cp (8 coefficients)."""
    Ts = [T0_ + (T1_ - T0_) * i / 60 for i in range(61)]
    ys = [float(f(T)) for T in Ts]
    n, sx, sy = len(Ts), sum(Ts), sum(ys)
    sxx, sxy = sum(t * t for t in Ts), sum(t * y for t, y in zip(Ts, ys))
    b = (n * sxy - sx * sy) / (n * sxx - sx * sx)
    return [(sy - b * sx) / n, b, 0, 0, 0, 0, 0, 0]


def sub_entry(text, key, value):
    new, n = re.subn(rf"(^\s*{key}\s+)[^;]*;", rf"\g<1>{value};", text, flags=re.M)
    if n == 0:
        raise KeyError(f"{key} not found")
    return new


def make(case_id, tutorial, out, ntasks=32):
    r = {x["id"]: x for x in rows()}[case_id]
    p = params(r)
    m = MATS[p["mat"]]
    q = LIQ[p["mat"]]
    if os.path.exists(out):
        raise SystemExit(f"{out} exists")
    shutil.copytree(tutorial, out)
    # --- material ---
    pm = open(f"{out}/constant/physicalProperties.metal").read()
    rho = m.rho
    for key, val in (("nu", f"{q['nu']:.4g}"), ("rho", f"{rho:.6g}"), ("Tsolidus", f"{m.Ts:.6g}"),
                     ("Tliquidus", f"{max(m.Tl, m.Ts + 10):.6g}"), ("LatentHeat", f"{m.L:.6g}"),
                     ("elec_resistivity", f"{q['rho_e']:.4g}"),
                     ("poly_kappa", "(" + " ".join(f"{c:.6g}" for c in poly_fit(m.k, 300.0, m.Tl + 500)) + ")"),
                     ("poly_cp", "(" + " ".join(f"{c:.6g}" for c in poly_fit(m.c, 300.0, m.Tl + 500)) + ")")):
        pm = sub_entry(pm, key, val)
    open(f"{out}/constant/physicalProperties.metal", "w").write(pm)
    ph = open(f"{out}/constant/phaseProperties").read()
    for key, val in (("sigma", q["sigma"]), ("dsigmadT", q["dsigmadT"]), ("Tvap", q["Tvap"]), ("Mm", q["Mm"]),
                     ("LatentHeatVap", q["Lvap"])):
        ph = sub_entry(ph, key, f"{val:.6g}")
    open(f"{out}/constant/phaseProperties", "w").write(ph)
    # --- laser: one beam at normal incidence (the tutorial's laser1 convention) ---
    n_e, A, note = laser_inputs(p)
    for f in os.listdir(f"{out}/constant"):
        if f.startswith("timeVsLaser"):
            os.remove(f"{out}/constant/{f}")
    z0 = 1e-3
    open(f"{out}/constant/timeVsLaserPower0", "w").write(f"(\n    (0 {p['P']:.6g})\n    (1 {p['P']:.6g})\n)\n")
    open(f"{out}/constant/timeVsLaserPosition0", "w").write(
        f"(\n    (0 (0 {LY:.6g} {z0:.6g}))\n    (1 (0 {LY:.6g} {z0 + p['v'] * 1e-3:.6g}))\n)\n")
    lp = open(f"{out}/constant/LaserProperties").read()
    head = lp[: lp.index("lasers")]
    lp = head + ("lasers\n(\n    laser0\n    {\n        timeVsLaserPosition\n        {\n"
                 "            file \"$FOAM_CASE/constant/timeVsLaserPosition0\";\n            outOfBounds clamp;\n        }\n"
                 "        timeVsLaserPower\n        {\n            file \"$FOAM_CASE/constant/timeVsLaserPower0\";\n"
                 "            outOfBounds clamp;\n        }\n        V_incident (0 1 0);\n"
                 f"        laserRadius {p['spot'] * 0.5e-3:.6g};\n        wavelength {p['wavelength']:.6g};\n"
                 f"        e_num_density {n_e:.6g};\n    }}\n);\n")
    open(f"{out}/constant/LaserProperties", "w").write(lp)
    # --- mesh: 3D box, same patch names and vertical layout as the tutorial ---
    nx, ny, nz = round(LX / H_CELL), round(LY / H_CELL), round(LZ / H_CELL)
    bm = open(f"{out}/system/blockMeshDict").read()
    x0, x1 = -LX / 2e-3, LX / 2e-3
    verts = [(x0, 0, 0), (x1, 0, 0), (x1, LY * 1e3, 0), (x0, LY * 1e3, 0), (x0, 0, LZ * 1e3), (x1, 0, LZ * 1e3),
             (x1, LY * 1e3, LZ * 1e3), (x0, LY * 1e3, LZ * 1e3)]
    bm = re.sub(r"vertices\s*\(.*?\);", "vertices\n(\n" + "".join(f"    ({a:.6g} {b:.6g} {c:.6g})\n" for a, b, c in verts)
                + ");", bm, count=1, flags=re.S)
    bm = re.sub(r"\n\s*hex \(0 1 2 3 4 5 6 7\) \([^)]*\)", f"\n    hex (0 1 2 3 4 5 6 7) ({nx} {ny} {nz})", bm, count=1)
    bm = bm.replace("type empty;", "type wall;")
    open(f"{out}/system/blockMeshDict", "w").write(bm)
    sf = open(f"{out}/system/setFieldsDict").read()
    sf = re.sub(r"box \([^)]*\) \([^)]*\);", f"box ({-LX:.6g} {PLATE[0]:.6g} -1) ({LX:.6g} {PLATE[1]:.6g} 1);", sf, count=1)
    open(f"{out}/system/setFieldsDict", "w").write(sf)
    # side patches were 'empty' (2D): give every initial field a real condition there
    bc = {"U": "slip", "p_rgh": "fixedFluxPressure; value uniform 0"}
    for f in os.listdir(f"{out}/initial"):
        path = f"{out}/initial/{f}"
        txt = open(path).read()
        kind = bc.get(f.split(".orig")[0], "zeroGradient")
        txt = re.sub(r'"defaultFaces\|rightWall\|leftWall"\s*\{\s*type\s+empty;\s*\}',
                     f'"(leftWall|rightWall)" {{ type {kind}; }}', txt)
        if f == "T":
            txt = re.sub(r"internalField\s+uniform\s+[0-9.eE+-]+;", f"internalField   uniform {T0};", txt)
        open(path, "w").write(txt)
    cd = open(f"{out}/system/controlDict").read()
    for key, val in (("endTime", f"{T_END}"), ("writeInterval", "0.01"), ("maxDeltaT", "5e-6")):
        cd = sub_entry(cd, key, val)
    open(f"{out}/system/controlDict", "w").write(cd)
    dp = open(f"{out}/system/decomposeParDict").read()
    dp = sub_entry(dp, "numberOfSubdomains", str(ntasks))
    dp = sub_entry(dp, "method", "scotch")
    open(f"{out}/system/decomposeParDict", "w").write(dp)
    cap_dt = math.sqrt(rho * H_CELL ** 3 / (2 * math.pi * q["sigma"]))
    info = dict(id=case_id, mat=p["mat"], wavelength_m=p["wavelength"], P_W=p["P"], v_mm_s=p["v"], spot_mm=p["spot"],
                cells=nx * ny * nz, cell_m=H_CELL, end_s=T_END, T0_K=T0, n_e=n_e, absorptivity_normal=A,
                absorptivity_note=note, capillary_dt_s=cap_dt, liquid=q, rho=rho, Ts=m.Ts, Tl=m.Tl, L=m.L)
    json.dump(info, open(f"{out}/case_info.json", "w"), indent=1)
    return info


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("case_id", nargs="?")
    ap.add_argument("--tutorial")
    ap.add_argument("--out")
    ap.add_argument("--ntasks", type=int, default=32)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--absorptivity", action="store_true")
    a = ap.parse_args()
    if a.list:
        print("\n".join(r["id"] for r in rows()))
    elif a.absorptivity:
        for r in rows():
            p = params(r)
            n_e, A, note = laser_inputs(p)
            print(f"{r['id']} {p['mat']} {p['wavelength'] * 1e9:.0f} nm: A_normal = {A:.3f} (n_e {n_e:.3g}; {note})")
    else:
        print(make(a.case_id, a.tutorial, a.out or a.case_id, a.ntasks))
