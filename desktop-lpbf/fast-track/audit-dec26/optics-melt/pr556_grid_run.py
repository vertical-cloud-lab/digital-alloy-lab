"""Finding F14, run on PR 556's own code: what does its calibration grid look like to its own supervisor check and to
its own simulated controller?

This is the one check in this folder that runs the design's code and not mine, because the finding is about what that
code sends. It needs an extracted copy of PR 556's control folder (6b4855a), outside this checkout:

    mkdir /tmp/pr556_tree
    git archive <PR 556's head> desktop-lpbf/fast-track/control | tar -x -C /tmp/pr556_tree
    python pr556_grid_run.py /tmp/pr556_tree/desktop-lpbf/fast-track/control

It builds the grid exactly as xy2-100/calibration.md step 2 does (fieldcal.grid_points(5.0, 60.0), fieldcal.grid_layer),
then (a) asks ftctl.backref, the supervisor's rule, about that layer, and (b) loads it to the simulated controller on
the "s2cal" bed, as tests/test_fieldcal.py does.
"""
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, sys.argv[1] if len(sys.argv) > 1 else "/tmp/pr556_tree/desktop-lpbf/fast-track/control")
from ftctl import backref, fieldcal as fc                    # noqa: E402
from ftctl.config import Config                              # noqa: E402
from ftctl.hw.xy2 import MARK_ABS, FakeXy2Device, Xy2Scan, iter_records   # noqa: E402
from ftctl.scanprog import synthetic                         # noqa: E402

cfg = Config()
axis = backref.axis_xy(cfg.scan)
grid = fc.grid_points(5.0, 60.0)
lay = fc.grid_layer(grid)
segs = np.asarray(lay.segs, float)
d = backref.axis_distance(segs, axis)
inside = d < cfg.backref.r_min_mm
out = dict(lens_axis_mm=list(map(float, axis)), keepout_mm=float(cfg.backref.r_min_mm), grid_points=int(len(grid)),
           marks=int(len(segs)), power_W=sorted(set(np.asarray(lay.power_W, float).tolist())),
           speed_mm_s=sorted(set(np.asarray(lay.speed_mm_s, float).tolist())),
           marks_inside_keepout=int(inside.sum()), nearest_mm=float(d.min()),
           nearest_marks=[dict(mark_mm=[round(float(v), 2) for v in segs[i]], nearest_mm=round(float(d[i]), 2))
                          for i in np.argsort(d)[:6]])
errs, warns = backref.check_layer(cfg.backref, axis, lay)
out["supervisor_check_errors"] = errs
dev = FakeXy2Device(ticks_per_status=5000)
card = Xy2Scan(cfg, synthetic(80).timing(), link=dev, heartbeat_hz=0, reply_timeout_s=0.02, bed="s2cal")
card.open()
try:
    lt = card.load_layer(lay, cfg.laser)
    loaded = sum(1 for r in iter_records(dev.lists[card.list_no]) if r[0] == MARK_ABS)
    out["controller"] = dict(accepted=True, marks_loaded=int(loaded), list_time_s=round(float(lt["t_list_xy2"]), 3))
except Exception as e:                                       # noqa: BLE001
    out["controller"] = dict(accepted=False, error=f"{type(e).__name__}: {e}"[:300])

print(f"grid points {out['grid_points']}, marks {out['marks']}, at {out['power_W']} W and {out['speed_mm_s']} mm/s")
print(f"marks with a point inside the {out['keepout_mm']:g} mm keep-out: {out['marks_inside_keepout']}; nearest "
      f"{out['nearest_mm']:.2f} mm")
for row in out["nearest_marks"]:
    print("   ", row["mark_mm"], "->", row["nearest_mm"], "mm from the lens axis")
print("(a) supervisor's back-reflection check:", errs if errs else "no error")
print("(b) simulated controller, bed s2cal:", out["controller"])
pathlib.Path(__file__).with_name("out").mkdir(exist_ok=True)
pathlib.Path(__file__).with_name("out").joinpath("pr556_grid_run.json").write_text(json.dumps(out, indent=1))
