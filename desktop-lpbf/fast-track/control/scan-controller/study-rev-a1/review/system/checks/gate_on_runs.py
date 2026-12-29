"""Second check of finding B1: how long the firmware really holds the gate on each bed, against the board's dwell
limit and the firmware's own longest-gate rule.

    python gate_on_runs.py <path to PR 556's desktop-lpbf/fast-track/control> [out.json]

The 293 ms and 50.2 ms that `default_limits()` and the board's spec quote are from `custom-control/program_limits.py`,
which times the RTC4 card's LASERON line. This runs the two committed build programs through PR 556's own XY2-100
driver into the firmware's C core (host build, as in `c_core.py`) and counts the frames with the gate on, which is
what the board's dwell timer would see. It then asks the C core to accept a gate-on run longer than the shortest
dwell time the board's simulation gives with JP2 fitted.

No hardware is involved. The board's times (75.3 / 100.0 / 133.6 ms with JP2 open, 323.6 / 430.0 / 574.4 ms with it
fitted) are simulated values copied from `sim/spice/README.md` section 4; nothing here re-derives them.
"""
import json
import pathlib
import shutil
import sys
import tempfile

import numpy as np

src = pathlib.Path(sys.argv[1]).resolve()
work = pathlib.Path(tempfile.mkdtemp(prefix="gateon_")) / "control"
shutil.copytree(src / "ftctl", work / "ftctl", ignore=shutil.ignore_patterns("__pycache__"))
shutil.copytree(src / "xy2-100" / "firmware", work / "xy2-100" / "firmware",
                ignore=shutil.ignore_patterns("build"))
sys.path.insert(0, str(work))
sys.path.insert(0, str(work / "xy2-100" / "firmware" / "test"))

import xy2core  # noqa: E402
from ftctl import backref  # noqa: E402
from ftctl.config import Config  # noqa: E402
from ftctl.hw import xy2  # noqa: E402
from ftctl.scanprog import Layer, load_npz  # noqa: E402

PROGRAMS = src.parent / "process" / "out"
BOARD_MS = {"JP2 open": (75.3, 100.0, 133.6), "JP2 fitted": (323.6, 430.0, 574.4)}   # simulated, sim/spice/README.md
out = {"board_dwell_ms_simulated": BOARD_MS}


def longest_run(gate):
    """Longest unbroken run of gate-on frames, and how many runs there are."""
    g = (np.asarray(gate) > 0).astype(np.int8)
    if not g.any():
        return 0, 0
    d = np.diff(np.concatenate(([0], g, [0])))
    on, off = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
    return int((off - on).max()), int(len(on))


def run_layer(cfg, timing, layer, bed):
    dev = xy2core.CoreDevice(ticks_per_status=20000)
    card = xy2.Xy2Scan(cfg, timing, link=dev, bed=bed, heartbeat_hz=0, reply_timeout_s=0.02)
    card.open()
    try:
        info = card.load_layer(layer, cfg.laser)
    except xy2.Xy2Error as e:
        return dict(refused_by="the host's check", why=str(e))
    except xy2.Nak as e:
        return dict(refused_by="the controller", why=f"NAK {xy2.NAK_NAMES.get(e.code, e.code)} rule "
                                                     f"{xy2.RULE_NAMES.get(e.rule, e.rule)}")
    card.start()
    for _ in range(2_000_000):
        if not card.busy():
            break
    st = card.status()
    fr = dev.list_frames()
    run, n = longest_run(fr["gate"])
    return dict(frames=int(len(fr["gate"])), gate_runs=n, longest_gate_on_ms=round(run * xy2.TICK * 1e3, 2),
                fault=xy2.FAULT_NAMES.get(st["fault"], st["fault"]), list_s=round(info["t_list_xy2"], 2))


# ---- 1. the committed programs, as the supervisor loads them (hatch turned toward the lens axis)
def program(name, bed, layers):
    cfg = Config().for_bed(bed)
    prog = load_npz(PROGRAMS / name)
    prog, turned = backref.inward_program(prog, backref.axis_xy(cfg.scan), cfg.backref.min_angle_deg)
    rows = {}
    for k in layers:
        if k < prog.n_layers:
            rows[str(k)] = run_layer(cfg, prog.timing(), prog.layer(k), bed)
    worst = max((r.get("longest_gate_on_ms", 0.0) for r in rows.values()), default=0.0)
    return dict(program=name, bed=bed, layers_in_program=prog.n_layers, layers_run=sorted(int(k) for k in rows),
                longest_gate_on_ms=worst, per_layer=rows)


out["t3_program"] = program("build_t3_three_bars_11mm.npz", "t3", [0, 1, 2, 100, 200, 365])
out["d40_program"] = program("build_first_coupons_15mm.npz", "d40", [0, 1, 2, 100, 250, 499])

# ---- 2. the same T3 layer on a controller told it is the d40 bed (the wrong limits row)
cfg = Config().for_bed("t3")
prog = load_npz(PROGRAMS / "build_t3_three_bars_11mm.npz")
prog, _ = backref.inward_program(prog, backref.axis_xy(cfg.scan), cfg.backref.min_angle_deg)
out["t3_layer_with_bed_d40"] = run_layer(cfg, prog.timing(), prog.layer(0), "d40")


# ---- 3. what the firmware accepts on the T3 bed: one straight mark along a bar, at a speed that sets its length in time
def one_mark(ms, bed="t3"):
    cfg = Config().for_bed(bed)
    lay0 = prog.layer(0)
    x0, x1, y = -50.0, 50.0, 0.0
    v = 100.0 / (ms / 1e3)                                   # mm/s for a 100 mm mark lasting `ms`
    lay = Layer(0, lay0.z_mm, np.array([[x0, y, x1, y]]), np.array([200.0]), np.array([v]), np.array([1], np.uint8),
                np.array([0], np.uint8))
    r = run_layer(cfg, prog.timing(), lay, bed)
    r["mark_speed_mm_s"] = round(v, 1)
    return r


out["one_100mm_mark_on_t3"] = {f"{ms} ms": one_mark(ms) for ms in (300, 330, 360, 390, 410)}

# ---- 4. margins
t3 = out["t3_program"]["longest_gate_on_ms"]
d40 = out["d40_program"]["longest_gate_on_ms"]
lim = xy2.default_limits(Config())
gmax = {b["name"]: b["gate_on_max"] * xy2.TICK * 1e3 for b in lim.beds}
out["firmware_gate_on_max_ms"] = gmax
out["margins"] = {
    "t3: shortest board time (JP2 fitted) over the longest run": round(BOARD_MS["JP2 fitted"][0] / t3, 3) if t3 else None,
    "t3: firmware limit over the shortest board time (JP2 fitted)": round(gmax["t3"] / BOARD_MS["JP2 fitted"][0], 3),
    "t3: longest run over the longest board time with JP2 open": round(t3 / BOARD_MS["JP2 open"][2], 3) if t3 else None,
    "d40: shortest board time (JP2 open) over the longest run": round(BOARD_MS["JP2 open"][0] / d40, 3) if d40 else None,
    "d40: firmware limit over the shortest board time (JP2 open)": round(gmax["d40"] / BOARD_MS["JP2 open"][0], 3),
}

text = json.dumps(out, indent=1)
print(text)
if len(sys.argv) > 2:
    pathlib.Path(sys.argv[2]).write_text(text + "\n")
