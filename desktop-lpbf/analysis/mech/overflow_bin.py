"""Overflow bin on two cam shafts (decisions.md items 9 and 10, decided 2026-12-06): hand calculations on the model's own numbers.

1. What the funnel block held back: the stagnant wedge in its 13 degree pocket, by angle of repose.
2. The bin's volume against what a build sends to it (requirements_budgets.py's dose model), per module and reservoir.
3. The face seal's closing force (Lindley, as analysis/seals/seals.py) over the shim band, and what each of the four lobes carries.
4. The torque to turn a cam shaft through its half turn (cam rise against the seal's load, friction at the lobes and the bores), the
   force at the L-handle, the holding margin at top dead center, and the stresses in the shaft and lobes.
5. Where the bin's weight sits on the shafts while it slides out (when it would tip).

Run:  /tmp/venv/bin/python desktop-lpbf/analysis/mech/overflow_bin.py
Writes analysis/out/mech/overflow_bin.json and overflow_bin.md. Every input that is not read from the model is a named assumption.
Nothing here is measured: section 6 of the report lists the bench check that replaces each assumption.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "cad"))
sys.path.insert(0, str(HERE.parent / "seals"))
import lpbf_low as L  # noqa: E402
import seals as S  # noqa: E402

OUT = HERE.parent / "out" / "mech"
MP = L.MP
B = L.BIN
G = 9.81

# ---- assumptions (not in the model) ----
RHO_SOLID, PACK_BED = 2.68, 0.50          # AlSi10Mg, bed and overflow at 50 % (requirements_budgets.py; the model's 1.35 g/cm3)
LAYER_UM, DOSE_FACTOR = 30.0, 1.8         # requirements_budgets.py
REPOSE_DEG = (30.0, 40.0, 45.0)           # angle of repose of 15-63 um AlSi10Mg: free-flowing gas-atomized lots ~30, cohesive or humid ~45
FILL_USABLE = 0.85                        # share of the bin's volume a 20 mm slot fills before powder stands in the slot (cones at both ends)
SHIM_GAP = (0.05, 0.10, 0.15)             # clamped flange stops this far short of the floor (joints.py: shimmed at assembly), mm
SHORE = (70.0, 75.0, 80.0)                # FKM 75 +/- 5 Shore A (Parker's tolerance)
MU_LOBE = (0.10, 0.20, 0.30)              # 17-4 PH lobe on the 316L rail, dry to lightly greased
MU_BORE = (0.10, 0.20, 0.30)              # 303 shaft in the 6061 bracket's bore
HANDLE_ARM = 0.015                        # m, a fingertip or the gripper's pad bears 15 mm from the shaft's axis on the 20 mm handle
RHO = dict(ss=8.0, al=2.70)               # g/cm3


def funnel_wedge(theta_deg):
    """Stagnant powder (cm3) in the old funnel's pocket and in the slot above it: the pocket floor fell from 2 mm deep at the slot's
    back end (y +52) to 20 mm at the outlet's back edge (y -27), 13 degrees, 20 mm wide (git 6e97f5f, cad/lpbf_low.py section 4).
    Powder stays wherever it lies under the repose line drawn up from the outlet's back edge."""
    run, drop, width, t_floor = 79.0, 18.0, 20.0, 20.0
    k_floor, k_rep = drop / run, math.tan(math.radians(theta_deg))

    def area(z_top):                        # y-z area between the pocket floor and min(repose line, z_top) over the run; z from the outlet edge
        y_hit = min(run, z_top / k_rep)
        a = (k_rep - k_floor) * y_hit ** 2 / 2
        a += z_top * (run - y_hit) - k_floor * (run ** 2 - y_hit ** 2) / 2
        return a
    pocket = area(20.0) * width / 1000.0                    # up to the floor's underside
    with_slot = area(20.0 + t_floor) * width / 1000.0       # up through the 20 mm floor plate to the chamber floor
    return pocket, with_slot


def main():
    parts = L.build()
    by = {p.name: p for p in parts}

    def vol(prefix):
        return sum(p.shape.Volume() for n, p in by.items() if n.startswith(prefix)) / 1000.0        # cm3
    R = {}

    # ---- 1. the funnel's stagnant wedge ----
    R["funnel"] = [dict(repose_deg=t, pocket_cm3=round(funnel_wedge(t)[0], 1), with_slot_cm3=round(funnel_wedge(t)[1], 1),
                        pocket_g=round(funnel_wedge(t)[0] * RHO_SOLID * PACK_BED, 0), with_slot_g=round(funnel_wedge(t)[1] * RHO_SOLID * PACK_BED, 0))
                   for t in REPOSE_DEG]

    # ---- 2. volume against a build's overflow ----
    v_geo = ((B["x1"] - B["x0"]) * (B["y1"] - B["y0"]) * B["depth"]
             + (B["x1"] - B["x0"]) * (B["y_step"] - B["wall"] - B["y0"]) * (B["depth_front"] - B["depth"])) / 1000.0
    v_use = FILL_USABLE * v_geo
    rows = []
    for key, m in MP.MODULES.items():
        a = math.pi * (m["bore"] / 20.0) ** 2                                   # cm2
        res = MP.RESERVOIRS[m["reservoir"]]
        res_cm3 = res["vol_cm3"] if "vol_cm3" in res else res.get("volume_cm3")
        per_mm_bed = a * 0.1                                                    # cm3 of bed per mm of build
        per_mm_over = per_mm_bed * (DOSE_FACTOR - 1.0)                          # cm3 to the overflow per mm of build (same packing)
        h_res = res_cm3 / (per_mm_bed * DOSE_FACTOR)                            # build height one reservoir feeds, mm
        h_build = min(MP.BUILD_STROKE, h_res)
        over = per_mm_over * h_build
        rows.append(dict(module=key, bore_mm=m["bore"], reservoir=m["reservoir"], reservoir_cm3=round(res_cm3, 0), build_mm_per_reservoir=round(h_res, 1),
                         overflow_cm3_per_15mm=round(per_mm_over * 15.0, 1), overflow_cm3_one_reservoir=round(over, 0),
                         overflow_g_one_reservoir=round(over * RHO_SOLID * PACK_BED, 0), bin_fill=round(over / v_use, 2),
                         build_mm_to_fill_bin=round(v_use / per_mm_over, 0), build_mm_to_fill_jar=round(104.0 / per_mm_over, 0)))
    R["volume"] = dict(geometric_cm3=round(v_geo, 0), usable_cm3=round(v_use, 0), usable_share=FILL_USABLE, jar_cm3=104.0, rows=rows)

    # ---- 3. the face seal ----
    gl = L.GLANDS["overflow_bin"]
    path = gl["inner_perimeter"] + math.pi * gl["width"]                        # center-line length, as seals.py
    seal = []
    for gap in SHIM_GAP:
        sq = (gl["cs"] - gl["depth"] - gap) / gl["cs"]
        for sh in SHORE:
            n_mm = S.lindley(gl["cs"], sq, sh)
            seal.append(dict(gap_mm=gap, squeeze_pct=round(100 * sq, 1), shore=sh, N_per_mm=round(n_mm, 2), total_N=round(n_mm * path, 0)))
    F_nom = [s for s in seal if s["gap_mm"] == SHIM_GAP[1] and s["shore"] == SHORE[1]][0]["total_N"]
    F_lo, F_hi = min(s["total_N"] for s in seal), max(s["total_N"] for s in seal)
    # with the chamber pumped down the atmosphere helps: it pushes the bin up over the area inside the ring
    hx, hy = (B["x1"] - B["x0"]) / 2 + 1.5 + gl["width"] / 2, (B["y1"] - B["y0"]) / 2 + 1.5 + gl["width"] / 2
    a_seal = (2 * hx) * (2 * hy) / 1e6                                          # m2 inside the ring's center line
    R["seal"] = dict(ring=gl["ring"], path_mm=round(path, 0), cases=seal, nominal_N=F_nom, range_N=[F_lo, F_hi],
                     area_inside_ring_cm2=round(a_seal * 1e4, 1), atmosphere_helps_N=round(101325.0 * a_seal, 0),
                     overpressure_20mbar_N=round(2000.0 * a_seal, 1))

    # ---- masses (from the drawn solids) ----
    m_bin = vol("Overflow bin (") * RHO["ss"] / 1000.0
    m_fin = vol("Overflow bin grip fin") * RHO["al"] / 1000.0
    m_full = v_use * RHO_SOLID * PACK_BED / 1000.0
    R["mass"] = dict(bin_kg=round(m_bin, 2), grip_fin_kg=round(m_fin, 2), powder_full_kg=round(m_full, 2), total_full_kg=round(m_bin + m_fin + m_full, 2))
    W_full = (m_bin + m_fin + m_full) * G

    # ---- 4. the cam ----
    e, r_l, r_s = B["ecc"] / 1000.0, B["lobe_d"] / 2000.0, B["shaft_d"] / 2000.0
    cam = []
    for label, F, mu_l, mu_b, gap in (("lowest", F_lo, MU_LOBE[0], MU_BORE[0], SHIM_GAP[2]), ("nominal", F_nom, MU_LOBE[1], MU_BORE[1], SHIM_GAP[1]),
                                      ("highest", F_hi, MU_LOBE[2], MU_BORE[2], SHIM_GAP[0])):
        sq_mm = gl["cs"] - gl["depth"] - gap                                    # the ring's squeeze at top dead center, mm
        worst = (0.0, 0.0)
        for k in range(0, 1801):
            th = math.radians(k / 10.0)                                         # 0 = lobes down (released), 180 = lobes up (clamped)
            lift = e * (1 - math.cos(th)) * 1000.0                              # mm above the released height (2e = 3 mm at the top)
            s = lift - (B["lift"] - sq_mm)                                      # squeeze reached, mm
            Fs = 0.0 if s <= 0 else F * (s / sq_mm) ** 1.5                      # Lindley's load rises a little faster than linearly: exponent 1.5
            Fsh = (Fs + W_full) / 2.0                                           # per shaft (two lobes)
            T = Fsh * (e * math.sin(th) + mu_l * r_l + mu_b * r_s)
            if T > worst[1]:
                worst = (k / 10.0, T)
        Fsh_top = (F + W_full) / 2.0
        T_fric_top = Fsh_top * (mu_l * r_l + mu_b * r_s)
        # the handle holds itself at the top while the cam's restoring torque is below the friction torque: angle either side of the top
        hold = math.degrees(math.asin(min(1.0, (mu_l * r_l + mu_b * r_s) / e)))
        tau = 16 * worst[1] / (math.pi * (2 * r_s) ** 3) / 1e6                  # shaft torsion, MPa
        # each lobe stands 2 mm in front of (or 1 mm behind) its bracket: the shaft bends over that overhang plus half the lobe
        arm_b = (2.0 + (B["lobes_y"][0][1] - B["lobes_y"][0][0]) / 2) / 1000.0
        sig_b = 32 * (Fsh_top / 2) * arm_b / (math.pi * (2 * r_s) ** 3) / 1e6
        # line contact, lobe (R 4) on the flat rail, 8 mm long: Hertz, steel on steel
        Fl = Fsh_top / 2
        E_star = 1 / (2 * (1 - 0.3 ** 2) / 195e9)
        p0 = math.sqrt(Fl * E_star / (math.pi * r_l * 0.008)) / 1e6
        cam.append(dict(case=label, seal_N=F, per_lobe_N=round(Fl, 0), peak_torque_Nm=round(worst[1], 2), at_deg=worst[0],
                        handle_force_N=round(worst[1] / HANDLE_ARM, 0), friction_torque_at_top_Nm=round(T_fric_top, 2),
                        self_holding_within_deg_of_top=round(hold, 0), shaft_torsion_MPa=round(tau, 0), shaft_bending_MPa=round(sig_b, 0),
                        hertz_MPa=round(p0, 0)))
    R["cam"] = dict(ecc_mm=B["ecc"], lobe_d_mm=B["lobe_d"], shaft_d_mm=B["shaft_d"], lift_mm=B["lift"], handle_arm_mm=HANDLE_ARM * 1000, cases=cam,
                    yield_MPa=dict(shaft_303=240, lobe_17_4PH_H900=1170, rail_nitronic60=345, rail_if_316L=170))

    # ---- 5. sliding out on the shafts ----
    # center of mass along y of the empty and the full bin (drawn solids; powder at the cavity's centroid)
    def ycm(prefix):
        ps = [p for n, p in by.items() if n.startswith(prefix)]
        v = sum(p.shape.Volume() for p in ps)
        return sum(p.shape.Volume() * p.shape.Center().y for p in ps) / v
    y_bin, y_fin = ycm("Overflow bin ("), ycm("Overflow bin grip fin")
    v_back = (B["x1"] - B["x0"]) * (B["y1"] - B["y0"]) * B["depth"]
    v_front = (B["x1"] - B["x0"]) * (B["y_step"] - B["wall"] - B["y0"]) * (B["depth_front"] - B["depth"])
    y_pow = (v_back * (B["y0"] + B["y1"]) / 2 + v_front * (B["y0"] + B["y_step"] - B["wall"]) / 2) / (v_back + v_front)
    y_empty = (m_bin * y_bin + m_fin * y_fin) / (m_bin + m_fin)
    y_full = (m_bin * y_bin + m_fin * y_fin + m_full * y_pow) / (m_bin + m_fin + m_full)
    y_front_end = B["shaft_y"][0]                                               # the shafts' front ends
    R["slide"] = dict(y_cm_empty=round(y_empty, 0), y_cm_full=round(y_full, 0), shaft_front_end_y=y_front_end,
                      travel_before_tipping_empty_mm=round(y_empty - y_front_end, 0), travel_before_tipping_full_mm=round(y_full - y_front_end, 0),
                      rail_back_end_leaves_shafts_at_mm=round((B["y1"] - 2.0) - y_front_end, 0),
                      slide_force_full_N=[round(mu * W_full, 1) for mu in MU_LOBE])

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "overflow_bin.json").write_text(json.dumps(R, indent=1))
    write_md(R)
    print(json.dumps(R, indent=1))


def write_md(R):
    v, s, c, sl = R["volume"], R["seal"], R["cam"], R["slide"]
    nom = [k for k in c["cases"] if k["case"] == "nominal"][0]
    hi = [k for k in c["cases"] if k["case"] == "highest"][0]
    lo = [k for k in c["cases"] if k["case"] == "lowest"][0]
    T = ["# Overflow bin on two cam shafts: hand calculations", "",
         "Generated by `analysis/mech/overflow_bin.py` from the model's numbers (`cad/lpbf_low.py`: `BIN`, `GLANDS[\"overflow_bin\"]`, the drawn "
         "solids). Nothing here is measured; the last section lists the bench check that replaces each assumption.", "",
         "## 1. What the funnel block held back", "",
         "The funnel's pocket floor sloped 13° to an outlet at the slot's front end. Powder lying under the repose line from the outlet's "
         "back edge never reaches the jar:", "",
         "| Angle of repose | In the funnel's pocket | With the slot above it (to the chamber floor) |", "|---|---|---|"]
    for f in R["funnel"]:
        T.append(f"| {f['repose_deg']:.0f}° | {f['pocket_cm3']} cm³ ({f['pocket_g']:.0f} g) | {f['with_slot_cm3']} cm³ ({f['with_slot_g']:.0f} g) |")
    T += ["", "That powder is one alloy's, lying in a part that is bolted to the machine. The bin has no such surface: everything below "
          "the floor plate leaves with the bin.", "",
          "## 2. Volume", "",
          f"The bin holds {v['geometric_cm3']:.0f} cm³ to the brim; {v['usable_cm3']:.0f} cm³ counted as usable ({100 * v['usable_share']:.0f} %: "
          f"a 20 mm slot leaves cones at both ends). The jar held {v['jar_cm3']:.0f} cm³.", "",
          "| Module | Reservoir | Build one reservoir feeds | Overflow per 15 mm | Overflow from one reservoir | Bin filled | Build that fills the bin | Build that filled the jar |",
          "|---|---|---|---|---|---|---|---|"]
    for r in v["rows"]:
        T.append(f"| {r['module']} (Ø{r['bore_mm']}) | {r['reservoir']}, {r['reservoir_cm3']:.0f} cm³ | {r['build_mm_per_reservoir']} mm | {r['overflow_cm3_per_15mm']} cm³ | "
                 f"{r['overflow_cm3_one_reservoir']:.0f} cm³ ({r['overflow_g_one_reservoir']:.0f} g) | {100 * r['bin_fill']:.0f} % | {r['build_mm_to_fill_bin']:.0f} mm | "
                 f"{r['build_mm_to_fill_jar']:.0f} mm |")
    T += ["", f"Dose model: `requirements_budgets.py` ({LAYER_UM:.0f} µm layers, dose factor {DOSE_FACTOR}, 50 % packing in the bed and in the bin). "
          "A build is limited to the 40 mm stroke or to what one reservoir feeds, whichever is less.", "",
          "## 3. The face seal", "",
          f"Ring {s['ring']} (1.78 mm FKM), {s['path_mm']:.0f} mm long on its center line. Lindley's load, as `analysis/seals/seals.py`:", "",
          "| Flange short of the floor | Squeeze | 70 Shore A | 75 Shore A | 80 Shore A |", "|---|---|---|---|---|"]
    for gap in SHIM_GAP:
        cs = [k for k in s["cases"] if k["gap_mm"] == gap]
        T.append(f"| {gap:.2f} mm | {cs[0]['squeeze_pct']} % | " + " | ".join(f"{k['total_N']:.0f} N ({k['N_per_mm']} N/mm)" for k in cs) + " |")
    T += ["", f"Nominal {s['nominal_N']:.0f} N, range {s['range_N'][0]:.0f} to {s['range_N'][1]:.0f} N, shared by four lobes. With the chamber pumped down "
          f"the atmosphere pushes the bin up with {s['atmosphere_helps_N']:.0f} N over the {s['area_inside_ring_cm2']} cm² inside the ring, about what the ring "
          f"itself takes, so the lobes are then nearly unloaded; each 20 mbar of chamber overpressure pushes the bin down with {s['overpressure_20mbar_N']} N, "
          "which the lobes carry on top of the ring's load.", "",
          "## 4. The cam", "",
          f"Lobes Ø{c['lobe_d_mm']:.0f}, {c['ecc_mm']} mm off center, on Ø{c['shaft_d_mm']:.0f} shafts: half a turn lifts the rails {c['lift_mm']:.0f} mm. The ring is "
          "touched only over the last part of the turn, where the cam's lever arm is already short.", "",
          "| Case | Seal load | Per lobe | Peak torque per shaft | At | Force at the handle (15 mm arm) | Friction torque at the top | Holds itself within | Shaft torsion | Shaft bending | Lobe on rail (Hertz) |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for k in c["cases"]:
        T.append(f"| {k['case']} | {k['seal_N']:.0f} N | {k['per_lobe_N']:.0f} N | {k['peak_torque_Nm']} N·m | {k['at_deg']:.0f}° | {k['handle_force_N']:.0f} N | "
                 f"{k['friction_torque_at_top_Nm']} N·m | ±{k['self_holding_within_deg_of_top']:.0f}° | {k['shaft_torsion_MPa']:.0f} MPa | {k['shaft_bending_MPa']:.0f} MPa | "
                 f"{k['hertz_MPa']:.0f} MPa |")
    T += ["", f"Cases: lowest = softest ring, least squeeze, friction {MU_LOBE[0]}; highest = hardest ring, most squeeze, friction {MU_LOBE[2]}. "
          f"Yield: 303 shaft {c['yield_MPa']['shaft_303']} MPa, 17-4 PH H900 lobe {c['yield_MPa']['lobe_17_4PH_H900']} MPa, Nitronic 60 rail "
          f"{c['yield_MPa']['rail_nitronic60']} MPa (annealed 316L: {c['yield_MPa']['rail_if_316L']} MPa). A line contact first yields below the surface at a peak "
          f"pressure of about 1.67 x yield (Tresca): {1.67 * c['yield_MPa']['rail_nitronic60']:.0f} MPa for Nitronic 60, {1.67 * c['yield_MPa']['rail_if_316L']:.0f} MPa for "
          f"annealed 316L. The lobes press on the rails with {lo['hertz_MPa']:.0f} to {hi['hertz_MPa']:.0f} MPa ({nom['hertz_MPa']:.0f} nominal), so rails of the bin's "
          "own 316L would dent; the model's rails are Nitronic 60 flats welded on, which also do not gall on the 303 shafts they slide on.", "",
          "## 5. Sliding out", "",
          f"Released, the rails lie on the two shafts. The bin's center of mass is at y {sl['y_cm_empty']:.0f} empty and y {sl['y_cm_full']:.0f} full; the shafts "
          f"end at y {sl['shaft_front_end_y']:.0f}. So the bin rests on the shafts by itself for the first {sl['travel_before_tipping_empty_mm']:.0f} mm (empty) to "
          f"{sl['travel_before_tipping_full_mm']:.0f} mm (full) of its travel; beyond that whoever holds the grip block carries it, and the rails' back ends leave the "
          f"shafts at {sl['rail_back_end_leaves_shafts_at_mm']:.0f} mm. Sliding a full bin takes {sl['slide_force_full_N'][0]} to {sl['slide_force_full_N'][2]} N.", "",
          f"Mass: bin {R['mass']['bin_kg']} kg, grip fin {R['mass']['grip_fin_kg']} kg, powder when full {R['mass']['powder_full_kg']} kg: {R['mass']['total_full_kg']} kg.", "",
          "## 6. What replaces each assumption", "",
          "| Assumption | Value used | Bench check |", "|---|---|---|",
          f"| Angle of repose | {REPOSE_DEG[0]:.0f}–{REPOSE_DEG[2]:.0f}° | funnel or fixed-base cone test on the lot (ISO 4490 / ASTM B213 flow, ISO 4324 repose) |",
          f"| Usable share of the bin | {100 * FILL_USABLE:.0f} % | fill a printed bin through a 20 × 144 slot and weigh it |",
          f"| Ring load | Lindley, {SHORE[0]:.0f}–{SHORE[2]:.0f} Shore A | load cell under one lobe while clamping |",
          f"| Friction at the lobes and bores | {MU_LOBE[0]}–{MU_LOBE[2]} | torque wrench on a handle, bin clamped and released ten times |",
          "| The ring seals at 17–23 % squeeze after a powdery land is wiped | – | helium or pressure-rise leak test of the clamped bin after ten dirty cycles |"]
    (OUT / "overflow_bin.md").write_text("\n".join(T) + "\n")


if __name__ == "__main__":
    main()
