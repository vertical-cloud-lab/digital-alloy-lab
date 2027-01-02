"""FT-1 materials audit: the quick calculations behind README.md (Jan 2, 2027).

Each section prints its inputs, with where each number comes from, and its result, and the whole is written to
calcs.md and calcs.json next to this script. Nothing here is a finite-element run: the thermal inputs are the FE's
own results (analysis/out/fea/thermal.md and thermal_t3.md), and the rest are hand calculations to see how near a
limit each part is. "est." marks an assumed number.

Run: python3 desktop-lpbf/fast-track/audit-dec26/materials/calcs.py
"""
from __future__ import annotations

import json
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT: list[str] = []
RES: dict = {}


def say(s: str = "") -> None:
    OUT.append(s)


# ------------------------------------------------------------------------------------------------------------------
# materials (sources in README.md, "Sources")
# ------------------------------------------------------------------------------------------------------------------
AL = dict(E=68.9e3, a=23.6e-6, a_hot=24.5e-6)       # 6061-T6: E MPa; CTE 20-100 °C and mean 20-200 °C (ASM)
SS = dict(E=193e3, a=17.3e-6, a_hot=17.5e-6)        # 304/316: CTE 0-100 °C and mean 20-200 °C (ASM, AK Steel)
MACOR = dict(E=66.9e3, a=9.3e-6)                    # Corning Macor data sheet, 25-300 °C
PEEK = dict(E23=4.0e3, E_hot=0.5e3, a_lo=45e-6, a_hi=120e-6, Tg=143.0)   # Victrex 450G; E_hot est. above Tg
PTFE_A = 120e-6                                     # PTFE mean CTE 20-200 °C, est. (100-200e-6/K over the range)
GLASS_A = 5e-6                                      # E-glass

# ------------------------------------------------------------------------------------------------------------------
say("# Quick calculations for the materials audit")
say()
say("Made by `calcs.py`. Inputs and their sources are printed with each result; README.md cites the data sheets. "
    "These are hand checks against limits, not FE runs; the temperatures are the FE's own (thermal.md, "
    "thermal_t3.md).")

# ------------------------------------------------------------------------------------------------------------------
say()
say("## 1. The plate in its bore: clearance left at the worst FE case")
say()
say("Same alloy (6061) for plate and block, so only their temperature difference closes the gap. The FE's worst "
    "closures are taken against the smallest clearance the drawings allow.")
say()
say("| Bed | Smallest clearance a side (drawings) | Worst FE closure | Left | FE case |")
say("|---|---:|---:|---:|---|")
rows = [("Ø40 (MK-04 in MK-03)", (40.000 - 39.800) / 2, 0.054, "90 W of laser heat, heaters off (thermal.md)"),
        ("T3 (MK-25 in MK-24), along x", 0.085, 0.061, "125 W of laser heat, no dwell (thermal_t3.md)")]
RES["gap"] = []
for name, c, d, case in rows:
    say(f"| {name} | {c * 1000:.0f} µm | {d * 1000:.0f} µm | **{(c - d) * 1000:.0f} µm** | {case} |")
    RES["gap"].append(dict(bed=name, clearance_um=c * 1000, closure_um=d * 1000, left_um=(c - d) * 1000))
say()
say("Both stay open. The T3's 24 µm at worst tolerance is about one fine powder particle: a particle that has "
    "worked into the gap above the rope can be pinched there in a hot no-dwell build, which is one more reason to "
    "keep a soft wiper (PTFE) rather than a hard one.")

# ------------------------------------------------------------------------------------------------------------------
say()
say("## 2. The wiper rope's squeeze, cold and hot")
say()
rope = 3.175                      # 1/8 in. rope, nominal
groove = 3.0                      # 3 x 3 groove, depth from ft_model (rope=3.0)
res = []
for gap in (0.100, 0.125):
    cold = rope - (groove + gap)
    hot_ptfe = cold + rope * PTFE_A * 180
    hot_glass = cold + rope * GLASS_A * 180
    res.append((gap, cold, hot_glass, hot_ptfe))
say("| Radial gap | Squeeze cold (1/8 in. rope in a 3.0 deep groove) | Hot, glass rope | Hot, PTFE braid (ΔT 180 K) |")
say("|---:|---:|---:|---:|")
for gap, c, hg, hp in res:
    say(f"| {gap:.3f} mm | {c * 1000:.0f} µm | {hg * 1000:.0f} µm | {hp * 1000:.0f} µm |")
say()
say("The squeeze is light either way (2-5 % of the rope). A PTFE braid squeezes about twice as hard when hot, then "
    "cold-flows and takes a set, so it should be re-seated (or replaced: it costs cents a plate) if powder starts to "
    "pass. Glass doesn't grow, but its binder burns off and the rope loses loft. The thermal effect of the swap is "
    "nil: the rope carries about 0.006 W/K as glass and 0.017 W/K as PTFE, against the 0.83 W/K of the gap and rope "
    "together (thermal.md), because the 0.1 mm argon gap carries almost all of it.")
# rope conduction, the numbers quoted above
A_rope = math.pi * 39.8e-3 * 3.0e-3
for k, nm in ((0.05, "glass"), (0.25, "PTFE")):
    U = 1 / (3.0e-3 / k + 2 / 200.0)
    RES.setdefault("rope_WK", {})[nm] = round(U * A_rope, 4)
RES["rope_squeeze_um"] = [dict(gap_mm=g, cold=round(c * 1000), hot_glass=round(hg * 1000), hot_ptfe=round(hp * 1000))
                          for g, c, hg, hp in res]

# ------------------------------------------------------------------------------------------------------------------
say()
say("## 3. How hot the well block's leads run, and where the lacing and splices sit")
say()
say("A lead leaving a 200 °C block is a fin: its excess temperature falls as exp(−x/λ), λ = √(kA / hP). Inputs: "
    "copper k 400 W/mK; a 22 AWG conductor (0.33 mm², est.: LulzBot doesn't state the gauge; 50 W at 24 V is 2.1 A); "
    "the fiberglass braid's 1.86 mm OD (mp_leads.py); h = 10 W/m²K (natural convection plus radiation in argon, "
    "est., 7-15). In a laced bundle each wire sheds less heat, so λ is longer: a bundle factor of 2 is shown too.")
say()
kA = 400 * 0.33e-6
P = math.pi * 1.86e-3
lam1 = math.sqrt(kA / (10 * P))
lam2 = lam1 * math.sqrt(2)
say(f"λ = {lam1 * 1000:.0f} mm for a lone lead, {lam2 * 1000:.0f} mm in a bundle.")
say()
say("| Distance from the block | Lone lead, fan (39 °C box) | Bundle, fan | Bundle, still air (71 °C box) |")
say("|---:|---:|---:|---:|")
RES["leads"] = []
for x in (20, 50, 100, 150, 200):
    t1 = 39 + 161 * math.exp(-x / 1000 / lam1)
    t2 = 39 + 161 * math.exp(-x / 1000 / lam2)
    t3 = 71 + 129 * math.exp(-x / 1000 / lam2)
    say(f"| {x} mm | {t1:.0f} °C | {t2:.0f} °C | {t3:.0f} °C |")
    RES["leads"].append(dict(x_mm=x, lone_fan=round(t1), bundle_fan=round(t2), bundle_still=round(t3)))
say()
say("So lacing within 100 mm of the block sits at roughly 60-160 °C: past the point where a microcrystalline wax "
    "(melting near 60-90 °C) stays put. The splices' polyolefin heat-shrink (125 °C class) is fine at 150 mm or more "
    "(under 100 °C even in still air); the PTFE extensions (200 °C) are fine anywhere on this path.")

# ------------------------------------------------------------------------------------------------------------------
say()
say("## 4. Screw clamp force when the cassette heats")
say()
say("Change in a joint's clamp force from 20 °C to its running temperature, from the stack's and the screw's "
    "different growth (ΔF ≈ δ · k_b·k_j/(k_b+k_j), k_j taken as 4 k_b for aluminum stacks, est.). A positive δ "
    "tightens the joint. Proof loads are A2/A4-70's 450 MPa on the stress area, 80 % of that at 200 °C (est.).")
say()


def joint(name, parts, screw_T, screw_len, As, d, preload, note):
    """parts: (length mm, CTE 1/K, mean temperature °C) for each layer clamped; screw_T: its mean temperature"""
    grow = sum(L * a * (T - 20) for L, a, T in parts)
    sgrow = screw_len * SS["a_hot"] * (screw_T - 20)
    delta = grow - sgrow
    Le = screw_len + 0.8 * d
    kb = SS["E"] * As / Le
    kj = 4 * kb
    dF = delta * kb * kj / (kb + kj)
    proof_hot = 0.8 * 450 * As
    return dict(joint=name, delta_um=round(delta * 1000, 1), dF_N=round(dF), preload_N=preload,
                hot_N=round(preload + dF), proof_hot_N=round(proof_hot), note=note)


J = []
# M2 316 flat head through the 6 mm substrate disc into the plate: grip about 4.8 mm of 6061 under the head
J.append(joint("M2 316 flat head: MK-05 disc on MK-04 (200 °C)", [(4.8, AL["a_hot"], 200)], 200, 4.8, 2.07, 2.0,
               500, "preload 500 N is about 0.2 N·m (K 0.2, est.)"))
# M3 316 x 25 up through the deck (6.6 under the c'bore), the Macor (12.7) into the block's tap (5.7 engaged)
J.append(joint("M3 316 x 25: deck + Macor standoff into MK-03", [(6.6, AL["a_hot"], 37), (12.7, MACOR["a"], 118)],
               90, 19.3, 5.03, 3.0, 1500, "deck 37 °C, Macor mean 118 °C, screw mean 90 °C (est.)"))
# M2 18-8 x 16 through MK-27a (about 10 mm of 6061 under the head) and 2 mm of PEEK into the T3 block
peek_grow_mean = 2.0 * (PEEK["a_lo"] * (min(141, PEEK["Tg"]) - 20) + PEEK["a_hi"] * max(0, 141 - PEEK["Tg"]))
J.append(joint("M2 18-8 x 16: MK-27c on its PEEK plate into MK-24", [(10.0, AL["a_hot"], 60)], 100, 12.0, 2.07, 2.0,
               400, "collector body 60 °C, PEEK mean 141 °C (added below), screw mean 100 °C (est.)"))
J[-1]["delta_um"] = round(J[-1]["delta_um"] + peek_grow_mean * 1000, 1)
kb = SS["E"] * 2.07 / (12.0 + 1.6)
J[-1]["dF_N"] = round(J[-1]["delta_um"] / 1000 * kb * 0.8)
J[-1]["hot_N"] = J[-1]["preload_N"] + J[-1]["dF_N"]
# M3 into MK-03 for the nozzle (6061 on 6061, 200 °C): grip 6 mm
J.append(joint("M3 316 x 14: MK-11a on MK-03 (200 °C)", [(6.0, AL["a_hot"], 190)], 195, 6.0, 5.03, 3.0, 1500,
               "nozzle foot 190 °C, screw 195 °C (est.)"))
say("| Joint | δ (µm) | Change in clamp | Preload (est.) | Hot clamp | Screw proof at 200 °C | Note |")
say("|---|---:|---:|---:|---:|---:|---|")
for j in J:
    say(f"| {j['joint']} | {j['delta_um']:+.1f} | {j['dF_N']:+d} N | {j['preload_N']} N | {j['hot_N']} N | "
        f"{j['proof_hot_N']} N | {j['note']} |")
RES["joints"] = J
say()
say("- **The M2 substrate screws tighten by about 300 N when hot.** From 0.2 N·m (about 500 N) that reaches the "
    "screw's estimated proof load at 200 °C, and from a full 0.35 N·m it passes it, so the screw stretches and comes "
    "out loose and longer. Torque them to about 0.15 N·m (about 375 N cold, 680 N hot) and replace them every few "
    "builds. The 6061 thread (3.5 mm engaged) is stronger than the screw even when overaged (section 5).")
say("- **The Macor standoffs' screws lose about a fifth of their clamp** as the stack heats, because Macor grows "
    "less than the screw. The block sits on four of them with nothing pulling it sideways: fine.")
say("- **The M3 screws of the Ø40 nozzle and collector (MK-11a, MK-11b) tighten by about 600 N** at 200 °C, "
    "because the 6061 under their heads grows more than the stainless. From a full torque they pass proof and "
    "come back loose: set them at about 0.6 N·m and check them once after the first heat.")
say("- **The PEEK joints barely change on the way up (+90 N), but they relax once hot.** The PEEK's face on the "
    "block runs at 197-199 °C, above its 143 °C Tg, where its stiffness falls about tenfold (est.) and it creeps "
    "under the clamp. Its creep over the first hours is of the same order as the M2's stretch at 400 N "
    "(about 14 µm), so most of the clamp can go. Retighten after the first heat, and watch the slot height "
    "(its 4.00 ± 0.05 sits on the PEEK).")

# ------------------------------------------------------------------------------------------------------------------
say()
say("## 5. 6061-T6 hot: how much strength is left in the cassette's threads")
say()
UTS = {20: 310, 204: 130}
YS = {20: 276, 204: 103}
say("6061-T6 after up to 10,000 h at temperature: UTS 310 → 130 MPa and yield 276 → 103 MPa at 204-205 °C "
    "(Matmatch's elevated-temperature data for 6061-T6). Shear strength taken as 0.6 UTS.")
say()
say("| Thread | Engaged | Stripping load at 20 °C | at 204 °C (overaged) | Screw proof (A2/A4-70) at 200 °C |")
say("|---|---:|---:|---:|---:|")
RES["threads"] = []
for d, Le, As in ((2.0, 3.5, 2.07), (3.0, 5.7, 5.03), (3.0, 6.0, 5.03)):
    Ats = 0.75 * math.pi * d * Le
    s20 = Ats * 0.6 * UTS[20]
    s204 = Ats * 0.6 * UTS[204]
    say(f"| M{d:.0f} | {Le} mm | {s20 / 1000:.1f} kN | {s204 / 1000:.1f} kN | {0.8 * 450 * As / 1000:.2f} kN |")
    RES["threads"].append(dict(d=d, Le=Le, strip20_kN=round(s20 / 1000, 2), strip204_kN=round(s204 / 1000, 2)))
say()
say("The threads hold: the screw gives before the overaged aluminum does. What overaging does cost is wear: each "
    "substrate change runs an M2 steel screw through a thread that has lost about half its hardness, so the M2 taps "
    "in MK-04 and MK-25 will be the first things to wear out. An M2 stainless helical insert restores one.")

# ------------------------------------------------------------------------------------------------------------------
say()
say("## 6. Oxygen through hoses, tubes and seals")
say()
say("Permeation J = P · (2πL) · Δp / ln(r_o/r_i) for a tube and P · (L·t/w) · Δp for a flat gasket, with Δp the 0.21 "
    "atm of oxygen in room air (15.96 cmHg). 1 barrer = 1e-10 cm³(STP)·cm/(cm²·s·cmHg).")
say()


def tube_ingress(P_barrer, L_cm, od_mm, id_mm):
    return P_barrer * 1e-10 * 2 * math.pi * L_cm * 15.96 / math.log(od_mm / id_mm) * 60    # cm³/min O2


rows = []
q = tube_ingress(4.5, 762, 6.35, 3.96)
q_hi = tube_ingress(5.9, 762, 6.35, 3.96)
for flow in (1.0, 0.5, 0.15):
    rows.append(("PTFE sample tube L234, 25 ft, 1/4 x 0.047 in. (P 4.5-5.9, PFA/FEP values)", flow,
                 q / (flow * 1000) * 1e6, q_hi / (flow * 1000) * 1e6))
qe = tube_ingress(20, 381, 13.5, 6.35)
for flow in (86, 5):
    rows.append(("EPDM hose L298, 12.5 ft, 1/4 in. ID, about 13.5 mm OD (P about 20, est.)", flow,
                 qe / (flow * 1000) * 1e6, qe / (flow * 1000) * 1e6))
qg = 1.5e-10 * (33 * 0.08 / 0.5) * 15.96 * 60 * 2
rows.append(("FKM window gaskets, two, Ø105 x 0.8 x 5 mm (P about 1.5)", 86, qg / 86000 * 1e6, qg / 86000 * 1e6))
say("| Path | Gas flow past it (L/min) | O2 added (ppm) |")
say("|---|---:|---:|")
RES["o2"] = []
for name, flow, lo, hi in rows:
    rng = f"{lo:.2g}" if abs(hi - lo) < 1e-12 else f"{lo:.2g}-{hi:.2g}"
    say(f"| {name} | {flow:g} | {rng} |")
    RES["o2"].append(dict(path=name, flow_Lmin=flow, ppm_lo=lo, ppm_hi=hi))
say()
say("- The PTFE sample line adds 4-38 ppm at the analyzer's 0.15-1 L/min, and it adds it to the reading, not to the "
    "box: the analyzer reads high, which is the safe direction. It matters only if the analyzer is run below about "
    "100 ppm, where 25 ft of L299's 316 tube, or a shorter PTFE run, takes it away.")
say("- The EPDM supply hose and the FKM seals add nothing that matters against 86 L/min. In flow-through mode the "
    "box's oxygen is set by the purge and by leaks through gaps, not by permeation through any elastomer here.")

# ------------------------------------------------------------------------------------------------------------------
say()
say("## 7. Water that the T3's PEEK plates give off on their first heat")
say()
vol = 13.5 * 2.8 * 0.2 + 13.5 * 2.6 * 0.2               # cm³, MK-27b and MK-27d, about 135 x 28 and 135 x 26 x 2 mm
mass = vol * 1.30
water = mass * 0.002                                      # 0.2 % in room air (Victrex 450G: 0.1-0.5 %)
ppm = water / 18 * 22.4 / 60 / 86 * 1e6                   # released over an hour into 86 L/min
say(f"About {mass:.0f} g of PEEK holding about 0.2 % water (est.; Victrex gives 0.5 % saturated) is "
    f"{water * 1000:.0f} mg. Given up over the first hour at 200 °C into 86 L/min of argon, that is about "
    f"{ppm:.0f} ppm of water: a one-time bake-out, done before the first build.")
RES["peek_water"] = dict(mass_g=round(mass, 1), water_mg=round(water * 1000), ppm_over_1h=round(ppm, 1))

# ------------------------------------------------------------------------------------------------------------------
say()
say("## 8. Dissimilar metals (MIL-STD-889 anodic index, in volts)")
say()
IDX = {"6061 and other wrought aluminum (not 2000 series)": 0.90, "2024 (the Ruland collar)": 0.75,
       "brass and bronze": 0.40, "copper": 0.35, "18 % Cr stainless (304, 316, passive)": 0.50,
       "12 % Cr stainless (416)": 0.60, "zinc plate, galvanized": 1.20, "nickel": 0.30}
pairs = [("6061 and other wrought aluminum (not 2000 series)", "18 % Cr stainless (304, 316, passive)",
          "screws in the cassette; dry argon"),
         ("6061 and other wrought aluminum (not 2000 series)", "brass and bronze", "any aluminum wetted in the "
          "chiller loop with its brass barbs and bronze reliefs"),
         ("18 % Cr stainless (304, 316, passive)", "brass and bronze", "the loop's 316 strainer and Procon pump with "
          "brass"),
         ("6061 and other wrought aluminum (not 2000 series)", "12 % Cr stainless (416)", "MK-27f in MK-27a, dry argon"),
         ("6061 and other wrought aluminum (not 2000 series)", "zinc plate, galvanized", "the L285 clamp's band on "
          "the deck")]
say("Limits in MIL-STD-889's guidance: 0.15 V in harsh (wet, salty) service, 0.25 V in normal indoor service, "
    "0.50 V where temperature and humidity are controlled.")
say()
say("| Pair | Difference | Where | Verdict |")
say("|---|---:|---|---|")
RES["galvanic"] = []
for a, b_, where in pairs:
    dv = abs(IDX[a] - IDX[b_])
    wet = "loop" in where
    if wet:
        verdict = ("fine in water" if dv <= 0.15 else "acceptable in clean water" if dv <= 0.25 else
                   "too far apart for water without an inhibitor or isolation")
    else:
        verdict = "fine dry (the argon box is dry)" if dv <= 0.50 else "isolate" 
    say(f"| {a} / {b_} | {dv:.2f} V | {where} | {verdict} |")
    RES["galvanic"].append(dict(a=a, b=b_, dv=dv, where=where, verdict=verdict))


# ------------------------------------------------------------------------------------------------------------------
say()
say("## 9. Screws that tie a hot block to a cooler part: the sideways misfit")
say()
say("Section 4 is the clamp along each screw. This is the other direction. When a block at 200 °C is screwed to "
    "something cooler, the block grows more across the screw pattern, so each screw's thread (in the block) moves "
    "sideways against its head (on the cooler part). The head stays put as long as friction under it holds, so the "
    "screw bends as a beam fixed at both ends: it yields at δ_y = σ_y·L²/(3·E·d) and pushes with F = 12·E·I·δ/L³. "
    "Both are taken on the thread's minor diameter. σ_y is 360 MPa, A2/A4-70 at about 80 % of 450 MPa when warm "
    "(est.). μ under the head is 0.15 (est.). The block grows about the pattern's center. Temperatures are the FE's.")
say()
M2d3, M3d3 = 1.567, 2.387            # ISO 724 minor diameters of the external thread
SIGY = 0.8 * 450.0
cases = [
    # name, r from the pattern's center (mm), T block, T cool part, free length (mm), d3, clamp (N), where L comes from
    ("T3 nozzle MK-27a on its PEEK plate into MK-24 (M2 x 16 at x ±64)", 64.0, 198.0, 46.0, 11.6, M2d3, 400.0,
     "9.6 of MK-27a under the counterbore + 2.0 of PEEK; body mean 46 °C, PEEK's block face 197-199 °C "
     "(thermal_t3.md)"),
    ("T3 collector MK-27c on its PEEK plate into MK-24 (M2 x 16 at x ±64.5)", 64.5, 198.0, 63.0, 12.6, M2d3, 400.0,
     "10.6 of MK-27c under the counterbore + 2.0 of PEEK; collector 63 °C"),
    ("Ø40 block MK-03 on its Macor standoffs (M3 x 25 at ±33, ±33)", math.hypot(33, 33), 200.0, 37.0, 19.3, M3d3,
     1166.0, "6.6 of deck under the counterbore + 12.7 of Macor; deck 37 °C; hot clamp from section 4"),
    ("T3 block MK-24 on its Macor standoffs (M3 x 25 at x ±48, 80 apart in y)", math.hypot(48, 40), 200.0, 37.0,
     19.3, M3d3, 1166.0, "as the Ø40 (MK-01 holes A2)"),
]
say("| Joint | Misfit at each screw | Screw yields at | Misfit / yield | Sideways force at yield (plastic) | "
    "Friction under the head | What gives |")
say("|---|---:|---:|---:|---:|---:|---|")
RES["misfit"] = []
for name, r, Tb, Tc, L, d, clamp, src in cases:
    delta = r * (AL["a_hot"] * (Tb - 20.0) - AL["a"] * (Tc - 20.0))
    dy = SIGY * L ** 2 / (3.0 * SS["E"] * d)
    I = math.pi * d ** 4 / 64.0
    Fy = 12.0 * SS["E"] * I * dy / L ** 3
    Fp = 1.7 * Fy                     # round section's shape factor, 16/(3π)
    fr = 0.15 * clamp
    gives = ("the screw bends past yield each heat (the head holds)" if delta > dy and Fp < fr else
             "the head slides before the screw yields" if delta > dy else "nothing: elastic")
    say(f"| {name} | {delta * 1000:.0f} µm | {dy * 1000:.0f} µm | {delta / dy:.1f} | {Fy:.0f} N ({Fp:.0f} N) | "
        f"{fr:.0f} N | {gives} |")
    RES["misfit"].append(dict(joint=name, misfit_um=round(delta * 1000), yield_um=round(dy * 1000),
                              ratio=round(delta / dy, 1), F_yield_N=round(Fy), F_plastic_N=round(Fp),
                              head_friction_N=round(fr), gives=gives, free_length_source=src))
say()
say("Free lengths: " + "; ".join(f"{c[0].split(' (')[0]}: {c[7]}" for c in cases) + ".")
say()
say("- **The T3 nozzle and collector are the ones that matter.** Their two M2 screws sit 128-129 mm apart, and "
    "the block under them runs about 150 K hotter than the bodies above the PEEK, which was put there to keep them "
    "cool. So each screw is pushed 0.22-0.24 mm sideways: 3-4.5 times what it takes elastically. On the first heat "
    "they bend past yield. On the way down they bend back. The clamp on the PEEK, which sets the slot's 4.00 ± 0.05 "
    "height, goes in a few cycles, and then the heads slide in their counterbores. The Ø2.4 holes (0.2 mm a side) "
    "don't help, because the head is held by friction, not by the hole. Fixes, in order of effort: (1) retighten "
    "after each of the first few heats and replace the M2s when they come out bent; (2) slot the screw holes along "
    "x in MK-27a to d (Ø2.4 to 2.4 x 3.2) and put a conical spring washer under each head, so the block slides under "
    "a known clamp; (3) add one locating pin at x = 0 so the slot stays centered while both ends slide.")
say("- **The Macor standoffs' screws bend too, less (about 2-2.6 times).** Nothing pushes the blocks sideways, so "
    "losing some clamp there costs nothing but a re-torque. Check them after the first three heats. If they keep "
    "loosening, put M3 conical spring washers (316) under the heads.")
say("- Parts that run at the block's own temperature (MK-05 on MK-04, MK-11a and b on MK-03) see only the "
    "build's 40-106 K at the substrate over a short span: a few µm, nothing.")

# ------------------------------------------------------------------------------------------------------------------
say()
say("## 10. The cartridge heaters in their Ø6.10 bores, in argon")
say()
say("MK-04, MK-25 and the blocks take Ø6 x 20 mm, 24 V 50 W cartridges in Ø6.10 plain bores, with no paste. "
    "Centered, a 6.00 cartridge has 0.05 mm of gas round it, and argon conducts only about 65 % as well as air "
    "(0.0266 against 0.0407 W/mK at 500 K). Radiation across the gap is small next to conduction (about 4 W/m²K). "
    "Heated length is 17 of 20 mm (est.).")
say()
area = math.pi * 6.0e-3 * 17e-3
kAr, kAir = 0.0266, 0.0407
rows = []
for label, P in (("full power (warm-up, or a step)", 50.0), ("the Ø40's hold, about 12 W each (thermal.md)", 12.4)):
    q = P / area
    for gas, k in (("argon", kAr), ("air", kAir)):
        for gap, glabel in ((0.05e-3, "centered, 0.05 mm"), (0.025e-3, "touching one side (about half, est.)")):
            rows.append((label, gas, glabel, q / 1000, q * gap / k))
say("| Power | Gas | Gap | Heat flux (kW/m²) | Sheath over the bore wall |")
say("|---|---|---|---:|---:|")
for label, gas, glabel, qk, dT in rows:
    say(f"| {label} | {gas} | {glabel} | {qk:.0f} | {dT:.0f} K |")
RES["cartridge"] = [dict(power=a, gas=b, gap=c, q_kW_m2=round(d), dT_K=round(e)) for a, b, c, d, e in rows]
say()
say("- At 50 W the flux is about 100 W/in², the top of what a cartridge in a plain bore wants. In argon, with a "
    "block at 200 °C, the sheath runs about 350-500 °C during warm-up and about 240-280 °C on hold. That is within "
    "an Incoloy or stainless sheath's rating, and argon keeps the coil from oxidizing, but it shortens heater life. "
    "The leads leave from the hot end: the sleeve over their first 41 mm has to be glass (it is).")
say("- Nothing to change for FT-0. If a heater fails early, ream the bores to 6.05 (a close slip fit) or use a "
    "boron nitride paste. Nickel anti-seize (L169) would help the heat but bakes its grease out into the argon.")

(HERE / "calcs.md").write_text("\n".join(OUT) + "\n", encoding="utf-8")
(HERE / "calcs.json").write_text(json.dumps(RES, indent=1) + "\n", encoding="utf-8")
print("\n".join(OUT))
