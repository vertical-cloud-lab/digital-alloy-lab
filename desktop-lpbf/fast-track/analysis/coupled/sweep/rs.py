"""Sweeps of the tuning variables and response surfaces (issue 424).

    python rs.py column     # Q1: laser power x interlayer delay (x absorptivity, x argon flow) -> growth per layer
    python rs.py window     # Q2: laser power x slide soot (x lid temperature) -> window and slide temperature, focus shift
    python rs.py head       # Q4: chilled-water flow x inlet stability -> the scan head's temperature swing and the spot's drift
    python rs.py gas        # Q3: argon flow x nozzle (REF, OPT) -> spatter back on the part, fume caught, shear (out/q3)
    python rs.py plots      # the figures (figures/rs_*.png) from out/sweep/*.json

Response surfaces are full quadratics in the two swept variables, fitted by least squares to the model runs; each fit's
R^2 and largest residual are stored with it. The models swept are the coupled study's own: column.py (Q1; the argon
flow enters through the cross-flow's h, scaled from the heated CFD's 17.2 W/m2K at 86 L/min as (Q/86)^0.5, the
laminar boundary layer's law), window.py (Q2, CalculiX), the head model below (Q4) and the heated CFD runs (Q3).
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
CPL = HERE.parent
sys.path.insert(0, str(CPL))
sys.path.insert(0, str(CPL / "q1_bed"))
sys.path.insert(0, str(CPL / "q2_window"))
OUT = CPL / "out/sweep"
FIG = CPL / "figures"

# chart chrome (the dataviz reference palette)
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
S1, S2, S3, S4 = "#257de0", "#f47230", "#00b894", "#f2a600"
CRIT, WARN = "#dc3c3d", "#fbb315"
BLUES = ["#cce3fd", "#b6d5f8", "#9dc8f7", "#84b9f3", "#6aabf1", "#519ced", "#338ced", "#257de0", "#2370cd",
         "#1b64be", "#1757ac", "#0f4a96", "#0e3d7e"]


def quad_fit(x, y, z):
    X = np.c_[np.ones_like(x), x, y, x * x, y * y, x * y]
    c, *_ = np.linalg.lstsq(X, z, rcond=None)
    zp = X @ c
    ss = float(np.sum((z - z.mean()) ** 2)) or 1e-12
    return dict(coef=c.tolist(), terms=["1", "x", "y", "x^2", "y^2", "xy"], r2=1 - float(np.sum((z - zp) ** 2)) / ss,
                max_abs_resid=float(np.max(np.abs(z - zp))))


def quad_eval(fit, x, y):
    c = fit["coef"]
    return c[0] + c[1] * x + c[2] * y + c[3] * x * x + c[4] * y * y + c[5] * x * y


# ------------------------------------------------------------------ Q1: the column model
def column():
    import column as C
    import params as P
    import twoway as TW
    g86, _ = TW.cfd_gas()
    base = P.PROCESS["AlSi10Mg"]
    rows = []
    for A in (0.45, 0.6):
        for lpm in (60.0, 86.0, 110.0):
            gas = C.Gas(h_top=g86.h_top * (lpm / 86.0) ** 0.5, T_gas_C=g86.T_gas_C, label=f"{lpm:g} L/min")
            for Pw in (150.0, 200.0, 250.0, 300.0):
                for d in (0.0, 10.0, 20.0, 40.0, 60.0):
                    key = f"sw_{Pw:g}_{d:g}"
                    P.PROCESS[key] = dict(E_layer=base["E_layer"] * Pw / 300.0, t_cycle=base["t_cycle"] + d,
                                          t_recoat=base["t_recoat"] + d)
                    s, _ = C.simulate(C.Case(alloy=key, A=A, gas=gas, name=key))
                    rows.append(dict(A=A, lpm=lpm, P_W=Pw, delay_s=d, worst_layer_um=s["growth_max_layer_um"],
                                     total_um=s["growth_total_um"], rise_K=s["Tp_rise_K"], build_h=s["build_h"],
                                     layers_over_3um=s["layers_over_3um"]))
            print("column", A, lpm, "done", flush=True)
    fits = {}
    for A in (0.45, 0.6):
        for lpm in (60.0, 86.0, 110.0):
            r = [q for q in rows if q["A"] == A and q["lpm"] == lpm]
            x = np.array([q["P_W"] for q in r]); y = np.array([q["delay_s"] for q in r])
            for m in ("worst_layer_um", "total_um", "rise_K"):
                fits[f"A{A}_{lpm:g}_{m}"] = quad_fit(x, y, np.array([q[m] for q in r]))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "column.json").write_text(json.dumps(dict(rows=rows, fits=fits, note="x = laser power W, y = added interlayer delay s"), indent=1))
    return rows, fits


# ------------------------------------------------------------------ Q2: the window and slide
def window():
    import window as W
    rows = []
    for lid in (25.0, 45.0, 65.0):
        gs = W.GasSide(f"lid {lid:g} C", T_gas_C=37.0, h_low=4.0, T_lid_C=lid, T_walls_C=max(40.0, lid - 10.0))
        for Pw in (150.0, 225.0, 300.0):
            for soot in (0.0, 0.005, 0.01, 0.02):
                ls = W.Load("slide", P_W=Pw, face_low=max(soot, 200e-6), bulk_ppm_cm=20.0)
                lw = W.Load("window", P_W=Pw)
                rw, rs_, _, _ = W.solve_stack(lw, ls, gs, iters=3)
                rows.append(dict(lid_C=lid, P_W=Pw, soot=soot, win_T_max_C=rw["T_max_C"], win_T_seat_C=rw["T_seat_C"],
                                 slide_T_max_C=rs_["T_max_C"], win_sigma_MPa=rw["sigma_max_MPa"],
                                 slide_sigma_MPa=rs_["sigma_max_MPa"],
                                 focus_shift_mm=rw["focus_shift_mm"] + rs_["focus_shift_mm"]))
            print("window", lid, Pw, "done", flush=True)
    fits = {}
    for lid in (25.0, 45.0, 65.0):
        r = [q for q in rows if q["lid_C"] == lid]
        x = np.array([q["P_W"] for q in r]); y = np.array([q["soot"] * 100 for q in r])
        for m in ("win_T_max_C", "slide_T_max_C", "focus_shift_mm", "slide_sigma_MPa"):
            fits[f"lid{lid:g}_{m}"] = quad_fit(x, y, np.array([q[m] for q in r]))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "window.json").write_text(json.dumps(dict(rows=rows, fits=fits, note="x = laser power W, y = slide soot %"), indent=1))
    return rows, fits


# ------------------------------------------------------------------ Q4: the scan head on chilled water
HEAD = dict(P_scan_W=60.0, P_idle_W=20.0, UA_W_K=30.0, UA_air_W_K=1.5, F_mm=254.4, half_field_mm=56.0,
            offset_urad_K=(15.0, 30.0), gain_ppm_K=(25.0, 100.0))


def head():
    """The head's temperature swing between idle and scanning, and from the water's inlet wander, and the spot's
    drift it causes: offset 15-30 urad/K x F, gain 25-100 ppm/K x the half field (SCANLAB's hurrySCAN sheets)."""
    rows = []
    for q in (0.5, 1.0, 2.0, 3.0, 5.0, 7.0):
        mcp = 1000.0 * 4186.0 * q / 60000.0                  # W/K
        for wander in (0.1, 0.3, 0.5, 1.0, 2.0, 4.0):
            dP = HEAD["P_scan_W"] - HEAD["P_idle_W"]
            swing = dP * (1.0 / HEAD["UA_W_K"] + 0.5 / mcp) + wander
            lo = swing * (HEAD["offset_urad_K"][0] * 1e-6 * HEAD["F_mm"] * 1e3 + HEAD["gain_ppm_K"][0] * 1e-6 * HEAD["half_field_mm"] * 1e3)
            hi = swing * (HEAD["offset_urad_K"][1] * 1e-6 * HEAD["F_mm"] * 1e3 + HEAD["gain_ppm_K"][1] * 1e-6 * HEAD["half_field_mm"] * 1e3)
            rows.append(dict(flow_lpm=q, inlet_wander_K=wander, head_swing_K=swing, drift_um_lo=lo, drift_um_hi=hi,
                             water_rise_K=HEAD["P_scan_W"] / mcp))
    air = dict(head_above_room_K=HEAD["P_scan_W"] / HEAD["UA_air_W_K"],
               note="air-cooled: 60 W through ~1.5 W/K of natural convection; SCANLAB's range is 25 +- 10 C")
    x = np.array([r["flow_lpm"] for r in rows]); y = np.array([r["inlet_wander_K"] for r in rows])
    fits = {m: quad_fit(x, y, np.array([r[m] for r in rows])) for m in ("drift_um_lo", "drift_um_hi")}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "head.json").write_text(json.dumps(dict(rows=rows, fits=fits, air=air, inputs=HEAD,
                                                   note="x = water flow L/min, y = inlet wander K"), indent=1))
    return rows


# ------------------------------------------------------------------ Q3: the gas (from the heated CFD runs)
GAS_CASES = {"xcoarse": {"REF": [("ref60_xc", 60.0), ("h200_xc", 86.0), ("ref110_xc", 110.0)],
                         "OPT": [("opt70_xc", 70.0), ("opt100_xc", 100.0), ("opt130_xc", 130.0)]},
             "medium": {"REF": [("ref60_m", 60.0), ("h200_m", 86.0), ("ref110_m", 110.0)],
                        "OPT": [("opt70_m", 70.0), ("opt100_m", 100.0), ("opt130_m", 130.0)]}}
# held out of the fits, to test the quadratics between their runs
GAS_CHECKS = {"medium": {"REF": [("ref75_m", 75.0)], "OPT": [("opt85_m", 85.0)]}}


def gas():
    """Rows for every run found; fits keyed '<nozzle>_<metric>' (x-coarse) and 'medium_<nozzle>_<metric>';
    the held-out runs (GAS_CHECKS) are scored against the fits, not fitted."""
    rows = []
    todo = [(check, mesh, fam, name, lpm) for check, table in ((False, GAS_CASES), (True, GAS_CHECKS))
            for mesh, fams in table.items() for fam, lst in fams.items() for name, lpm in lst]
    for check, mesh, fam, name, lpm in todo:
        p = CPL / "out/q3" / f"{name}.json"
        if not p.exists():
            continue
        d = json.loads(p.read_text())
        g, h = d["gas"], d["heat"]
        sp = g["spatter"]["AlSi10Mg"]["mean_over_sizes"]
        sp3 = g["spatter"]["316L"]["mean_over_sizes"]
        rows.append(dict(mesh=mesh, cells=h.get("ncells"), nozzle=fam, lpm=lpm, spatter_back_Al=sp["build"] + sp["plate"],
                         spatter_back_316L=sp3["build"] + sp3["plate"],
                         spatter_collector_Al=sp["collector"], fume_caught=g["fume"]["caught"],
                         sheet_3mm=g["sheet"]["z3"]["mean"], tau_max_plate_Pa=h["plate"]["tau_max_Pa"],
                         tau_mean_plate_Pa=h["plate"]["tau_mean_Pa"], h_plate=h["plate"]["h_vs_inlet"],
                         **({"check": True} if check else {})))
    fits = {}
    for mesh, fams in GAS_CASES.items():
        for fam in fams:
            r = [q for q in rows if q["nozzle"] == fam and q["mesh"] == mesh and not q.get("check")]
            if len(r) >= 3:
                x = np.array([q["lpm"] for q in r])
                for m in ("spatter_back_Al", "fume_caught", "tau_max_plate_Pa"):
                    c = np.polyfit(x, [q[m] for q in r], 2)
                    key = f"{fam}_{m}" if mesh == "xcoarse" else f"{mesh}_{fam}_{m}"
                    fits[key] = dict(coef=c.tolist(), terms=["x^2", "x", "1"], note=f"exact quadratic through 3 runs, {mesh} mesh")
    checks = []
    for q in rows:
        if not q.get("check"):
            continue
        for m in ("spatter_back_Al", "fume_caught", "tau_max_plate_Pa"):
            fk = f"{q['nozzle']}_{m}" if q["mesh"] == "xcoarse" else f"{q['mesh']}_{q['nozzle']}_{m}"
            if fk in fits:
                fv = float(np.polyval(fits[fk]["coef"], q["lpm"]))
                checks.append(dict(mesh=q["mesh"], nozzle=q["nozzle"], lpm=q["lpm"], metric=m, run=q[m], fit=round(fv, 5),
                                   miss=round(fv - q[m], 5)))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "gas.json").write_text(json.dumps(dict(rows=rows, fits=fits, checks=checks), indent=1))
    return rows


# ------------------------------------------------------------------ figures
def _style(ax):
    ax.tick_params(colors=INK2, labelsize=8)
    for s in ax.spines.values():
        s.set_color(AXIS)
    ax.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)


def _stamp(fig, text):
    try:
        fig.get_layout_engine().set(rect=(0, 0.05, 1, 0.95))
    except Exception:  # noqa: BLE001
        pass
    fig.text(0.01, 0.008, text, fontsize=6.5, color=INK2, ha="left", va="bottom")


def plots():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("blues", BLUES)
    FIG.mkdir(parents=True, exist_ok=True)
    made = []
    # Q1
    p = OUT / "column.json"
    if p.exists():
        d = json.loads(p.read_text())
        fig, axs = plt.subplots(1, 2, figsize=(9.2, 3.9), constrained_layout=True)
        for ax, A in zip(axs, (0.45, 0.6)):
            f = d["fits"][f"A{A}_86_worst_layer_um"]
            X, Y = np.meshgrid(np.linspace(150, 300, 61), np.linspace(0, 60, 61))
            Z = quad_eval(f, X, Y)
            cs = ax.contourf(X, Y, Z, levels=12, cmap=cmap)
            cl = ax.contour(X, Y, Z, levels=[3.0], colors=CRIT, linewidths=1.6, linestyles="--")
            ax.clabel(cl, fmt="3 µm (a tenth of the layer)", fontsize=7, colors=CRIT)
            pts = [r for r in d["rows"] if r["A"] == A and r["lpm"] == 86.0]
            ax.scatter([r["P_W"] for r in pts], [r["delay_s"] for r in pts], s=10, c=INK, zorder=3, label="column-model runs")
            ax.plot([300], [0], marker="*", ms=12, c=S2, mec="white", zorder=4, clip_on=False, label="the 300 W set, no dwell")
            ax.set_title(f"Worst layer's growth, absorptivity {A}  (fit R² {f['r2']:.3f})", fontsize=9, color=INK)
            ax.set_xlabel("laser power (W)", fontsize=8, color=INK2)
            ax.set_ylabel("added interlayer delay (s)", fontsize=8, color=INK2)
            _style(ax)
            cb = fig.colorbar(cs, ax=ax, shrink=0.9)
            cb.set_label("µm thinner powder layer", fontsize=8, color=INK2)
            cb.ax.tick_params(labelsize=7, colors=INK2)
        axs[0].legend(fontsize=7, loc="upper left", frameon=False)
        fig.suptitle("SIMULATED: FT-1T3 bed, AlSi10Mg, 86 L/min argon (h from the heated CFD)", fontsize=10, color=INK)
        _stamp(fig, "column.py: plate and block nodes, ftctl PI, rod fin, bars growing 30 µm a layer; quadratic response surface over 20 runs a panel")
        fig.savefig(FIG / "rs_q1_growth.png", dpi=150); plt.close(fig); made.append("rs_q1_growth.png")
    # Q2
    p = OUT / "window.json"
    if p.exists():
        d = json.loads(p.read_text())
        fig, axs = plt.subplots(1, 3, figsize=(12.5, 3.8), constrained_layout=True)
        X, Y = np.meshgrid(np.linspace(150, 300, 61), np.linspace(0, 2, 61))
        for ax, (lid, m, lab) in zip(axs, ((25.0, "win_T_max_C", "window's center (°C), ring on the 22 °C loop"),
                                           (65.0, "win_T_max_C", "window's center (°C), bare lid at 65 °C"),
                                           (45.0, "focus_shift_mm", "focus shift, window + slide (mm)"))):
            f = d["fits"][f"lid{lid:g}_{m}"]
            Z = quad_eval(f, X, Y)
            cs = ax.contourf(X, Y, Z, levels=12, cmap=cmap)
            if m == "win_T_max_C":
                cl = ax.contour(X, Y, Z, levels=[55.0, 65.0], colors=[WARN, CRIT], linewidths=1.6, linestyles="--")
                ax.clabel(cl, fmt={55.0: "55 °C", 65.0: "65 °C"}, fontsize=7)
            pts = [r for r in d["rows"] if r["lid_C"] == lid]
            ax.scatter([r["P_W"] for r in pts], [r["soot"] * 100 for r in pts], s=10, c=INK, zorder=3)
            ax.set_title(f"{lab}\n(quadratic fit R² {f['r2']:.3f}, worst miss {f['max_abs_resid']:.2g})", fontsize=8.5, color=INK)
            ax.set_xlabel("laser power (W)", fontsize=8, color=INK2)
            ax.set_ylabel("slide's absorbed share, lower face (%)", fontsize=8, color=INK2)
            _style(ax)
            cb = fig.colorbar(cs, ax=ax, shrink=0.9); cb.ax.tick_params(labelsize=7, colors=INK2)
        fig.suptitle("SIMULATED: fused-silica window Ø100×5 over a Ø101.6×1 cover slide, layer-mean scanning beam", fontsize=10, color=INK)
        _stamp(fig, "window.py: CalculiX CAX8 disks, pocket conduction + radiation, gas under the slide 37 °C (heated CFD), seats on the lid; quadratic fit over 12 runs a panel. "
                    "Dashed: 55 / 65 °C on the window's center (ftctl's thresholds, which it reads on the ring)")
        fig.savefig(FIG / "rs_q2_window.png", dpi=150); plt.close(fig); made.append("rs_q2_window.png")
    # Q4 head
    p = OUT / "head.json"
    if p.exists():
        d = json.loads(p.read_text())
        fig, ax = plt.subplots(figsize=(6.2, 3.8), constrained_layout=True)
        for wander, col, lab in ((0.3, S1, "loop or compressor chiller, inlet ±0.3 K"), (2.0, S2, "radiator chiller, inlet follows the room ±2 K")):
            r = [q for q in d["rows"] if q["inlet_wander_K"] == wander]
            x = [q["flow_lpm"] for q in r]
            ax.fill_between(x, [q["drift_um_lo"] for q in r], [q["drift_um_hi"] for q in r], color=col, alpha=0.25, lw=0)
            ax.plot(x, [0.5 * (q["drift_um_lo"] + q["drift_um_hi"]) for q in r], color=col, lw=2)
            ax.text(x[-1], 0.5 * (r[-1]["drift_um_lo"] + r[-1]["drift_um_hi"]), "  " + lab, fontsize=7, color=INK, va="center")
        ax.set_xlim(0, 11.5)
        ax.set_xlabel("chilled-water flow through the scan head (L/min)", fontsize=8, color=INK2)
        ax.set_ylabel("spot drift at the plate's edge (µm)", fontsize=8, color=INK2)
        ax.set_title("SIMULATED: hurrySCAN 25 drift from its temperature swing", fontsize=9.5, color=INK)
        _style(ax)
        _stamp(fig, "rs.py head(): 60 W scanning / 20 W idle, 30 W/K to the water; SCANLAB drift 15–30 µrad/K offset, 25–100 ppm/K gain (band)")
        fig.savefig(FIG / "rs_q4_head_drift.png", dpi=150); plt.close(fig); made.append("rs_q4_head_drift.png")
    # Q3 gas
    p = OUT / "gas.json"
    if p.exists():
        d = json.loads(p.read_text())
        if d["rows"]:
            fig, axs = plt.subplots(1, 3, figsize=(12.5, 3.7), constrained_layout=True)
            for ax, (m, lab, scale) in zip(axs, (("spatter_back_Al", "AlSi10Mg spatter back on the plate and part (%)", 100),
                                                  ("fume_caught", "fume caught by the collector (%)", 100),
                                                  ("tau_max_plate_Pa", "peak shear on the plate (Pa)", 1))):
                main = "medium" if any(f"medium_{f}_{m}" in d["fits"] for f in ("REF", "OPT")) else "xcoarse"
                for fam, col in (("REF", S1), ("OPT", S2)):
                    name = {"REF": "REF slot 120×4 (as drawn)", "OPT": "OPT slot 128×5 (Pareto pick)"}[fam]
                    for mesh in ("xcoarse", "medium"):
                        r = sorted([q for q in d["rows"] if q["nozzle"] == fam and q.get("mesh", "xcoarse") == mesh
                                    and not q.get("check")], key=lambda q: q["lpm"])
                        fk = f"{fam}_{m}" if mesh == "xcoarse" else f"medium_{fam}_{m}"
                        if not r or fk not in d["fits"]:
                            continue
                        lead = mesh == main
                        xs = np.linspace(r[0]["lpm"], r[-1]["lpm"], 60)     # the fitted quadratic through the three runs
                        ax.plot(xs, np.polyval(d["fits"][fk]["coef"], xs) * scale, color=col, lw=2 if lead else 1,
                                ls="-" if lead else (0, (3, 2)), alpha=1 if lead else 0.6)
                        ax.plot([q["lpm"] for q in r], [q[m] * scale for q in r], color=col, lw=0, marker="o",
                                ms=7 if lead else 5, mec="white" if lead else col, mfc=col if lead else "white",
                                label=name if lead else None)
                        if lead:
                            for q in (q for q in d["rows"] if q.get("check") and q["nozzle"] == fam and q["mesh"] == mesh):
                                ax.plot([q["lpm"]], [q[m] * scale], lw=0, marker="D", ms=6.5, mfc="white", mec=col, mew=1.8,
                                        zorder=6, label="held-out run (not in the fit)" if fam == "REF" else None)
                            wp = {"REF": 86.0, "OPT": 100.0}[fam]
                            for q in r:
                                if q["lpm"] == wp:
                                    ax.plot([wp], [q[m] * scale], marker="*", ms=13, color=col, mec="white", zorder=5)
                if m == "tau_max_plate_Pa":
                    ax.axhspan(0.0525, 0.1179, color=WARN, alpha=0.15, lw=0, label="63 µm AlSi10Mg pick-up band\n(Shao & Lu 2000)")
                    ax.legend(handles=[ax.get_legend_handles_labels()[0][-1]], fontsize=7, frameon=False, loc="upper left")
                ax.set_xlabel("argon flow (L/min)", fontsize=8, color=INK2)
                ax.set_title(lab, fontsize=9, color=INK)
                _style(ax)
            hs, ls = axs[0].get_legend_handles_labels()
            order = sorted(range(len(ls)), key=lambda i: ls[i].startswith("held-out"))   # the nozzles first
            axs[0].legend([hs[i] for i in order], [ls[i] for i in order], fontsize=7, frameon=False)
            if main == "medium":
                fig.suptitle("SIMULATED: heated half-chamber CFD, bed 200 °C, buoyantSimpleFoam k-ω SST (medium: 485 k REF / 600 k OPT cells; "
                             "dashed, hollow: x-coarse)", fontsize=10, color=INK)
            else:
                fig.suptitle("SIMULATED: heated half-chamber CFD, bed 200 °C, buoyantSimpleFoam k-ω SST (xcoarse: 86.5 k REF / 123 k OPT cells)", fontsize=10, color=INK)
            _stamp(fig, "q3_gas/runs.py + the Pareto study's gpost.py spatter tracker (2 alloys x 5 sizes x 1,800 a size); lines: quadratic through the 3 runs a nozzle; diamonds: runs held out of the fit; stars: 86 / 100 L/min working points")
            fig.savefig(FIG / "rs_q3_gas.png", dpi=150); plt.close(fig); made.append("rs_q3_gas.png")
    return made


if __name__ == "__main__":
    w = sys.argv[1]
    if w == "column":
        column()
    elif w == "window":
        window()
    elif w == "head":
        head()
    elif w == "gas":
        gas()
    elif w == "plots":
        print(plots())
