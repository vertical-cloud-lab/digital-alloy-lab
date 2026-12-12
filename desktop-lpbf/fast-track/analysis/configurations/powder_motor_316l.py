"""What a hopper full of 316L does to the shake: PR 355's MuJoCo model with the powder's mass scaled by density.

The same hopper volume at the same packing holds 2.95x the mass in 316L (7,900 against 2,680 kg/m3). That lowers the
arm's modes, moves them away from the motor's speed, and makes the cord's rest line sag more and drift as the hopper
empties. This script imports desktop-lpbf/analysis/powder/deposit/motor_mujoco.py as it is, runs its 3D model for
AlSi10Mg (to check this MuJoCo gives PR 355's committed numbers) and for 316L, and settles the model under gravity at
each fill to read the cord's sag. No random numbers: the model is deterministic.

    python powder_motor_316l.py        # writes analysis/out/configurations/powder/dem/motor_316L.json
"""
from __future__ import annotations

import copy
import json
import os
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parents[1]
DEPOSIT = FT.parent / "analysis" / "powder" / "deposit"
RES = FT / "analysis" / "out" / "configurations" / "powder" / "dem"
os.environ.setdefault("DEPOSIT_WORK", "/tmp/cfg-powder/work/motor")
sys.path.insert(0, str(DEPOSIT))
import motor_mujoco as mm  # noqa: E402

K_RHO = 7900.0 / 2680.0
GEOM0 = copy.deepcopy(mm.GEOM)
SRC = "fast-track/analysis/configurations/powder_motor_316l.py (PR 355's motor_mujoco.py, powder mass x 2.948)"
COMMITTED = FT.parent / "analysis" / "out" / "powder" / "deposit" / "motor3d.json"


def set_material(k):
    for name, g in mm.GEOM.items():
        g["powder_full"] = GEOM0[name]["powder_full"] * k


def rest_line(fill, hopper):
    """Settle under gravity with the motor off and no cord contact (as simulate3d does) and return the cord's height
    at near / mid / far (m)."""
    import mujoco
    xml, info = mm.mjcf3d(fill, hopper)
    model = mujoco.MjModel.from_xml_string(xml)
    data = mujoco.MjData(model)
    jst = model.joint("stage").qposadr[0]
    cid = {p: model.site(f"cord_{p}").id for p in mm.POS}
    for _ in range(int(0.3 / model.opt.timestep)):
        data.ctrl[0] = data.qpos[jst]
        mujoco.mj_step(model, data)
    return {p: float(data.site_xpos[cid[p]][2]) for p in mm.POS}, info


def run(material, k):
    set_material(k)
    out = dict(material=material, powder_full_kg={h: mm.GEOM[h]["powder_full"] for h in mm.GEOM}, modes={}, cases={}, sag={})
    for hop in ("t3", "d40"):
        for fill in (1.0, 0.5, 0.25, 0.0):
            out["modes"][f"{hop}_fill{fill:g}"] = mm.modes3d(fill, hop)[:2]
        z = {fill: rest_line(fill, hop)[0] for fill in (1.0, 0.5, 0.0)}
        out["sag"][hop] = {f"fill{fill:g}": {p: (z[fill][p] - z[0.0][p]) * 1e6 for p in mm.POS} for fill in (1.0, 0.5)}
    runs = [("t3", f, 12.0) for f in (1.0, 0.5, 0.25)] + [("t3", 0.5, v) for v in (9.0, 7.5, 6.0)]
    runs += [("d40", 1.0, 12.0), ("d40", 0.5, 12.0), ("d40", 0.5, 7.5)]
    for hop, fill, v in runs:
        a, info = mm.simulate3d(fill, hop, t_end=0.5, volts=v)
        s = mm.steady3d(a)
        key = f"{hop}_fill{fill:g}_{v:g}V"
        out["cases"][key] = dict(freq_hz=s["freq_hz"], **{p: dict(gap_min_um=s[p]["cord_gap_min_um"], gap_max_um=s[p]["cord_gap_max_um"],
                                                                  Gamma_z=s[p]["Gamma_z"]) for p in mm.POS})
        print(material, key, round(s["freq_hz"], 1), {p: (round(s[p]["cord_gap_min_um"]), round(s[p]["cord_gap_max_um"]))
                                                      for p in mm.POS}, "Gz mid %.1f" % s["mid"]["Gamma_z"], flush=True)
    return out


def main():
    al = run("AlSi10Mg", 1.0)
    ss = run("316L", K_RHO)
    set_material(1.0)
    ref = json.load(open(COMMITTED))
    rc = ref["cases"]["t3_fill0.5_12V"]
    check = dict(committed_freq_hz=rc["freq_hz"], here_freq_hz=al["cases"]["t3_fill0.5_12V"]["freq_hz"],
                 committed_far_gap_um=[rc["far"]["cord_gap_min_um"], rc["far"]["cord_gap_max_um"]],
                 here_far_gap_um=[al["cases"]["t3_fill0.5_12V"]["far"]["gap_min_um"], al["cases"]["t3_fill0.5_12V"]["far"]["gap_max_um"]],
                 committed_modes_hz=ref["modes"]["t3_fill0.5"][:2], here_modes_hz=al["modes"]["t3_fill0.5"])
    records = []

    def rec(config, metric, value, unit, note, status="simulated"):
        records.append(dict(config=config, metric=metric, value=float(f"{value:.4g}") if isinstance(value, float) else value,
                            unit=unit, status=status, source=SRC, note=note))

    for cfg, hop in (("FT-1T3", "t3"), ("FT-1-d40", "d40"), ("FT-1V", "d40"), ("FT-1-d25", "d40")):
        for mat, o in (("alsi10mg", al), ("316l", ss)):
            m = o["modes"]
            rec(cfg, f"motor_{mat}_arm_mode1_full_to_empty", f"{m[hop + '_fill1'][0]:.0f} to {m[hop + '_fill0'][0]:.0f}", "Hz",
                f"first mode of the hopper on its arm, full to empty; second mode {m[hop + '_fill1'][1]:.0f} to "
                f"{m[hop + '_fill0'][1]:.0f} Hz; powder {o['powder_full_kg'][hop] * 1e3:.0f} g when full")
            c = o["cases"][f"{hop}_fill0.5_12V"]
            rec(cfg, f"motor_{mat}_cord_gap_far_half_full_12V", f"{c['far']['gap_min_um']:.0f} to {c['far']['gap_max_um']:.0f}", "um",
                f"the cord's gap over a 40 um layer at the slit's far end, half full, 12 V (motor at {c['freq_hz']:.0f} Hz); "
                f"mid slit {c['mid']['gap_min_um']:.0f} to {c['mid']['gap_max_um']:.0f} um; slit shake mid {c['mid']['Gamma_z']:.1f} g")
            rec(cfg, f"motor_{mat}_cord_sag_full_vs_empty_far", o["sag"][hop]["fill1"]["far"], "um",
                "how much lower the cord's rest line sits at the far end with the hopper full than empty (settled under "
                f"gravity, no bed contact); mid slit {o['sag'][hop]['fill1']['mid']:.1f} um, near the arm "
                f"{o['sag'][hop]['fill1']['near']:.1f} um. The gap set with a full hopper opens by this much as it empties")
        if hop == "t3":
            worst = max(((v, ss["cases"][f"t3_fill0.5_{v:g}V"]["far"]["gap_max_um"] - ss["cases"][f"t3_fill0.5_{v:g}V"]["far"]["gap_min_um"])
                         for v in (12.0, 9.0, 7.5, 6.0)), key=lambda x: x[1])
            rec(cfg, "motor_316l_worst_voltage_half_full", worst[0], "V",
                f"largest swing of the cord's far end among 12, 9, 7.5 and 6 V, half full: {worst[1]:.0f} um peak to peak "
                "(AlSi10Mg: 9 V, on the first mode)")
    out = dict(records=records, meta=dict(alsi10mg=al, s316l=ss, reproduces_committed=check,
                                          mujoco=__import__("mujoco").__version__,
                                          note="deterministic; damping 3 %, as PR 355's runs"))
    RES.mkdir(parents=True, exist_ok=True)
    with open(RES / "motor_316L.json", "w") as f:
        json.dump(out, f, indent=1, default=float)
    print(json.dumps(check, indent=1))
    for r in records:
        print(r["config"], r["metric"], r["value"], r["unit"])


if __name__ == "__main__":
    main()
