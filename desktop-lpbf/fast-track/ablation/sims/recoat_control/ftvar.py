#!/usr/bin/env python
"""ftctl ablation runs for issue 558 (stream recoat_control): G6 loop, G1/G5 no vent, H1 no bed heater, M5 fewer
thermocouples, and the one-sided vs two-sided recoat (part 3). One seed per call; writes ftvar_seed<N>.json in the cwd.

    python ftvar.py --suite build  --seed 1     # baseline, loop, no_vent, no_heater on the 2 mm D40 and T3 builds, and the T3 build
    python ftvar.py --suite m5     --seed 1     # each sensor channel removed, with the hazard it watches injected
    python ftvar.py --suite twosided --seed 1   # ftctl's one-sided vs two-sided T3 and D40 builds (two-sided-recoat/layer_time.py's subclass)

ftctl is read from $ABL_CODE (the study commit, read-only); nothing is written there.
"""
import argparse
import json
import math
import os
import pathlib
import sys
import tempfile
from dataclasses import replace

CODE = pathlib.Path(os.environ.get("ABL_CODE", ".")) / "desktop-lpbf" / "fast-track"
sys.path.insert(0, str(CODE / "control"))
sys.path.insert(0, str(CODE / "two-sided-recoat"))

from ftctl.clock import SimClock  # noqa: E402
from ftctl.config import Config  # noqa: E402
from ftctl.hw.sim import make_sim_machine  # noqa: E402
from ftctl.lasers import preset  # noqa: E402
from ftctl.logger import BuildLog  # noqa: E402
from ftctl.scanprog import load_npz, synthetic  # noqa: E402
from ftctl.supervisor import Supervisor  # noqa: E402

PROG = {"t3": CODE / "process" / "out" / "build_t3_three_bars_11mm.npz",
        "d40": CODE / "process" / "out" / "build_first_coupons_15mm.npz"}
TMP = tempfile.mkdtemp(prefix="ftvar-")


class Probe:
    """Tracks the world's true maxima (not what a blinded supervisor reads)."""

    def __init__(self, w):
        self.w, self.mx = w, dict(plate=0.0, block=0.0, window=0.0, tube=0.0, box=0.0, o2_scan=0.0)
        orig = w._heat

        def heat(t0, t1, dt):
            r = orig(t0, t1, dt)
            for k, v in (("plate", w.Tp), ("block", w.Tb), ("window", w.window_C), ("tube", w.tube_C), ("box", w.box_C)):
                self.mx[k] = max(self.mx[k], v)
            if w.list_busy:
                self.mx["o2_scan"] = max(self.mx["o2_scan"], w.o2)
            return r
        w._heat = heat


def blind(m, channel, frozen):
    """Remove one channel from what the supervisor reads: it sees a fixed nominal value, as if the sensor were deleted
    and the software told to ignore it. The world keeps its true state (the Probe)."""
    io = m.io
    if channel in ("window", "beam_tube", "box_air", "stage"):
        orig = io.temps

        def temps():
            d = orig()
            d[channel] = frozen
            return d
        io.temps = temps
    elif channel in ("o2_ppm", "o2_pct"):
        orig = io.analog

        def analog():
            d = orig()
            d[channel] = frozen
            return d
        io.analog = analog
    elif channel in ("plate", "block"):
        h = m.plate if channel == "plate" else m.block
        h.pv = lambda: frozen
    else:
        raise ValueError(channel)


def build(bed="d40", state="FT-1", layers=None, height=None, seed=1, loop=False, no_vent=False, program="synth",
          laser=True, thermal=None, faults=(), blind_ch=None, blind_val=None, two_sided=False, block_offset=None,
          absorptivity=None):
    cfg = Config().for_state(state, bed)
    if loop:
        cfg = cfg.with_loop()
    if no_vent:
        cfg.vent_after_build = False
    if laser:
        cfg.laser = preset("ylr-300-ac")
    th = {}
    if thermal:
        th.update(thermal)
    if block_offset is not None:
        th["block_offset_K"] = block_offset
    if absorptivity is not None:
        th["absorptivity"] = absorptivity
    if th:
        cfg = replace(cfg, thermal=replace(cfg.thermal, **th))
    prog = synthetic(100) if program == "synth" else load_npz(str(PROG[program]))
    if height:
        layers = int(round(height / prog.layer_mm))
    ls = list(range(min(layers or prog.n_layers, prog.n_layers)))
    clock = SimClock(speed=0)
    m = make_sim_machine(cfg, clock, prog.timing(), seed=seed)
    probe = Probe(m.world)
    log = BuildLog(pathlib.Path(tempfile.mkdtemp(dir=TMP)), clock, "run")
    cls = Supervisor
    if two_sided:
        from layer_time import TwoSided
        cls = TwoSided
    sup = cls(m, cfg, prog, log, clock)
    for k, fn in faults:
        m.world.on_layer(k, fn)
    if blind_ch:
        blind(m, blind_ch, blind_val)
    s = sup.run(ls, startup=True, finish=True)
    t = s["times_s"]
    out = dict(result=s["result"], fault=(s["fault"] or {}).get("code"), fault_t_s=(s["fault"] or {}).get("t"),
               fault_msg=(s["fault"] or {}).get("message"), layers_done=s["layers_done"], layers_requested=len(ls),
               height_mm=s["height_mm"], total_h=t.get("total_s", 0) / 3600, build_h=t.get("build_s", 0) / 3600,
               purge_h=t.get("purge_s", 0) / 3600, heat_h=t.get("heat_s", 0) / 3600,
               startup_h=t.get("startup_s", 0) / 3600, cooldown_h=t.get("cooldown_s", 0) / 3600,
               vent_h=t.get("vent_s", 0) / 3600,
               period_s=(s["layer_period_s"] or {}).get("mean"), recoat_s=(s["recoat_s"] or {}).get("mean"),
               dwell_s=(s["dwell_s"] or {}).get("mean"), scan_s=(s["scan_s"] or {}).get("mean"),
               argon_m3=s["sim"]["argon_used_L"] / 1000.0, plate_max_C=s["sim"]["plate_max_C"],
               true_max={k: round(v, 1) for k, v in probe.mx.items()}, warnings=s["warnings"],
               final_state=s["final_state"])
    return out


# ------------------------------------------------------------------------------------------------ suites
def suite_build(seed):
    res = {}
    thermal_h1 = dict(setpoint_C=Config().thermal.ambient_C)          # plate (and block) set point at ambient
    variants = {
        "baseline": dict(),
        "loop": dict(loop=True),
        "no_vent": dict(no_vent=True),
        "no_heater": dict(thermal=thermal_h1),
        "no_heater_band30": dict(thermal=dict(thermal_h1, dwell_band_K=30.0)),
        "no_heater_nodwell": dict(thermal=dict(thermal_h1, dwell_band_K=1e3)),
    }
    cases = {"d40_2mm": dict(bed="d40", height=2.0, program="synth", laser=False),
             "t3_2mm": dict(bed="t3", height=2.0, program="synth", laser=False),
             "t3_build": dict(bed="t3", program="t3", laser=True),         # the 366-layer three-bar build
             "d40_build": dict(bed="d40", program="d40", laser=True)}      # the 333-layer coupons
    for cn, ck in cases.items():
        for vn, vk in variants.items():
            kw = dict(ck)
            for k, v in vk.items():
                if k == "thermal":
                    kw["thermal"] = v
                else:
                    kw[k] = v
            r = build(seed=seed, **kw)
            res[f"{cn}|{vn}"] = r
            print(cn, vn, r["result"], r["fault"], round(r["total_h"], 3), round(r["build_h"], 3), r["argon_m3"],
                  flush=True)
    return res


def hazards(layer=20):
    """channel -> (hazard description, injection function(world), frozen nominal value for the blinded supervisor)."""
    def stuck(zone):
        return lambda w: w.heater_stuck_on.add(zone)
    return {
        "plate": ("plate SSR shorted (heater full on)", stuck("plate"), 200.0),
        "block": ("block SSR shorted (heater full on)", stuck("block"), 200.0),
        "window": ("cover slide fouled, 20 % of the beam absorbed at the window",
                   lambda w: setattr(w, "cover_slide_fouling", 0.20), 40.0),
        "beam_tube": ("stray beam, 30 W into the beam tube", lambda w: setattr(w, "stray_W", 30.0), 25.0),
        "box_air": ("box fan stops", lambda w: setattr(w, "box_fan_failed", True), 40.0),
        "stage": ("a stage motor overheats: box air +20 K (the stage reads box + 3 K)",
                  lambda w: setattr(w, "box_extra_K", 20.0), 43.0),
        "o2_ppm": ("0.5 L/min air leak at the lid", lambda w: setattr(w, "extra_leak_Lpm", 0.5), 20.0),
    }


def suite_m5(seed):
    res = {}
    base = dict(bed="t3", program="t3", laser=True, layers=120, seed=seed)
    res["m5|no_fault"] = build(**base)
    for ch, (desc, fn, nominal) in hazards().items():
        r_with = build(faults=[(20, fn)], **base)
        r_without = build(faults=[(20, fn)], blind_ch=ch, blind_val=nominal, **base)
        # the same sensor present, no fault, but blind: does the blind channel alone change the build?
        r_blind_only = build(blind_ch=ch, blind_val=nominal, **base)
        res[f"m5|{ch}|hazard_sensor_present"] = dict(r_with, hazard=desc)
        res[f"m5|{ch}|hazard_sensor_removed"] = dict(r_without, hazard=desc)
        res[f"m5|{ch}|no_hazard_sensor_removed"] = r_blind_only
        print(ch, "present:", r_with["result"], r_with["fault"], "| removed:", r_without["result"], r_without["fault"],
              "| no hazard, removed:", r_blind_only["result"], r_blind_only["fault"], flush=True)
    # a removed channel that the supervisor's TC_OPEN check treats as lost (a wire off) is a fault by design
    return res


def suite_twosided(seed):
    res = {}
    for bed, prog, n in (("t3", "t3", None), ("d40", "d40", None)):
        for off in (0.0, -20.0):
            for A in (0.30, 0.45):
                for two in (False, True):
                    r = build(bed=bed, program=prog, laser=True, block_offset=off, absorptivity=A, two_sided=two,
                              seed=seed)
                    res[f"{bed}|off{off:g}|A{A}|{'two' if two else 'one'}"] = r
                    print(bed, off, A, two, r["result"], round(r["build_h"], 3), round(r["recoat_s"] or 0, 2),
                          flush=True)
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--suite", required=True, choices=["build", "m5", "twosided"])
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    out = dict(build=suite_build, m5=suite_m5, twosided=suite_twosided)[a.suite](a.seed)
    pathlib.Path(f"ftvar_{a.suite}_seed{a.seed}.json").write_text(json.dumps(out, indent=1, default=str))
