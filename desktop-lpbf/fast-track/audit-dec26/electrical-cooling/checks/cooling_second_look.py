"""Audit check (FT-1 audit Dec 26, cooling): a second, separate look at findings C1 and C5.

Written by the audit's lead without importing cooling_hydraulics.py or anything from the repo. It answers four
questions with short arithmetic:
  1. What does Procon's model number "113A140F31BA 250" say about the pump's own relief valve?
     (The matrix below is typed from Procon's "Series 1-6 Rotary Vane pumps - Model Number Matrix".)
  2. What pressure can a 1/4 hp motor hold on a 140 GPH vane pump?
  3. What does the laser's inlet see if the external relief does not open?
  4. At what falling flow does a Gems FS-380 0.5 gpm switch open, and how warm does the laser's water get there?

Run: python cooling_second_look.py out/cooling_second_look.json
"""
import json
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "out/cooling_second_look.json"
res = {}

# ---------------------------------------------------------------- 1. the model number
SERIES = {"1": "Series 1 brass, integral strainer", "2": "Series 2 brass", "3": "Series 3 stainless steel",
          "4": "Series 4 brass", "5": "Series 5 stainless steel"}
MOUNT = {"A": "clamp-on, .188 in. double flat drive"}
ELASTOMER = {"F": "FDA nitrile", "G": "ethylene propylene", "R": "fluorocarbon", "S": "neoprene"}
ROTATION = {"1": "clockwise", "2": "counterclockwise", "3": "clockwise, slinger", "4": "counterclockwise, slinger"}
CLEARANCE = {"1": "standard"}
VALVE = {"A": "plastic, high temperature, by-pass", "B": "plastic, high temperature, solid",
         "C": "plastic, high temperature, balanced by-pass", "D": "plastic, high temperature, balanced solid",
         "X": "no relief valve"}
SPRING = {"A": (151, 250, 170), "B": (100, 150, 130), "C": (60, 99, 99), "D": (30, 59, 50)}   # psi: low, high, default
PSI = 0.0689476  # bar


def decode(model: str):
    body, setting = model.split()
    # 1 1 3 A 140 F 3 1 B A : class, agency, series, mount, flow (3 digits), elastomer, rotation, clearance, valve, spring
    cls, agency, series, mount = body[0], body[1], body[2], body[3]
    flow = int(body[4:7])
    elast, rot, clr, valve, spring = body[7], body[8], body[9], body[10], body[11]
    lo, hi, default = SPRING[spring]
    return dict(model=model, product_class=cls, agency=agency, series=SERIES[series], mount=MOUNT.get(mount, mount),
                flow_gph=flow, flow_lpm=round(flow * 3.78541 / 60, 2), elastomer=ELASTOMER[elast],
                rotation=ROTATION[rot], clearance=CLEARANCE.get(clr, clr), relief_valve=VALVE[valve],
                spring_psi=[lo, hi], spring_bar=[round(lo * PSI, 1), round(hi * PSI, 1)],
                setting_psi=int(setting), setting_bar=round(int(setting) * PSI, 1),
                passes_water_when_stopped="by-pass" in VALVE[valve])


d = decode("113A140F31BA 250")
res["model_number"] = d
res["low_spring_option"] = dict(code="D", range_psi=SPRING["D"][:2], default_psi=SPRING["D"][2],
                                note="the matrix's note 6 excludes spring D only for valve types C, D, K and L")

# ---------------------------------------------------------------- 2. the motor
Q = d["flow_lpm"] / 60000.0          # m3/s
HP = 745.7
motor = {}
for eff in (0.4, 0.5, 0.6):
    row = {}
    for label, shaft_hp in (("rated 1/4 hp", 0.25), ("at a 1.35 service factor", 0.25 * 1.35)):
        p_pa = shaft_hp * HP * eff / Q
        row[label] = round(p_pa / 1e5, 1)
    motor[f"pump efficiency {int(eff * 100)} %"] = row
res["motor_holds_bar"] = motor

# ---------------------------------------------------------------- 3. the relief does not open
# The laser's line drops dp35 at 3.5 L/min (unknown: 0.6 to 2.0 bar) and goes with flow squared. The head's branch
# takes about 1 L/min at 2 bar through its needle valve (the design's figure), also with flow squared.
stuck = {}
for dp35 in (0.6, 1.2, 2.0):
    k_laser = dp35 / 3.5 ** 2            # bar per (L/min)^2
    k_head = 2.0 / 1.0 ** 2
    # two branches in parallel share 8.83 L/min at the same pressure p: q = sqrt(p / k)
    lo, hi = 0.0, 50.0
    for _ in range(60):
        p = (lo + hi) / 2
        q = (p / k_laser) ** 0.5 + (p / k_head) ** 0.5
        if q > d["flow_lpm"]:
            hi = p
        else:
            lo = p
    stuck[f"laser drops {dp35} bar at 3.5 L/min"] = dict(
        all_flow_through_laser_bar=round(k_laser * d["flow_lpm"] ** 2, 1),
        shared_with_head_branch_bar=round(p, 1), laser_lpm=round((p / k_laser) ** 0.5, 1),
        times_3p5_bar=round(p / 3.5, 2))
res["relief_does_not_open"] = stuck
res["relief_note"] = ("Pressure across the laser's line only; hose and fitting losses downstream add to it. "
                      "Every case but the lowest is over 3.5 bar, and each is inside what the motor holds.")

# ---------------------------------------------------------------- 4. the flow switch
GPM = 3.78541
set_gpm, tol, diff = 0.50, 0.20, 0.20
closes_hi = set_gpm * (1 + tol) * GPM
closes_lo = set_gpm * (1 - tol) * GPM
opens_lo = set_gpm * (1 - tol) * (1 - diff) * GPM
res["flow_switch"] = dict(set_gpm=set_gpm, closes_on_rising_lpm=[round(closes_lo, 2), round(closes_hi, 2)],
                          opens_on_falling_lpm=[round(opens_lo, 2), round(closes_hi, 2)],
                          share_of_3p5_lpm=[round(opens_lo / 3.5, 2), round(closes_hi / 3.5, 2)])
heat = {}
for wallplug in (0.25, 0.30, 0.35):
    q_w = 400.0 / wallplug - 400.0       # heat left in the laser at 400 W out
    heat[f"wall-plug {int(wallplug * 100)} %"] = dict(
        heat_w=round(q_w),
        rise_K_at_3p5=round(q_w / (3.5 / 60 * 4180), 1),
        rise_K_at_switch_low=round(q_w / (opens_lo / 60 * 4180), 1),
        rise_K_at_switch_high=round(q_w / (closes_hi / 60 * 4180), 1))
res["water_rise_through_laser"] = heat

json.dump(res, open(OUT, "w"), indent=1)
print("model number:", {k: d[k] for k in ("series", "flow_lpm", "relief_valve", "spring_bar", "setting_bar",
                                          "passes_water_when_stopped")})
print("motor holds (bar):", motor)
for k, v in stuck.items():
    print(" ", k, "->", v)
print("flow switch:", res["flow_switch"])
print("water rise:", heat)
