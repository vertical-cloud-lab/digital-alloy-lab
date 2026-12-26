"""How much the supervisor's loop has to do between two polls when it loads a layer: the size of the list it sends
to the controller, and the time the host takes to build and check it.

    python layer_upload_size.py <path to PR 556's desktop-lpbf/fast-track/control> [out.json]

Why it matters: since PR 556's a12107f5 the board's host beat is fed only while the supervisor's loop has polled
within 2 s. Loading a layer is one call with no poll in it: the driver builds the records, checks them against the
controller's rules, and sends them in packets of 84 records, each acknowledged. In the simulation that call takes no
time. On the machine it takes real time on the Pi and on the USB link, and above about 2.4 s the board's latch clears
(checks/host_beat_chain.py).

This counts records, bytes and packets for every tenth layer of the two committed programs, and times the host's
part (build and check) on whatever computer runs it. It does not time the USB link or the Pico: that needs the
parts. The times are from this script's computer, not from the Pi 5.
"""
import json
import pathlib
import statistics
import sys
import time

sys.dont_write_bytecode = True
control = pathlib.Path(sys.argv[1]).resolve()
sys.path.insert(0, str(control))

from ftctl import backref  # noqa: E402
from ftctl.config import Config  # noqa: E402
from ftctl.hw import xy2  # noqa: E402
from ftctl.scanprog import load_npz  # noqa: E402

PROGRAMS = control.parent / "process" / "out"
out = {"records_per_packet": xy2.RECS_PER_PACKET, "record_bytes": xy2.REC.size, "payload_bytes": xy2.MAX_PAYLOAD,
       "controller_list_limit_records": 16384}
for key, name, bed in (("coupons on the d40 bed", "build_first_coupons_15mm.npz", "d40"),
                       ("t3 bars on the t3 bed", "build_t3_three_bars_11mm.npz", "t3")):
    cfg = Config().for_bed(bed)
    prog = load_npz(PROGRAMS / name)
    prog, _ = backref.inward_program(prog, backref.axis_xy(cfg.scan), cfg.backref.min_angle_deg)   # as the supervisor
    dev = xy2.FakeXy2Device()
    card = xy2.Xy2Scan(cfg, prog.timing(), link=dev, bed=bed, heartbeat_hz=0, reply_timeout_s=0.02)
    card.open()
    rows = []
    for k in range(0, prog.n_layers, 10):
        layer = prog.layer(k)
        t0 = time.perf_counter()
        blob, _ = card.build_records(layer)
        t1 = time.perf_counter()
        card.check(blob)
        t2 = time.perf_counter()
        n = len(blob) // xy2.REC.size
        rows.append(dict(layer=k, records=n, bytes=len(blob), packets=-(-n // xy2.RECS_PER_PACKET),
                         build_s=t1 - t0, check_s=t2 - t1))
    big = max(rows, key=lambda r: r["records"])
    slow = max(rows, key=lambda r: r["build_s"] + r["check_s"])
    out[key] = dict(layers_sampled=len(rows), layers_in_program=prog.n_layers,
                    records_median=int(statistics.median(r["records"] for r in rows)),
                    records_max=big["records"], bytes_max=big["bytes"], packets_max=big["packets"],
                    share_of_the_controllers_list_limit=round(big["records"] / 16384, 2),
                    host_build_and_check_s_median=round(statistics.median(r["build_s"] + r["check_s"] for r in rows), 3),
                    host_build_and_check_s_max=round(slow["build_s"] + slow["check_s"], 3),
                    of_which_check_s=round(slow["check_s"], 3))
out["note"] = ("host times are from the computer that ran this script, not the Pi 5; the USB link and the Pico's own "
               "handling of each packet are not timed here")
text = json.dumps(out, indent=1, ensure_ascii=False)
print(text)
if len(sys.argv) > 2:
    pathlib.Path(sys.argv[2]).write_text(text + "\n")
