"""Marks that join: does the controller's gate-on limit hold a stretch of marks, or only each mark? (B1, second check)

    python joined_marks.py <path to PR 556's desktop-lpbf/fast-track/control> [out.json]

`gate_on_runs.py` checked B1's fix with the committed programs and with one long mark. PR 556's own fresh review of
that fix then found what neither had tried (firmware 2.0.5, `1e5a3d36`): the rule limited each run, and runs that
join keep the gate on from one into the next. This script is that case from the review's side, through the driver's
`load_layer()` into the firmware's C core, on the d40 bed, whose limit is 67.8 ms until a board's own time is
written in:

1. six 61 ms marks end to end (a zigzag) at six powers, so that a POWER record stands between each two;
2. the same six marks at one power (one polyline);
3. six 61 ms marks side by side at six powers, with a jump back between each two;
4. one 61 ms mark, as the control;
5. case 1 with the scan program's mark delay set to 0 (it is 0.55 ms in the committed programs);
6. case 1 with the laser-off delay set to 1.0 ms (it is 0.5 ms), longer than the gap to the next mark;
7. case 5 with the driver's own check switched off, so that the list reaches the controller and its firmware answers;
8. case 1 with the mark delay set to 0.26 ms: the shortest gap between two gates that the rule lets through, which is
   the gap the board's dwell timer has to open a fresh window after (finding B4).

Each mark is 18.3 mm at 300 mm/s, inside the 40 mm bed and above the controller's speed floor. Cases 1 to 4 use the
committed program's timing. Cases 5 and 6 change one number in it, as a scan program with its own timing would.

For each: whether the list is taken, by whom it is refused, and the longest unbroken time the gate is on in the
frames the core sends, which is what the board's dwell timer sees.

No hardware is involved. The board's own time (75.3 ms at the short corner with JP2 open) is simulated, copied from
`sim/spice/README.md` section 4.
"""
import json
import pathlib
import shutil
import sys
import tempfile

import numpy as np

sys.dont_write_bytecode = True
src = pathlib.Path(sys.argv[1]).resolve()
work = pathlib.Path(tempfile.mkdtemp(prefix="joined_")) / "control"
shutil.copytree(src / "ftctl", work / "ftctl", ignore=shutil.ignore_patterns("__pycache__"))
shutil.copytree(src / "xy2-100" / "firmware", work / "xy2-100" / "firmware",
                ignore=shutil.ignore_patterns("build", "__pycache__"))
sys.path.insert(0, str(work))
sys.path.insert(0, str(work / "xy2-100" / "firmware" / "test"))

import xy2core  # noqa: E402
from ftctl.config import Config  # noqa: E402
from ftctl.hw import xy2  # noqa: E402
from ftctl.scanprog import Layer, load_npz  # noqa: E402

BED = "d40"
MARK_MS = 61.0
SPEED = 300.0                                   # mm/s, so a 61 ms mark is 18.3 mm
PROG = load_npz(src.parent / "process" / "out" / "build_first_coupons_15mm.npz")
CFG = Config().for_bed(BED)


def longest_run(gate):
    """The longest unbroken gate-on run, the number of runs and the shortest gap between two runs, in frames."""
    g = (np.asarray(gate) > 0).astype(np.int8)
    if not g.any():
        return 0, 0, None
    d = np.diff(np.concatenate(([0], g, [0])))
    on, off = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
    gap = int((on[1:] - off[:-1]).min()) if len(on) > 1 else None
    return int((off - on).max()), int(len(on)), gap


def layer(n, powers, joined):
    """n marks of MARK_MS. joined: a zigzag, each mark starting where the last one ended, 0.2 mm further up.
    Not joined: n lines side by side, 1 mm apart, all marked the same way, so a jump back lies between each two."""
    half = SPEED * MARK_MS / 1e3 / 2
    rows = []
    for i in range(n):
        if joined:
            a, b = (-half, half) if i % 2 == 0 else (half, -half)
            rows.append([a, 0.2 * i - 0.5, b, 0.2 * (i + 1) - 0.5])
        else:
            rows.append([-half, 1.0 * i - 2.5, half, 1.0 * i - 2.5])
    z = PROG.layer(0).z_mm
    return Layer(0, z, np.array(rows), np.array(powers, float), np.full(n, SPEED), np.ones(n, np.uint8),
                 np.zeros(n, np.uint8))


def run(lay, host_check=True, **change):
    dev = xy2core.CoreDevice(ticks_per_status=20000)
    timing = dict(PROG.timing(), **change)
    card = xy2.Xy2Scan(CFG, timing, link=dev, bed=BED, heartbeat_hz=0, reply_timeout_s=0.02)
    card.open()
    if not host_check:
        card.check = lambda blob: None          # this instance only: the controller's own rules decide
    try:
        card.load_layer(lay, CFG.laser)
    except xy2.Nak as e:
        return dict(taken=False, refused_by="the controller",
                    why=f"NAK {xy2.NAK_NAMES.get(e.code, e.code)} rule {xy2.RULE_NAMES.get(e.rule, e.rule)}")
    except xy2.Xy2Error as e:
        return dict(taken=False, refused_by="the host's check", why=str(e)[:200])
    card.start()
    for _ in range(2_000_000):
        if not card.busy():
            break
    st = card.status()
    fr = dev.list_frames()
    frames, runs, gap = longest_run(fr["gate"])
    return dict(taken=True, gate_runs=runs, longest_gate_on_ms=round(frames * xy2.TICK * 1e3, 2),
                shortest_gap_ms=None if gap is None else round(gap * xy2.TICK * 1e3, 3),
                fault=xy2.FAULT_NAMES.get(st["fault"], st["fault"]))


lim = xy2.default_limits(Config())
gmax = {b["name"]: round(b["gate_on_max"] * xy2.TICK * 1e3, 2) for b in lim.beds}
out = dict(
    what="marks that join, through the driver into the firmware's C core; simulated, no hardware",
    bed=BED, mark_ms=MARK_MS, firmware_gate_on_max_ms=gmax[BED],
    committed_timing_ms={k: round(v * 1e3, 3) for k, v in PROG.timing().items()
                         if k in ("mark_delay", "polygon_delay", "laser_on_delay", "laser_off_delay")},
    board_dwell_ms_simulated_short_corner_JP2_open=75.3,
    firmware_version=getattr(xy2, "FW_VERSION", None),
    cases={
        "1. six 61 ms marks end to end, six powers (a POWER record between each two)":
            run(layer(6, [200, 205, 210, 215, 220, 225], True)),
        "2. six 61 ms marks end to end, one power (one polyline)": run(layer(6, [200] * 6, True)),
        "3. six 61 ms marks side by side, six powers, a jump back between each two":
            run(layer(6, [200, 205, 210, 215, 220, 225], False)),
        "4. one 61 ms mark": run(layer(1, [200], False)),
        "5. as 1, with the mark delay set to 0":
            run(layer(6, [200, 205, 210, 215, 220, 225], True), mark_delay=0.0),
        "6. as 1, with the laser-off delay set to 1.0 ms":
            run(layer(6, [200, 205, 210, 215, 220, 225], True), laser_off_delay=0.001),
        "7. as 5, with the driver's own check switched off":
            run(layer(6, [200, 205, 210, 215, 220, 225], True), host_check=False, mark_delay=0.0),
        "8. as 1, with the mark delay set to 0.26 ms":
            run(layer(6, [200, 205, 210, 215, 220, 225], True), mark_delay=0.00026),
    })
for name, r in out["cases"].items():
    r["longer_than_the_limit"] = bool(r.get("taken") and r["longest_gate_on_ms"] > gmax[BED])
out["a_list_was_taken_that_holds_the_gate_past_the_limit"] = any(r["longer_than_the_limit"] for r in out["cases"].values())
text = json.dumps(out, indent=1, ensure_ascii=False)
print(text)
if len(sys.argv) > 2:
    pathlib.Path(sys.argv[2]).write_text(text + "\n")
