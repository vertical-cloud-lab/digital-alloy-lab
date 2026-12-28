"""Audit check (FT-1 audit Dec 26, electrical): the laser's 208 V circuit, its cord, the cabinet's inrush and heat.

Own arithmetic; nothing is imported from the repo. Inputs are the laser's label (200-240 VAC, 10 A), the two
cords on the table (PR 500's 12/3 SJOOW with a loose L6-20P; the Dec 19 change list's molded 14 AWG cord to an
IEC C13), Mean Well's inrush and hold-up figures, and the cabinet's drawn size (24 x 24 x 8 in).

Run: python elec_laser_circuit.py out/elec_laser_circuit.json
"""
import json
import math
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "out/elec_laser_circuit.json"
res = {}

# ---------------------------------------------------------------- 1. voltage at the laser
# NEC Chapter 9 Table 8, uncoated copper, ohm per 1000 ft at 75 C
R_KFT = {12: 1.98, 14: 3.14}
I_TYP, I_MAX = 7.1, 10.5            # PR 500's figures; the label says 10 A
volt = []
for v_service, label in ((208.0, "nominal"), (197.6, "ANSI C84.1 Range A service minimum (-5 %)"),
                         (191.4, "Range B service minimum (-8 %)")):
    for branch_ft in (25, 50, 100):
        for cord_awg, cord_ft in ((14, 6), (12, 10)):
            r = 2 * branch_ft * R_KFT[12] / 1000 + 2 * cord_ft * R_KFT[cord_awg] / 1000
            volt.append(dict(service_v=v_service, service=label, branch_ft=branch_ft,
                             cord=f"{cord_ft} ft of {cord_awg} AWG", loop_ohm=round(r, 4),
                             v_at_laser_typ=round(v_service - I_TYP * r, 1),
                             v_at_laser_max=round(v_service - I_MAX * r, 1)))
res["voltage_at_laser"] = volt

# ---------------------------------------------------------------- 2. does a 20 A breaker protect a 14 AWG cord?
AREA = {14: 2.08, 12: 3.31, 18: 0.823}   # mm2
K_PVC = 115                              # IEC 60364-5-54, PVC on copper, 70 C start to 160 C
withstand = {awg: (K_PVC * s) ** 2 for awg, s in AREA.items()}   # A2s
cord = {}
for awg in (18, 14, 12):
    rows = []
    for i_fault in (60, 100, 200, 375, 1000, 2000):
        t_limit = withstand[awg] / i_fault ** 2
        rows.append(dict(fault_a=i_fault, seconds_to_160C=round(t_limit, 3)))
    cord[f"{awg} AWG"] = dict(k2s2_A2s=round(withstand[awg]), limits=rows)
res["cord_short_circuit_withstand"] = cord
# A 20 A molded-case breaker: instantaneous above about 10 x (200 A), one cycle or less. Below that it is the
# thermal element: UL 489 asks for a trip within 2 min at 200 % (40 A); at 5 x (100 A) makers' curves show 1.5-8 s.
res["breaker_20A"] = dict(
    instantaneous_above_a=200, clearing_s_above=0.0167,
    i2t_at_375A_one_cycle=round(375 ** 2 * 0.0167), i2t_at_2000A_half_cycle=round(2000 ** 2 * 0.0083),
    thermal_at_100A_s="1.5 to 8 (makers' curves; not a guaranteed figure)",
    note="14 AWG allows 5.7 s at 100 A and 1.4 s at 200 A; the short at the laser's inlet is 375 A or more (PR 500)")

# Overload: only currents between the cord's rating and what the breaker holds matter.
# NEC Table 400.5(A)(1) column B (two current-carrying conductors), 30 C ambient, 60 C cord.
AMPACITY = {14: 18.0, 12: 25.0}
over = {}
for awg, amp in AMPACITY.items():
    over[f"{awg} AWG"] = {f"{i} A": round(30 + 30 * (i / amp) ** 2, 1) for i in (10.5, 15, 20, 22.6)}
res["cord_temperature_C_at_30C_room"] = over
res["cord_note"] = ("22.6 A is the most a 20 A breaker may carry for an hour or more (1.13 x). The laser's own "
                    "input fuse or breaker (to read off the unit) is what limits an overload of its cord.")

# ---------------------------------------------------------------- 3. breaker choices
res["breaker_choice"] = dict(
    continuous_load_a=10.0, at_125_pct=12.5,
    ok_15A=12.5 <= 15, ok_20A=12.5 <= 20,
    c13_c14="IEC 60320 C13/C14: 10 A (IEC), 15 A (UL/CSA); the label's 10 A fits")

# ---------------------------------------------------------------- 4. inrush, from the hold-up time
# Bulk capacitor from the hold-up time: P_in * t_hold = 0.5 C (Vpk^2 - Vmin^2), Vpk = 163 V at 115 VAC.
def bulk_uF(p_out, eff, t_hold, v_pk=163.0, v_min=80.0):
    return 2 * (p_out / eff) * t_hold / (v_pk ** 2 - v_min ** 2) * 1e6

SUP = {  # P_out W, efficiency, hold-up at 115 VAC (s), cold inrush at 115 VAC (A), active PFC?: Mean Well sheets
    "HDR-150-15": (142.5, 0.885, 0.012, 35, False),
    "SDR-240-24": (240, 0.94, 0.020, 33, True),
    "HDR-60-5": (32.5, 0.85, 0.012, 30, False),
    "HRP-600-24": (648, 0.885, 0.016, 35, True),
}
inr = {}
for name, (p, eff, th, ipk, pfc) in SUP.items():
    # A PFC supply holds its bulk capacitor near 390 V and rides through down to about 300 V; one without PFC
    # holds the line's peak (163 V) and rides down to about 80 V. Either way the inrush charges it to 163 V.
    c = bulk_uF(p, eff, th, 390.0, 300.0) if pfc else bulk_uF(p, eff, th)
    q = c * 1e-6 * 163.0
    tau = q / ipk
    inr[name] = dict(bulk_uF_est=round(c), tau_ms=round(tau * 1e3, 2), i2t_A2s=round(ipk ** 2 * tau / 2, 2))
res["inrush_per_supply"] = inr

def group(names):
    ipk = sum(SUP[n][3] for n in names)
    # currents add; each decays with its own time constant: integrate the sum squared
    taus = [inr[n]["tau_ms"] / 1e3 for n in names]
    pk = [SUP[n][3] for n in names]
    i2t = 0.0
    for a in range(len(names)):
        for b in range(len(names)):
            i2t += pk[a] * pk[b] * (taus[a] * taus[b]) / (taus[a] + taus[b])
    return ipk, i2t

BRK = {"Q2 (C6)": (["HDR-150-15", "HDR-150-15"], 6, 5), "Q3 (C6)": (["SDR-240-24", "HDR-60-5"], 6, 5),
       "Q4 (C10)": (["HRP-600-24"], 10, 5),
       "Q1 (C15)": (["HDR-150-15", "HDR-150-15", "SDR-240-24", "HDR-60-5", "HRP-600-24"], 15, 5),
       "Q2 as D6": (["HDR-150-15", "HDR-150-15"], 6, 10)}
grp = {}
for name, (members, rating, mult) in BRK.items():
    ipk, i2t = group(members)
    thr_rms = rating * mult
    i2t_thr = thr_rms ** 2 * 0.0083          # a half-cycle at the lowest instantaneous threshold
    grp[name] = dict(peak_a=ipk, lowest_release_rms_a=thr_rms, lowest_release_peak_a=round(thr_rms * math.sqrt(2), 1),
                     inrush_i2t=round(i2t, 2), release_i2t=round(i2t_thr, 1), margin=round(i2t_thr / i2t, 1))
res["inrush_by_breaker"] = grp
res["inrush_note"] = ("Cold start only. After a short interruption the supplies' thermistors are still hot and "
                      "the peak is several times higher: wait a minute before closing a breaker again.")

# ---------------------------------------------------------------- 5. cabinet heat, IEC 60890 effective area
W, H, D = 0.6096, 0.6096, 0.2032           # 24 x 24 x 8 in
six = 2 * (W * H + W * D + H * D)
free = 1.8 * H * (W + D) + 1.4 * W * D      # single enclosure, free on all sides
wall = 1.4 * W * (H + D) + 1.8 * D * H      # single enclosure, back against a wall or panel
K = 5.5
heat = {}
for label, p in (("every heater on", 139.0), ("heaters held", 79.0)):
    heat[label] = dict(watts=p, rise_six_faces_K=round(p / (K * six), 1), rise_free_standing_K=round(p / (K * free), 1),
                       rise_back_to_a_panel_K=round(p / (K * wall), 1))
res["cabinet_heat"] = dict(area_six_faces_m2=round(six, 3), area_free_m2=round(free, 3), area_wall_m2=round(wall, 3),
                           cases=heat)

json.dump(res, open(OUT, "w"), indent=1)

print("voltage at the laser, 10.5 A, 100 ft of 12 AWG + 6 ft of 14 AWG:")
for r in volt:
    if r["branch_ft"] == 100 and r["cord"].startswith("6 ft"):
        print(f"  {r['service_v']:6.1f} V service -> {r['v_at_laser_max']} V ({r['service']})")
print("14 AWG cord withstand k2S2 =", round(withstand[14]), "A2s;",
      "20 A breaker at 375 A, one cycle:", res["breaker_20A"]["i2t_at_375A_one_cycle"], "A2s;",
      "at 2 kA, half cycle:", res["breaker_20A"]["i2t_at_2000A_half_cycle"], "A2s")
print("cord temperature at 30 C room:", over)
for k, v in inr.items():
    print(f"  {k}: C about {v['bulk_uF_est']} uF, tau {v['tau_ms']} ms, I2t {v['i2t_A2s']} A2s")
for k, v in grp.items():
    print(f"  {k}: peak {v['peak_a']} A, inrush I2t {v['inrush_i2t']} against {v['release_i2t']} A2s, margin {v['margin']}")
print("cabinet:", res["cabinet_heat"])
