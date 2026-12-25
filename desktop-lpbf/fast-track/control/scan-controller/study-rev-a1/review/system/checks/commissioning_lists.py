"""Do the commissioning run's scan lists pass this board's controller?

    python commissioning_lists.py <PR 556's desktop-lpbf/fast-track/control> <PR 508's ftctl/commission.py> [out.json]

PR 508 (the commissioning checks) wrote its lists for the RTC4 card, before the scan board came in. PR 505 (the
procedures) noted on Dec 18 that two of them hold the gate past the board's dwell limit. This puts each list through
PR 556's own XY2-100 driver: first the host's copy of the controller's LIST_END rules, then, where a list passes,
the firmware's C core (host build, as in `c_core.py`), counting the frames with the gate on. It also tries a list
with a power set point and no mark, which is what a gate-low test of the laser needs (finding S3).

No hardware is involved. The board's dwell times are simulated values copied from `sim/spice/README.md` section 4.
"""
import json
import math
import pathlib
import shutil
import sys
import tempfile

import numpy as np

src = pathlib.Path(sys.argv[1]).resolve()
com = pathlib.Path(sys.argv[2]).resolve()
work = pathlib.Path(tempfile.mkdtemp(prefix="comlists_")) / "control"
shutil.copytree(src / "ftctl", work / "ftctl", ignore=shutil.ignore_patterns("__pycache__"))
shutil.copytree(src / "xy2-100" / "firmware", work / "xy2-100" / "firmware",
                ignore=shutil.ignore_patterns("build"))
shutil.copy(com, work / "ftctl" / "commission508.py")       # PR 508's list builders, beside PR 556's driver
sys.path.insert(0, str(work))
sys.path.insert(0, str(work / "xy2-100" / "firmware" / "test"))

import xy2core  # noqa: E402
from ftctl import commission508 as c508  # noqa: E402
from ftctl.config import Config  # noqa: E402
from ftctl.hw import xy2  # noqa: E402
from ftctl.scanprog import Layer, load_npz  # noqa: E402

TIMING = load_npz(src.parent / "process" / "out" / "build_first_coupons_15mm.npz").timing()
BOARD_MS = {"JP2 open": (75.3, 100.0, 133.6)}               # simulated, sim/spice/README.md
out = {"board_dwell_ms_simulated": BOARD_MS,
       "firmware_gate_on_max_ms": {b["name"]: b["gate_on_max"] * xy2.TICK * 1e3
                                   for b in xy2.default_limits(Config()).beds}}


def longest_run(gate):
    g = (np.asarray(gate) > 0).astype(np.int8)
    if not g.any():
        return 0, 0
    d = np.diff(np.concatenate(([0], g, [0])))
    on, off = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
    return int((off - on).max()), int(len(on))


def train(gate):
    """The gate as the board's dwell one-shot sees it: the shortest gate, and the shortest gap between two gates."""
    g = (np.asarray(gate) > 0).astype(np.int8)
    d = np.diff(np.concatenate(([0], g, [0])))
    on, off = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
    if len(on) < 2:
        return {}
    gaps = (on[1:] - off[:-1]) * xy2.TICK * 1e3
    return dict(shortest_gate_on_ms=round(float((off - on).min()) * xy2.TICK * 1e3, 2),
                shortest_gap_ms=round(float(gaps.min()), 2), median_gap_ms=round(float(np.median(gaps)), 2),
                gaps_under_1_ms=int((gaps < 1.0).sum()))


def card_for(cfg, bed):
    dev = xy2core.CoreDevice(ticks_per_status=20000)
    card = xy2.Xy2Scan(cfg, TIMING, link=dev, bed=bed, heartbeat_hz=0, reply_timeout_s=0.02)
    card.open()
    return dev, card


def finish(dev, card):
    card.start()
    for _ in range(4_000_000):
        if not card.busy():
            break
    st = card.status()
    fr = dev.list_frames()
    run, n = longest_run(fr["gate"])
    row = dict(frames=int(len(fr["gate"])), gate_runs=n, longest_gate_on_ms=round(run * xy2.TICK * 1e3, 2),
               gate_on_share=round(float((fr["gate"] > 0).mean()), 3),
               fault=xy2.FAULT_NAMES.get(st["fault"], st["fault"]))
    row.update(train(fr["gate"]))
    return fr, row


def run_layer(make, cfg, bed):
    try:
        layer = make()
    except Exception as e:                                   # the builder's own checks (field, back-reflection)
        return dict(refused_by="PR 508's own builder", why=f"{type(e).__name__}: {e}"[:300])
    row = dict(vectors=int(len(layer.segs)))
    dev, card = card_for(cfg, bed)
    try:
        card.load_layer(layer, cfg.laser)
    except xy2.Xy2Error as e:
        row.update(refused_by="the host's copy of the controller's rules", why=str(e))
        return row
    except xy2.Nak as e:
        row.update(refused_by="the controller", why=f"NAK {xy2.NAK_NAMES.get(e.code, e.code)} rule "
                                                    f"{xy2.RULE_NAMES.get(e.rule, e.rule)}")
        return row
    row.update(finish(dev, card)[1])
    return row


def split_circle(P_W, loops, d_mm=10.0, v_mm_s=1000.0, n_seg=36, turn_deg=10.0):
    """PR 505's rule 13 as a list: one loop of the dump circle a gate. Each loop starts `turn_deg` further round, so
    its start is not the last loop's end and the driver has to jump (gate off) between them."""
    segs = []
    for k in range(loops):
        a = np.linspace(0.0, 2 * math.pi, n_seg + 1) + math.radians(turn_deg) * k
        x, y = d_mm / 2 * np.cos(a), d_mm / 2 * np.sin(a)
        segs.append(np.c_[x[:-1], y[:-1], x[1:], y[1:]])
    segs = np.vstack(segs)
    n = len(segs)
    return Layer(0, 0.0, segs, np.full(n, float(P_W)), np.full(n, float(v_mm_s)), np.ones(n, np.uint8),
                 np.zeros(n, np.uint8))


d40 = Config().for_bed("d40")
s2 = Config().for_state("S2")
lists = {}
# the first emission into the dump, at the 10 % floor (40 W), as PR 508 builds it: about 1 s of loops
lists["dump circle, 1 s (PR 508's default; task A7 as written)"] = run_layer(
    lambda: c508.dump_circle_layer(40.0), s2, "s2cal")
# the power ladder's list: 5 s of loops
lists["dump circle, 5 s (the power ladder's list)"] = run_layer(
    lambda: c508.dump_circle_layer(40.0, seconds=5.0), s2, "s2cal")
# one loop only: 31 ms
lists["dump circle, one loop"] = run_layer(lambda: c508.dump_circle_layer(40.0, seconds=0.0314), s2, "s2cal")
# 32 loops, one loop a gate (PR 505's rule 13), my construction
lists["dump circle, 32 loops, one loop a gate (rule 13)"] = run_layer(lambda: split_circle(40.0, 32), s2, "s2cal")
# the burned grid (check 7), on S2's calibration field
lists["burned grid, 9 x 9 (check 7)"] = run_layer(lambda: c508.burned_grid_layer(s2), s2, "s2cal")
lists["burned grid, 8 x 8 check grid"] = run_layer(lambda: c508.burned_grid_layer(s2, n=8), s2, "s2cal")
# the same grid on a controller left on the Ø40 bed's limits row
lists["burned grid, 9 x 9, bed left at d40"] = run_layer(lambda: c508.burned_grid_layer(s2), s2, "d40")
# rung 1's bare-plate tracks and the single-layer pads, on the Ø40 bed
lists["rung 1 track (ladder_layer)"] = run_layer(lambda: c508.ladder_layer(), d40, "d40")
lists["single-layer pads (check 15)"] = run_layer(lambda: c508.pad_layer(d40), d40, "d40")
out["lists"] = lists

# ---- for comparison, the gate train of a build layer: the first layer of each committed program, as the supervisor
#      hands it over (hatch turned toward the lens axis)
from ftctl import backref  # noqa: E402

build = {}
for name, bed in (("build_first_coupons_15mm.npz", "d40"), ("build_t3_three_bars_11mm.npz", "t3")):
    cfg = Config().for_bed(bed)
    prog = load_npz(src.parent / "process" / "out" / name)
    prog, _ = backref.inward_program(prog, backref.axis_xy(cfg.scan), cfg.backref.min_angle_deg)
    build[f"{name}, layer 0"] = run_layer(lambda: prog.layer(0), cfg, bed)
out["build_layers_for_comparison"] = build

# ---- a list with a power set point and no mark: emission on, gate low, analog at the floor (S3's first test)
dev, card = card_for(s2, "s2cal")
P = card.da(40.0)
blob = b"".join([xy2.rec(xy2.DIGITAL_OUT, 1), xy2.rec(xy2.POWER, P), xy2.rec(xy2.JUMP_ABS, 0, 0),
                 xy2.rec(xy2.WAIT, card.ticks10(1.0)), xy2.rec(xy2.POWER, 0), xy2.rec(xy2.DIGITAL_OUT, 0),
                 xy2.rec(xy2.END)])
test = dict(power_code_asked=int(P))
bad = card.check(blob)
if bad is not None:
    test.update(refused_by="the host's copy of the controller's rules", rule=xy2.RULE_NAMES[bad[0]], record=bad[1])
else:
    try:
        lst = 2 if card.list_no == 1 else 1
        card.upload(lst, blob)
        card.list_no = lst
        fr, row = finish(dev, card)
        test.update(row)
        test["frames_with_gate_on"] = int((fr["gate"] > 0).sum())
        test["frames_at_the_asked_power_code"] = int((fr["power"] == P).sum())
        test["seconds_at_the_asked_power_code"] = round(float((fr["power"] == P).sum()) * xy2.TICK, 3)
    except xy2.Nak as e:
        test.update(refused_by="the controller", why=f"NAK {xy2.NAK_NAMES.get(e.code, e.code)} rule "
                                                     f"{xy2.RULE_NAMES.get(e.rule, e.rule)}")
out["power_set_with_no_mark"] = test

text = json.dumps(out, indent=1)
print(text)
if len(sys.argv) > 3:
    pathlib.Path(sys.argv[3]).write_text(text + "\n")
