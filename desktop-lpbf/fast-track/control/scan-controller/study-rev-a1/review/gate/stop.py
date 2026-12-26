"""What the gate and the 0-10 V output do when the laser side loses its supply with the gate on (PR 653, item 5).

    python3 stop.py             # writes out/stop.json

clamp.py's first try at this let the 12 V source sink current, which a DC/DC cannot do. Here the DC/DC only sources,
and +12V_L then falls through its own loads (the 78L05's load, the op-amp, the gate current). Two ways of stopping:
the DC/DC output stops dead (its input was cut and it has no hold-up), or it ramps down over 20 ms (the 5 V rail
ahead of it draining). The opto LEDs stay lit throughout, which is the worst case for the gate: the logic side is
assumed to outlive the laser side.
"""
import json
import pathlib

import numpy as np

import clamp
from clamp import run            # spice.run with U27's comparators checked
from spice import cross

HERE = pathlib.Path(__file__).resolve().parent
MS = 1e-3


def lost(fall, vth=1.8, **kw):
    t_off, t_end = 3 * MS, 3 * MS + fall + 40 * MS
    d = clamp.deck([(1 * MS, t_end)], t_end, vth1=vth, vth2=vth, **kw)
    lines = []
    for l in d.split("\n"):
        if l.startswith("V12 "):
            l = f"V12 n12s 0 PWL(0 12.4 {t_off:g} 12.4 {t_off + fall:g} 0)"
        elif l.startswith("R12 "):
            l = "B12 n12s v12 I = max(0, (V(n12s) - V(v12)) / 20)"          # the DC/DC only sources
        lines.append(l)
    lines.append("Bq v12 0 I = min(1, max(0, V(v12))) * 17.5m")             # 78L05 load and the op-amp, about 17.5 mA
    r = run("\n".join(lines), f"tran 2u {t_end:g} 0 5u", clamp.SAVE,
            options=".options method=gear reltol=1e-3 abstol=1e-9 vntol=1e-4")
    t = r["time"]
    m = t > t_off
    g_off = cross(t, r["gout"], 1.0, t_off, rising=False)
    a_off = cross(t, r["aout"], 1.0, t_off, rising=False)
    before = float(np.interp(t_off - 1e-5, t, r["aout"]))
    g2 = cross(t, r["gout"], 5.0, t_off, rising=False)
    return dict(supply_falls_in_ms=fall / MS, q_threshold_V=vth, aout_before_V=round(before, 2),
                gate_below_5V_after_ms=None if g2 is None else round((g2 - t_off) / MS, 2),
                gate_below_1V_after_ms=None if g_off is None else round((g_off - t_off) / MS, 2),
                aout_below_1V_after_ms=None if a_off is None else round((a_off - t_off) / MS, 2),
                aout_highest_after_V=round(float(r["aout"][m].max()), 2),
                gate_back_on_later=bool((r["gout"][t > (g_off or t_end) + 1e-4] > 2.0).any()) if g_off else None)


if __name__ == "__main__":
    rows = []
    for name, kw in (("as drawn", {}), ("2N7002 in D12's place, C76 to +5V_L", dict(dump="fet", c76_to="v5"))):
        for fall in (0.2 * MS, 20 * MS):
            for vth in (1.0, 1.8, 2.5):
                r = dict(circuit=name, **lost(fall, vth, **kw)); rows.append(r); print(r, flush=True)
    (HERE / "out" / "stop.json").write_text(json.dumps(dict(
        about="Simulated (review/gate/stop.py): the laser-side supply is lost with the gate on and the 0-10 V output at "
              "full scale. Times are from the moment the DC/DC output starts to fall.", rows=rows,
        state_check=clamp.CHECK), indent=1) + "\n")
    print(clamp.CHECK)
