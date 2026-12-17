"""(b) Crosstalk on the routed scan controller board (issue 551).

1. Per-unit-length coupling (C, L, kC, kL) from fieldsolve2d for the geometries the router made: two 0.2 mm tracks on
   In2.Cu (between the In1 plane and the B.Cu pour), on F.Cu (over In1) and on B.Cu (under In2), against their edge
   gap, and broadside (one track on In2.Cu, one on B.Cu, 0.21 mm apart) against their lateral offset.
2. Every pair of nets that runs together (routed_geometry.py: same-layer edge gap <= 1 mm, or broadside offset <= 1 mm)
   gets the weakly coupled near- and far-end crosstalk for its coupled length, against the victim's limit: 0.1 V on
   analog nets, the logic low-level margin on logic nets.
3. The worst runs are simulated in ngspice as coupled ladders (60 LC sections with mutual L and C) with the drivers'
   output resistance and the receivers' input capacitance, which also shows the aggressor's own ringing.

    /tmp/venv312/bin/python crosstalk.py       # out/crosstalk.json, img/crosstalk_*.png (+ img/video/)
"""
from __future__ import annotations

import json
import math
import pathlib
import subprocess
import tempfile

import numpy as np

import fieldsolve2d as fs
import vizstyle as vz

HERE = pathlib.Path(__file__).resolve().parent
OUT, IMG = HERE / "out", HERE / "img"
W = 0.2                     # mm, the Default net class's track (the router's width on every signal here)
FINE = 0.005
GAPS = [0.15, 0.2, 0.3, 0.5, 0.75, 1.0]
OFFS = [0.0, 0.25, 0.5, 0.75, 1.0]
FULL = [(-1e9, 1e9)]

# Driver and receiver models (estimates from data-sheet classes; labeled in the output)
LOGIC_V = 3.3
TR_FAST, TR_SLOW = 1.5e-9, 5.0e-9      # RP2350 GPIO 10-90 % rise, fast / slow slew into ~10 pF (est.)
RS_DRV = 33.0                          # ohm, RP2350 / CA-IS37xx output resistance at 4-8 mA drive (est.)
C_IN = 4e-12                           # F, a CMOS input plus its pad (CA-IS3741 ~2 pF, 74LVC ~3.5 pF; est.)
MARGIN_LOGIC = 0.8                     # V, LVCMOS V_IL(max) at 3.3 V (data-sheet class) - what a low-held victim may see
LIMIT_ANALOG = 0.1                     # V, the analog limit given for AOUT and its chain
ANALOG = {"AOUT", "OPA_OUT", "OPA_IN", "OPA_FB", "DAC_OUT", "VREF_2V5", "BUCK_FB"}
SAFETY = {"WD_HB", "WD_CLR", "ARM", "GATE_REQ", "GATE_DRV", "HB_OK", "SYNC_OK", "NARM", "NGATE", "ARM_L",
          "GATE_DRV_L", "GATE_OUT", "WDH_RC", "WDS_RC", "WDH_C", "WDS_C"}
SUPPLIES = {"+3V3", "+5V", "+3V3_H", "+5V_H", "+5V_L", "+12V_L", "+24V", "+24V_F", "+24V_IN", "VSYS", "+3V3_AUX",
            "GND", "GND_H", "GND_L", "0V_F"}


def pair_params(kind, d):
    if kind == "In2.Cu":
        tr = [("a", "In2.Cu", 0.0, W), ("b", "In2.Cu", W + d, W)]
        planes = {"In1.Cu": FULL, "B.Cu": FULL}
    elif kind == "F.Cu":
        tr = [("a", "F.Cu", 0.0, W), ("b", "F.Cu", W + d, W)]
        planes = {"In1.Cu": FULL}
    elif kind == "B.Cu":
        tr = [("a", "B.Cu", 0.0, W), ("b", "B.Cu", W + d, W)]
        planes = {"In2.Cu": FULL, "In1.Cu": FULL}
    else:                                       # broadside: In2 track over a B.Cu track, d = center offset
        tr = [("a", "In2.Cu", 0.0, W), ("b", "B.Cu", d, W)]
        planes = {"In1.Cu": FULL}
    S = fs.stack_section(tr, planes, air=4.0)
    S.grid(fine=FINE, coarse=0.12)
    C, C0 = S.capacitance(), S.capacitance(air=True)
    L = fs.MU0 * fs.EPS0 * np.linalg.inv(C0)
    tpd = math.sqrt(L[0, 0] * C[0, 0])          # s/m, line a alone (approx.)
    z0 = math.sqrt(L[0, 0] / C[0, 0])
    return dict(kind=kind, d_mm=d, C11_pF_per_mm=C[0, 0] * 1e9, C22_pF_per_mm=C[1, 1] * 1e9,
                Cm_pF_per_mm=-C[0, 1] * 1e9, L11_nH_per_mm=L[0, 0] * 1e6, L22_nH_per_mm=L[1, 1] * 1e6,
                Lm_nH_per_mm=L[0, 1] * 1e6, kC=-C[0, 1] / math.sqrt(C[0, 0] * C[1, 1]),
                kL=L[0, 1] / math.sqrt(L[0, 0] * L[1, 1]), Z0=z0, tpd_ps_per_mm=tpd * 1e9)


def tables():
    t = {}
    for kind in ("In2.Cu", "F.Cu", "B.Cu"):
        t[kind] = [pair_params(kind, g) for g in GAPS]
    t["In2.Cu/B.Cu"] = [pair_params("broadside", o) for o in OFFS]
    return t


def interp(tab, kind, d):
    rows = tab[kind]
    xs = np.array([r["d_mm"] for r in rows])
    out = {}
    for k in ("Cm_pF_per_mm", "Lm_nH_per_mm", "kC", "kL", "C11_pF_per_mm", "L11_nH_per_mm", "Z0", "tpd_ps_per_mm"):
        out[k] = float(np.interp(d, xs, [r[k] for r in rows]))
    return out


def estimate(tab, run_list, tr):
    """Weakly coupled, matched-line crosstalk summed over a net pair's runs (each run at its own gap/layer)."""
    nxt = fxt = 0.0
    for r in run_list:
        p = interp(tab, r["layer"], r["gap_mm"] if r["layer"] != "In2.Cu/B.Cu" else r["cc_mm"])
        Td = r["length_mm"] * p["tpd_ps_per_mm"] * 1e-12
        kb = 0.25 * (p["kC"] + p["kL"])
        nxt += kb * LOGIC_V * min(1.0, 2 * Td / tr)
        fxt += 0.5 * abs(p["kC"] - p["kL"]) * Td / tr * LOGIC_V
    gs = (RS_DRV - 56.0) / (RS_DRV + 56.0)
    return dict(next_V=nxt, fext_V=fxt, far_open_bound_V=2 * (fxt + abs(gs) * nxt))


# --------------------------------------------------------------------------------------------------------------------
# ngspice: two coupled lines as an LC ladder
# --------------------------------------------------------------------------------------------------------------------
def ladder(p, length_mm, tr, n=60, rs=RS_DRV, c_in=C_IN, victim_rs=RS_DRV, tstop=40e-9):
    dz = length_mm / n
    L1 = p["L11_nH_per_mm"] * dz * 1e-9
    Lm = p["Lm_nH_per_mm"] * dz * 1e-9
    Cg = (p["C11_pF_per_mm"] - p["Cm_pF_per_mm"]) * dz * 1e-12
    Cm = p["Cm_pF_per_mm"] * dz * 1e-12
    k = Lm / L1
    lines = ["* coupled ladder", f"Va src 0 PULSE(0 {LOGIC_V} 1n {tr / 0.8:.4g} {tr / 0.8:.4g} 100n 200n)",
             f"Rsa src a0 {rs}", f"Rsb 0 b0 {victim_rs}"]
    for i in range(n):
        lines += [f"La{i} a{i} a{i + 1} {L1:.6g}", f"Lb{i} b{i} b{i + 1} {L1:.6g}", f"K{i} La{i} Lb{i} {k:.6f}",
                  f"Ca{i} a{i + 1} 0 {Cg:.6g}", f"Cb{i} b{i + 1} 0 {Cg:.6g}", f"Cm{i} a{i + 1} b{i + 1} {Cm:.6g}"]
    lines += [f"Cla a{n} 0 {c_in}", f"Clb b{n} 0 {c_in}",
              f".tran 10p {tstop}", ".control", "run",
              f"wrdata {{OUT}} v(a{n}) v(b0) v(b{n}) v(a0)", "quit", ".endc", ".end"]
    with tempfile.TemporaryDirectory() as td:
        cir = pathlib.Path(td) / "c.cir"
        dat = pathlib.Path(td) / "c.dat"
        cir.write_text("\n".join(lines).replace("{OUT}", str(dat)))
        subprocess.run(["ngspice", "-b", str(cir)], capture_output=True, timeout=300)
        d = np.loadtxt(dat)
    t = d[:, 0]
    return dict(t=t, a_far=d[:, 1], b_near=d[:, 3], b_far=d[:, 5], a_near=d[:, 7])


def main():
    tab = tables()
    geo = json.load(open(OUT / "routed_geometry.json"))
    rows = []
    for r in geo["coupled"]:
        a, b = r["a"], r["b"]
        if r["coupled_mm"] < 2.0 or (a in SUPPLIES and b in SUPPLIES):
            continue
        for agg, vic in ((a, b), (b, a)):
            if agg in SUPPLIES or vic in SUPPLIES:
                continue
            e1 = estimate(tab, r["runs"], TR_FAST)
            lim = LIMIT_ANALOG if vic in ANALOG else MARGIN_LOGIC
            rows.append(dict(aggressor=agg, victim=vic, victim_class="analog" if vic in ANALOG else
                             ("safety logic" if vic in SAFETY else "logic"), domain=r["domain_a"],
                             coupled_mm=r["coupled_mm"],
                             min_gap_mm=r["min_gap_mm"], by_layer=r["by_layer"], next_V=e1["next_V"],
                             fext_V=e1["fext_V"], far_open_bound_V=e1["far_open_bound_V"], limit_V=lim,
                             ratio=max(e1["next_V"], e1["far_open_bound_V"]) / lim))
    rows.sort(key=lambda x: -x["ratio"])
    # ngspice on the worst distinct net pairs, each as one coupled ladder over its total coupled length at the
    # spacing of its longest run (conservative: every run taken at the closest spacing of that kind)
    sims, done = {}, set()
    for r in rows:
        key = tuple(sorted((r["aggressor"], r["victim"])))
        if key in done or len(done) >= 4:
            continue
        done.add(key)
        runs = next(c for c in geo["coupled"] if {c["a"], c["b"]} == set(key))["runs"]
        main_kind = max({x["layer"] for x in runs}, key=lambda k: sum(x["length_mm"] for x in runs if x["layer"] == k))
        dmin = min((x["cc_mm"] if main_kind == "In2.Cu/B.Cu" else x["gap_mm"]) for x in runs if x["layer"] == main_kind)
        p = interp(tab, main_kind, dmin)
        length = r["coupled_mm"]
        for tr in (TR_FAST, TR_SLOW):
            s = ladder(p, length, tr)
            th = LOGIC_V / 2
            a = s["a_far"]
            i_cross = int(np.argmax(a > th))
            recross = bool(np.any(a[i_cross:] < th)) if i_cross > 0 else False
            sims[f"{r['aggressor']} -> {r['victim']}, tr {tr * 1e9:.1f} ns"] = dict(
                aggressor=r["aggressor"], victim=r["victim"], tr_ns=tr * 1e9,
                coupled_mm=length, spacing_mm=dmin, layer=main_kind, victim_near_peak_V=float(np.max(np.abs(s["b_near"]))),
                victim_far_peak_V=float(np.max(np.abs(s["b_far"]))), aggressor_far_overshoot_V=float(a.max() - LOGIC_V),
                aggressor_recrosses_threshold=recross,
                trace=dict(t_ns=(s["t"][::10] * 1e9).round(3).tolist(), a_far=s["a_far"][::10].round(4).tolist(),
                           b_far=s["b_far"][::10].round(4).tolist(), b_near=s["b_near"][::10].round(4).tolist()))
    out = dict(label="simulated (fieldsolve2d coupling + weakly coupled line formulas + ngspice ladders); drivers and "
                     "receivers are estimates", width_mm=W, tables=tab,
               assumptions=dict(logic_V=LOGIC_V, tr_fast_s=TR_FAST, tr_slow_s=TR_SLOW, rs_driver_ohm=RS_DRV,
                                c_in_F=C_IN, logic_margin_V=MARGIN_LOGIC, analog_limit_V=LIMIT_ANALOG),
               pairs=rows, ngspice=sims)
    (OUT / "crosstalk.json").write_text(json.dumps(out, indent=1))
    for r in rows[:20]:
        print(f"{r['aggressor']:10s} -> {r['victim']:10s} {r['coupled_mm']:6.1f} mm gap {r['min_gap_mm']:.3f}: NEXT "
              f"{r['next_V'] * 1e3:6.1f} mV, FEXT {r['fext_V'] * 1e3:5.1f} mV, open-end bound "
              f"{r['far_open_bound_V'] * 1e3:6.1f} mV vs {r['limit_V']:.2f} V")
    for k, v in sims.items():
        print(k, {kk: (round(vv, 3) if isinstance(vv, float) else vv) for kk, vv in v.items() if kk != "trace"})
    for kind, rr in tab.items():
        print(kind, [(round(x["d_mm"], 2), round(x["kC"], 3), round(x["kL"], 3), round(x["Z0"], 1)) for x in rr])
    plots(out)


def plots(out):
    tab = out["tables"]
    for video in (False, True):
        fsz = 24 if video else 9
        fig = vz.figure(video, w=7.6, h=4.4)
        ax = fig.add_subplot(111)
        same = [np.mean([0.25 * (tab[k][i]["kC"] + tab[k][i]["kL"]) * 100 for k in ("In2.Cu", "F.Cu", "B.Cu")])
                for i in range(len(GAPS))]
        spread = max(abs(0.25 * (tab[k][i]["kC"] + tab[k][i]["kL"]) * 100 - same[i])
                     for k in ("In2.Cu", "F.Cu", "B.Cu") for i in range(len(GAPS)))
        bs = [0.25 * (r["kC"] + r["kL"]) * 100 for r in tab["In2.Cu/B.Cu"]]
        ax.plot(GAPS, same, color=vz.SERIES[0], marker="o")
        ax.plot(OFFS, bs, color=vz.SERIES[1], marker="o")
        ax.text(GAPS[-1] + 0.03, same[-1] + 0.6, f"same layer: F.Cu, In2.Cu or B.Cu\n(agree within {spread:.1f} points),"
                " vs edge gap", color=vz.INK, va="bottom", fontsize=fsz)
        ax.text(OFFS[-1] + 0.03, bs[-1], "In2.Cu over B.Cu (0.21 mm apart),\nvs lateral offset", color=vz.INK,
                va="center", fontsize=fsz)
        ax.axvline(0.152, color=vz.AXIS, lw=1.0)
        ax.text(0.17, 0.6, "router's clearance, 0.15 mm", color=vz.INK2, fontsize=fsz, va="bottom")
        ax.set_xlim(0, 1.75)
        ax.set_ylim(0, 35)
        ax.set_xlabel("Spacing, mm (two 0.2 mm tracks)")
        ax.set_ylabel("Near-end coefficient Kb, % of the edge")
        ax.set_title("Near-end crosstalk coefficient between two tracks (simulated)", loc="left")
        vz.save(fig, IMG, "crosstalk_kb", video)
        # the worst run's waveforms
        k0 = next(k for k, v in out["ngspice"].items() if abs(v["tr_ns"] - 1.5) < 1e-6)
        sim0 = out["ngspice"][k0]
        s = sim0["trace"]
        agg, vic = sim0["aggressor"], sim0["victim"]
        fig = vz.figure(video, w=7.6, h=4.4)
        ax = fig.add_subplot(111)
        t = np.array(s["t_ns"])
        ax.plot(t, s["a_far"], color=vz.SERIES[0])
        ax.plot(t, s["b_far"], color=vz.SERIES[1])
        ax.plot(t, s["b_near"], color=vz.SERIES[2])
        ax.axhline(MARGIN_LOGIC, color=vz.CRITICAL, lw=1.0)
        ax.text(39, MARGIN_LOGIC + 0.08, "logic low margin 0.8 V", color=vz.CRITICAL, ha="right", fontsize=fsz)
        ax.text(14, 3.45, f"{agg} at its receiver (far end)", color=vz.INK, fontsize=fsz)
        j = int(np.argmax(np.abs(s["b_far"])))
        ax.annotate(f"{vic} at its receiver (far end)", (t[j], s["b_far"][j]), (11, 1.45), color=vz.INK,
                    fontsize=fsz, arrowprops=dict(arrowstyle="-", color=vz.INK2, lw=0.8))
        k = int(np.argmax(np.abs(s["b_near"])))
        ax.annotate(f"{vic} at its driver (near end)", (t[k], s["b_near"][k]), (14, 0.35), color=vz.INK,
                    fontsize=fsz, arrowprops=dict(arrowstyle="-", color=vz.INK2, lw=0.8))
        ax.set_xlim(0, 40)
        ax.set_ylim(-0.5, 4.5)
        ax.set_xlabel("Time, ns")
        ax.set_ylabel("V")
        where = "under" if sim0["layer"] == "In2.Cu/B.Cu" else "beside"
        ax.set_title(f"{agg} {where} {vic} for {sim0['coupled_mm']:.0f} mm ({sim0['layer']}), 1.5 ns edges "
                     "(simulated)", loc="left")
        vz.save(fig, IMG, "crosstalk_worst_pair", video)


if __name__ == "__main__":
    main()
