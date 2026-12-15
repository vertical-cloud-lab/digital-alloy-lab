"""CalculiX reruns for issue 445: the pieces of the issue 260 study whose answer could flip if the printed part's
surface is taped with aluminum foil or painted white, so that it reflects most of the bed's scattered 1070 nm light.

It reuses ../fea_printed.py's geometry, mesh, light model and boundary conditions unchanged, and changes only two
surface properties per material: the absorptivity at 1070 nm (alpha1070) and the thermal emissivity (eps), which
../fea_printed.py held at 0.9 for every material, bare 6061 included.

Cases (each as in ../fea_printed.py):
  scatter   T3 hopper arm (MK-28d) + carriage bracket (MK-28e) parked beside the bed: steady temperature
  recoater  the same pair's blade compliance, sag, creep and first mode, each grade at its arm temperature from
            `scatter` (A 0.3, no dwell, the hotter case)
  nozzle    T3 slot nozzle body (MK-27a) on its PEEK plate (MK-27b), bounding case and calibrated case

Surface values (all estimates; details.md gives the reasoning):
  aluminum foil tape  alpha1070 0.12 (polished aluminum reflects ~94 % at 1 um, rolled foil less), eps 0.05
  white paint/coat    alpha1070 0.20 (TiO2 or boron nitride white reflects ~80 % at 1 um), eps 0.90
  fouled coat         alpha1070 0.50 (after process condensate darkens it; between white and black), eps 0.90
  bare 6061           alpha1070 0.15, eps 0.10 (the issue 260 run used 0.9)

    /tmp/venv312/bin/python desktop-lpbf/fast-track/printed/high-temp/fea_coated.py [scatter|recoater|nozzle|all|gf20]

`gf20` runs only Polymaker's PPS-GF20 (gray, and aluminum-taped) through all three cases and merges its rows in.

Writes out/fea_coated.json and out/fea_coated.md. Decks go to $PRINTED_RUN (/tmp/printed-ccx).
"""
from __future__ import annotations

import json
import pathlib
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
PRINTED = HERE.parent
sys.path.insert(0, str(PRINTED))
import fea_printed as FP  # noqa: E402
import materials as MAT  # noqa: E402

OUT = HERE / "out"

SURF = {
    "Al tape": dict(alpha1070=0.12, eps=0.05),
    "white coat": dict(alpha1070=0.20, eps=0.90),
    "fouled coat": dict(alpha1070=0.50, eps=0.90),
}


def add_variant(base, surface):
    name = f"{base.split(' (')[0]}, {surface} (FDM)"
    md = dict(MAT.MATS[base])                     # a shallow copy: knock() is a closure, shared on purpose
    md.update(SURF[surface])
    md["src"] = md["src"] + f"; surface: {surface} (estimate, issue 445)"
    MAT.MATS[name] = md
    return name


# the bare-metal row with a realistic emissivity, and the printed grades as issue 260 had them (eps 0.9)
MAT.MATS["6061-T6, eps 0.1"] = dict(MAT.MATS["6061-T6"], eps=0.10)
VARIANTS = [add_variant(b, s) for b in ("PPS-CF (FDM)", "PPA-CF (FDM)") for s in ("Al tape", "white coat",
                                                                                  "fouled coat")]
VARIANTS += [add_variant("PC (FDM)", "white coat")]
SCATTER_MATS = ["6061-T6", "6061-T6, eps 0.1", "PPS-CF (FDM)", "PPA-CF (FDM)"] + VARIANTS

# Polymaker Fiberon PPS-GF20, from its TDS V1.1 (the image on
# https://wiki.polymaker.com/polymaker-products/polymaker-filaments/fiberon-tm/fiberon-tm-pps-gf20, read 2026-12-15):
# E 4552 / 2557 MPa XY / Z (ISO 527), bending modulus 4111 MPa XY, density 1.36 g/cm3, Tg 95.0 C (DSC), HDT 236.3 /
# 125.8 C at 0.45 / 1.8 MPa, all on specimens annealed at 130 C for 10 h (a 230 C anneal gives 248.9 / 219.6 C).
# knock(T) is read off the TDS's 1.8 MPa HDT curve for the 130 C anneal (ISO 75 flatwise: 0.34 mm = 0.2 % strain, so
# E(T) = 1.8 / (1.8 / 4111 + 6 s(T) h / L^2) with h 4 mm, L 64 mm; s about 0.01 mm at 90 C, 0.05 at 100, 0.13 at 110,
# 0.27 at 120) and above 125 C off the 0.45 MPa curve. It is an estimate: a 2 K/min ramp includes some creep. The
# gray color's alpha1070 (0.6, between white 0.2 and carbon black 0.9), k and the 10 h creep factor are estimates.
MAT.MATS["PPS-GF20 (FDM)"] = dict(
    process="FDM, in-house H2D", E_xy=4552, E_z=2557, nu=0.35, rho=1360, k=0.3, alpha1070=0.6, HDT045=236.3, Tg=95.0,
    knock=MAT._interp([(20, 1.0), (80, 0.92), (90, 0.88), (100, 0.60), (110, 0.37), (120, 0.22), (126, 0.18),
                       (150, 0.135), (200, 0.085), (236, 0.05)]),
    creep10h=0.8, color="gray",
    src="Polymaker Fiberon PPS-GF20 TDS V1.1 (E 4.55 / 2.56 GPa XY / Z, annealed 130 C 10 h; HDT 236.3 / 125.8 C; "
        "Tg 95.0 C; 1.36 g/cm3); knock read off its HDT curves (estimate); alpha1070 (gray), k and creep estimates")
GF20 = ["PPS-GF20 (FDM)", add_variant("PPS-GF20 (FDM)", "Al tape")]


def merge_rows(results, case, sub, mats):
    """Put sub's rows for mats into results[case], replacing any earlier rows for the same materials. Each new row
    carries its run's time and mesh size: gmsh meshes the same geometry a few tenths of a percent differently from
    run to run, so rows from a partial run (`gf20`) sit on a slightly different mesh from the rest."""
    made = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())
    new = [dict(r, run=made, mesh_nodes=sub.get("nodes")) for r in sub["rows"]]
    old = [r for r in results.get(case, {}).get("rows", []) if r["material"] not in mats]
    top = {k: v for k, v in sub.items() if k != "rows"}
    # a run with at least as many rows as it leaves untouched sets the case's mesh size; a partial run doesn't
    results[case] = dict(results.get(case, {}), **top) if len(new) >= len(old) else dict(results.get(case, {}))
    results[case]["rows"] = old + new


def eps_of(md):
    return md.get("eps", FP.EPS)


# ../fea_printed.py found the arm's end face against the hopper at y = hy + hw/2 (37.0 at 99c41ed). Since PR 418's
# hopper fix the arm starts 0.79 mm further out (y 37.79, the wall's thickness), so a rerun as is loses the arm's
# contact with the hopper: the scatter case drops the 70 C joint and the recoater case leaves the hopper block
# floating. Restore the contact the issue 260 study had: the hopper block (and the joint) reach the arm's end face.
_recoater_geometry = FP.recoater_geometry


def recoater_geometry_in_contact():
    g = _recoater_geometry()
    y_arm = g["arm"].BoundingBox().ymin
    if y_arm > g["y_end"] + 1e-6:
        hl, hw, hh, hy = g["hl"], g["hw"], g["hh"], g["hy"]
        g["hop"] = FP.box(-hl / 2, hl / 2, hy - hw / 2, y_arm, 1.0, hh)
        g["gap_closed_mm"] = round(y_arm - g["y_end"], 3)
        g["y_end"] = y_arm
    return g


FP.recoater_geometry = recoater_geometry_in_contact


def case_scatter_as_is(results, mats=("6061-T6", "PPS-CF (FDM)")):
    """Issue 260's own case_scatter (../fea_printed.py) on the current CAD, without the contact fix above: the arm's
    end face misses the 70 C hopper joint, so the arm loses that heat path. Kept to show what the gap does."""
    FP.recoater_geometry = _recoater_geometry
    try:
        g = FP.recoater_geometry()
        sub = {}
        FP.case_scatter(sub, mats=mats)
    finally:
        FP.recoater_geometry = recoater_geometry_in_contact
    made = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())
    sc = sub["scatter"]
    results["scatter_as_is"] = dict({k: v for k, v in sc.items() if k != "rows"},
                                    rows=[dict(r, run=made) for r in sc["rows"]],
                                    gap_mm=round(g["arm"].BoundingBox().ymin - g["y_end"], 3))


# --------------------------------------------------------------------------------------------------------------------
def case_scatter(results, mats=SCATTER_MATS):
    """../fea_printed.py's case_scatter with a per-material emissivity."""
    import ft_model as M
    g = FP.recoater_geometry()
    print("    hopper contact: gap closed", g.get("gap_closed_mm", 0.0), "mm; y_end", g["y_end"], flush=True)
    park_x = M.T3["park"][1]
    arm = g["arm"].translate(FP.V(park_x, 0, 0))
    brk = g["brk"].translate(FP.V(park_x, 0, 0))
    m = FP.mesh("scatter", [("arm", arm), ("bracket", brk)], hmax=2.5)
    src = FP.scatter_sources()
    b = m["bnd"]
    on_end = (np.abs(b["cen"][:, 1] - g["y_end"]) < 1e-3) & (np.abs(b["n"][:, 1] + 1) < 1e-3)
    on_foot = (np.abs(b["cen"][:, 2] - g["z_car"]) < 1e-3) & (np.abs(b["n"][:, 2] + 1) < 1e-3)
    free = ~(on_end | on_foot)
    assert on_end.sum() > 0 and on_foot.sum() > 0, "joint faces not found"
    rows = []
    for mat in mats:
        md = MAT.MATS[mat]
        for A, duty_key in ((0.3, "no_dwell"), (0.6, "dwell_10K")):
            P_r = FP.LASER_W * (1 - A)
            duty = FP.DUTY[duty_key]
            E = (FP.lambert_flux(b["cen"], b["n"], P_r, src) + FP.FLOOR_W_M2) * duty
            q = md["alpha1070"] * E
            tag = "".join(ch for ch in mat if ch.isalnum())[:24]
            job = f"hsc_{tag}_{int(A * 10)}"
            with open(FP.RUN / f"{job}.inp", "w") as f:
                f.write("*HEADING\nscatter (issue 445)\n")
                FP.write_mesh(f, m)
                f.write(FP.nset("NFOOT", np.unique(b["tri"][on_foot].ravel())))
                f.write("*PHYSICAL CONSTANTS, ABSOLUTE ZERO=-273.15, STEFAN BOLTZMANN=5.669E-11\n")
                f.write(f"*MATERIAL, NAME=M\n*CONDUCTIVITY\n{md['k']}\n*DENSITY\n{md['rho'] * 1e-12:.4e}\n"
                        "*SPECIFIC HEAT\n1.0E9\n")
                f.write("*SOLID SECTION, ELSET=EALL, MATERIAL=M\n")
                f.write("*INITIAL CONDITIONS, TYPE=TEMPERATURE\nNALL, 40.0\n")
                f.write("*STEP\n*HEAT TRANSFER, STEADY STATE\n")
                f.write("*BOUNDARY\nNFOOT, 11, 11, 37.0\n")
                f.write("*DFLUX\n")
                for e, k, qq in zip(b["el"][free], b["fc"][free], q[free]):
                    f.write(f"{e},S{k},{qq * 1e-3:.6g}\n")
                f.write("*FILM\n")
                for e, k in zip(b["el"][free], b["fc"][free]):
                    f.write(f"{e},F{k},{FP.BOX_AIR},{FP.H_CONV * 1e-3:.6g}\n")
                for e, k in zip(b["el"][on_end], b["fc"][on_end]):
                    f.write(f"{e},F{k},{FP.T_HOPPER},{FP.H_JOINT * 1e-3:.6g}\n")
                f.write("*RADIATE\n")
                for e, k in zip(b["el"][free], b["fc"][free]):
                    f.write(f"{e},R{k},{FP.BOX_AIR},{eps_of(md)}\n")
                f.write("*NODE PRINT, NSET=NALL\nNT\n*END STEP\n")
            FP.run_ccx(job)
            t, _ = FP.read_dat(job)
            T = list(t.values())[0][:, 0]
            Tn = dict(zip(m["ntags"].tolist(), T))
            Ta = np.array([Tn[n] for n in np.unique(m["tets"][m["body"] == 0].ravel())])
            Tb = np.array([Tn[n] for n in np.unique(m["tets"][m["body"] == 1].ravel())])
            rows.append(dict(material=mat, A=A, duty=round(duty, 2), alpha=md["alpha1070"], eps=eps_of(md),
                             flux_mean_W_m2=round(float(np.average(E[free], weights=b["area"][free])), 0),
                             arm_mean_C=round(float(Ta.mean()), 1), arm_max_C=round(float(Ta.max()), 1),
                             bracket_mean_C=round(float(Tb.mean()), 1), bracket_max_C=round(float(Tb.max()), 1),
                             HDT045=md["HDT045"], Tg=md["Tg"]))
            print("   ", rows[-1], flush=True)
    merge_rows(results, "scatter", dict(rows=rows, park_x=park_x, sources=len(src), floor_W_m2=FP.FLOOR_W_M2,
                                        h=FP.H_CONV, nodes=int(len(m["ntags"])), elements=int(len(m["tets"]))), mats)


# --------------------------------------------------------------------------------------------------------------------
def case_recoater(results, mats=None):
    """../fea_printed.py's case_recoater, unchanged, at each variant's arm temperature (A 0.3, no dwell)."""
    temps = {}
    for r in results.get("scatter", {}).get("rows", []):
        if r["A"] == 0.3:
            temps[r["material"]] = max(40.0, r["arm_mean_C"])
    mats = mats or ["6061-T6", "PPS-CF (FDM)", "PPS-CF, Al tape (FDM)", "PPS-CF, white coat (FDM)", "PPA-CF (FDM)",
                    "PPA-CF, Al tape (FDM)", "PC, white coat (FDM)"]
    sub = {}
    FP.case_recoater(sub, mats=mats, temps=temps)
    merge_rows(results, "recoater", sub["recoater"], mats)


# --------------------------------------------------------------------------------------------------------------------
def case_nozzle(results, mats=None):
    """../fea_printed.py's case_nozzle with a per-material emissivity on the outer faces. Two variants of the printed
    body: whole outside taped, and whole outside painted white; both at A 0.3 (more reflected light), bounding and
    calibrated conditions."""
    import ft_model as M
    gas = M.t3_gas()
    nz = gas["noz"]
    m = FP.mesh("nozzle", [("body", FP.fab_piece("MK-27a").solid), ("base", FP.fab_piece("MK-27b").solid)], hmax=2.0)
    b = m["bnd"]
    y_exit = nz["y"][1]
    on_bottom = (np.abs(b["cen"][:, 2] - 0.0) < 1e-3) & (b["n"][:, 2] < -0.99)
    x0, x1 = nz["x"]
    y0, y1 = nz["y"]
    inner = ((b["cen"][:, 0] > x0 + 0.5) & (b["cen"][:, 0] < x1 - 0.5) & (b["cen"][:, 1] > y0 + 0.5) &
             (b["cen"][:, 1] < y1 - 0.05) & (b["cen"][:, 2] > 0.05) & (b["cen"][:, 2] < nz["z"][1] - 0.05))
    slot_ch = inner & (b["cen"][:, 1] > nz["slot"]["y"][0] - 0.1)
    inner_up = inner & ~slot_ch
    exit_face = (np.abs(b["cen"][:, 1] - y_exit) < 1e-3) & (b["n"][:, 1] > 0.99)
    outer = ~(on_bottom | inner)
    src = FP.scatter_sources()
    rows = []
    conds = [("bounding", FP.H_INT, FP.T_BED), ("calibrated", 120.0, FP.T_SINK_EXIT_VF)]
    mats = mats or ["6061-T6, eps 0.1", "PPS-CF (FDM)", "PPS-CF, Al tape (FDM)", "PPS-CF, white coat (FDM)",
                    "PPS-CF, fouled coat (FDM)"]
    for cond, h_int, t_sink_exit in conds:
        for mat in mats:
            md = MAT.MATS[mat]
            A = 0.3
            P_r = FP.LASER_W * (1 - A)
            E = (FP.lambert_flux(b["cen"], b["n"], P_r, src) + FP.FLOOR_W_M2) * FP.DUTY["no_dwell"]
            q = md["alpha1070"] * E
            tag = "".join(ch for ch in mat if ch.isalnum())[:24]
            job = f"hnz_{cond[:3]}_{tag}"
            with open(FP.RUN / f"{job}.inp", "w") as f:
                f.write("*HEADING\nnozzle (issue 445)\n")
                FP.write_mesh(f, m)
                f.write(FP.nset("NBOT", np.unique(b["tri"][on_bottom].ravel())))
                f.write("*PHYSICAL CONSTANTS, ABSOLUTE ZERO=-273.15, STEFAN BOLTZMANN=5.669E-11\n")
                f.write(f"*MATERIAL, NAME=MB\n*CONDUCTIVITY\n{md['k']}\n*DENSITY\n{md['rho'] * 1e-12:.4e}\n"
                        "*SPECIFIC HEAT\n1.0E9\n")
                f.write("*MATERIAL, NAME=MP\n*CONDUCTIVITY\n0.25\n*DENSITY\n1.3e-9\n*SPECIFIC HEAT\n1.0E9\n")
                f.write("*SOLID SECTION, ELSET=B0, MATERIAL=MB\n*SOLID SECTION, ELSET=B1, MATERIAL=MP\n")
                f.write("*INITIAL CONDITIONS, TYPE=TEMPERATURE\nNALL, 100.0\n")
                f.write("*STEP\n*HEAT TRANSFER, STEADY STATE\n*FILM\n")
                for e, k in zip(b["el"][on_bottom], b["fc"][on_bottom]):
                    f.write(f"{e},F{k},{FP.T_BLOCK_FRONT},{2000.0 * 1e-3:.6g}\n")
                for e, k in zip(b["el"][inner_up], b["fc"][inner_up]):
                    f.write(f"{e},F{k},{FP.T_ARGON[0]},{h_int * 1e-3:.6g}\n")
                for e, k, c in zip(b["el"][slot_ch], b["fc"][slot_ch], b["cen"][slot_ch]):
                    tg = FP.T_ARGON[0] + (FP.T_ARGON[1] - FP.T_ARGON[0]) * np.clip(
                        (c[1] - nz["slot"]["y"][0]) / (nz["slot"]["y"][1] - nz["slot"]["y"][0]), 0, 1)
                    f.write(f"{e},F{k},{tg:.2f},{h_int * 1e-3:.6g}\n")
                for e, k in zip(b["el"][outer], b["fc"][outer]):
                    f.write(f"{e},F{k},{FP.BOX_AIR},{FP.H_CONV * 1e-3:.6g}\n")
                f.write("*RADIATE\n")
                for e, k, n_ in zip(b["el"][outer], b["fc"][outer], b["n"][outer]):
                    Ts = t_sink_exit if (n_[1] > 0.7) else FP.BOX_AIR
                    f.write(f"{e},R{k},{Ts},{eps_of(md)}\n")
                f.write("*DFLUX\n")
                for e, k, qq in zip(b["el"][outer], b["fc"][outer], q[outer]):
                    f.write(f"{e},S{k},{qq * 1e-3:.6g}\n")
                f.write("*NODE PRINT, NSET=NALL\nNT\n*END STEP\n")
            FP.run_ccx(job)
            t, _ = FP.read_dat(job)
            T = list(t.values())[0][:, 0]
            Tn = dict(zip(m["ntags"].tolist(), T))
            bn = np.unique(m["tets"][m["body"] == 0].ravel())
            Tb = np.array([Tn[n] for n in bn])
            zb = m["xyz"][m["idx"][bn], 2]
            ex_nodes = np.unique(b["tri"][exit_face & (b["body"] == 0)].ravel())
            Tex = np.array([Tn[n] for n in ex_nodes]) if len(ex_nodes) else np.array([np.nan])
            rows.append(dict(material=mat, condition=cond, A=A, alpha=md["alpha1070"], eps=eps_of(md),
                             body_mean_C=round(float(Tb.mean()), 1), body_max_C=round(float(Tb.max()), 1),
                             body_lowest_2mm_mean_C=round(float(Tb[zb < 4.0].mean()), 1),
                             exit_face_max_C=round(float(Tex.max()), 1), HDT045=md["HDT045"], Tg=md["Tg"]))
            print("   ", rows[-1], flush=True)
    merge_rows(results, "nozzle", dict(rows=rows, nodes=int(len(m["ntags"])), elements=int(len(m["tets"]))), mats)


# --------------------------------------------------------------------------------------------------------------------
def dagger(res, r):
    """' †' for a row meshed in a separate run (see merge_rows)."""
    n = r.get("mesh_nodes")
    return " †" if n and res.get("nodes") and n != res["nodes"] else ""


def footnote(res):
    odd = sorted({(r.get("run"), r.get("mesh_nodes")) for r in res["rows"] if dagger(res, r)})
    if not odd:
        return []
    runs = "; ".join(f"{run}, {n:,} nodes" for run, n in odd)
    return [f"† From a separate run ({runs}); the other rows used {res['nodes']:,} nodes. Gmsh meshes the same "
            "geometry slightly differently from run to run.", ""]


def report(results):
    md = ["# CalculiX reruns, issue 445: taped and painted printed parts", "",
          f"Made {results.get('made', '')} by [`fea_coated.py`](../fea_coated.py), with "
          "[`../../fea_printed.py`](../../fea_printed.py)'s geometry, mesh, light model and boundary conditions. "
          "Surface values are estimates ([`../details.md`](../details.md#calculix-reruns) gives them).", ""]
    sc = results.get("scatter")
    if sc:
        md += ["## Recoater arm and bracket parked beside the bed (MK-28d/e)", "",
               "| Material and surface | α 1070 | ε | Arm mean / max (°C), A 0.3, no dwell | Arm mean (°C), A 0.6, "
               "+10 K dwell | Bracket max (°C), A 0.3 | Tg (°C) |", "|---|---:|---:|---|---:|---:|---:|"]
        by = {}
        for r in sc["rows"]:
            by.setdefault(r["material"], {})[r["A"]] = r
        for mat, d in by.items():
            a, c = d.get(0.3), d.get(0.6)
            md.append(f"| {mat}{dagger(sc, a)} | {a['alpha']:.2f} | {a['eps']:.2f} | "
                      f"{a['arm_mean_C']:.1f} / {a['arm_max_C']:.1f} | "
                      f"{c['arm_mean_C']:.1f} | {a['bracket_max_C']:.1f} | {a['Tg'] if a['Tg'] else '–'} |")
        md.append("")
        md += footnote(sc)
    rc = results.get("recoater")
    if rc:
        base = [r for r in rc["rows"] if r["material"] == "6061-T6"][0]
        md += ["## Recoater stiffness at those temperatures", "",
               "| Material and surface | T (°C) | Blade sag, full (µm) | Rise as the powder runs out (µm) | "
               "Creep in 10 h (µm, est.) | Drag z (µm/N) | Lift (µm/N) | f1 (Hz) | Drag z vs 6061 |",
               "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for r in rc["rows"]:
            md.append(f"| {r['material']}{dagger(rc, r)} | {r['T_C']:.0f} | {abs(r['sag_full_um']):,.0f} | "
                      f"{abs(r['rise_as_hopper_empties_um']):,.0f} | {abs(r['creep_drift_10h_um']):,.0f} | "
                      f"{abs(r['drag_z_um_per_N']):.1f} | {abs(r['lift_z_um_per_N']):.0f} | {r['f1_Hz']:.0f} | "
                      f"{abs(r['drag_z_um_per_N']) / abs(base['drag_z_um_per_N']):.0f}x |")
        md.append("")
        md += footnote(rc)
    nzr = results.get("nozzle")
    if nzr:
        md += ["## T3 slot nozzle body on the block (MK-27a on MK-27b), A 0.3", "",
               "| Body and surface | Condition | α 1070 | ε | Mean (°C) | Lowest 2 mm (°C) | Exit face max (°C) | "
               "Body max (°C) | HDT 0.45 MPa (°C) | Tg (°C) |", "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for r in nzr["rows"]:
            md.append(f"| {r['material']}{dagger(nzr, r)} | {r['condition']} | {r['alpha']:.2f} | {r['eps']:.2f} | "
                      f"{r['body_mean_C']:.1f} | {r['body_lowest_2mm_mean_C']:.1f} | {r['exit_face_max_C']:.1f} | "
                      f"{r['body_max_C']:.1f} | {r['HDT045'] or '–'} | {r['Tg'] or '–'} |")
        md.append("")
        md += footnote(nzr)
    asis = results.get("scatter_as_is")
    if asis:
        md += ["## Issue 260's scatter case as it runs on the current CAD", "",
               f"[`../../fea_printed.py`](../../fea_printed.py) unchanged: since PR 418 the arm's end face sits "
               f"{asis['gap_mm']:.2f} mm from the hopper face, so the 70 °C joint is empty. Run "
               f"{asis['rows'][0]['run']} (`fea_coated.py asis`).", "",
               "| Material | A | Arm mean / max (°C) | Bracket max (°C) |", "|---|---:|---|---:|"]
        for r in asis["rows"]:
            md.append(f"| {r['material']} | {r['A']:.1f} | {r['arm_mean_C']:.1f} / {r['arm_max_C']:.1f} | "
                      f"{r['bracket_max_C']:.1f} |")
        md.append("")
    (OUT / "fea_coated.md").write_text("\n".join(md) + "\n")


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "fea_coated.json"
    results = json.loads(path.read_text()) if path.exists() else {}
    t0 = time.time()
    if which in ("scatter", "all"):
        case_scatter(results)
    if which in ("recoater", "all"):
        case_recoater(results)
    if which in ("nozzle", "all"):
        case_nozzle(results)
    if which == "gf20":                         # PPS-GF20 bare and taped only, merged into the earlier results
        case_scatter(results, GF20)
        case_recoater(results, GF20)
        case_nozzle(results, GF20)
    if which == "asis":                         # issue 260's scatter case as it runs on the current CAD
        case_scatter_as_is(results)
    if which in ("all", "scatter", "recoater", "nozzle"):   # partial runs tag their own rows and keep this
        results["made"] = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())
    path.write_text(json.dumps(results, indent=1, default=float))
    report(results)
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
