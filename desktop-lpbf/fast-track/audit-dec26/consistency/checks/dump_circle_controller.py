"""Would the scan controller accept a small circle into the Kentek dump's lens? (C-08, the fix's second check)

    python dump_circle_controller.py <PR 556's desktop-lpbf/fast-track/control> <a committed build .npz> [out.json]

`dump_small_circle.py` showed that a circle of about 0.5 mm keeps the beam inside the lens's clear aperture. It
counted travel time only. The controller's gate window also stays open through the polygon delay at every corner of
a polyline, and its rule RUN_SLOW compares travel with the whole gate-on time. This puts candidate lists through
the host's copy of the controller's LIST_END rules on PR 556 (`ftctl/hw/xy2.py`, `check_list`), with that branch's
default limits block and its S2 bed, and reads the gate windows the walk gives.

The lists are built here, not by PR 508's `dump_circle_layer`: each gate is one polyline of `loops` loops, and each
new gate starts `turn_deg` further round, so the driver has to jump (gate off) between gates.

Nothing is run on hardware. The firmware's C core is not built here; PR 556 states that it gives the same answer as
the host's copy for every list (`check_list`'s docstring), and I did not test that statement.
"""
import json
import math
import os
import pathlib
import shutil
import sys
import tempfile

import numpy as np

src = pathlib.Path(sys.argv[1]).resolve()
npz = pathlib.Path(sys.argv[2]).resolve()
work = pathlib.Path(tempfile.mkdtemp(prefix="dumpcircle_")) / "control"
shutil.copytree(src / "ftctl", work / "ftctl", ignore=shutil.ignore_patterns("__pycache__"))
sys.path.insert(0, str(work))
os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")

from ftctl.config import Config  # noqa: E402
from ftctl.hw import xy2  # noqa: E402
from ftctl.scanprog import Layer, load_npz  # noqa: E402

TIMING = load_npz(npz).timing()
cfg = Config().for_state("S2")
LIM = xy2.default_limits(cfg)
NAMES = [b["name"] for b in LIM.beds]
BED = NAMES.index("s2cal")
TICK = xy2.TICK


def card_with(timing, lim=LIM):
    card = xy2.Xy2Scan(cfg, timing, link=None, bed=BED, heartbeat_hz=0)
    card.limits = lim
    return card


def circle_layer(P_W, d_mm, v_mm_s, n_seg, loops, gates, turn_deg=20.0, center=(0.0, 0.0)):
    segs = []
    for g in range(gates):
        a0 = math.radians(turn_deg) * g
        a = a0 + np.linspace(0.0, 2 * math.pi * loops, n_seg * loops + 1)
        x, y = center[0] + d_mm / 2 * np.cos(a), center[1] + d_mm / 2 * np.sin(a)
        segs.append(np.c_[x[:-1], y[:-1], x[1:], y[1:]])
    segs = np.vstack(segs)
    n = len(segs)
    return Layer(0, 0.0, segs, np.full(n, float(P_W)), np.full(n, float(v_mm_s)), np.ones(n, np.uint8),
                 np.zeros(n, np.uint8))


def try_list(P_W, d_mm, v_mm_s, n_seg, loops, gates=8, lim=LIM, timing=TIMING):
    card = card_with(timing, lim)
    layer = circle_layer(P_W, d_mm, v_mm_s, n_seg, loops, gates)
    row = dict(P_W=P_W, d_mm=d_mm, v_mm_s=v_mm_s, n_seg=n_seg, loops_a_gate=loops, gates=gates)
    try:
        blob, _ = card.build_records(layer)
    except Exception as e:  # noqa: BLE001
        row.update(verdict="refused by the driver", why=f"{type(e).__name__}: {e}"[:200])
        return row
    bad = xy2.check_list(blob, lim, BED)
    walk = xy2._walk(list(xy2.iter_records(blob)), (0, 0), None, BED)       # the timeline, with no rule applied
    wins = walk["wins"]
    on_ms = [(b - a) * 0.5e-3 for a, b in wins]
    gaps = [(wins[k + 1][0] - wins[k][1]) * 0.5e-3 for k in range(len(wins) - 1)]
    travel = math.pi * d_mm * loops                                        # the circle's own length, mm
    row.update(gate_on_ms=round(max(on_ms), 2) if on_ms else 0.0,
               gap_ms=round(min(gaps), 2) if gaps else None,
               travel_ms=round(travel / v_mm_s * 1e3, 2),
               travel_over_gate_mm_s=round(travel / (max(on_ms) * 1e-3), 1) if on_ms else None,
               duty=round(sum(on_ms) / (sum(on_ms) + sum(gaps)), 3) if gaps else None)
    if bad is None:
        row["verdict"] = "accepted"
    else:
        row["verdict"] = "refused: " + xy2.RULE_NAMES.get(bad[0], str(bad[0]))
        row["record"] = int(bad[1])
    return row


out = dict(
    source=dict(pr556_control=str(src).split("/tmp/ft/")[-1], timing_from=npz.name),
    limits=dict(bed="s2cal", gate_on_max_ms=LIM.beds[BED]["gate_on_max"] * TICK * 1e3,
                board_gate_max_ms=LIM.board_gate_max * TICK * 1e3,
                speed_floor_mm_s=100.0, power_max_code=LIM.power_max,
                power_max_W_about=300.0, box_bits=[LIM.beds[BED][k] for k in ("x_min", "x_max", "y_min", "y_max")]),
    timing={k: TIMING[k] for k in ("polygon_delay", "mark_delay", "laser_on_delay", "laser_off_delay", "jump_delay")},
)

# 1. PR 508's circle as written (10 mm, 1000 mm/s, 36 segments), one loop a gate: the earlier review's fix
out["pr508_circle_one_loop_a_gate"] = try_list(300.0, 10.0, 1000.0, 36, 1)

# 2. the small circle the cold report proposed, as PR 508 would segment it
grid = []
for d in (0.5, 1.0):
    for v in (100.0, 150.0, 200.0, 300.0, 500.0):
        for n_seg in (36, 12, 8):
            # the most loops whose gate stays under the bed's limit, by trying
            best = None
            for loops in range(1, 200):
                r = try_list(300.0, d, v, n_seg, loops)
                if r["verdict"] != "accepted":
                    if best is None:
                        best = r
                    break
                best = r
            grid.append(best)
out["small_circle_most_loops_a_gate"] = grid

# 3. the same with the polygon delay set to zero for this list (the limits block allows 0 to 500 us)
t0 = dict(TIMING)
t0["polygon_delay"] = 0.0
grid0 = []
for d in (0.5, 1.0):
    for v in (100.0, 110.0, 150.0, 200.0):
        best = None
        for loops in range(1, 200):
            r = try_list(300.0, d, v, 36, loops, timing=t0)
            if r["verdict"] != "accepted":
                if best is None:
                    best = r
                break
            best = r
        grid0.append(best)
out["small_circle_polygon_delay_zero"] = grid0

# 4. the power ceiling: the ladder's top steps on the default block
out["power"] = [dict(P_W=P, verdict=try_list(P, 0.5, 200.0, 8, 4)["verdict"]) for P in (300.0, 320.0, 360.0, 400.0)]

text = json.dumps(out, indent=1)
print(text)
if len(sys.argv) > 3:
    pathlib.Path(sys.argv[3]).write_text(text + "\n")
