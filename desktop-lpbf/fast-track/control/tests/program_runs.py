"""FT-1's scan programs (PR 682) run from purge to vent on the joined control program (PR 683), in simulation
(Sterling's Dec 31 request on PR 683, part 3): the coupons, rungs 1 and 2 and T3, at the 30 mm and the 15 mm
keep-out, and the files with lines above 300 W, which must be refused.

Each build is the supervisor (purge, heat, home, every layer, cool-down, vent) on the simulated machine, with this
branch's XY2-100 driver and the controller (the Python fake, or the firmware's C core) behind it, as tests/xy2rig.py
puts them together. Each list the controller ran is compared with the layer it was made from (tests/drawn.py: every
line present, power and speed, ends melted through PR 682's galvo model, the keep-out). Nothing here is a safety
function, and no hardware is involved.

    python tests/program_runs.py --out out/program-runs.json            # every case, every layer
    python tests/program_runs.py --cases coupons-30 t3-30 --layers 5    # a few layers of two

tests/test_program_runs.py runs a few layers of each in the suite.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import tempfile
import time
import zlib
from concurrent.futures import ProcessPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
CONTROL = HERE.parent
PROCESS = CONTROL.parent / "process"
for p in (str(CONTROL), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

import drawn  # noqa: E402
import xy2rig  # noqa: E402
from ftctl.config import Config  # noqa: E402
from ftctl.scanprog import load_npz  # noqa: E402

# name: (file under process/, the controller's bed, keep-out in mm, run or refuse)
CASES = {
    "coupons-30": ("out/build_first_coupons_15mm.npz", "d40", 30.0, "run"),
    "coupons-15": ("out/at-keepout-15/build_first_coupons_15mm.npz", "d40", 15.0, "run"),
    "rung1-30": ("out/rung1_bare_plate.npz", "d40", 30.0, "run"),
    "rung1-15": ("out/at-keepout-15/rung1_bare_plate.npz", "d40", 15.0, "run"),
    "rung2-30": ("out/rung2_single_tracks.npz", "d40", 30.0, "run"),
    "rung2-15": ("out/at-keepout-15/rung2_single_tracks.npz", "d40", 15.0, "run"),
    "t3-30": ("out/build_t3_two_bars_11mm.npz", "t3", 30.0, "run"),
    "t3-15": ("out/at-keepout-15/build_t3_three_bars_11mm.npz", "t3", 15.0, "run"),
    "rung1-over300W-30": ("out/rung1_bare_plate_over300W.npz", "d40", 30.0, "refuse"),
    "rung1-over300W-15": ("out/at-keepout-15/rung1_bare_plate_over300W.npz", "d40", 15.0, "refuse"),
    "rung2-over300W-30": ("out/rung2_single_tracks_over300W.npz", "d40", 30.0, "refuse"),
    "rung2-over300W-15": ("out/at-keepout-15/rung2_single_tracks_over300W.npz", "d40", 15.0, "refuse"),
}
MAX_PROBLEMS = 20


def rig_for(name: str, kind: str = "fake", cfg=None):
    path, bed, keepout, role = CASES[name]
    prog = load_npz(PROCESS / path)
    cfg = cfg or Config().for_bed(bed)
    r = xy2rig.XyRig(prog, pathlib.Path(tempfile.mkdtemp(prefix=f"prog_{name}_")), kind, cfg=cfg,
                     scan_kw=dict(bed=bed))
    return r, prog, keepout, role


class Drawn:
    """Compares each list the controller ran with the layer it was made from, as the build goes (a T3 layer's frames
    run to hundreds of MB, so each list's are dropped once it is checked)."""

    def __init__(self, r, keepout_mm: float):
        self.r, self.keepout = r, keepout_mm
        self.made = {}                  # the list's CRC -> the layer it was made from
        self.done = 0                   # entries of r.dev.executed already checked
        self.rows = []

    def attach(self):
        scan = self.r.scan
        load = scan.load_layer

        def recording(layer, laser_cfg=None):
            self.flush()
            lt = load(layer, laser_cfg)
            self.made[zlib.crc32(scan.last_records)] = layer
            return lt
        scan.load_layer = recording

    def flush(self):
        ex = self.r.dev.executed
        while self.done < len(ex) and (self.done < len(ex) - 1 or self.r.dev.run is None):
            e = ex[self.done]
            layer = self.made.get(zlib.crc32(e["blob"]))
            row = dict(i=self.done, layer=None if layer is None else int(layer.index), end=e.get("end"))
            if layer is None:
                row["problems"] = ["a list the supervisor never loaded"]
            else:
                row.update(drawn.compare(self.r.scan, layer, e, self.keepout),
                           remainder=layer.src is not None)
            e["result"] = None
            self.rows.append(row)
            self.done += 1


def run_case(name: str, n_layers=None, kind: str = "fake", layers=None) -> dict:
    """One case from purge to vent: every layer, the first n_layers, or the layers named (0-based)."""
    t_wall = time.time()
    r, prog, keepout, role = rig_for(name, kind)
    sup = r.supervisor()
    d = Drawn(r, keepout)
    d.attach()
    if layers is None:
        layers = list(range(prog.n_layers if n_layers is None else min(int(n_layers), prog.n_layers)))
    layers = [int(k) for k in layers]
    s = r.summary = sup.run(layers)                 # finish: the cool-down and the vent
    d.flush()
    states = [st.value for _, _, st, _ in sup.sm.history]
    f = s.get("fault") or {}
    out = dict(case=name, program=CASES[name][0], bed=CASES[name][1], keepout_mm=keepout, role=role,
               layers=len(layers), of=prog.n_layers, result=s["result"], fault=f.get("code"),
               message=(f.get("message") or "")[:400] or None, final_state=s.get("final_state"),
               purged="PURGE" in states, vented="VENT" in states, layers_done=s.get("layers_done"),
               lists_run=len(r.dev.executed), armed=bool(r.dev.armed), emission=bool(r.w.emission),
               timing=[e["text"] for e in r.events("recipe", "SCAN_TIMING")],
               sim_hours=round(r.clock.now() / 3600.0, 3))
    rows = d.rows
    probs = [f"list {x['i']} (layer {x['layer']}): {p}" for x in rows for p in x.get("problems", [])]
    out.update(lists_checked=len(rows), lines_checked=sum(x.get("lines", 0) for x in rows),
               runs_checked=sum(x.get("runs", 0) for x in rows),
               worst_start_um=max((x.get("worst_start_um", 0) for x in rows), default=None),
               worst_end_um=max((x.get("worst_end_um", 0) for x in rows), default=None),
               min_v_on=min((x.get("min_v_on", 1) for x in rows), default=None),
               min_v_off=min((x.get("min_v_off", 1) for x in rows), default=None),
               r_min_lit_mm=min((x.get("r_min_lit_mm", float("inf")) for x in rows), default=None),
               problems=len(probs), first_problems=probs[:MAX_PROBLEMS])
    if role == "refuse":
        heat = [e for e in r.log.events if (e["kind"], e["code"]) == ("heaters", "ON")]
        out["passed"] = (s["result"] == "fault" and f.get("code") == "FIELD_LIMIT" and "POWER" in (f.get("message") or "")
                         and not r.dev.executed and not r.dev.armed and not out["purged"] and not heat)
    else:
        out["passed"] = (s["result"] == "complete" and out["purged"] and out["vented"]
                         and out["layers_done"] == len(layers) and len(rows) == len(layers) and not probs
                         and s.get("final_state") in ("SAFE_TO_OPEN", "IDLE", "DONE", "STOPPED"))
    out["wall_s"] = round(time.time() - t_wall, 1)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--cases", nargs="*", default=list(CASES))
    ap.add_argument("--layers", type=int, default=None, help="the first N layers of each (default: all)")
    ap.add_argument("--kind", default="fake", choices=("fake", "core"))
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    res = []
    if a.jobs > 1:
        with ProcessPoolExecutor(a.jobs) as ex:
            futs = [ex.submit(run_case, c, a.layers, a.kind) for c in a.cases]
            for fu in futs:
                res.append(fu.result())
                print(json.dumps({k: res[-1][k] for k in ("case", "passed", "result", "layers", "lists_checked",
                                                          "problems", "wall_s")}), flush=True)
    else:
        for c in a.cases:
            res.append(run_case(c, a.layers, a.kind))
            print(json.dumps({k: res[-1][k] for k in ("case", "passed", "result", "layers", "lists_checked",
                                                      "problems", "wall_s")}), flush=True)
    if a.out:
        pathlib.Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        pathlib.Path(a.out).write_text(json.dumps(dict(kind=a.kind, layers=a.layers, cases=res), indent=1,
                                                  default=str))
    return 0 if all(x["passed"] for x in res) else 1


if __name__ == "__main__":
    sys.exit(main())
