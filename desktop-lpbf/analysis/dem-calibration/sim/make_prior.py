#!/usr/bin/env python3
"""Write params/posterior_v0.json: the PRIOR for the DEM contact parameters of the lab's powders (issue 501).

v0 is not calibrated against any DEM run. It combines
- literature and vendor values for AlSi10Mg 20-63 um (powder-doser's literature table, label "literature");
- the measured SEM size and shape of the seven atomized Al lots (psd/*.json and
  feedstock-mechanisms/data/al-lots-psd/*/summary.json, label "measured");
- powder-doser's measured dosing of AlSi10Mg and of our lot 9fxeqt (label "measured");
- first-principles estimates of the cohesive forces (van der Waals with roughness, capillary,
  electrostatic), computed below per powder (label "estimate").

Contact model these parameters belong to (sim/dem_run.py, FORCE_MODEL): Hertz-Mindlin + JKR adhesion with
work of adhesion w (pull-off force 1.5*pi*w*R*), Coulomb cap mu*(F_JKR + 2*F_pulloff), and a constant
directional rolling torque mu_r*R*(F_JKR + 2*F_pulloff). Usage: python make_prior.py  (from this folder's parent)
"""
import json
import math
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(ROOT, "..", "..", ".."))
G = 9.81
EPS0 = 8.854e-12
A_HAMAKER = 1.5e-19     # J, Al2O3 surfaces across air (literature 1.4-1.6e-19; native oxide on Al)
H0 = 0.4e-9             # m, van der Waals cut-off distance (common choice 0.3-0.4 nm)
GAMMA_W = 0.072         # N/m, water surface tension
THETA_W = math.radians(40.0)  # contact angle of water on native alumina, 20-50 deg in the literature
E_BREAKDOWN = 3.0e6     # V/m, air


def lot_shape(lot):
    p = os.path.join(REPO, "feedstock-mechanisms", "data", "al-lots-psd", lot, "summary.json")
    if not os.path.exists(p):
        return None
    sh = json.load(open(p)).get("shape", {})
    out = {}
    for k in ("circularity", "aspect_ratio", "solidity"):
        if isinstance(sh.get(k), dict):
            out[k] = {"median": round(sh[k]["median"], 3), "p10": round(sh[k]["p10"], 3), "n": sh[k]["n"]}
    return out


def forces(d, rho):
    """Cohesive forces between two equal spheres of diameter d [m] (R* = d/4), and to a flat (R* = d/2)."""
    m = rho * math.pi / 6 * d**3
    W = m * G
    Rs = d / 4
    out = {"d_um": d * 1e6, "weight_N": W}
    # van der Waals: smooth spheres (upper bound) and Rabinovich rough-surface model, asperity radius r
    out["vdw_smooth_N"] = A_HAMAKER * Rs / (6 * H0**2)
    for r in (10e-9, 50e-9, 200e-9):
        f = A_HAMAKER * Rs / (6 * H0**2) * (r / (r + Rs) + 1 / (1 + r / H0) ** 2)
        out[f"vdw_rough_r{int(r*1e9)}nm_N"] = f
        out[f"w_equiv_r{int(r*1e9)}nm_mJ_m2"] = f / (1.5 * math.pi * Rs) * 1e3
    # capillary: full meniscus on smooth spheres (upper bound), and a meniscus at one asperity (r = 50 nm)
    out["cap_smooth_N"] = 4 * math.pi * GAMMA_W * Rs * math.cos(THETA_W)
    out["cap_asperity_r50nm_N"] = 4 * math.pi * GAMMA_W * 50e-9 * math.cos(THETA_W)
    # electrostatics: image force on a grounded plate, q at the center, image at distance d
    for qm in (1e-7, 1e-6, 1e-5, 1e-4):
        q = qm * m
        out[f"image_qm{qm:.0e}_N"] = q**2 / (4 * math.pi * EPS0 * d**2)
    qmax = EPS0 * E_BREAKDOWN * math.pi * d**2
    out["qm_gauss_limit_C_kg"] = qmax / m
    out["qm_image_equals_weight_C_kg"] = math.sqrt(W * 4 * math.pi * EPS0 * d**2) / m
    out["Bo_per_mJ_m2"] = 1.5 * math.pi * 1e-3 * Rs / W   # pull-off/weight for w = 1 mJ/m^2
    return out


def r3(x):
    if isinstance(x, float):
        return float(f"{x:.3g}")
    if isinstance(x, dict):
        return {k: r3(v) for k, v in x.items()}
    if isinstance(x, list):
        return [r3(v) for v in x]
    return x


def P(point, lo, hi, dist, label, basis):
    return {"point": point, "lo": lo, "hi": hi, "dist": dist, "label": label, "basis": basis}


def main():
    psd_dir = os.path.join(ROOT, "psd")
    powders = {}
    for fn in sorted(os.listdir(psd_dir)):
        if not fn.endswith(".json"):
            continue
        name = fn[:-5]
        p = json.load(open(os.path.join(psd_dir, fn)))
        lot = name.replace("_m63", "")
        ref = name == "alsi10mg_ref"
        shape = None if ref else lot_shape(lot)
        alloy = p.get("alloy") or ("AlSi10Mg" if ref else "not recorded")
        rho = 2670.0
        irregular = bool(shape and shape.get("aspect_ratio", {}).get("median", 1) < 0.85)
        d50v = p.get("vol_D50_um")
        entry = {
            "psd_file": f"psd/{fn}", "alloy": alloy, "lot": None if ref else lot,
            "vol_D50_um": d50v, "count_frac_below_20um": p.get("count_frac_below_20um"),
            "d_min_um": min(p["d_um"]), "d_max_um": max(p["d_um"]),
            "psd_label": "model (vendor spec -> log-normal)" if ref else "measured (SEM, 1-2 fields)",
            "shape_sem": shape, "shape_label": None if ref else "measured (SEM)",
            "rho_kg_m3": P(rho, 2650.0, 2700.0, "uniform", "literature", "Al alloys 2660-2700 kg/m^3"),
        }
        if ref:
            group = "commercial gas-atomized, spherical"
            w = P(0.2e-3, 0.02e-3, 2.0e-3, "loguniform", "estimate",
                  "rough-surface van der Waals with 10-200 nm asperities gives w_equiv 0.08-0.6 mJ/m^2 at d = 42 um (cohesion_estimates); "
                  "DEM calibrations of 20-63 um Ti-6Al-4V and steel AM powders use surface energies of order 0.1 mJ/m^2 "
                  "(w = 2*gamma = 0.2 mJ/m^2); range widened one decade each way")
            mur = P(0.05, 0.01, 0.2, "loguniform", "estimate", "spherical with satellites; rolling resistance stands in for shape")
            mupp = P(0.4, 0.2, 0.6, "uniform", "literature", "oxidized Al-Al sliding, DEM AM-powder literature 0.3-0.5")
        else:
            group = "lab-atomized Al, " + ("irregular (SEM aspect-ratio median < 0.85)" if irregular else "near-spherical")
            w = P(1.0e-3, 0.1e-3, 10.0e-3, "loguniform", "estimate",
                  "no flow, density or repose measurement exists for our lots; powder-doser measured our lot 9fxeqt "
                  "(Al 4047, as atomized) at 0.011 g/s against 0.236 g/s for AlSi10Mg at the same setting, with "
                  "chunks clogging the tube and nothing fed at 10-15 deg tilt, so the prior is centered 5x above "
                  "AlSi10Mg's and spans two decades")
            mur = (P(0.2, 0.05, 0.5, "loguniform", "estimate", "irregular particles and ligaments in SEM (aspect ratio p10 0.31-0.58)")
                   if irregular else
                   P(0.05, 0.01, 0.2, "loguniform", "estimate", "near-spherical in SEM (aspect ratio median 0.86-0.94)"))
            mupp = P(0.5, 0.3, 0.7, "uniform", "estimate", "fresh lab powder, oxide state unknown")
        entry["group"] = group
        entry["params"] = {
            "w_pp_J_m2": w,
            "w_pw_J_m2": dict(w, basis="same as particle-particle unless calibrated (6061 plate, native oxide)"),
            "mu_pp": mupp,
            "mu_pw": P(0.4, 0.2, 0.6, "uniform", "literature", "Al powder on 6061/steel"),
            "mur_pp": mur,
            "mur_pw": dict(mur, basis="same as particle-particle"),
            "e_pp": P(0.5, 0.3, 0.7, "uniform", "literature", "metal powders at < 0.1 m/s impact; weakly influential in slow flows"),
            "e_pw": P(0.5, 0.3, 0.7, "uniform", "literature", "as e_pp"),
            "E_real_Pa": P(7.0e10, 6.8e10, 7.5e10, "uniform", "literature", "Al 6063 68.9 GPa, AlSi10Mg 70-75 GPa"),
            "nu": P(0.33, 0.32, 0.34, "uniform", "literature", "Al alloys"),
        }
        d50 = (d50v or 40.0) * 1e-6
        entry["bond_number_at_point_w"] = {
            "d_um": round(d50 * 1e6, 1),
            "Bo_pulloff_over_weight": round(forces(d50, rho)["Bo_per_mJ_m2"] * w["point"] * 1e3, 2),
            "label": "model (JKR pull-off 1.5*pi*w*R*, R* = d/4, over the weight of one particle)"}
        powders[name] = entry

    est = {f"d{d}um": r3(forces(d * 1e-6, 2670.0)) for d in (15, 20, 30, 42, 63, 100, 160)}
    doc = {
        "version": "v0",
        "kind": "PRIOR (not calibrated). Superseded by posterior_v1.json when that file exists.",
        "issue": "https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/501",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "made_by": "desktop-lpbf/analysis/dem-calibration/sim/make_prior.py",
        "contact_model": {
            "name": "Hertz-Mindlin + JKR adhesion (work of adhesion w) + constant-directional-torque rolling resistance",
            "engine": "Chrono DEM-Engine 3.2 custom force model, sim/dem_run.py FORCE_MODEL",
            "normal": "JKR on Hertz elasticity: F = 4 E* a^3/(3 R*) - sqrt(8 pi w E* a^3); pull-off 1.5 pi w R*; "
                      "contact forms at zero overlap and breaks at delta_c = -3 a_c^2/R*",
            "damping": "viscous, from restitution e (Tsuji form on the contact radius)",
            "tangential": "Mindlin spring 8 G* a with history, capped by mu (F_JKR + 2 F_pulloff)",
            "rolling": "torque mu_r R* (F_JKR + 2 F_pulloff) opposing relative rolling (type A, constant directional torque)",
            "mapping_to_other_codes": {
                "work_of_adhesion": "w = 2*gamma (gamma = surface energy, LAMMPS granular jkr and EDEM JKR use gamma)",
                "LIGGGHTS_sjkr": "cohesionEnergyDensity k [J/m^3] gives F = k*A_contact; there is no exact match: "
                                 "set k so the pull-off at the typical contact equals 1.5 pi w R*",
                "LIGGGHTS_rolling_epsd2": "coefficientRollingFriction = mu_r",
            },
            "w_reduces_to": "w = 0 gives Hertz-Mindlin with rolling resistance",
        },
        "stiffness": {
            "E_real_Pa": 7.0e10,
            "E_sim_Pa_v0": 5.0e7,
            "w_scaling_v0": "none (w kept at its real value, so the static JKR pull-off force is right)",
            "alternative": "Haervig et al. 2017 (Powder Technol. 319) keep the sticking velocity instead: "
                           "w_sim = w_real*(E_sim/E_real)^(2/5); at 50 MPa that is 0.055*w_real",
            "dt_rule": "dt = 0.2 * Rayleigh time of the smallest particle (6.1e-8 s at 50 MPa and d_min 15 um; "
                       "1.6e-9 s at 70 GPa)",
            "status": "the stiffness and time-step study (50 MPa to 70 GPa) runs on ORC; posterior_v1.json gives the verdict",
            "label": "model",
        },
        "units": "SI: Pa, J/m^2, kg/m^3; mu, mu_r, e dimensionless",
        "how_to_use": "Use params.<name>.point for a single run; sample (lo, hi, dist) for uncertainty. "
                      "alsi10mg_ref is the commercial reference powder; the lots are named by their atomizer lot id, "
                      "_m63 = the -63 um sieve fraction.",
        "powders": powders,
        "calibration_targets": {
            "alsi10mg_ref": {
                "apparent_density_g_cm3": {"value": 1.35, "range": [1.30, 1.45], "label": "literature (vendor ASTM B212)",
                                           "phi": round(1.35 / 2.67, 3)},
                "tapped_density_g_cm3": {"value": 1.60, "range": [1.53, 1.65], "label": "literature", "phi": round(1.60 / 2.67, 3)},
                "hausner": {"range": [1.09, 1.24], "label": "literature"},
                "angle_of_repose_deg": {"value": 30, "range": [25, 39], "label": "literature (AlSi7Mg analog)"},
                "doser_mg_per_rev_30rpm": {"tilt_0": 48.93, "tilt_22p5": 230.95, "tilt_45": 338.93, "label": "measured (powder-doser battery 116)"},
                "doser_bulk_flow_g_s_40deg_100rpm": {"value": 0.236, "label": "measured (powder-doser issue 163)"},
                "moisture_wt_pct": {"value": 0.03, "label": "literature"},
            },
            "9fxeqt (as atomized)": {
                "doser_bulk_flow_g_s_40deg_100rpm": {"value": 0.011, "label": "measured (powder-doser, 2026-09-30)",
                                                     "note": "fell about 10x within the first minute; chunks clogged the tube; nothing fed at 10 and 15 deg tilt"},
            },
            "all_other_lots": "no flow, density, repose or moisture measurement (feedstock-mechanisms/data/evidence_map.csv)",
        },
        "cohesion_estimates": {
            "label": "estimate (first-principles, per particle pair of equal diameter d, R* = d/4)",
            "inputs": {"A_hamaker_J": A_HAMAKER, "H0_m": H0, "gamma_water_N_m": GAMMA_W, "theta_water_deg": 40,
                       "rho": 2670, "air_breakdown_V_m": E_BREAKDOWN},
            "by_diameter": est,
            "reading": "Smooth-sphere van der Waals is 3 orders above weight, but 10-200 nm asperities cut it to an "
                       "equivalent w of 0.08-0.6 mJ/m^2 (d = 42 um), the range DEM calibrations of AM powders find. A capillary "
                       "bridge at a single 50 nm asperity (3.5e-8 N) is a few times the rough van der Waals force, so humidity "
                       "can raise the effective w several-fold; both are folded into the one effective w. Electrostatic image forces stay below weight unless the "
                       "charge-to-mass ratio exceeds about 1e-4 C/kg (for 42 um), 10-100x what grounded metal powders "
                       "typically carry; they are left out of the model and get their own cheap test.",
        },
    }
    out = os.path.join(ROOT, "params", "posterior_v0.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as f:
        json.dump(r3(doc), f, indent=1)
    print("wrote", out)


if __name__ == "__main__":
    main()
