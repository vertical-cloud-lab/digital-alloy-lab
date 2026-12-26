"""What the 0-10 V output holds while the gate is off: a check of item 3, section 2a.

    python analog_between_marks.py <path to PR 556's desktop-lpbf/fast-track/control> [out.json]

If the gate came on with nothing asking for it (U27's output stuck high, a request pin held high, or the gate
review's armed-state case), the laser would give whatever the analog input asks for at that moment. This script
runs layers of the two committed programs' kind on the firmware's C core and looks at the power word in every frame
whose gate is off:

- inside a list, in the jumps between two marks;
- in the list's first jump (from the park point to the first vector) and its last (back to the park point). The
  power for the first mark is set a few frames before its gate comes on (the laser-on delay), so the count of
  those frames is reported apart;
- and where the beam rests when the list has ended.

Idle frames between lists are not recorded by the test harness. `idle_frame()` in `xy2_core.c` writes power 0 into
them, by reading.

No hardware is involved, and the power word is the firmware's number, not a voltage measured at J3.
"""
import json
import pathlib
import shutil
import sys
import tempfile

import numpy as np

sys.dont_write_bytecode = True
src = pathlib.Path(sys.argv[1]).resolve()
work = pathlib.Path(tempfile.mkdtemp(prefix="analog_")) / "control"
shutil.copytree(src / "ftctl", work / "ftctl", ignore=shutil.ignore_patterns("__pycache__"))
shutil.copytree(src / "xy2-100" / "firmware", work / "xy2-100" / "firmware",
                ignore=shutil.ignore_patterns("build", "__pycache__"))
sys.path.insert(0, str(work))
sys.path.insert(0, str(work / "xy2-100" / "firmware" / "test"))

import xy2core  # noqa: E402
from ftctl.config import Config  # noqa: E402
from ftctl.hw import xy2  # noqa: E402
from ftctl.scanprog import synthetic  # noqa: E402

prog = synthetic(80)


def one_layer(k):
    dev = xy2core.CoreDevice(ticks_per_status=2000)
    cfg = Config()
    card = xy2.Xy2Scan(cfg, prog.timing(), link=dev, heartbeat_hz=0, reply_timeout_s=0.02)
    card.open()
    park = card.park()
    card.load_layer(prog.layer(k), cfg.laser)
    card.start()
    for _ in range(200000):
        if not card.busy():
            break
    fr = dev.list_frames()
    gate = fr["gate"] > 0
    power = fr["power"].astype(int)
    on = np.flatnonzero(gate)
    first, last = int(on[0]), int(on[-1])
    off_inside = (~gate[first:last + 1])
    p_inside = power[first:last + 1][off_inside]
    st = card.status()
    tick_ms = xy2.TICK * 1e3
    return dict(
        layer=k, frames=int(len(fr)), gate_on_frames=int(gate.sum()),
        power_word_while_marking=sorted(set(int(p) for p in power[gate])),
        gate_off_frames_between_marks=int(off_inside.sum()),
        of_them_with_power_above_zero=int((p_inside > 0).sum()),
        gate_off_time_between_marks_at_power_ms=round(float((p_inside > 0).sum()) * tick_ms, 1),
        power_words_seen_there=sorted(set(int(p) for p in p_inside)),
        frames_before_the_first_gate=first,
        of_them_with_power_above_zero_all_at_the_end=int((power[:first] > 0).sum()),
        power_is_zero_until_then=bool((power[:first - int((power[:first] > 0).sum())] == 0).all()),
        frames_after_the_last_mark=int(len(fr) - 1 - last),
        power_words_after_the_last_mark=sorted(set(int(p) for p in power[last + 1:])),
        rests_at=[int(st["x"]), int(st["y"])], park_point=[int(park[0]), int(park[1])],
        bed_box=dict((key, int(card.limits.beds[card.bed][key])) for key in ("x_min", "x_max", "y_min", "y_max")))


res = {"frame_period_us": xy2.TICK * 1e6, "layers": [one_layer(k) for k in (0, 1, 40)]}
tot_off = sum(r["gate_off_frames_between_marks"] for r in res["layers"])
tot_hot = sum(r["of_them_with_power_above_zero"] for r in res["layers"])
res["summary"] = dict(
    share_of_gate_off_frames_between_marks_that_hold_the_marking_power=round(tot_hot / max(tot_off, 1), 4),
    first_jump_at_power_zero_until_the_power_is_set_for_the_first_mark=all(r["power_is_zero_until_then"]
                                                                             for r in res["layers"]),
    most_frames_at_power_before_the_first_gate=max(r["of_them_with_power_above_zero_all_at_the_end"]
                                                   for r in res["layers"]),
    after_the_last_mark_power_zero_from_some_frame_on=all(0 in r["power_words_after_the_last_mark"] for r in res["layers"]),
    rests_at_the_park_point=all(r["rests_at"] == r["park_point"] for r in res["layers"]))
text = json.dumps(res, indent=1)
print(text)
if len(sys.argv) > 2:
    pathlib.Path(sys.argv[2]).write_text(text + "\n")
