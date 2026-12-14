"""Stitch error budget for the rotary-bed alternative (issue 441, alternative C), as an estimate.

The rotary bed turns an annulus under fixed arms, each with two galvo heads that mark on the fly. Seams fall
between the two heads on an arm (at one radius) and between arms (at one angle). This script reuses
motion_budget.py's terms for the galvos, the build plate and the fiducial fix, treats the arms as one mode
like the fixed array's frame, and adds what a turntable brings: the angle encoder at the rim, the bearing's
radial runout, and growth of the table and arms with temperature.

    python desktop-lpbf/large-format/rotary_budget.py

Inputs: motion_budget_inputs.csv and rotary_budget_inputs.csv. Outputs: out/motion/rotary_budget.json and .md.
"""
import json
import math
from pathlib import Path

import motion_budget as mb

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "motion"
ARCSEC = math.pi / 180 / 3600

CONFIGS = [
    dict(id="R0", label="Rotary bed, conditioned, encoder and bearing not mapped, calibrated once per build",
         fiducials=False, controlled=True, mapped=False),
    dict(id="R1", label="R0 with a fiducial fix on table marks every revolution (every 5 min at most), encoder and "
         "bearing mapped", fiducials=True, controlled=True, mapped=True),
]


def budget(V, R, cfg):
    V2 = dict(V, fixed_f1_hz=R["arm_f1_hz"])
    b = mb.budget(V2, None, dict(cfg, kind="fixed"))
    terms = {k: (b["kinds"][k], s) for k, s in b["terms"].items()}
    r = R["r_outer_m"]
    terms["on-the-fly timing"] = ("fast", R["v_table_mm_s"] * 1e3 * V["otf_jitter_us"] * 1e-6 / math.sqrt(3))
    if cfg["mapped"]:
        terms["table angle (encoder)"] = ("static", R["enc_mapped_um"])
        terms["bearing runout"] = ("static", R["runout_mapped_um"])
    else:  # as the gantry's X scale: only the change across a seam's neighborhood counts, 0.4 of it
        terms["table angle (encoder)"] = ("static", R["enc_grad_arcsec"] * ARCSEC * r * 1e6 * 0.4 / math.sqrt(3))
        terms["bearing runout"] = ("static", R["runout_um"] / 2 * 0.4 / math.sqrt(3))
    t_upd = V["fid_interval_s"] if cfg["fiducials"] else V["free_interval_s"]
    dT = V["dTdiff_ctrl_K"] if cfg["controlled"] else V["dTdiff_free_K"]
    grow = R["steel_cte_um_m_K"] * r * dT * 0.5
    terms["table and arm growth"] = ("slow", mb.ramp(grow, t_upd, mb.T_SWING_THERMAL))
    one = math.sqrt(sum(s**2 for _, s in terms.values()))
    return {"terms": {k: round(s, 2) for k, (_, s) in terms.items()},
            "kinds": {k: kd for k, (kd, _) in terms.items()},
            "one_sigma_um": round(one, 2), "mismatch_2sigma_um": round(2 * math.sqrt(2) * one, 1),
            "f1_hz": R["arm_f1_hz"]}


def main():
    V, S = mb.read_inputs(HERE / "motion_budget_inputs.csv")
    R, RS = mb.read_inputs(HERE / "rotary_budget_inputs.csv")
    results = []
    for cfg in CONFIGS:
        b = budget(V, R, dict(cfg, floor="floor_office_um_s"))
        q = budget(V, R, dict(cfg, floor="floor_quiet_um_s"))
        b.update(id=cfg["id"], label=cfg["label"], quiet=q)
        results.append(b)
        print(f"{cfg['id']}: 2 sigma mismatch, office floor {b['mismatch_2sigma_um']:6.1f} um, quiet floor "
              f"{q['mismatch_2sigma_um']:6.1f} um")
    sens = []
    for f1 in (20, 40, 80):
        R2 = dict(R, arm_f1_hz=f1)
        o = budget(V, R2, dict(CONFIGS[1], floor="floor_office_um_s"))["mismatch_2sigma_um"]
        qq = budget(V, R2, dict(CONFIGS[1], floor="floor_quiet_um_s"))["mismatch_2sigma_um"]
        sens.append({"arm_f1_hz": f1, "office": o, "quiet": qq})
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump({"inputs": R, "sources": RS, "results": results, "arm_mode_sensitivity_R1": sens},
              open(OUT / "rotary_budget.json", "w"), indent=1)
    keys = list(dict.fromkeys(k for r in results for k in r["terms"]))
    L = ["Rotary bed (estimate; arms taken as one 40 Hz mode, not modeled):", ""]
    L += [f"- **{r['id']}**: {r['label']}" for r in results]
    L += ["", "| term (1 sigma per exposure, um; office floor) | kind | " + " | ".join(r["id"] for r in results) + " |",
          "|---|---|" + "---|" * len(results)]
    for k in keys:
        kind = next(r["kinds"][k] for r in results if k in r["kinds"])
        L.append(f"| {k} | {kind} | " + " | ".join((f"{r['terms'][k]:.2f}" if k in r["terms"] else "-") for r in results) + " |")
    L.append("| **stitch mismatch, 2 sigma, office floor (400 um/s)** | | " + " | ".join(f"**{r['mismatch_2sigma_um']:.0f}**" for r in results) + " |")
    L.append("| **stitch mismatch, 2 sigma, quiet floor (100 um/s)** | | " + " | ".join(f"**{r['quiet']['mismatch_2sigma_um']:.0f}**" for r in results) + " |")
    L += ["", "R1 against the arms' first mode (2 sigma, office / quiet floor): " +
          ", ".join(f"{s['arm_f1_hz']} Hz: {s['office']:.0f} / {s['quiet']:.0f} um" for s in sens) + "."]
    (OUT / "rotary_budget.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
