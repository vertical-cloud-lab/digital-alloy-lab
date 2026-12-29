"""Second check of one row of item 2: how long the firmware keeps marking after the host stops sending (the host
crashed, or the USB lead was pulled), on the firmware's C core.

    python host_stops.py <path to PR 556's desktop-lpbf/fast-track/control> [out.json]

The driver starts a layer and polls STATUS for a while, as its 20 Hz thread would. Then nothing more is sent. The
C core's clock runs on, and the frames it still plays from the list are counted, with the gate on and off.

This is the firmware's own host timeout only. On the board, permit P2 (the host beat on IN4, 162-333 ms simulated)
is a second, separate stop, and which comes first depends on what makes the beat (finding S1). No hardware is
involved, and nothing here is about USB itself: a pulled lead is taken to mean "no more packets arrive".
"""
import json
import pathlib
import shutil
import sys
import tempfile

src = pathlib.Path(sys.argv[1]).resolve()
work = pathlib.Path(tempfile.mkdtemp(prefix="hoststop_")) / "control"
shutil.copytree(src / "ftctl", work / "ftctl", ignore=shutil.ignore_patterns("__pycache__"))
shutil.copytree(src / "xy2-100" / "firmware", work / "xy2-100" / "firmware",
                ignore=shutil.ignore_patterns("build"))
sys.path.insert(0, str(work))
sys.path.insert(0, str(work / "xy2-100" / "firmware" / "test"))

import xy2core  # noqa: E402
from ftctl.clock import SimClock  # noqa: E402
from ftctl.config import Config  # noqa: E402
from ftctl.hw import xy2  # noqa: E402
from ftctl.scanprog import synthetic  # noqa: E402

prog = synthetic(80)
out = {}


def run(talk_s, host_timeout_ms=250):
    cfg = Config()
    clock = SimClock()
    dev = xy2core.CoreDevice(clock=clock.now)
    card = xy2.Xy2Scan(cfg, prog.timing(), link=dev, heartbeat_hz=0, reply_timeout_s=0.02,
                       host_timeout_ms=host_timeout_ms)
    card.open()
    card.load_layer(prog.layer(0), cfg.laser)
    card.start()
    t = 0.0
    while t < talk_s:                               # the driver's STATUS thread, 20 Hz
        clock.sleep(0.05)
        t += 0.05
        card.status()
    before = len(dev.list_frames())
    for _ in range(200):                            # the host is gone: 2 s of the controller's own time
        clock.sleep(0.01)
        dev._catch_up()
    fr = dev.list_frames()
    after = fr[before:]
    return dict(host_timeout_ms=host_timeout_ms, host_talked_for_s=round(t, 2), frames_in_the_whole_list=None,
                list_frames_played_after_the_last_packet=int(len(after)),
                of_them_with_the_gate_on=int((after["gate"] > 0).sum()),
                ms_of_list_after_the_last_packet=round(len(after) * xy2.TICK * 1e3, 2),
                ms_with_the_gate_on=round(int((after["gate"] > 0).sum()) * xy2.TICK * 1e3, 2),
                fault=xy2.FAULT_NAMES.get(dev.fault, dev.fault), still_armed=bool(dev.armed))


out["host stops, at four moments in a layer"] = [run(t) for t in (0.1, 0.2, 0.35, 0.5)]
out["the same with the timeout at its shortest and longest settings"] = [run(0.2, 50), run(0.2, 2000)]

text = json.dumps(out, indent=1)
print(text)
if len(sys.argv) > 2:
    pathlib.Path(sys.argv[2]).write_text(text + "\n")
