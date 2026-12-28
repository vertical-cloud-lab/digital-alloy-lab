#!/usr/bin/env python3
"""Independent recheck of a sample of PR 498's torques (fe653cc), from first principles.

Does not import schedule.py. Thread geometry: ISO 68-1 basic profile (d2 = d - 0.6495 P, d3 = d - 1.2269 P,
D1 = d - 1.0825 P). Torque: T = F [P/(2 pi) + d2 mu_G / (2 cos 30 deg) + (D_km / 2) mu_K]  (Motosh / VDI 2230 long form;
a 90 deg flat head bears on its cone: mu_K / sin 45 deg at the cone's mean radius).
For each joint the schedule's torque is turned back into a preload at four friction values:
  0.08 (anti-seize or oiled), 0.12 (the schedule's), 0.20 and 0.30 (dry austenitic stainless, VDI 2230 table A5 classes D-E).
Then: von Mises stress in the screw (tension + thread torsion) against its 0.2 % proof stress; the internal thread's
strip load over the engagement traced on the drawings (shear area pi d Le' [1/2 + 0.57735 (d - D2)/P] with one pitch
taken off Le for the lead-in; ultimate shear of the tapped part); bearing stress under the head.
Writes torque-recheck.csv next to this file.   /tmp/venv/bin/python torque_recheck.py
"""
import csv, math, pathlib

HERE = pathlib.Path(__file__).resolve().parent
TH = {"M2": (2.0, 0.40), "M3": (3.0, 0.50), "M4": (4.0, 0.70), "M5": (5.0, 0.80), "M6": (6.0, 1.00), "M8": (8.0, 1.25),
      "M12": (12.0, 1.75), "1/4-20": (6.35, 1.27), "3/8-16": (9.525, 1.5875), "#4-40": (2.845, 0.635)}
RP = {"A2-70": 450.0, "A4-70": 450.0, "8.8": 640.0}                 # MPa, ISO 3506-1 / ISO 898-1
# ultimate shear of the tapped part, MPa. 6061-T6: 207 (ASM); hot 6061 at 200 C after long soak: about 0.55 of that
# (MIL-HDBK-5 fig. 3.6.2: Ftu at 400 F, 10000 h, about 50-60 % of room temperature); 6105-T5 extrusion 0.6 x 260;
# class 8 steel nut 0.6 x 800; brass insert 0.6 x 340; low-carbon sheet 0.6 x 340
TAU = {"6061": 207.0, "6061@200C": 115.0, "6105-T5": 156.0, "steel8": 480.0, "brass": 200.0, "sheet steel": 200.0,
       "Al (bought unit)": 150.0}
BEAR = {"6061": 260.0, "6061@200C": 140.0, "PEEK": 60.0, "Macor": 345.0, "maple": 6.0, "zinc die-cast": 200.0,
        "304 sheet": 400.0, "steel washer": 500.0}

def geom(th):
    d, P = TH[th]
    d2, d3, D1 = d - 0.6495 * P, d - 1.2269 * P, d - 1.0825 * P
    As = math.pi / 4 * ((d2 + d3) / 2) ** 2
    return d, P, d2, d3, D1, As

def k_len(th, head, dw, dh, mu):
    """torque arm per unit preload, mm"""
    d, P, d2, d3, D1, As = geom(th)
    thread = P / (2 * math.pi) + d2 * mu / (2 * math.cos(math.radians(30)))
    if head == "FH":
        under = (dw + d) / 4 * mu / math.sin(math.radians(45))
    else:
        under = (dw + dh) / 4 * mu
    return thread, under

def preload(th, head, dw, dh, mu, T):
    a, b = k_len(th, head, dw, dh, mu)
    return T * 1000.0 / (a + b)                                       # N

def vm_ratio(th, grade, head, dw, dh, mu, T):
    d, P, d2, d3, D1, As = geom(th)
    F = preload(th, head, dw, dh, mu, T)
    a, _ = k_len(th, head, dw, dh, mu)
    ds = (d2 + d3) / 2
    sig = F / As
    tau = F * a / (math.pi * ds ** 3 / 16)
    return math.sqrt(sig ** 2 + 3 * tau ** 2) / RP[grade]

def strip(th, mat, le):
    d, P, d2, d3, D1, As = geom(th)
    le_eff = max(le - P, 0.0)
    return TAU[mat] * math.pi * d * le_eff * (0.5 + 0.57735 * (d - d2) / P)   # N

# joint, class, torque (N m), thread, grade, head, bearing d_w, hole d_h, tapped material, engagement (mm), clamped
# material under the head, where the engagement comes from
J = [
 ("E4-BRK M6 x 12 BH into 13117", "TS-M6-BH", 4.5, "M6", "A2-70", "BH", 10.5, 6.6, "steel8", 4.5, "6061", "T-nut body 4.5 (schedule note)"),
 ("E4-PIVOT-M8 M8 x 25 into 30-3030 end tap", "ET-M8-SH", 13.0, "M8", "A2-70", "SH", 13.0, 9.0, "6105-T5", 15.0, "zinc die-cast", "25 less the pivot's 10 (est.)"),
 ("E4-KNEE-M8 M8 x 16 into 13025/13049", "TS-M8-SLIDE", 9.0, "M8", "8.8", "SH", 13.0, 9.0, "steel8", 6.0, "6061", "T-nut body (est.)"),
 ("B2-M12 M12 x 35 FH into 45-4545 end tap", "ET-M12-FH", 48.0, "M12", "A2-70", "FH", 24.0, 13.5, "6105-T5", 19.1, "6061", "35 - 15.9 plate"),
 ("B9-FH M8 x 25 FH into 30-3030 end tap", "ET-M8-FH", 14.0, "M8", "A2-70", "FH", 16.0, 9.0, "6105-T5", 12.3, "6061", "25 - 12.7 plate"),
 ("B3 M6 x 55 through maple into 13117", "MP-M6-SH-TNUT", 4.0, "M6", "A2-70", "SH", 10.0, 6.6, "steel8", 4.5, "steel washer", "T-nut body 4.5"),
 ("B4 1/4-20 x 3/4 BH into E-Z Lok 400-4", "IN-1/4-BH", 1.7, "1/4-20", "A2-70", "BH", 11.1, 7.1, "brass", 12.7, "6061", "3/4 - 1/4 in. chock"),
 ("MK09A-A M6 x 12 into the scan head", "VN-M6-SH", 3.5, "M6", "A4-70", "SH", 10.0, 6.6, "Al (bought unit)", 6.6, "6061", "12 - (12 - 6.6 c'bore)"),
 ("MK09D-A M6 x 20 into 13117 (top slots)", "TS-M6-SH", 4.5, "M6", "A2-70", "SH", 10.0, 6.6, "steel8", 4.5, "6061", "T-nut body 4.5"),
 ("MK09D-BC M5 x 16 into MK-09a/gusset edge taps", "AL-M5-SH", 3.0, "M5", "A2-70", "SH", 8.5, 5.5, "6061", 9.5, "6061", "16 - (12 - 5.5 c'bore)"),
 ("MK09A-C M5 x 20 FH into gusset taps", "AL-M5-FH", 3.0, "M5", "A2-70", "FH", 10.4, 5.5, "6061", 8.0, "6061", "20 - 12 plate"),
 ("MK22B-FLANGE M4 x 12 into the head's input plate", "AL-M4-SH", 1.6, "M4", "A2-70", "SH", 7.0, 4.5, "Al (bought unit)", 4.0, "6061", "12 - 8 flange"),
 ("WINDOW M3 x 20 FH into MK-02c", "AL-M3-FH-SEAL", 0.6, "M3", "A2-70", "FH", 6.0, 3.4, "6061", 3.8, "6061", "20 - 6 - 7.5 - 1.9 - 0.8"),
 ("HOLDER M4 x 40 into MK-02c (3 washers)", "AL-M4-SH", 1.6, "M4", "A2-70", "SH", 7.0, 4.5, "6061", 5.4, "steel washer", "40 - 2.4 - 32.2"),
 ("SUB40 M2 x 8 FH into MK-04 (hot)", "AL-M2-FH-HOT", 0.15, "M2", "A4-70", "FH", 3.8, 2.4, "6061@200C", 2.1, "6061@200C", "8 - 6 disc + 0.15 sunk"),
 ("MK03-STANDOFF M3 into MK-03 through Macor (x 25, not x 35)", "CE-M3-SH", 0.35, "M3", "A4-70", "SH", 5.5, 3.4, "6061@200C", 5.7, "6061", "25 - 6.6 - 12.7"),
 ("MK11A M3 x 14 nozzle into MK-03 (hot)", "AL-M3-SH-HOT", 0.45, "M3", "A4-70", "SH", 5.5, 3.4, "6061@200C", 5.4, "6061@200C", "14 - (12 - 3.4)"),
 ("T3-SUB M3 x 25 into MK-26 (hot)", "AL-M3-SH-HOT", 0.45, "M3", "A4-70", "SH", 5.5, 3.4, "6061@200C", 4.0, "6061@200C", "25 - 20.6 = 4.4, thread 4.0"),
 ("T3-NOZ M2 x 16 through PEEK into MK-24", "AL-M2-SH-PEEK", 0.15, "M2", "A2-70", "SH", 3.8, 2.4, "6061@200C", 4.0, "6061", "thread 4.0 (MK-24 E)"),
 ("LSM-DECK M3 x 8 through the stage's 3 mm slot floor", "ZB-M3-SH", 0.7, "M3", "A4-70", "SH", 5.5, 3.6, "6061", 5.0, "6061", "8 - 3"),
 ("CARRIAGE M3 x 6 into the X-LSM carriage", "ZB-M3-SH", 0.7, "M3", "A4-70", "SH", 5.5, 3.4, "Al (bought unit)", 3.4, "6061", "6 - 2.6"),
 ("VSR-BLOCK M6 x 40 into the X-VSR platform", "VN-M6-SH", 3.5, "M6", "A4-70", "SH", 10.0, 6.6, "Al (bought unit)", 6.6, "6061", "40 - 33.4"),
 ("VSR-BASE M6 into MK-15b (x 12, not x 30)", "AL-M6-SH", 5.5, "M6", "A4-70", "SH", 10.0, 6.6, "6061", 9.0, "Al (bought unit)", "12 - 3 base flange"),
 ("GLAND M5 x 25 into the deck", "AL-M5-SH-SEAL", 3.0, "M5", "A4-70", "SH", 8.5, 5.5, "6061", 10.0, "steel washer", "through the 10 mm deck"),
 ("C6-RAIL M6 pan into the 2.7 mm back panel", "SP-M6-PAN", 2.5, "M6", "A2-70", "pan", 12.0, 6.6, "sheet steel", 2.7, "steel washer", "panel 2.7"),
 ("STUD 3/8-16 nut on the box stud", "ST-3/8-NUT", 4.5, "3/8-16", "A2-70", "hex", 14.3, 10.3, "steel8", 8.3, "6061", "nut height"),
 ("MK22-CUBE 4-40 into the cage cube", "OP-4-40-AL", 0.5, "#4-40", "A2-70", "SH", 4.6, 3.3, "Al (bought unit)", 2.9, "6061", "schedule note"),
]
MUS = (0.08, 0.12, 0.20, 0.30)
rows = []
for name, cls, T, th, grade, head, dw, dh, mat, le, clamp, src in J:
    d, P, d2, d3, D1, As = geom(th)
    F = {mu: preload(th, head, dw, dh, mu, T) for mu in MUS}
    vm = {mu: vm_ratio(th, grade, head, dw, dh, mu, T) for mu in MUS}
    fs = strip(th, mat, le)
    area = math.pi / 4 * (dw ** 2 - dh ** 2) if head != "FH" else math.pi / 4 * (dw ** 2 - d ** 2)
    p12 = F[0.12] / area
    K12 = T * 1000 / (F[0.12] * d)
    flag = []
    if vm[0.08] > 0.9: flag.append("screw over 0.9 proof if lubricated")
    if fs / F[0.08] < 1.5: flag.append("thread strip factor under 1.5 if lubricated")
    if fs / F[0.12] < 2.0: flag.append("thread strip factor under 2 at mu 0.12")
    if le < (1.0 if mat in ("steel8", "sheet steel") else 1.5) * d and mat not in ("steel8",):
        flag.append("engagement %.2f d" % (le / d))
    if p12 > BEAR.get(clamp, 1e9): flag.append("bearing %.0f MPa over %s's %.0f" % (p12, clamp, BEAR[clamp]))
    rows.append(dict(joint=name, cls=cls, torque_Nm=T, thread=th, grade=grade, tapped=mat, engagement_mm=le,
                     engagement_from=src, F_kN_mu008=round(F[0.08] / 1e3, 2), F_kN_mu012=round(F[0.12] / 1e3, 2),
                     F_kN_mu020=round(F[0.20] / 1e3, 2), F_kN_mu030=round(F[0.30] / 1e3, 2), K_at_mu012=round(K12, 3),
                     screw_vm_over_proof_mu008=round(vm[0.08], 2), screw_vm_over_proof_mu012=round(vm[0.12], 2),
                     strip_kN=round(fs / 1e3, 2), strip_factor_mu012=round(fs / F[0.12], 1),
                     strip_factor_mu008=round(fs / F[0.08], 1), bearing_MPa_mu012=round(p12), clamp=clamp,
                     flags="; ".join(flag)))
with open(HERE / "torque-recheck.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)
for r in rows:
    print(f"{r['joint'][:52]:52s} T {r['torque_Nm']:5} F(.08/.12/.20/.30) {r['F_kN_mu008']:5}/{r['F_kN_mu012']:5}/{r['F_kN_mu020']:5}/{r['F_kN_mu030']:5} kN "
          f"vm {r['screw_vm_over_proof_mu008']:4}/{r['screw_vm_over_proof_mu012']:4} strip {r['strip_kN']:5} x{r['strip_factor_mu012']:4} bear {r['bearing_MPa_mu012']:4} | {r['flags']}")
