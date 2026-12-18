"""Electric (capacitive) coupling from FT-1's real neighbors, placed as the CAD has them, onto the scan controller's
board nets and its XY2-100 and laser cables at the recommended position P3 (issue 551).

interference.py does the magnetic side for every neighbor. This script does the electric side:

1. Geometry (CAD): for every cable FT-1's CAD draws (out/ft1_layout.json) and the routes interference.py estimates,
   the distance from the P3 box and from the P3 cable routes, and how much of each route runs within 20, 50 and
   100 mm of it.
2. The XY2-100 and laser cables (model): capacitance2d.py's per-meter capacitances (2D solve, cables lying on the
   wooden bench top, i.e. 40 mm above grounded metal, the conservative case) are interpolated at each point's
   distance to the aggressor and summed along the real route. The same lumped circuit as capacitance2d.py then gives
   the common mode at the far end: without a braid (the local bound, and the whole cable held by the 4.7 nF GND_H
   capacitor), and with a braid bonded 360 degrees or by a 50 mm pigtail. 2 % pair imbalance gives the differential.
3. The board nets (model): the aggressor's transient field at the box, E = V / (r ln(2h/a)) for a wire at height h over
   grounded metal (an upper bound: the image's cancellation is ignored), puts a charge eps0 E A on each net's exposed
   copper (its outer-layer track area from the routed board, widened by the 0.25 mm to the pour on each side). That
   charge, delivered over the transient's rise time, develops V = (q / C)(tau / t_r)(1 - exp(-t_r / tau)) on the
   net's own R || C. In the box, E is divided by the 1590D's electric-field shielding at f = 0.35 / t_r
   (out/shielding_sweep.json, the box as built: lid on its 6 screws).

Every aggressor's transient is an estimate; their sources are in AGGRESSORS. Nothing here is measured.

    python3 neighbors.py        # out/neighbors.json
"""
from __future__ import annotations

import collections
import json
import math
import pathlib
import re

import numpy as np

import interference as I

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
EPS0 = 8.8541878128e-12
ER_FR4 = 4.4

CAP = json.loads((OUT / "capacitance2d.json").read_text())
SW = json.loads((OUT / "shielding_sweep.json").read_text())
LIFT_MM = 40          # cables on the wooden bench top: ~40 mm above the bench's steel frame (CAD: 44.5 mm top)
GAPS = [0.0, 20.0, 50.0, 100.0]

# ------------------------------------------------------------------------------------------------
# Aggressors: route, transient (dV in V, rise time in s), which conductors carry it, and why (all estimates)
# ------------------------------------------------------------------------------------------------
LAY = I.LAY


def cad(key, i=0):
    return [c for c in LAY["cables"] if c["key"] == key][i]["pts"]


AGGRESSORS = [
    dict(key="mains_cab", label="Cabinet mains cord (CAD)", route=cad("mains_cab"), dV=2000.0, tr=5e-9, both=True,
         basis="IEC 61000-4-4 level 3 EFT burst, 2 kV / 5 ns, as the bound for contact arcs elsewhere on the circuit "
               "(test level, not a measurement)"),
    dict(key="station", label="Interlock-station cable (CAD): K1's coil through the E-stop", route=cad("station"),
         dV=500.0, tr=50e-9, both=False,
         basis="K1's 24 VDC coil broken by the E-stop's contact with no suppressor: a showering arc, ~500 V / 50 ns "
               "(estimate)"),
    dict(key="stack", label="Stack-light cable (CAD)", route=cad("stack"), dV=24.0, tr=20e-9, both=False,
         basis="relay contact closing on the 24 V lamps: 24 V / 20 ns (estimate)"),
    dict(key="interlock", label="Laser interlock cable (CAD): the G9SE's outputs", route=cad("interlock"), dV=24.0,
         tr=20e-9, both=False, basis="safety-relay contact edge, 24 V / 20 ns (estimate; it switches rarely)"),
    dict(key="heater_1", label="Bed heater harness (CAD)", route=cad("heater", 0), dV=24.0, tr=10e-6, both=False,
         basis="the D1D20 DC SSR switching 24 V in ~10 us (estimate)"),
    dict(key="heater_2", label="Well-block heater cable, H2 (CAD)", route=cad("heater", 1), dV=24.0, tr=10e-6, both=False,
         basis="as the bed harness"),
    dict(key="zaber48", label="Zaber 48 V cord (CAD)", route=cad("zaber48"), dV=1.0, tr=1e-6, both=False,
         basis="DC; the stepper drives are inside the stages, so the cord carries only ~1 V of ripple edges (estimate)"),
    dict(key="pm15", label="+-15 V head cable (CAD)", route=cad("pm15"), dV=0.5, tr=1e-6, both=False,
         basis="DC from the HDR-150-15s; ~0.5 V of load steps when the galvos accelerate (estimate)"),
    dict(key="zaber_ac", label="Zaber AC cord (CAD)", route=cad("zaber_ac"), dV=2000.0, tr=5e-9, both=True,
         basis="EFT bound as the cabinet's cord"),
    dict(key="laser_mains", label="Laser mains cord (route estimated)", route=I.LASER_CORD, dV=2000.0, tr=5e-9,
         both=True, basis="EFT bound as the cabinet's cord"),
    dict(key="chiller_cord", label="Chiller mains cord (position estimated)", route=I.CHILLER_CORD, dV=2000.0,
         tr=5e-9, both=True, basis="EFT bound; the compressor's own relay is the likeliest real source"),
]
# Left out on purpose: the cabinet's internal mains and heater wiring (behind 14 ga steel, whose electric-field
# shielding is > 100 dB below 100 MHz with the door seam's leakage, model), the PC's mains cord and Ethernet cable
# (they leave with the PC), the fan cable (24 V DC), the thermocouple cables and the hoses (not aggressors).

# ------------------------------------------------------------------------------------------------
# Board nets: exposed copper from the routed board, and each node's R || C (design.py values; estimates as stated)
# ------------------------------------------------------------------------------------------------
NODES = {
    "rs422_board": dict(nets=["CLK_P", "CLK_N"], R=20.0, C=30e-12, thr=0.2, gain=1.0,
                        basis="SP3485 driver output ~20 ohm (estimate); the pair's own and pad capacitance"),
    "clock": dict(nets=["XY_CLK", "H_CLK"], R=50.0, C=10e-12, thr=0.4, gain=1.0,
                  basis="Pico and CA-IS3741 outputs ~50 ohm (estimate)"),
    "analog_board": dict(nets=["OPA_IN", "OPA_FB", "DAC_OUT"], R=7.5e3, C=27e-12, thr=0.1, gain=4.0,
                         basis="the gain-4 stage's input side: Rf || Rg = 7.5 kOhm with C44 22 pF + ~5 pF stray; the "
                               "output side (OPA_OUT, AOUT) is driven through 49.9 ohm and is far quieter"),
    "gate_board": dict(nets=["NGATE", "GATE_DRV_L", "GATE_OUT"], R=1.0e3, C=15e-12, thr=1.0, gain=1.0,
                       basis="NGATE: the 6N137's open collector with its 1 kOhm pull-up, ~15 pF (data sheet + est.)"),
    "gate_logic": dict(nets=["GATE_REQ", "GATE_DRV", "GATE_FINAL"], R=50.0, C=10e-12, thr=0.4, gain=1.0,
                       basis="LVC gate outputs ~50 ohm (estimate)"),
    "wd_rc": dict(nets=["WDH_RC", "WDH_C"], R=30.1e3, C=1e-9, thr=0.013, gain=1.0,
                  basis="U10's timing node: 30.1 kOhm and 1.0 nF (spec.md)"),
    "heartbeat": dict(nets=["WD_HB"], R=50.0, C=10e-12, thr=0.4, gain=1.0, basis="Pico GPIO output ~50 ohm (estimate)"),
    "permit_rc": dict(nets=["DW_RC", "DW_C", "DW_JP"], R=100e3, C=1e-6, thr=0.013, gain=1.0,
                      basis="U52's timing node: 100 kOhm and 1 uF (spec.md)"),
    "dwell_filter": dict(nets=["FAULT_RAW", "FAULT_F"], R=1e3, C=1e-9, thr=1.0, gain=1.0,
                         basis="R62 1 kOhm, C63 1 nF (spec.md)"),
}
H_POUR_MM = 0.25      # the pour beside and the plane under each outer-layer trace (7628 prepreg + copper)
WIRE_H_MM, WIRE_A_MM = 50.0, 0.7    # aggressor conductor height over grounded metal and radius (estimates)


def outer_track_areas():
    s = I.PCB.read_text()
    nets = {int(a): b for a, b in re.findall(r'\(net (\d+) "([^"]*)"\)', s)}
    A = collections.defaultdict(float)
    for x1, y1, x2, y2, w, lay, n in re.findall(
            r'\(segment\s*\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)\s*\(width ([\d.]+)\)\s*'
            r'\(layer "([^"]+)"\)\s*\(net (\d+)\)', s):
        if lay in ("F.Cu", "B.Cu"):
            L = math.hypot(float(x2) - float(x1), float(y2) - float(y1))
            A[nets[int(n)]] += L * (float(w) + 2 * H_POUR_MM)
    return A


# ------------------------------------------------------------------------------------------------
# Geometry helpers
# ------------------------------------------------------------------------------------------------
def poly_dist(P, poly):
    poly = np.asarray(poly, float)
    d = np.full(len(P), np.inf)
    for a, b in zip(poly[:-1], poly[1:]):
        ab = b - a
        t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)
        d = np.minimum(d, np.linalg.norm(P - (a + t[:, None] * ab), axis=1))
    return d


def box_dist(poly, c, h):
    P = I.resample(poly, 2.0)
    q = np.maximum(np.abs(P - np.asarray(c)) - np.asarray(h), 0)
    return float(np.linalg.norm(q, axis=1).min())


def c_table(shielded, field):
    rows = {c["gap_mm"]: c[field] for c in CAP["cases"] if c["lift_mm"] == LIFT_MM and c["shielded"] == shielded}
    return np.array([max(rows[g], 1e-6) for g in GAPS]) * 1e-12      # F/m


def c_at(gap_mm, tab):
    """log-linear interpolation of a per-meter capacitance in the gap; beyond 100 mm, the last decade's slope."""
    lg = np.log(tab)
    g = np.asarray(gap_mm, float)
    inside = np.interp(np.minimum(g, GAPS[-1]), GAPS, lg)
    slope = (lg[-1] - lg[-2]) / (GAPS[-1] - GAPS[-2])
    return np.exp(np.where(g > GAPS[-1], lg[-1] + slope * (g - GAPS[-1]), inside))


# ------------------------------------------------------------------------------------------------
# 2. Cables
# ------------------------------------------------------------------------------------------------
import capacitance2d as C2  # noqa: E402

C_VG = {c["gap_mm"]: c["C_vg_pF_per_m"] for c in CAP["cases"] if c["lift_mm"] == LIFT_MM and not c["shielded"]}[100.0]


def cable_coupling(route, L_cable, ag, r_rx=C2.R_RX, c_hold=C2.C_BLEED + C2.C_ISO):
    P = I.resample(route, 5.0)
    mids = (P[:-1] + P[1:]) / 2
    dl = np.linalg.norm(np.diff(P, axis=0), axis=1) / 1000.0
    d = np.maximum(poly_dist(mids, ag["route"]) - 8.0, 0.0)     # surface-to-surface gap: ~8 mm of the two radii
    f_av = "C_av_both_pF_per_m" if ag["both"] else "C_av_pF_per_m"
    f_as = "C_as_both_pF_per_m" if ag["both"] else "C_as_pF_per_m"
    cav = c_at(d, c_table(False, f_av))
    cas = c_at(d, c_table(True, f_as))
    cc = float(np.sum(cav * dl))                      # F, aggressor to the unshielded cable's CM node
    cs = float(np.sum(cas * dl))                      # F, aggressor to the braid
    dv, tr = ag["dV"], ag["tr"]
    i0 = int(np.argmin(d))
    c_cm_local = float(cav[i0]) + C_VG * 1e-12
    local = dv * float(cav[i0]) / c_cm_local
    ctot = C_VG * 1e-12 * L_cable + c_hold
    tau = r_rx * ctot
    lumped = dv * cc / ctot * (tau / tr) * (1 - math.exp(-tr / tau))
    i_s = cs * dv / tr
    v360 = (C2.R_T + C2.M_T / tr) * L_cable * i_s        # bound: the shield current runs the whole cable
    vpig = v360 + C2.L_PIG * i_s / tr
    return dict(min_gap_mm=round(float(d.min()), 1), run_within_100mm_m=round(float(dl[d < 100].sum()), 2),
                C_to_cable_pF=round(cc * 1e12, 4), C_to_braid_pF=round(cs * 1e12, 4),
                Vcm_unshielded_bound_V=float(f"{local:.3g}"), Vcm_unshielded_V=float(f"{lumped:.3g}"),
                Vcm_braid_pigtail_V=float(f"{vpig:.3g}"), Vcm_braid_360_V=float(f"{v360:.3g}"),
                Vdm_unshielded_V=float(f"{C2.IMBALANCE * lumped:.3g}"),
                Vdm_unshielded_bound_V=float(f"{C2.IMBALANCE * local:.3g}"),
                Vdm_braid_360_V=float(f"{C2.IMBALANCE * v360:.3g}"))


# ------------------------------------------------------------------------------------------------
# 3. Board nets
# ------------------------------------------------------------------------------------------------
def se_E(option, f):
    return float(np.interp(math.log10(f), np.log10(SW["f_Hz"]), SW[option]["E"]))


def board_coupling(r_mm, ag, areas):
    r = max(r_mm, 10.0) / 1000.0
    E = ag["dV"] / (r * math.log(2 * WIRE_H_MM / WIRE_A_MM))
    f = 0.35 / ag["tr"]
    se = se_E("metal_al_nogasket", f)
    out = {}
    for k, n in NODES.items():
        A = sum(areas.get(x, 0.0) for x in n["nets"]) * 1e-6
        q = EPS0 * E * A
        tau = n["R"] * n["C"]
        v = n["gain"] * q / n["C"] * (tau / ag["tr"]) * (1 - math.exp(-ag["tr"] / tau))
        out[k] = dict(V_open=float(f"{v:.3g}"), V_box=float(f"{v / 10 ** (se / 20):.3g}"))
    return dict(E_at_box_V_per_m=round(E, 1), f_Hz=f, box_SE_E_dB=round(se, 1), nets=out)


def main():
    pos = I.POSITIONS["P3"]
    L_xy2 = I.poly_len(pos["xy2"]) / 1000.0
    L_laser = I.poly_len(pos["laser"]) / 1000.0
    areas = outer_track_areas()
    geo = []
    for i, c in enumerate(LAY["cables"]):
        geo.append(dict(cable=f"{c['key']}" + (f" #{i}" if c["key"] in ("hose", "heater", "tc_ext") else ""),
                        what=c.get("name", ""), length_m=round(I.poly_len(c["pts"]) / 1000, 2), source="CAD",
                        **dist_row(c["pts"], pos)))
    for name, route in (("mains_inside", I.MAINS_INSIDE), ("heater_inside", I.HEATER_INSIDE),
                        ("laser_mains", I.LASER_CORD), ("chiller_cord", I.CHILLER_CORD)):
        geo.append(dict(cable=name, what="route estimated in interference.py (not drawn in the CAD)",
                        length_m=round(I.poly_len(route) / 1000, 2), source="estimate", **dist_row(route, pos)))
    rows = []
    for ag in AGGRESSORS:
        r_box = box_dist(ag["route"], pos["center"], pos["half"])
        xy2 = cable_coupling(pos["xy2"], L_xy2, ag)
        # the laser cable: GND_L has no chassis tie on the board, so only the barrier (~60 pF) holds it; the laser's
        # input (~10 kOhm, spec.md) is the far end's load. Its inputs respond in 20 us (gate) and 100 us (analog).
        las = cable_coupling(pos["laser"], L_laser, ag, r_rx=10e3, c_hold=C2.C_ISO)
        las["Vdm_seen_by_the_gate_input_V"] = float(f"{las['Vdm_unshielded_V'] * min(1.0, ag['tr'] / 20e-6):.3g}")
        rows.append(dict(key=ag["key"], label=ag["label"], dV_V=ag["dV"], rise_s=ag["tr"],
                         carried_on="both conductors (common-mode burst)" if ag["both"] else "one conductor",
                         basis=ag["basis"], distance_to_box_mm=round(r_box, 0),
                         board=board_coupling(r_box, ag, areas), xy2_cable=xy2, laser_cable=las))
    worst = {}
    for k, n in NODES.items():
        top = max(rows, key=lambda r: r["board"]["nets"][k]["V_open"])
        worst[k] = dict(thr_V=n["thr"], V_open=top["board"]["nets"][k]["V_open"],
                        V_box=top["board"]["nets"][k]["V_box"], worst_source=top["key"],
                        margin_dB_open=round(20 * math.log10(n["thr"] / max(top["board"]["nets"][k]["V_open"], 1e-15)), 1),
                        margin_dB_box=round(20 * math.log10(n["thr"] / max(top["board"]["nets"][k]["V_box"], 1e-15)), 1),
                        exposed_area_mm2=round(sum(areas.get(x, 0.0) for x in n["nets"]), 1), node=n["basis"])
    xw = {}
    for fld in ("Vcm_unshielded_bound_V", "Vcm_unshielded_V", "Vcm_braid_pigtail_V", "Vcm_braid_360_V",
                "Vdm_unshielded_V", "Vdm_unshielded_bound_V", "Vdm_braid_360_V"):
        top = max(rows, key=lambda r: r["xy2_cable"][fld])
        xw[fld] = dict(V=top["xy2_cable"][fld], source=top["key"])
    res = dict(
        what="Electric (capacitive) coupling from FT-1's neighbors onto the scan controller at P3 (model); the "
             "magnetic side is in interference.json",
        position="P3", xy2_cable_m=round(L_xy2, 2), laser_cable_m=round(L_laser, 2),
        assumptions=dict(
            cables=f"capacitance2d.py's per-meter values for cables {LIFT_MM} mm above grounded metal (on the wooden "
                   "bench top), interpolated in the gap along the real route; surface gap = axis distance - 8 mm",
            lumped="as capacitance2d.py: GND_H held by 4.7 nF + 60 pF, head receivers 1.5 kOhm, braid 15 mOhm/m + "
                   "1 nH/m over the whole cable, pigtail 50 nH, 2 % imbalance (estimates)",
            board=f"wire {WIRE_H_MM:.0f} mm over grounded metal, radius {WIRE_A_MM} mm; field at the box's nearest "
                  "point, no image cancellation (bound); exposed area = outer-layer track length x (width + 2 x "
                  f"{H_POUR_MM} mm) from the routed board; the box's E-field shielding at 0.35 / t_r",
            thresholds="as interference.py"),
        geometry_P3=geo, aggressors=rows, worst_board=worst, worst_xy2_cable=xw)
    (OUT / "neighbors.json").write_text(json.dumps(res, indent=1))
    print(f"P3: XY2-100 {L_xy2:.2f} m, laser {L_laser:.2f} m")
    for r in rows:
        x = r["xy2_cable"]
        print(f"{r['key']:13s} box {r['distance_to_box_mm']:5.0f} mm  E {r['board']['E_at_box_V_per_m']:8.1f} V/m | xy2 gap "
              f"{x['min_gap_mm']:6.1f} mm  C {x['C_to_cable_pF']:8.4f} pF  CM bound {x['Vcm_unshielded_bound_V']:.3g} V  "
              f"CM {x['Vcm_unshielded_V']:.3g} V  pig {x['Vcm_braid_pigtail_V']:.3g} V  360 {x['Vcm_braid_360_V']:.3g} V")
    for k, w in worst.items():
        print(f"  board {k:13s} open {w['V_open']:.3g} V  box {w['V_box']:.3g} V  thr {w['thr_V']} V  "
              f"margin {w['margin_dB_open']} / {w['margin_dB_box']} dB  ({w['worst_source']}, {w['exposed_area_mm2']} mm2)")
    print("xy2 worst:", xw)


def dist_row(route, pos):
    out = dict(to_box_mm=round(box_dist(route, pos["center"], pos["half"]), 0))
    for vk in ("xy2", "laser"):
        P = I.resample(pos[vk], 5.0)
        d = poly_dist(P, route)
        out[f"to_{vk}_cable_min_mm"] = round(float(d.min()), 0)
        out[f"{vk}_cable_within_50mm_m"] = round(float((d < 50).sum() * 5.0 / 1000), 2)
        out[f"{vk}_cable_within_100mm_m"] = round(float((d < 100).sum() * 5.0 / 1000), 2)
    return out


if __name__ == "__main__":
    main()
