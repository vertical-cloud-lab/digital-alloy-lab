"""Q1 one-way against two-way: the column model (column.py) with the cross-flow's heat transfer from the coupled gas.

One-way: the thermal FE's flat-plate correlation, 17.9 W/m2K to a 45.1 C jet, the same at every plate temperature.
Two-way: the heated CFD's own heat from the plate at two bed temperatures (out/q3/h200_xc.json, h255_xc.json: the
gas's flow, temperature and properties respond to the bed), fitted as Q = h (T_plate - T_ref): the slope is what the
plate's rise feels, the intercept what its set-point power feels. The 3D CalculiX bed coupled through preCICE
(../precice/) checks the same thing with the gas resolved face by face. Sensitivity: the air around the block and rod
10 K warmer than the FE's 35 C (the box's gas runs 45-52 C in the CFD).
"""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import column as C  # noqa: E402
import params as P  # noqa: E402

OUT = HERE.parent / "out/q1"
Q3 = HERE.parent / "out/q3"


def cfd_gas():
    a = json.loads((Q3 / "h200_xc.json").read_text())["heat"]["plate"]
    b = json.loads((Q3 / "h255_xc.json").read_text())["heat"]["plate"]
    slope = (b["Q_W"] - a["Q_W"]) / (b["T_wall_C"] - a["T_wall_C"])        # W/K over the plate's top
    h = slope / (a["area_mm2"] * 1e-6)
    T_ref = a["T_wall_C"] - a["Q_W"] / slope
    return C.Gas(h_top=round(h, 3), T_gas_C=round(T_ref, 2), label=f"two-way: heated CFD, h {h:.2f} W/m2K to {T_ref:.1f} C"), \
        dict(Q200=a["Q_W"], Q255=b["Q_W"], h=h, T_ref=T_ref)


def cfd_gas_opt(T_ref):
    """The OPT nozzle (128 x 5 mm slot, 100 L/min): one heated case (out/q3/opt100_xc.json), so its h is taken through
    the REF fit's reference temperature."""
    a = json.loads((Q3 / "opt100_xc.json").read_text())["heat"]["plate"]
    h = a["Q_W"] / (a["area_mm2"] * 1e-6 * (a["T_wall_C"] - T_ref))
    return C.Gas(h_top=round(h, 3), T_gas_C=round(T_ref, 2), label=f"two-way, OPT 100 L/min: h {h:.2f} W/m2K to {T_ref:.1f} C"), \
        dict(Q200=a["Q_W"], h=h, T_ref=T_ref)


KEYS = ("Tp_rise_K", "Tb_max_C", "growth_total_um", "growth_max_layer_um", "layers_over_3um",
        "plate_bore_closure_max_um", "build_h", "Qgas_mean_W")


def main():
    g2, fit = cfd_gas()
    g3, fit3 = cfd_gas_opt(fit["T_ref"])
    rows = []
    for A in P.ABSORPTIVITY:
        for dwell in (None, 5.0):
            tag = f"A{A:g}_" + ("nodwell" if dwell is None else "dwell5")
            r = dict(case=tag)
            for lab, kw in (("oneway", {}), ("twoway", dict(gas=g2)), ("twoway_OPT100", dict(gas=g3)),
                            ("box+10K", dict(T_box_C=P.BOX_AIR_C + 10.0))):
                s, _ = C.simulate(C.Case(A=A, dwell_band_K=dwell, name=tag, **kw))
                r[lab] = {k: s.get(k) for k in KEYS}
            rows.append(r)
            print(tag, {k: (r["oneway"][k], r["twoway"][k], r["box+10K"][k]) for k in KEYS[:4]})
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "twoway_column.json").write_text(json.dumps(dict(gas_fit=fit, gas_fit_OPT100=fit3, rows=rows), indent=1))
    return rows


if __name__ == "__main__":
    main()
