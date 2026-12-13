"""Validation of the coupled chamber model's gas side: the mesh study, the DAL isothermal study, and published LPBF
chamber measurements and wall-jet laws. Writes out/validation.json.

    python validate.py            # needs the solved cases h200_xc, h200_c, h200_m (and h200_f) under $CPL_RUNS (default /tmp/cpl)

1. Mesh convergence of the heated case (bed 200 C, REF nozzle, 86 L/min): xcoarse, coarse, medium, fine (86.5 k, 202 k,
   485 k, 1.17 M cells), with the Pareto study's GCI (Celik et al. 2008; pareto/gas-cfd/gci.py) on the finest three.
2. The DAL isothermal study on the same meshes (pareto/gas-cfd/out/studies/REF_T3.json: simpleFoam, constant density).
3. The plate's shear along the flow against plane turbulent wall-jet laws: Wygnanski, Katz & Horev (1992) via Naqavi,
   Tyacke & Tucker (2018, doi:10.1017/jfm.2018.503): tau nu^2/(rho M0^2) = A (x M0/nu^2)^g, A 0.146, g -1.070
   (and Naqavi's DNS: 0.03, -0.967), M0 = Uj^2 h.
4. The gas temperature above the plate's center against NIST AMS 100-43 (Weaver et al. 2021,
   doi:10.6028/NIST.AMS.100-43): EOS M290, nitrogen flowing, plate at 80 C, a thermocouple 4.1-46.1 mm up.
5. The powder pick-up threshold as a shear (Shao & Lu 2000, doi:10.1029/2000JD900304, in Kok et al. 2012's form,
   doi:10.1088/0034-4885/75/10/106901): tau_t = A_N (rho_p g d + gamma/d), A_N 0.0123, gamma 1.65-5e-4 N/m.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
CPL = HERE.parent
REPO = CPL.parents[3]
sys.path.insert(0, str(CPL / "cht"))
sys.path.insert(0, str(REPO / "desktop-lpbf/pareto/gas-cfd"))
import foam_io as fio  # noqa: E402
import gas_case as GC  # noqa: E402
import post_heat as PH  # noqa: E402
from gci import gci  # noqa: E402

ROOT = pathlib.Path(os.environ.get("CPL_RUNS", "/tmp/cpl"))
LADDER = (("h200_f", "fine"), ("h200_m", "medium"), ("h200_c", "coarse"), ("h200_xc", "xcoarse"))
STUDY = REPO / "desktop-lpbf/pareto/gas-cfd/out/studies/REF_T3.json"
SLOT_EXIT_Y = -32.5       # mm: the REF nozzle's exit plane (gcfd.json layout); the plate spans y -25.5..25.5
SLOT_W, SLOT_H = 120.0, 4.0
LPM = 86.0
T_IN = 273.15 + 36.4


def p_area(v, a, q):
    o = np.argsort(v)
    c = np.cumsum(a[o]) / a.sum()
    return float(v[o][np.searchsorted(c, q)])


def plate_metrics(name):
    case = ROOT / name
    fr = GC.floor_results(case)
    plate, build, block = PH.masks(fr["x"], fr["y"])
    A, tau, q = fr["A"], fr["tau"], fr["q"]
    d = json.loads((CPL / "out/q3" / f"{name}.json").read_text())
    g, h = d["gas"], d["heat"]
    sp = g["spatter"]["AlSi10Mg"]["mean_over_sizes"]
    return dict(cells=h["ncells"], Q_plate_W=h["plate"]["Q_W"], h_plate=h["plate"]["h_vs_inlet"],
                tau_mean_plate_Pa=float((tau[plate] * A[plate]).sum() / A[plate].sum()),
                tau_p99_plate_Pa=p_area(tau[plate], A[plate], 0.99), tau_max_plate_Pa=float(tau[plate].max()),
                frac_plate_tau_gt_0p118=float(A[plate][tau[plate] > PH.TAU_HI].sum() / A[plate].sum()),
                tau_max_upstream_Pa=float(tau[block & (fr["y"] < -25.5)].max()),
                sheet_mean_3mm_m_s=g["sheet"]["z3"]["mean"], share_plate_ge_2p5_3mm=g["sheet"]["z3"]["share_ge_2p5"],
                fume_caught=g["fume"]["caught"], spatter_back_on_build_AlSi10Mg=sp["build"] + sp["plate"],
                outlet_T_C=h.get("outlet_T_C"), gas_under_slide_C=h.get("gas_under_slide_C"))


def mesh_study():
    """GCI on the finest three levels there are (fine, medium, coarse once the fine run exists), and on the coarser
    triplet (medium, coarse, xcoarse) for comparison."""
    rows = {lab: plate_metrics(n) for n, lab in LADDER if (ROOT / n).exists() and (CPL / "out/q3" / f"{n}.json").exists()}
    out = dict(levels=rows)
    order = [lab for _, lab in LADDER if lab in rows]
    for i, key in ((0, "gci"), (1, "gci_coarser")):
        trip = order[i:i + 3]
        if len(trip) == 3:
            f, m, c = (rows[t] for t in trip)
            out[key] = {k: gci(f[k], m[k], c[k], f["cells"], m["cells"], c["cells"]) for k in f if k != "cells"
                        and isinstance(f[k], (int, float))}
            out[key + "_levels"] = trip
    return out


def isothermal_study():
    d = json.loads(STUDY.read_text())
    keys = ("tau_mean_plate_Pa", "tau_p99_plate_Pa", "tau_max_plate_Pa", "frac_plate_tau_gt_0p118", "tau_max_upstream_Pa",
            "sheet_mean_3mm_m_s", "share_plate_ge_2p5_3mm", "fume_caught", "spatter_back_on_build_AlSi10Mg")
    return {lev: {k: d["gci"][k][f"f_{lev}"] for k in keys if k in d["gci"]} for lev in ("coarse", "medium", "fine")} | \
        dict(cells={k: v["cells"] for k, v in d["levels"].items()}, note="simpleFoam, constant density, no heat (DAL Pareto study)")


def argon(T):
    mu = 2.125e-5 * (T / 273.15) ** 1.5 * (273.15 + 144.0) / (T + 144.0)    # Sutherland, as gas_case.thermo_dict
    rho = 101325.0 / (208.13 * T)
    return mu, rho, mu / rho


def wall_jet(name=None):
    name = name or ("h200_f" if (ROOT / "h200_f" / "floor_geom.npz").exists() and (CPL / "out/q3/h200_f.json").exists() else "h200_m")
    case = ROOT / name
    fr = GC.floor_results(case)
    x, y, A, tau = fr["x"], fr["y"], fr["A"], fr["tau"]
    U = LPM / 60000.0 / (SLOT_W * SLOT_H * 1e-6)
    mu, rho, nu = argon(T_IN)
    M0 = U ** 2 * SLOT_H * 1e-3
    prof = []
    for y0 in np.arange(-25.0, 25.1, 2.5):
        mk = (np.abs(x) <= 40.0) & (np.abs(y - y0) <= 1.25)
        if not mk.any():
            continue
        s = (y0 - SLOT_EXIT_Y) * 1e-3
        law = {}
        for lab, a_, g_ in (("wygnanski1992", 0.146, -1.070), ("naqavi2018_dns", 0.03, -0.967)):
            law[lab] = rho * M0 ** 2 / nu ** 2 * a_ * (s * M0 / nu ** 2) ** g_
        prof.append(dict(y_mm=float(y0), x_from_slot_mm=s * 1e3, x_over_h=s * 1e3 / SLOT_H,
                         tau_cfd_mean_Pa=float((tau[mk] * A[mk]).sum() / A[mk].sum()), tau_cfd_max_Pa=float(tau[mk].max()),
                         **{f"tau_{k}_Pa": float(v) for k, v in law.items()}))
    return dict(case=name, U_slot_m_s=U, Re_slot=U * SLOT_H * 1e-3 / nu, M0=M0, nu=nu, rho=rho, profile=prof,
                note="the slot is 2 mm above the bed and x/h <= 21: short of the self-similar wall jet these laws fit")


def nist_profile(name=None):
    name = name or ("h200_f" if (CPL / "out/q3/h200_f.json").exists() else "h200_m")
    case = ROOT / name
    tl = fio.latest_time(case)
    C = PH.read_cells(case, tl) * 1e3
    T = PH.read_internal_scalar(tl / "T")
    mk = (np.abs(C[:, 0]) <= 6.0) & (np.abs(C[:, 1]) <= 6.0)
    z, t = C[mk, 2], T[mk]
    fr = GC.floor_results(case)
    plate = PH.masks(fr["x"], fr["y"])[0]
    Tw = float((fr["T"][plate] * fr["A"][plate]).sum() / fr["A"][plate].sum())
    heights = (4.1, 8.1, 12.1, 16.1, 20.1, 46.1)
    nist_T = (38.6, 31.6, 29.8, 28.8, 27.9, 26.4)
    zs = np.unique(np.round(z, 3))
    def at(h):
        return float(np.interp(h, zs, [t[np.isclose(np.round(z, 3), q)].mean() for q in zs]))
    cfd_T = [at(h) for h in heights]
    far = cfd_T[-1]
    return dict(case=name, heights_mm=heights, nist_T_C=nist_T, nist_theta=[(v - 26.4) / (80.0 - 26.4) for v in nist_T],
                cfd_T_C=[v - 273.15 for v in cfd_T], cfd_theta=[(v - far) / (Tw - far) for v in cfd_T], T_plate_C=Tw - 273.15,
                note="theta = (T - T at 46.1 mm) / (T_plate - T at 46.1 mm). NIST: nozzle centered 22.5 mm up, 3.5 m/s peak; "
                     "here a 4 mm slot 2 mm up, so the heated layer should be thinner here")


def pickup():
    out = {}
    for alloy, rho_p in (("AlSi10Mg", 2670.0), ("316L", 7980.0)):
        for d_um in (20, 40, 63):
            d = d_um * 1e-6
            out[f"{alloy}_{d_um}um"] = {f"gamma_{g:g}": 0.0123 * (rho_p * 9.81 * d + g / d) for g in (1.65e-4, 3e-4, 5e-4)}
    return out


def main():
    res = dict(mesh=mesh_study(), isothermal_study=isothermal_study(), pickup_threshold_Pa=pickup(),
               literature=dict(
                   shen2020=dict(doi="10.1007/s11837-020-04020-y", al_pickup_min_m_s=3.5, al_upper_limit_m_s=2.5,
                                 best_parts_m_s=2.1, attenuation_below_m_s=1.0),
                   weaver2021=dict(doi="10.6028/NIST.AMS.100-43", peak_m_s=3.5, at_mm=25, mid_plate_peak_m_s=2.0),
                   schniedenharn2018=dict(doi="10.1108/RPJ-07-2017-0149", range_m_s=[1.0, 4.0]),
                   philo2017=dict(note="SFF 2017 pp. 1203-1219", plate_mean_m_s=[0.60, 1.68], probe_mm=3)))
    for k, f in (("wall_jet", wall_jet), ("nist_temperature", nist_profile)):
        try:
            res[k] = f()
        except Exception as e:  # noqa: BLE001
            res[k] = dict(error=repr(e))
    (CPL / "out/validation.json").write_text(json.dumps(res, indent=1, default=float))
    return res


if __name__ == "__main__":
    r = main()
    print(json.dumps({k: (v if k != "isothermal_study" else "...") for k, v in r.items()}, indent=1, default=float)[:6000])
