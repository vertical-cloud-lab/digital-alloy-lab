"""The analog power command, end to end: what the supervisor on PR 556 sends for a power in watts, against what the
laser's maker says its analog input means.

Usage: python analog_command.py <PR 556 checkout>/desktop-lpbf/fast-track/control <out.json>

Three places state the scale:
- the laser's maker (IPG YLR-series user guide, 24-pin table, pin 12): "Analog Input 1-10 VDC = 10 - 100% Setpoint",
  1 mA (sink), with its own return on pin 14 ("Isolated Analog Com");
- the board (PR 653, control/scan-controller/design/spec.md): a 16-bit DAC8551 on a 2.500 V reference, gain 4, so
  0-10 V on J3's AOUT, held at 0 V unless the board is armed;
- the supervisor (PR 556, control/ftctl/config.py Laser.analog_V and control/ftctl/hw/xy2.py default_limits): volts
  = 10 x set point / 100, code = volts / 10 x 65535, and a ceiling at 300 W.
This script imports the supervisor's own code and prints the codes and volts it gives, so the three can be compared.
"""
import json
import sys

sys.path.insert(0, sys.argv[1])
from ftctl.config import Config            # noqa: E402
from ftctl.hw import xy2                   # noqa: E402

cfg = Config()
L = cfg.laser
rows = []
for P in (0.0, 20.0, 40.0, 50.0, 150.0, 155.0, 255.0, 300.0, 400.0):
    V = L.analog_V(P)
    rows.append(dict(P_W=P, setpoint_pct=round(L.setpoint_pct(P), 3), volts=round(V, 4),
                     code=int(min(max(round(V / 10.0 * xy2.DAC_MAX), 0), xy2.DAC_MAX))))
ceiling = int(xy2.default_limits(cfg).power_max)
out = dict(
    laser=dict(model=L.model, p_max_W=L.p_max_W, analog_min_V=L.analog_min_V, analog_max_V=L.analog_max_V,
               min_setpoint_pct=L.min_setpoint_pct, calibration=[list(t) for t in L.calibration]),
    dac_max=xy2.DAC_MAX, rows=rows, ceiling_code_in_default_limits=ceiling,
    ceiling_as_volts=round(ceiling / xy2.DAC_MAX * 10.0, 4),
    ceiling_as_W=round(ceiling / xy2.DAC_MAX * 10.0 / L.analog_max_V * L.p_max_W, 2),
)
json.dump(out, open(sys.argv[2], "w"), indent=1)
print(json.dumps(out, indent=1))
