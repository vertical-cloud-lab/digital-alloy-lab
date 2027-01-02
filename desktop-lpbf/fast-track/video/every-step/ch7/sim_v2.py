#!/usr/bin/env python3
"""Chapter 7 (v2): ftctl's simulated runs that the chapter shows, from open PR 562's ftctl at its pinned head.

PR 562 (issue 544) adds the build-module registry to ftctl: the ID resistor check (MODULE_MISMATCH), the tall Ø40's
seal limit, the dead-leg flush strokes and the as-bought machine without the percent O2 sensor (`--no-pct`). Its
control folder and the coupon program are extracted with `git archive` into /tmp/es/ch7/pr562 (never into the repo,
never into /tmp/pr), and the runs below are made there. The trimmed results go to sim-v2.json next to this script,
which build_storyboard.py reads, so the storyboard doesn't need the runs to be repeated.

    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch7/sim_v2.py     # about 1 min, in a heavy slot
"""
from __future__ import annotations

import io
import json
import math
import re
import subprocess
import sys
import tarfile
from dataclasses import replace
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(HERE.parent))
import es  # noqa: E402

SHA = es.OPEN_PRS[562]
DST = Path("/tmp/es/ch7/pr562")
OUT = HERE / "sim-v2.json"
PROGRAM = "desktop-lpbf/fast-track/process/out/build_first_coupons_15mm.npz"


def extract() -> Path:
    stamp = DST / ".sha"
    if not (stamp.exists() and stamp.read_text() == SHA):
        DST.mkdir(parents=True, exist_ok=True)
        tar = subprocess.run(["git", "-C", str(ROOT), "archive", SHA, "desktop-lpbf/fast-track/control", PROGRAM],
                             capture_output=True, check=True).stdout
        tarfile.open(fileobj=io.BytesIO(tar)).extractall(DST)
        stamp.write_text(SHA)
    return DST / "desktop-lpbf/fast-track/control"


def main():
    ctl = extract()
    sys.path.insert(0, str(ctl))
    sys.dont_write_bytecode = True
    from ftctl.clock import SimClock
    from ftctl.config import Config, Motion
    from ftctl.hw.sim import make_sim_machine
    from ftctl.logger import BuildLog
    from ftctl.modules import MODULES, DRIVES, ID_PULLUP_OHM, ID_SUPPLY_V, powder_plan
    from ftctl.scanprog import load_npz, synthetic
    from ftctl.supervisor import Supervisor

    coupons = load_npz(DST / PROGRAM)
    res = {"pr": 562, "sha": SHA, "program": PROGRAM, "runs": {}}

    # the used X-LSM150A recoater's top speed, from PR 510's Config.now_set() (Rehome.vmax); PR 562's modules.py runs
    # its build table at the same 26 mm/s both ways, so both strokes are capped here
    src510 = es.pr_file(510, "desktop-lpbf/fast-track/control/ftctl/config.py").read_text()
    vmax = float(re.search(r"class Rehome:.*?vmax: float = ([\d.]+)", src510, re.S).group(1))
    res["recoater_vmax_mm_s"] = vmax

    def as_bought(bed, **kw):
        """FT-1 as bought under the $35,000 cap (PR 562): the BYU screw drive, no percent O2 sensor (G6 later), the
        used X-LSM150A recoater at its 26 mm/s (PR 510's now_set)."""
        cfg = Config(motion=Motion(drive="byu-screw", spread_speed=vmax, return_speed=vmax)).for_bed(bed)
        cfg.gas = replace(cfg.gas, pct_fitted=False)
        for k, v in kw.items():
            setattr(cfg, k, v)
        return cfg

    def run(name, cfg, prog, n, finish=True, ohm=None, layers_only=False, check_layers=None):
        out = Path("/tmp/es/ch7/sim") / name
        out.mkdir(parents=True, exist_ok=True)
        clock = SimClock()
        m = make_sim_machine(cfg, clock, prog.timing(), seed=1)
        if ohm is not None:
            m.world.module_ohm = ohm
        log = BuildLog(out, clock, name)
        sup = Supervisor(m, cfg, prog, log, clock)
        if check_layers:                                  # the recipe checks only: no purge, nothing moves
            sup.connect()
            sup.check_module()
            sup.check_recipe(list(range(check_layers)))
            s = {"result": "checked"}
        else:
            s = sup.run(list(range(n)), finish=finish)
        ev = [{"t": round(e["t"], 1), "kind": e["kind"], "code": e["code"], "text": e["text"]} for e in log.events]
        keep = {k: s[k] for k in ("result", "layers_done", "height_mm", "times_s", "layer_period_s", "scan_s",
                                  "recoat_s", "dwell_s", "energy_J", "sim", "fault", "final_state") if k in s}
        firsts = {}
        for e in ev:
            key = f"{e['kind']}:{e['code']}"
            if key not in firsts:
                firsts[key] = {"t": e["t"], "text": e["text"]}
        keep["first_events"] = firsts
        keep["config"] = {"bed": cfg.scan_field.bed, "drive": cfg.motion.drive, "pct_fitted": cfg.gas.pct_fitted,
                          "argon_low_between_scans": cfg.argon_low_between_scans,
                          "piston_window_mm": [cfg.motion.piston_build_start_mm, cfg.motion.piston_min_mm],
                          "parks_mm": [cfg.motion.park_left_x, cfg.motion.park_right_x],
                          "dose_s": cfg.motion.dose_s, "choke_s": cfg.motion.choke_s,
                          "spread_speed": cfg.motion.spread_speed, "return_speed": cfg.motion.return_speed,
                          "setpoint_C": cfg.thermal.setpoint_C, "build_flow_Lpm": cfg.gas.build_flow_Lpm,
                          "timed_trace_open_s": round(cfg.gas.timed_trace_open_s(), 1),
                          "timed_vent_s": round(cfg.gas.timed_vent_s(), 1)}
        res["runs"][name] = keep
        print(name, keep.get("result"), keep.get("fault", {}).get("code") if keep.get("fault") else "",
              round(keep.get("times_s", {}).get("total_s", 0) / 3600, 2) if keep.get("times_s") else "")

    with es.heavy_slot("ch7 ftctl sims (PR 562)"):
        # the first build: the coupon program, 500 layers on the shallow Ø40, as bought
        run("first", as_bought("d40"), coupons, 500)
        # the same with the main flow only for the scans (Config.argon_low_between_scans, off by default)
        run("first_low", as_bought("d40", argon_low_between_scans=True), coupons, 500)
        # the tall Ø40 after a swap: module check, the dead-leg flush in the purge, three layers
        run("v40_start", as_bought("v40"), synthetic(3, size=10.0), 3, finish=False)
        # its whole recipe, checked: 3,567 layers of three vertical blanks against MK-41's hopper
        run("v40_recipe", as_bought("v40"), synthetic(3567, size=4.0), 3567, check_layers=3567)
        run("d40_recipe", as_bought("d40"), coupons, 500, check_layers=500)
        # a swap gone wrong: the T3's recipe with the shallow Ø40 still plugged in
        run("mismatch", as_bought("t3"), synthetic(3, size=10.0), 3, ohm=MODULES["d40"].id_ohm)
        # nothing plugged in
        run("unplugged", as_bought("v40"), synthetic(3, size=10.0), 3, ohm=math.inf)
        # the tall module with a 250 °C recipe: over its FKM seals
        hot = as_bought("v40")
        hot.thermal = replace(hot.thermal, setpoint_C=250.0)
        run("seal_limit", hot, synthetic(20, size=4.0), 20)
        # a recipe taller than the shallow module builds
        run("too_tall", as_bought("d40"), synthetic(510, size=4.0), 510)

    res["modules"] = {b: {"name": m.name, "stroke_mm": m.stroke_mm, "build_mm": m.build_mm, "id_ohm": m.id_ohm,
                          "id_volts": round(m.id_volts(), 3), "hopper_g": m.hopper_g,
                          "deadleg_strokes": m.deadleg_strokes,
                          "max_setpoint_C": None if math.isinf(m.max_setpoint_C) else m.max_setpoint_C}
                      for b, m in MODULES.items()}
    res["drives_mm"] = DRIVES
    res["id_pullup_ohm"], res["id_supply_V"] = ID_PULLUP_OHM, ID_SUPPLY_V
    res["powder_plan"] = {"d40_500": powder_plan(MODULES["d40"], 500, 0.030),
                          "v40_3567": powder_plan(MODULES["v40"], 3567, 0.030),
                          "t3_367": powder_plan(MODULES["t3"], 367, 0.030)}
    res["command"] = "python desktop-lpbf/fast-track/video/every-step/ch7/sim_v2.py"
    OUT.write_text(json.dumps(res, indent=1, default=str) + "\n")
    print(f"-> {OUT}")


if __name__ == "__main__":
    main()
