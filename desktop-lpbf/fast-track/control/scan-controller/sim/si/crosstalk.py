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
LIMIT_ANALOG = 0.1                     # V, 1 % of the 0-10 V output span at AOUT (estimate)
ANALOG = {"AOUT", "OPA_OUT", "OPA_IN", "OPA_FB", "DAC_OUT", "VREF_2V5", "BUCK_FB"}
ANALOG_IN = {"OPA_IN", "OPA_FB", "DAC_OUT", "VREF_2V5"}       # inside the gain of 4: 0.1 V / 4 at AOUT
# The issue's three groups, plus the timing and permit nodes whose false edges matter
GATE = {"GATE_REQ", "GATE_DRV", "GATE_FINAL", "OPTO_G_A", "LED_GATE", "NGATE", "GATE_DRV_L", "GATE_OUT", "LED_GATE_L",
        "ARM", "OPTO_A_A", "NARM", "ARM_L", "LED_ARM"}
CLOCK = {"XY_CLK", "H_CLK", "CLK_P", "CLK_N", "DAC_SCLK", "L_SCLK", "ETH_SCK"}
WATCH = {"XY_SYNC", "WD_HB", "WD_CLR", "WDS_RC", "WDS_C", "WDH_RC", "WDH_C", "SYNC_OK", "HB_OK", "HBP_RC", "HBP_C",
         "DW_RC", "DW_C", "DW_JP", "DWELL_WIN", "NDWELL", "FAULT_RAW", "FAULT_F", "NFAULT", "PERMIT", "PERMITS_OK",
         "P1_OK", "P2_OK", "BTN", "BTN_RC", "IN1", "IN2", "IN4"}
SAFETY = GATE | WATCH
# nets whose edges are slow: the EL357N collectors (10 k pull-ups; microseconds), the button and the RC-filtered nodes,
# the jumpers, the LED drives and the 1 k read-back legs
SLOW = {"IN1", "IN2", "IN3", "IN4", "BTN", "BTN_RC", "FAULT_F", "SERVICE", "DW_JP", "PERMIT_RB", "HOST_RB",
        "LED_PWR", "LED_ARM", "LED_GATE", "LED_P1", "LED_P2", "LED_PERMIT", "LED_HEAD", "LED_LASER", "LED_GATE_L"}
RC_NODES = {"WDS_RC", "WDS_C", "WDH_RC", "WDH_C", "HBP_RC", "HBP_C", "DW_RC", "DW_C"}
RS422 = {f"{a}_{b}" for a in ("CLK", "SYNC", "X", "Y", "Z", "ST") for b in ("P", "N")}
SUPPLIES = {"+3V3", "+5V", "+3V3_H", "+5V_H", "+5V_L", "+12V_L", "+24V", "+24V_F", "+24V_IN", "VSYS", "+3V3_AUX",
            "GND", "GND_H", "GND_L", "0V_F"}


def group(net):
    if net in ANALOG:
        return "analog"
    if net in GATE:
        return "gate/arm"
    if net in CLOCK:
        return "clock"
    if net in WATCH:
        return "watchdog/permit"
    if net in RS422:
        return "RS-422 leg"
    return "other logic"


def aggressor_model(net, dom):
    """(swing V, 10-90 % edge s, what) of a net as the aggressor (estimates from data-sheet classes)."""
    if net in ("GATE_DRV_L", "GATE_OUT"):
        return 12.0, 5e-9, "UCC27517 at 12 V, ~5 ns into a light load (data sheet: 9 ns into 1.8 nF)"
    if net in SLOW:
        return LOGIC_V, 2e-6, "opto collector, button, jumper or RC-filtered node: microsecond edges (data-sheet class)"
    if net in RC_NODES:
        return LOGIC_V, 20e-9, "one-shot timing node, ~20 ns discharge edge (estimate)"
    if net in ("NGATE", "NARM", "ARM_L"):
        return 5.0, 10e-9, "6N137 / 2N7002 pull-down to GND_L, ~10 ns (data-sheet class)"
    if net in ("AOUT", "OPA_OUT"):
        return 10.0, 0.4e-6, "OPA197, 20 V/us slew (data sheet)"
    if net in ANALOG:
        return 2.5, 0.4e-6, "DAC/reference node, slew-limited (estimate)"
    if net in RS422:
        return 3.3, 5e-9, "SP3485 at 3.3 V, fastest 5 ns edge (data sheet)"
    if dom == "HEAD":
        return 3.3, 2.5e-9, "CA-IS37xx output at 3.3 V, ~2.5 ns (estimate)"
    if dom == "LASER":
        return 5.0, 2.5e-9, "CA-IS3742 side 2 at 5 V, ~2.5 ns (estimate)"
    if dom == "FIELD":
        return 24.0, 10e-9, "24 V field input switched by a contact, ~10 ns at the terminal (estimate)"
    return LOGIC_V, TR_FAST, "RP2350 / 74LVC at 3.3 V, 1.5 ns fast slew (estimate)"


def victim_model(net, dom):
    """(limit V, why, source resistance in ohm holding the victim at its near end)."""
    rs = {"NGATE": 1e3, "NARM": 1e3, "ARM_L": 10e3, "IN1": 10e3, "IN2": 10e3, "IN3": 10e3, "IN4": 10e3,
          "PERMIT_RB": 1e3, "HOST_RB": 1e3, "SERVICE": 10e3}.get(net, RS_DRV)
    if net in ("AOUT", "OPA_OUT"):
        return LIMIT_ANALOG, "1 % of the 0-10 V span (estimate)", 49.9
    if net in ANALOG_IN:
        return LIMIT_ANALOG / 4, "0.1 V at AOUT through the gain of 4 (estimate)", RS_DRV
    if net == "BUCK_FB":
        return 0.05, "~4 % of the LM5164's 1.2 V reference (estimate)", 10e3
    if net in RS422:
        return 1.3, "SP3485 VOD 1.5 V min less the 0.2 V RS-422 receiver threshold (data sheet, standard)", RS_DRV
    if dom == "FIELD":
        return 1.0, "under an opto LED's forward voltage (data-sheet class)", 4.7e3
    return MARGIN_LOGIC, "LVCMOS V_IL max 0.8 V (data sheet, 74LVC at 3.3 V)", rs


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


def estimate(tab, run_list, tr, v=LOGIC_V):
    """Weakly coupled, matched-line crosstalk summed over a net pair's runs (each run at its own gap/layer)."""
    nxt = fxt = 0.0
    for r in run_list:
        p = interp(tab, r["layer"], r["gap_mm"] if r["layer"] != "In2.Cu/B.Cu" else r["cc_mm"])
        Td = r["length_mm"] * p["tpd_ps_per_mm"] * 1e-12
        kb = 0.25 * (p["kC"] + p["kL"])
        nxt += kb * v * min(1.0, 2 * Td / tr)
        fxt += 0.5 * abs(p["kC"] - p["kL"]) * Td / tr * v
    gs = (RS_DRV - 56.0) / (RS_DRV + 56.0)
    return dict(next_V=nxt, fext_V=fxt, far_open_bound_V=2 * (fxt + abs(gs) * nxt))


# --------------------------------------------------------------------------------------------------------------------
# ngspice: two coupled lines as an LC ladder
# --------------------------------------------------------------------------------------------------------------------
def ladder(p, length_mm, tr, n=None, rs=RS_DRV, c_in=C_IN, victim_rs=RS_DRV, tstop=40e-9, v=LOGIC_V):
    if n is None:
        # sections short against the edge (dz <= edge length / 40), so the ladder's own cutoff sits far above the
        # edge's bandwidth without forcing ngspice into sub-ps steps; 8 to 60 sections (within ~3 % of 40 sections)
        edge_mm = tr / (p["tpd_ps_per_mm"] * 1e-12)
        n = int(min(60, max(8, math.ceil(length_mm / (edge_mm / 40)))))
    dz = length_mm / n
    L1 = p["L11_nH_per_mm"] * dz * 1e-9
    Lm = p["Lm_nH_per_mm"] * dz * 1e-9
    Cg = (p["C11_pF_per_mm"] - p["Cm_pF_per_mm"]) * dz * 1e-12
    Cm = p["Cm_pF_per_mm"] * dz * 1e-12
    k = Lm / L1
    lines = ["* coupled ladder", f"Va src 0 PULSE(0 {v} 1n {tr / 0.8:.4g} {tr / 0.8:.4g} {max(100e-9, 10 * tr):.4g} "
             f"{2 * (max(100e-9, 10 * tr) + 2 * tr / 0.8):.4g})",
             f"Rsa src a0 {rs}", f"Rsb 0 b0 {victim_rs}"]
    for i in range(n):
        lines += [f"La{i} a{i} a{i + 1} {L1:.6g}", f"Lb{i} b{i} b{i + 1} {L1:.6g}", f"K{i} La{i} Lb{i} {k:.6f}",
                  f"Ca{i} a{i + 1} 0 {Cg:.6g}", f"Cb{i} b{i + 1} 0 {Cg:.6g}", f"Cm{i} a{i + 1} b{i + 1} {Cm:.6g}"]
    lines += [f"Cla a{n} 0 {c_in}", f"Clb b{n} 0 {c_in}",
              f".tran {tr / 100:.4g} {tstop} 0 {tr / 20:.4g}", ".control", "run",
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
    dom_of = geo["net_domains"]
    rows = []
    for r in geo["coupled"]:
        a, b = r["a"], r["b"]
        if r["coupled_mm"] < 2.0 or a in SUPPLIES or b in SUPPLIES:
            continue
        main_kind = max({x["layer"] for x in r["runs"]},
                        key=lambda k: sum(x["length_mm"] for x in r["runs"] if x["layer"] == k))
        dmin = min((x["cc_mm"] if main_kind == "In2.Cu/B.Cu" else x["gap_mm"]) for x in r["runs"]
                   if x["layer"] == main_kind)
        p = interp(tab, main_kind, dmin)
        for agg, vic in ((a, b), (b, a)):
            va, tra, what_a = aggressor_model(agg, dom_of.get(agg))
            lim, why, rsv = victim_model(vic, dom_of.get(vic))
            e1 = estimate(tab, r["runs"], tra, va)
            # ngspice: one coupled ladder over the pair's whole coupled length at its closest spacing (conservative),
            # the aggressor's own swing and edge, the victim held by its real source resistance
            s = ladder(p, r["coupled_mm"], tra, v=va, victim_rs=rsv, tstop=max(40e-9, 6 * tra))
            near = float(np.max(np.abs(s["b_near"])))
            far = float(np.max(np.abs(s["b_far"])))
            peak = max(near, far)
            rows.append(dict(aggressor=agg, victim=vic, aggressor_group=group(agg), victim_group=group(vic),
                             victim_class="analog" if vic in ANALOG else ("safety logic" if vic in SAFETY else
                                                                         "logic"),
                             domain=dom_of.get(a), coupled_mm=r["coupled_mm"], min_gap_mm=r["min_gap_mm"],
                             by_layer=r["by_layer"], sim_layer=main_kind, sim_spacing_mm=dmin,
                             aggressor_V=va, aggressor_tr_ns=tra * 1e9, aggressor_model=what_a,
                             victim_source_ohm=rsv, next_V=e1["next_V"], fext_V=e1["fext_V"],
                             far_open_bound_V=e1["far_open_bound_V"], sim_near_V=near, sim_far_V=far,
                             sim_peak_V=peak, limit_V=lim, limit_why=why,
                             ratio=max(e1["next_V"], e1["far_open_bound_V"], peak) / lim,
                             _trace=dict(t_ns=(s["t"][::10] * 1e9).round(3).tolist(),
                                         a_far=s["a_far"][::10].round(4).tolist(),
                                         b_far=s["b_far"][::10].round(4).tolist(),
                                         b_near=s["b_near"][::10].round(4).tolist())))
    rows.sort(key=lambda x: -x["ratio"])
    # the issue's question: gate, analog and clock lines against each other (and the watchdog/permit nodes)
    groups = ["clock", "gate/arm", "analog", "watchdog/permit", "RS-422 leg", "other logic"]
    matrix = {}
    for ga in groups:
        for gv in groups:
            rr = [x for x in rows if x["aggressor_group"] == ga and x["victim_group"] == gv]
            if rr:
                w = max(rr, key=lambda x: x["ratio"])
                matrix[f"{ga} -> {gv}"] = dict(n_pairs=len(rr), worst=f"{w['aggressor']} -> {w['victim']}",
                                               domain=w["domain"], coupled_mm=w["coupled_mm"],
                                               spacing_mm=w["sim_spacing_mm"], peak_V=max(w["sim_peak_V"],
                                                                                          w["next_V"],
                                                                                          w["far_open_bound_V"]),
                                               limit_V=w["limit_V"], ratio=w["ratio"])
    # waveforms kept for the worst four pairs and the worst of each group cell the issue names
    keep = set(range(min(4, len(rows))))
    for cell in ("clock -> gate/arm", "clock -> analog", "gate/arm -> analog", "clock -> watchdog/permit",
                 "gate/arm -> watchdog/permit"):
        if cell in matrix:
            w = matrix[cell]["worst"]
            keep |= {i for i, x in enumerate(rows) if f"{x['aggressor']} -> {x['victim']}" == w}
    sims = {}
    for i in sorted(keep):
        x = rows[i]
        sims[f"{x['aggressor']} -> {x['victim']}"] = dict(
            aggressor=x["aggressor"], victim=x["victim"], tr_ns=x["aggressor_tr_ns"], swing_V=x["aggressor_V"],
            coupled_mm=x["coupled_mm"], spacing_mm=x["sim_spacing_mm"], layer=x["sim_layer"],
            victim_source_ohm=x["victim_source_ohm"], victim_near_peak_V=x["sim_near_V"],
            victim_far_peak_V=x["sim_far_V"], limit_V=x["limit_V"], trace=x["_trace"])
    for x in rows:
        x.pop("_trace")
    out = dict(label="simulated (fieldsolve2d coupling + weakly coupled line formulas + ngspice ladders); drivers, "
                     "edges and receivers are estimates from data-sheet classes",
               board="scan-controller.kicad_pcb as routed (1115 tracks, 343 vias), routed_geometry.json",
               width_mm=W, tables=tab,
               assumptions=dict(logic_V=LOGIC_V, tr_fast_s=TR_FAST, rs_driver_ohm=RS_DRV, c_in_F=C_IN,
                                logic_margin_V=MARGIN_LOGIC, analog_limit_V=LIMIT_ANALOG,
                                ladder="60 LC sections over the pair's total coupled length at its closest spacing of "
                                       "the dominant kind; victim held at its near end by its source resistance, "
                                       "a 4 pF CMOS input at each far end"),
               group_matrix=matrix, pairs=rows, ngspice=sims)
    (OUT / "crosstalk.json").write_text(json.dumps(out, indent=1))
    print(f"{len(rows)} aggressor -> victim cases")
    for r in rows[:20]:
        print(f"{r['aggressor']:10s} -> {r['victim']:10s} {r['coupled_mm']:6.1f} mm gap {r['min_gap_mm']:.3f}: NEXT "
              f"{r['next_V'] * 1e3:6.1f} mV, open-end bound {r['far_open_bound_V'] * 1e3:6.1f} mV, sim "
              f"{r['sim_peak_V'] * 1e3:6.1f} mV vs {r['limit_V']:.3f} V -> {r['ratio']:.2f}")
    for k, v in matrix.items():
        print(f"{k:32s} {v['n_pairs']:3d} pairs, worst {v['worst']:24s} {v['peak_V'] * 1e3:6.0f} mV / "
              f"{v['limit_V']:.3f} V = {v['ratio']:.2f}")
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
        ax.text(0.17, 0.4, "0.15 mm clearance", color=vz.INK2, fontsize=fsz, va="bottom")
        ax.set_xlim(0, 1.75 if not video else 1.9)
        ax.set_ylim(0, 35)
        ax.set_xlabel("Spacing, mm (two 0.2 mm tracks)")
        ax.set_ylabel("Near-end coefficient Kb, % of the edge")
        ax.set_title("Near-end crosstalk between two tracks (simulated)" if video else
                     "Near-end crosstalk coefficient between two tracks (simulated)", loc="left")
        vz.save(fig, IMG, "crosstalk_kb", video)

        # the worst aggressor -> victim case's waveforms
        x0 = out["pairs"][0]
        sim0 = out["ngspice"][f"{x0['aggressor']} -> {x0['victim']}"]
        s = sim0["trace"]
        agg, vic, lim = sim0["aggressor"], sim0["victim"], sim0["limit_V"]
        fig = vz.figure(video, w=7.6, h=4.4)
        ax = fig.add_subplot(111)
        t = np.array(s["t_ns"])
        vmax = sim0["swing_V"]
        ax.plot(t, s["a_far"], color=vz.SERIES[0])
        ax.plot(t, s["b_far"], color=vz.SERIES[1])
        ax.plot(t, s["b_near"], color=vz.SERIES[2])
        ax.axhline(lim, color=vz.CRITICAL, lw=1.0)
        tend = float(t[-1])
        ax.text(tend * 0.97, lim + 0.03 * vmax, f"victim's limit {lim:.1f} V", color=vz.CRITICAL, ha="right",
                fontsize=fsz)
        ax.text(tend * 0.35, vmax * 1.04, f"{agg} at its receiver (far end)", color=vz.INK, fontsize=fsz)
        j = int(np.argmax(np.abs(s["b_far"])))
        ax.annotate(f"{vic}, far end: {sim0['victim_far_peak_V'] * 1e3:.0f} mV", (t[j], s["b_far"][j]),
                    (tend * 0.30, 0.45 * vmax), color=vz.INK, fontsize=fsz,
                    arrowprops=dict(arrowstyle="-", color=vz.INK2, lw=0.8))
        k = int(np.argmax(np.abs(s["b_near"])))
        ax.annotate(f"{vic}, near end: {sim0['victim_near_peak_V'] * 1e3:.0f} mV", (t[k], s["b_near"][k]),
                    (tend * 0.42, -0.10 * vmax), color=vz.INK, fontsize=fsz,
                    arrowprops=dict(arrowstyle="-", color=vz.INK2, lw=0.8))
        ax.set_xlim(0, tend)
        ax.set_ylim(-0.2 * vmax, 1.25 * vmax)
        ax.set_xlabel("Time, ns")
        ax.set_ylabel("V")
        where = "under" if sim0["layer"] == "In2.Cu/B.Cu" else "beside"
        ax.set_title(f"Worst crosstalk: {agg} onto {vic} (simulated)" if video else
                     f"{agg} {where} {vic} for {sim0['coupled_mm']:.0f} mm ({sim0['layer']}), "
                     f"{sim0['tr_ns']:.1f} ns edges (simulated)", loc="left")
        vz.save(fig, IMG, "crosstalk_worst_pair", video)

        # the issue's cells: worst case of each, as a share of the victim's limit
        cells = [("clock -> gate/arm", "clock onto gate/arm"), ("clock -> analog", "clock onto analog"),
                 ("gate/arm -> analog", "gate onto analog"), ("clock -> watchdog/permit", "clock onto watchdog/permit"),
                 ("gate/arm -> watchdog/permit", "gate onto watchdog/permit")]
        worst = max(out["group_matrix"].items(), key=lambda kv: kv[1]["ratio"])
        cells = [c for c in cells if c[0] in out["group_matrix"]]
        if worst[0] not in [c[0] for c in cells]:
            cells.append((worst[0], "worst on the board"))
        fig = vz.figure(video, w=7.8, h=4.0)
        ax = fig.add_axes([0.31, 0.14, 0.60, 0.68] if video else [0.33, 0.15, 0.6, 0.68])
        y = np.arange(len(cells))[::-1]
        vals = [out["group_matrix"][c]["ratio"] * 100 for c, _ in cells]
        ax.barh(y, vals, color=vz.SERIES[0], height=0.42)
        for yi, (c, lab), v in zip(y, cells, vals):
            m = out["group_matrix"][c]
            ax.text(0.5, yi + 0.25, f"{m['worst'].replace('->', 'onto')}: {m['peak_V'] * 1e3:.0f} mV of "
                    f"{m['limit_V'] * 1e3:.0f} mV", va="bottom", color=vz.INK, fontsize=fsz)
        ax.axvline(100, color=vz.CRITICAL, lw=1.2)
        ax.text(100, len(cells) - 0.45, "limit", color=vz.CRITICAL, ha="center", va="bottom", fontsize=fsz)
        ax.set_yticks(y)
        ax.set_yticklabels([lab for _, lab in cells])
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="y", visible=False)
        ax.set_xlim(0, 110)
        ax.set_xlabel("Worst induced peak, % of the victim's limit")
        fig.text(0.02, 0.93, "Crosstalk between gate, analog and clock lines (simulated)" if not video else
                 "Gate, analog and clock crosstalk (simulated)", fontsize=40 if video else 12, color=vz.INK)
        vz.save(fig, IMG, "crosstalk_groups", video)


if __name__ == "__main__":
    main()
