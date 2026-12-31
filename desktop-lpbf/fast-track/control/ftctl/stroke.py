"""The per-stroke load check of the two Zaber stages (issue 490; reliability causes P1, piston jam, and R2, recoater
crash; reliability/maintenance-plan.md: "the recoater stage's position error and current on every stroke; the
piston's current").

The Zaber controllers can't read their motor current: Zaber's ASCII protocol manual says that no firmware 7.xx
controller supports reading the current draw. Both stages have encoders, though (X-VSR20A-E01: a 500 CPR rotary
encoder, 2,000 states a turn of 1.2192 mm; X-LSM150B-E03: 200 CPR, 800 states a turn of 2.4384 mm; zaber.com), and
`encoder.pos.error` (= pos - encoder.pos, the following error) is the stepper's load angle. A two-phase stepper's
torque against its rotor's lag is close to sinusoidal, T = T_pullout x sin(lag / full step x 90 deg), so

    load = F / F_pullout = sin(min(|error| / full_step, 1) x 90 deg)

A full step at the carriage is 6.096 um on the piston (1.2192 mm / 200) and 12.192 um on the recoater (2.4384 / 200);
an encoder count is 0.610 um and 3.048 um. The piston's load at its 23 N drag (an estimate: the FEA worker's 8-25 N
running) is about a quarter of its 100 N: under 1 um of lag, one or two counts. Fines in the 0.1 mm gap raise it
layer by layer; a stall (Zaber flag FS, STAGE_FAULT) comes at one full step. The recoater's blade hitting a curled
part shows as a jump in one stroke.

What is checked, every layer (Supervisor.move(watch=...)): the piston's plate step and both recoater strokes, the
largest error read while the stage moves (each poll, 20 Hz). The encoders are coarse against a full step (10 counts a
full step on the piston, 4 on the recoater), so the limits are on the load: STROKE_LOAD over Stroke.stop_load; over
Stroke.warn_load a warning, or STROKE_LOAD on the axes in Stroke.stop_on_warn (the recoater: its drag doesn't creep
up, so a stroke at half its force has hit something). A rise of the piston's median load over the build's first
strokes by Stroke.rise_load is a warning to vacuum the gap at the next stop. Each value goes in the layer's row of the
build log (/layers: piston_err_um, piston_load, spread_err_um, spread_load, return_err_um, return_load).

Before each build, Supervisor.startup moves the piston up its stroke to the build start, after homing it hot, at
Stroke.check_current of its run current: it must not stall (the commissioning's hot piston stall-margin test, at one
current; under ~50 N of drag at 0.5). This is the maintenance plan's "run the piston through its full stroke and read
the stage's current" before a build, done with what these stages can report.
"""
from __future__ import annotations

import math
import statistics
from typing import Dict, List, Optional, Tuple


def load_fraction(err_um: float, full_step_um: float) -> float:
    """The load as a fraction of the pull-out force from the following error (sinusoidal torque-angle curve)."""
    if err_um is None or not math.isfinite(err_um) or not math.isfinite(full_step_um) or full_step_um <= 0:
        return float("nan")
    x = min(abs(err_um) / full_step_um, 1.0)
    return math.sin(x * math.pi / 2.0)


def error_for_load(load: float, full_step_um: float) -> float:
    """The inverse: the following error at a load fraction (used by the simulation and the tests)."""
    load = min(max(load, 0.0), 1.0)
    return math.asin(load) / (math.pi / 2.0) * full_step_um


class StrokeWatch:
    """Each stroke kind's history in a build, and the judgment of each new stroke.

    key: '<axis>:<kind>' (piston:step, recoater:spread, recoater:return, piston:start)."""

    def __init__(self, cfg):
        self.cfg = cfg
        self.hist: Dict[str, List[float]] = {}
        self.loads: Dict[str, List[float]] = {}
        self.warned: Dict[str, int] = {}

    def baseline(self, key: str) -> Optional[float]:
        """The median load of the build's first baseline_strokes strokes of this kind (None until there are that
        many)."""
        h = self.loads.get(key, [])
        n = self.cfg.baseline_strokes
        return statistics.median(h[:n]) if len(h) >= n else None

    def recent(self, key: str) -> Optional[float]:
        h = self.loads.get(key, [])
        n = self.cfg.baseline_strokes
        return statistics.median(h[-n:]) if len(h) >= 2 * n else None

    def judge(self, axis: str, kind: str, err_um: float, full_step_um: float,
              limits_um: Optional[Tuple[float, float]] = None) -> Tuple[str, float, str]:
        """Returns (level, load, text), level 'ok', 'warn', 'rise' or 'stop'.

        limits_um (warn, stop): an axis whose error is a scale's lag behind a closed-loop drive, not a stepper's load
        angle (issue 544: the BYU-built screw piston, hw/stepdir.py). Its load is then the lag as a share of the stop
        limit, and the limits are in um."""
        c = self.cfg
        key = f"{axis}:{kind}"
        if limits_um is not None:
            warn_um, stop_um = limits_um
            e = abs(err_um) if err_um is not None and math.isfinite(err_um) else float("nan")
            load = min(e / stop_um, 1.0) if math.isfinite(e) and stop_um > 0 else float("nan")
            stop_l, warn_l = 1.0, warn_um / stop_um
        else:
            load = load_fraction(err_um, full_step_um)
            stop_l, warn_l = c.stop_load, c.warn_load
        level, why = "ok", ""
        if math.isfinite(load) and load >= stop_l:
            level = "stop"
            why = (f"at or over its {limits_um[1]:g} um stop" if limits_um is not None else
                   f"over {c.stop_load:.0%}: the stall is near")
        elif math.isfinite(load) and load >= warn_l:
            level = "stop" if axis in c.stop_on_warn else "warn"
            why = f"over {limits_um[0]:g} um" if limits_um is not None else f"over {c.warn_load:.0%}"
        if level != "stop" and math.isfinite(load):          # a stroke that stops the build doesn't join the history
            self.hist.setdefault(key, []).append(abs(err_um))
            self.loads.setdefault(key, []).append(load)
            base, now = self.baseline(key), self.recent(key)
            if level == "ok" and base is not None and now is not None and now - base >= c.rise_load:
                level, why = "rise", (f"the median of the last {c.baseline_strokes} strokes, {now:.0%}, is "
                                      f"{now - base:.0%} over the build's first ones ({base:.0%})")
        if level == "ok":
            return level, load, ""
        self.warned[key] = self.warned.get(key, 0) + (level != "stop")
        if limits_um is not None:
            text = (f"{axis} {kind}: the scale {abs(err_um):.2f} um behind the pulses ({load:.0%} of the stop limit), "
                    f"{why}")
        else:
            text = (f"{axis} {kind}: following error {err_um:.2f} um = {load:.0%} of the pull-out force at its run "
                    f"current, {why}")
        if axis == "piston":
            text += ": fines in the 0.1 mm gap or a dry wiper (vacuum the gap, check the rope and the O-rings)"
        else:
            text += ": the blade dragging on something (a curled edge, spatter, a part standing proud of the layer)"
        return level, load, text

    def summary(self) -> dict:
        out = {}
        for key, h in self.hist.items():
            b = self.baseline(key)
            out[key] = dict(n=len(h), max_um=round(max(h), 3), median_um=round(statistics.median(h), 3),
                            max_load=round(max(self.loads[key]), 3),
                            baseline_load=None if b is None else round(b, 3), warnings=self.warned.get(key, 0))
        return out
