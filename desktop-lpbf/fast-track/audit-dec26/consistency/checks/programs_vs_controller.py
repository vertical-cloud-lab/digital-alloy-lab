"""Do the committed build programs pass the scan controller's rules? (C-21)

    python programs_vs_controller.py <PR 556's desktop-lpbf/fast-track/control> <PR 294's process/out> [out.json]

PR 294's `process/out/*.npz` are the build programs. PR 556's controller checks every list against its limits block
before it runs. This puts every layer of every program through the host's copy of those rules (`check_list` in
`ftctl/hw/xy2.py`) with the default limits block, twice: as the program stores the layer, and as the supervisor
hands it over (hatch turned toward the lens axis, `backref.inward_program`). It counts the layers refused, by rule.

PR 556's README and the Dec 25 system review give counts of their own. This is an independent count on today's
heads; the loop and the tally are mine, the rules are the controller's.
"""
import collections
import json
import pathlib
import shutil
import sys
import tempfile

src = pathlib.Path(sys.argv[1]).resolve()
progs = pathlib.Path(sys.argv[2]).resolve()
work = pathlib.Path(tempfile.mkdtemp(prefix="progcheck_")) / "control"
shutil.copytree(src / "ftctl", work / "ftctl", ignore=shutil.ignore_patterns("__pycache__"))
sys.path.insert(0, str(work))

from ftctl import backref  # noqa: E402
from ftctl.config import Config  # noqa: E402
from ftctl.hw import xy2  # noqa: E402
from ftctl.scanprog import load_npz  # noqa: E402

CASES = [("build_first_coupons_15mm.npz", "d40", None),
         ("rung1_bare_plate.npz", "d40", None),
         ("rung2_single_tracks.npz", "d40", None),
         ("build_t3_three_bars_11mm.npz", "t3", None),           # default block: the board taken as JP2 open
         ("build_t3_three_bars_11mm.npz", "t3", 0.430)]          # JP2 fitted, the board measured at its nominal time


def count(prog, cfg, lim, bed):
    card = xy2.Xy2Scan(cfg, prog.timing(), link=None, bed=bed, heartbeat_hz=0)
    card.limits = lim
    n = len(prog.layer_ptr) - 1
    by_rule = collections.Counter()
    first = {}
    for k in range(n):
        layer = prog.layer(k)
        if len(layer) == 0:
            continue
        try:
            blob, _ = card.build_records(layer)
        except Exception as e:  # noqa: BLE001
            by_rule["driver: " + type(e).__name__] += 1
            first.setdefault("driver: " + type(e).__name__, k)
            continue
        bad = xy2.check_list(blob, lim, bed)
        if bad is not None:
            name = xy2.RULE_NAMES.get(bad[0], str(bad[0]))
            by_rule[name] += 1
            first.setdefault(name, k)
    return dict(layers=n, refused=int(sum(by_rule.values())), by_rule=dict(by_rule), first_layer_refused=first)


out = []
for name, bedname, dwell in CASES:
    path = progs / name
    if not path.exists():
        out.append(dict(program=name, missing=True))
        continue
    cfg = Config().for_bed(bedname)
    lim = xy2.default_limits(cfg) if dwell is None else xy2.default_limits(cfg, board_dwell_s=dwell)
    bed = [b["name"] for b in lim.beds].index(bedname)
    prog = load_npz(path)
    row = dict(program=name, bed=bedname,
               board="default block (JP2 open, 75.3 ms)" if dwell is None else f"JP2 fitted, measured {dwell} s",
               gate_on_max_ms=lim.beds[bed]["gate_on_max"] * xy2.TICK * 1e3)
    row["as_stored"] = count(prog, cfg, lim, bed)
    turned, n_turned = backref.inward_program(prog, backref.axis_xy(cfg.scan), cfg.backref.min_angle_deg)
    row["as_the_supervisor_hands_it_over"] = count(turned, cfg, lim, bed)
    row["hatch_vectors_turned"] = int(n_turned)
    out.append(row)

text = json.dumps(out, indent=1)
print(text)
if len(sys.argv) > 3:
    pathlib.Path(sys.argv[3]).write_text(text + "\n")
