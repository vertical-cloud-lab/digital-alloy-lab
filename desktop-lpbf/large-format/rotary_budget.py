"""Stitch error budget for the rotary-bed alternative (issue 441, alternative C), as an estimate.

The rotary bed turns an annulus under fixed arms, each with two galvo heads that mark on the fly. Seams fall
between the two heads on an arm (at one radius) and between arms (at one angle). This script reuses
motion_budget.py's terms for the galvos, the build plate and the fiducial fix, takes the arms' response to
floor vibration from the frame FEA in rotary_modal.py (scaled to the floor level, as motion_budget.py does for
the gantry), and adds what a turntable brings: the angle encoder at the rim, the bearing's radial runout, and
growth of the table and arms with temperature.

    python desktop-lpbf/large-format/rotary_budget.py

Inputs: motion_budget_inputs.csv, rotary_budget_inputs.csv and out/motion/rotary_modal.json (run
rotary_modal.py first). Outputs: out/motion/rotary_budget.json and .md.
"""
import json
import math
from pathlib import Path

import motion_budget as mb

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "motion"
ARCSEC = math.pi / 180 / 3600

CONFIGS = [
    dict(id="R0", label="Rotary bed, arms cantilevered from a central post, conditioned, encoder and bearing not mapped, "
         "calibrated once per build", arms="cantilever", fiducials=False, controlled=True, mapped=False),
    dict(id="R1", label="R0 with a fiducial fix on table marks every revolution (every 5 min at most), encoder and "
         "bearing mapped", arms="cantilever", fiducials=True, controlled=True, mapped=True),
    dict(id="R2", label="R1 with each arm also resting on a column outside the annulus", arms="supported",
         fiducials=True, controlled=True, mapped=True),
]


def budget(V, R, fea, cfg):
    b = mb.budget(V, None, dict(cfg, kind="fixed"))
    terms = {k: (b["kinds"][k], s) for k, s in b["terms"].items()}
    arm = next(r for r in fea if r["id"] == cfg["arms"])
    spot = max(arm["floor_100um_s_spot_rms_um_x"], arm["floor_100um_s_spot_rms_um_y"])
    terms["floor vibration"] = ("fast", spot * V[cfg["floor"]] / V["floor_fea_um_s"])
    r = R["r_outer_m"]
    terms["on-the-fly timing"] = ("fast", R["v_table_mm_s"] * 1e3 * V["otf_jitter_us"] * 1e-6 / math.sqrt(3))
    if cfg["mapped"]:
        terms["table angle (encoder)"] = ("static", R["enc_mapped_um"])
        terms["bearing runout"] = ("static", R["runout_mapped_um"])
    else:  # seams between arms join metal lased at table angles 90 degrees apart: the whole error counts
        terms["table angle (encoder)"] = ("static", R["enc_grad_arcsec"] * ARCSEC * r * 1e6 / math.sqrt(3))
        terms["bearing runout"] = ("static", math.hypot(R["runout_um"] / 2 / math.sqrt(3), R["runout_mapped_um"]))
    t_upd = V["fid_interval_s"] if cfg["fiducials"] else V["free_interval_s"]
    dT = V["dTdiff_ctrl_K"] if cfg["controlled"] else V["dTdiff_free_K"]
    grow = R["steel_cte_um_m_K"] * r * dT * 0.5
    terms["table and arm growth"] = ("slow", mb.ramp(grow, t_upd, mb.T_SWING_THERMAL))
    one = math.sqrt(sum(s**2 for _, s in terms.values()))
    return {"terms": {k: round(s, 2) for k, (_, s) in terms.items()},
            "kinds": {k: kd for k, (kd, _) in terms.items()},
            "one_sigma_um": round(one, 2), "mismatch_2sigma_um": round(2 * math.sqrt(2) * one, 1),
            "f1_hz": arm["f_hz"][0]}


def main():
    V, S = mb.read_inputs(HERE / "motion_budget_inputs.csv")
    R, RS = mb.read_inputs(HERE / "rotary_budget_inputs.csv")
    fea = json.load(open(OUT / "rotary_modal.json"))["rows"]
    results = []
    for cfg in CONFIGS:
        b = budget(V, R, fea, dict(cfg, floor="floor_office_um_s"))
        q = budget(V, R, fea, dict(cfg, floor="floor_quiet_um_s"))
        b.update(id=cfg["id"], label=cfg["label"], quiet=q)
        results.append(b)
        print(f"{cfg['id']}: 2 sigma mismatch, office floor {b['mismatch_2sigma_um']:6.1f} um, quiet floor "
              f"{q['mismatch_2sigma_um']:6.1f} um")
    OUT.mkdir(parents=True, exist_ok=True)
    keys = list(dict.fromkeys(k for r in results for k in r["terms"]))
    L = ["Rotary bed (arms from rotary_modal.py's frame FEA; turntable terms are estimates):", ""]
    L += [f"- **{r['id']}**: {r['label']}" for r in results]
    L += ["", "| term (1 sigma per exposure, um; office floor) | kind | " + " | ".join(r["id"] for r in results) + " |",
          "|---|---|" + "---|" * len(results)]
    for k in keys:
        kind = next(r["kinds"][k] for r in results if k in r["kinds"])
        L.append(f"| {k} | {kind} | " + " | ".join((f"{r['terms'][k]:.2f}" if k in r["terms"] else "-") for r in results) + " |")
    L.append("| **stitch mismatch, 2 sigma, office floor (400 um/s)** | | " + " | ".join(f"**{r['mismatch_2sigma_um']:.0f}**" for r in results) + " |")
    L.append("| **stitch mismatch, 2 sigma, quiet floor (100 um/s)** | | " + " | ".join(f"**{r['quiet']['mismatch_2sigma_um']:.0f}**" for r in results) + " |")
    L.append("| first mode of the arms (Hz) | | " + " | ".join(f"{r['f1_hz']:.0f}" for r in results) + " |")
    sens = {}
    for cfg in CONFIGS:
        if not cfg["fiducials"]:
            continue
        row = []
        for fu in (1.0, 3.0, 6.0, 8.0, 10.0):
            V2 = dict(V, fid_um=fu)
            o = budget(V2, R, fea, dict(cfg, floor="floor_office_um_s"))["mismatch_2sigma_um"]
            q = budget(V2, R, fea, dict(cfg, floor="floor_quiet_um_s"))["mismatch_2sigma_um"]
            row.append({"fid_um": fu, "office_um": o, "quiet_um": q})
        sens[cfg["id"]] = row
        L += ["", f"{cfg['id']}'s 2 sigma mismatch (office / quiet floor) against the fiducial fix (1 sigma): "
              + ", ".join(f"{x['fid_um']:.0f} um: {x['office_um']:.0f} / {x['quiet_um']:.0f} um" for x in row) + "."]
    json.dump({"inputs": R, "sources": RS, "results": results, "fiducial_sensitivity": sens},
              open(OUT / "rotary_budget.json", "w"), indent=1)
    (OUT / "rotary_budget.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
