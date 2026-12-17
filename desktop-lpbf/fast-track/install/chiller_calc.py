"""The TEYU CW-6000DN's hookup (install/chilled-water.md section 0): bypass flow, line losses, the laser branch's switch.

Each input is labeled source (a datasheet or the repo's record), model (computed here) or estimate.

    python3 chiller_calc.py   ->   out/chiller.json
"""
import json
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent / "out"
RHO, MU = 998.0, 1.0e-3  # water near 20 C (source: standard properties)

# Pumps (source: TEYU's CW-6000 page, read 2026-12-17, the family's pump options). TEYU doesn't say which one the DN
# carries. Its 1.69 kW maximum draw is 0.56 kW over the DH's, whose pump is the 0.05 kW one: that fits the 0.6 kW pump
# (inference). The 0.37 kW pump is the other high-flow option.
PUMPS = {"0.6 kW, 4 bar, 75 L/min": (4.0, 75.0), "0.37 kW, 2.7 bar, 75 L/min": (2.7, 75.0)}

# The loads (source: ../cooling/README.md section 1 and out/sizing.md): branch flows and pressure limits.
BRANCH_LPM = {"laser": 4.5, "head": 5.0, "dump": 2.0}
IPG_BAR = (1.5, 3.5)       # IPG's inlet window (spec G22-15681; 3.5 bar on L1d's label)
SCANLAB_MAX_BAR = 4.0      # hurrySCAN datasheet: under 4 bar
IPG_MIN_LPM = 3.5          # IPG's minimum flow
GAUGE_SET_BAR = 2.5        # the setting chosen here: the chiller's front-panel gauge (estimate, inside 2.0-3.0)

# Gems FS-150, 1.0 gpm (source: Gems catalog page G-4): +-15 % set point on rising flow, up to 20 % differential.
FS150_LPM, FS150_TOL, FS150_DIFF = 3.785, 0.15, 0.20


def pump_bar(q_lpm, h0, qmax):
    """A centrifugal curve, H = H0 (1 - (Q/Qmax)^2) (model)."""
    return h0 * (1.0 - (q_lpm / qmax) ** 2)


def pump_lpm(p_bar, h0, qmax):
    return qmax * math.sqrt(max(0.0, 1.0 - p_bar / h0))


def line_dp_bar(lpm, bore_mm, length_m):
    """Darcy-Weisbach in smooth hose, Blasius above Re 2300, laminar below (model). Returns (bar, m/s, Re)."""
    q = lpm / 60000.0
    d = bore_mm / 1000.0
    v = q / (math.pi * d * d / 4.0)
    re = RHO * v * d / MU
    f = 64.0 / re if re < 2300 else 0.316 * re ** -0.25
    return f * length_m / d * RHO * v * v / 2.0 / 1e5, v, re


def main():
    res = {"inputs": {"pumps": {k: {"shutoff_bar": v[0], "max_lpm": v[1]} for k, v in PUMPS.items()},
                      "branches_lpm": BRANCH_LPM, "ipg_bar": IPG_BAR, "scanlab_max_bar": SCANLAB_MAX_BAR,
                      "gauge_set_bar": GAUGE_SET_BAR}}
    q_all = sum(BRANCH_LPM.values())
    q_no_dump = q_all - BRANCH_LPM["dump"]
    pumps = {}
    for name, (h0, qmax) in PUMPS.items():
        q_tot = pump_lpm(GAUGE_SET_BAR, h0, qmax)
        byp = q_tot - q_no_dump
        byp_gpm = byp / 3.785
        pumps[name] = {
            "no_bypass_bar_all_branches": round(pump_bar(q_all, h0, qmax), 2),
            "no_bypass_bar_dump_out": round(pump_bar(q_no_dump, h0, qmax), 2),
            "over_ipg_without_bypass": pump_bar(q_no_dump, h0, qmax) > IPG_BAR[1],
            "pump_lpm_at_gauge_set": round(q_tot, 1),
            "bypass_lpm_at_gauge_set_dump_out": round(byp, 1),
            "bypass_cv_needed": round(byp_gpm / math.sqrt(GAUGE_SET_BAR * 14.504), 2),
        }
    res["pumps"] = pumps
    hose = {}
    for label, lpm, bore, length in (("3/8 in. Push-Lok, 2 m to the machine and 2 m back, all branches", q_all, 9.5, 4.0),
                                     ("3/8 in. Push-Lok, laser branch, 1 m", BRANCH_LPM["laser"], 9.5, 1.0),
                                     ("6 mm PU tube (4 mm bore), head, per meter at 5 L/min", BRANCH_LPM["head"], 4.0, 1.0),
                                     ("6 mm PU tube (4 mm bore), head, per meter at 3 L/min", 3.0, 4.0, 1.0)):
        dp, v, re = line_dp_bar(lpm, bore, length)
        hose[label] = {"lpm": lpm, "bar": round(dp, 3), "m_per_s": round(v, 2), "Re": round(re)}
    res["lines"] = hose
    # The head's flow with 2.3 bar across its 6 mm runs (the head itself: under 0.1 bar at 5 L/min, SCANLAB), model.
    head = {}
    for total_m in (1.0, 2.0, 4.0):
        lo, hi = 0.1, 12.0
        for _ in range(60):
            mid = (lo + hi) / 2
            dp = line_dp_bar(mid, 4.0, total_m)[0] + 0.1 * (mid / 5.0) ** 2
            lo, hi = (mid, hi) if dp < GAUGE_SET_BAR - 0.2 else (lo, mid)
        head[f"{total_m:g} m of 6 mm tube in and out together"] = round(lo, 1)
    res["head_lpm_at_2.3_bar"] = head
    closes = (FS150_LPM * (1 - FS150_TOL), FS150_LPM * (1 + FS150_TOL))
    opens = (closes[0] * (1 - FS150_DIFF), closes[1])
    res["fs150"] = {"closes_rising_lpm": [round(x, 2) for x in closes],
                    "opens_falling_lpm": [round(x, 2) for x in opens],
                    "can_open_below_ipg_min": opens[0] < IPG_MIN_LPM}
    res["timed_fill"] = {"seconds": 30, "liters_at_4.5_lpm": round(4.5 * 0.5, 2), "tank_liters": 12,
                         "note": "the CW-6000's 12 L tank (source: TEYU) covers a 30 s fill; top it up after"}
    OUT.mkdir(exist_ok=True)
    (OUT / "chiller.json").write_text(json.dumps(res, indent=2) + "\n")
    for k, v in pumps.items():
        print(k, v)
    for k, v in hose.items():
        print(k, v)
    print("head", head)
    print("fs150", res["fs150"])


if __name__ == "__main__":
    main()
