"""MK-08 on its arm, as drawn until issue 492 (walls to z 35) and with its walls run up to z 60 (issue 492): the
structure's modes, and what the parked pulse does to the slit, from the 3D MuJoCo model of powder-deposit.md section 3.

    pip install mujoco numpy
    python desktop-lpbf/fast-track/process/hopper_modes.py      # -> out/hopper_modes.json, out/hopper_modes.md

The model is desktop-lpbf/analysis/powder/deposit/motor_mujoco.py's mjcf3d/simulate3d, unchanged: the 69 mm arm as
three hinge-spring segments, the hopper a rigid body off its tip, the QFF-130 motor as a DC motor model spinning its
counterweight on the arm's top face, the cord as three line contacts. This script only adds a "d40_tall" geometry and
runs both hoppers through the same cases:

- the first four modes at fills 1, 0.75, 0.5, 0.25 and 0 (motor locked);
- the parked pulse the Ø40 doses with (control/ftctl/config.py: DOSE_S["d40"] 0.11 s at 12 V, then the brake, the
  hopper parked): the slit's peak and rms acceleration during the pulse, and when it falls under 1 g after the brake.
  Issue 413's DEM moved its slit by this motion for the drawn hopper, so the ratio of the two hoppers' numbers says how
  far the DEM's dose can be carried over;
- the steady 12 V response, for comparison with powder-deposit.md's table.

Tags: model throughout. The added mass and height are estimates from the sheet (below).
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
DEPOSIT = HERE.parents[1] / "analysis" / "powder" / "deposit"
sys.path.insert(0, str(DEPOSIT))
import motor_mujoco as MM  # noqa: E402

SHEET_T, RHO_304 = 0.79e-3, 7930.0          # m, kg/m3 (fab/parts.py SHEET_T; 304)                              source
BULK = 1400.0                               # kg/m3, apparent density (Kraner et al. 2020)                      source
RIM_NOW, RIM_NEW = 0.035, 0.060             # m above the powder plane (ft_model P["hopper"][2], P["hopper_rim"])
# the sheet the taller walls add: wall A with its two end walls (46 + 2 x 20 mm wide) and wall B with its two 5 mm
# rivet flanges (46 + 2 x 5), each 25 mm taller (fab/parts.py mk08_hopper), and 2 more blind rivets (~0.15 g each)
ADDED_SHEET_M2 = ((46 + 2 * 20) + (46 + 2 * 5)) * 1e-3 * (RIM_NEW - RIM_NOW)
ADDED_KG = ADDED_SHEET_M2 * SHEET_T * RHO_304 + 2 * 0.15e-3                                               # estimate
# what each hopper holds filled to 5 mm under its rim, inside (process/out/powder_budget.json): 21.8 and 42.3 cm3
FILL_NOW_KG, FILL_NEW_KG = 21.8e-6 * BULK, 42.3e-6 * BULK                                                 # model

GEOMS = {
    # motor_mujoco's d40 as it is (powder_full 0.042 kg: the "~30 cm3" label x 1.40, which is the outside envelope)
    "d40 (motor_mujoco as is)": dict(MM.GEOM["d40"]),
    # the same with the fill the drawn hopper really takes (30.6 g, 5 mm under the rim)
    "d40, rim 35 (as drawn)": dict(MM.GEOM["d40"], powder_full=FILL_NOW_KG),
    # issue 492: walls to z 60; the arm, the motor and the slit unchanged
    "d40, rim 60 (issue 492)": dict(MM.GEOM["d40"], hop_h=RIM_NEW, m_shell=MM.GEOM["d40"]["m_shell"] + ADDED_KG,
                                    powder_full=FILL_NEW_KG),
}
FILLS = (1.0, 0.75, 0.5, 0.25, 0.0)
PULSE_S, VOLTS = 0.11, 12.0                  # config.py DOSE_S["d40"], the motor's rated voltage               source


def run_pulse(key, fill, t_end=0.35):
    """The parked pulse: 12 V for 0.11 s, then the brake; the stage still. Returns the slit's motion stats (mid)."""
    a, info = MM.simulate3d(fill, key, t_end=t_end, volts=VOLTS, stage=False, record_every=1, t_off=PULSE_S,
                            brake=True)
    t = a[:, 0]
    out = {}
    for k, p in enumerate(MM.POS):
        c = 3 + 5 * k
        z = a[:, c + 1] - a[0, c + 1]
        x = a[:, c] - a[:, 2] - (a[0, c] - a[0, 2])
        az = np.gradient(np.gradient(z, t), t) / 9.81
        ax = np.gradient(np.gradient(x, t), t) / 9.81
        on = t < PULSE_S
        after = t >= PULSE_S
        big = np.where(after & (np.abs(az) > 1.0))[0]
        out[p] = dict(peak_gz_on=float(np.max(np.abs(az[on]))), rms_gz_on=float(np.sqrt(np.mean(az[on] ** 2))),
                      peak_gx_on=float(np.max(np.abs(ax[on]))), rms_gx_on=float(np.sqrt(np.mean(ax[on] ** 2))),
                      pp_z_um_on=float(np.ptp(z[on]) * 1e6),
                      under_1g_after_brake_s=float(t[big[-1]] - PULSE_S) if len(big) else 0.0)
    w = a[:, -1]
    out["motor_hz_at_brake"] = float(np.interp(PULSE_S, t, w) / 2 / math.pi)
    out["m_kg"] = info["m"]
    return out


def main():
    OUT.mkdir(exist_ok=True)
    res = dict(added_kg=ADDED_KG, fill_now_kg=FILL_NOW_KG, fill_new_kg=FILL_NEW_KG, pulse_s=PULSE_S, volts=VOLTS,
               geoms={}, modes={}, pulse={}, steady={})
    for key, g in GEOMS.items():
        MM.GEOM[key] = g
        res["geoms"][key] = g
        res["modes"][key] = {f"{f:g}": [round(x, 1) for x in MM.modes3d(f, key)[:4]] for f in FILLS}
        res["pulse"][key] = {f"{f:g}": run_pulse(key, f) for f in (1.0, 0.5, 0.0)}
        res["steady"][key] = {}
        for f in (1.0, 0.5, 0.0):
            a, _ = MM.simulate3d(f, key, t_end=0.5, volts=VOLTS)
            s = MM.steady3d(a)
            res["steady"][key][f"{f:g}"] = dict(freq_hz=s["freq_hz"], Gamma_z_mid=s["mid"]["Gamma_z"],
                                                Gamma_x_mid=s["mid"]["Gamma_x"])
        print(key, res["modes"][key]["1"], res["modes"][key]["0"], flush=True)
    (OUT / "hopper_modes.json").write_text(json.dumps(res, indent=1))
    (OUT / "hopper_modes.md").write_text(report(res))
    print(report(res))


def report(res):
    keys = list(res["geoms"])
    md = ["# MK-08's modes and parked pulse, rim 35 against rim 60 (issue 492)", "",
          "Made by [`hopper_modes.py`](../hopper_modes.py) with `analysis/powder/deposit/motor_mujoco.py`'s 3D model "
          "(powder-deposit.md section 3). All numbers are model output; the taller walls' "
          f"{res['added_kg'] * 1e3:.1f} g of sheet and rivets is an estimate from the flat pattern.", "",
          "## The first two modes (Hz), motor locked", "",
          "| Hopper | Steel and fittings (g) | Powder, full (g) | " + " | ".join(f"fill {f}" for f in
                                                                           ("1", "0.75", "0.5", "0.25", "0")) + " |",
          "|---|---|---|" + "---|" * 5]
    for k in keys:
        g = res["geoms"][k]
        md.append(f"| {k} | {g['m_shell'] * 1e3:.0f} | {g['powder_full'] * 1e3:.1f} | " +
                  " | ".join(f"{res['modes'][k][f][0]:.0f} / {res['modes'][k][f][1]:.0f}"
                             for f in ("1", "0.75", "0.5", "0.25", "0")) + " |")
    md += ["", f"The QFF-130 runs at 159-170 Hz at 12 V (powder-deposit.md section 3).", "",
           f"## The parked pulse: {res['pulse_s']} s at {res['volts']:g} V, then the brake (slit, middle)", "",
           "| Hopper | Fill | Motor at the brake (Hz) | Peak / rms vertical (g) | Peak / rms along the stroke (g) | "
           "Vertical swing, peak to peak (µm) | Under 1 g after the brake (s) |", "|---|---|---|---|---|---|---|"]
    for k in keys:
        for f in ("1", "0.5", "0"):
            r = res["pulse"][k][f]
            m = r["mid"]
            md.append(f"| {k} | {f} | {r['motor_hz_at_brake']:.0f} | {m['peak_gz_on']:.1f} / {m['rms_gz_on']:.1f} | "
                      f"{m['peak_gx_on']:.1f} / {m['rms_gx_on']:.1f} | {m['pp_z_um_on']:.0f} | "
                      f"{m['under_1g_after_brake_s']:.3f} |")
    md += ["", "## Steady running at 12 V (slit, middle)", "", "| Hopper | Fill | Motor (Hz) | Γ vertical | Γ along |",
           "|---|---|---|---|---|"]
    for k in keys:
        for f in ("1", "0.5", "0"):
            s = res["steady"][k][f]
            md.append(f"| {k} | {f} | {s['freq_hz']:.0f} | {s['Gamma_z_mid']:.1f} | {s['Gamma_x_mid']:.1f} |")
    return "\n".join(md) + "\n"


if __name__ == "__main__":
    main()
