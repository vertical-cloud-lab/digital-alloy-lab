"""Where in a build the controller's own list rules stop the committed programs.

    python refused_layers.py <path to PR 556's desktop-lpbf/fast-track/control> [out.json]

PR 556's README (section 5) already says that the first-coupon program fails the firmware's `RUN_SLOW` rule at 216
of its 500 layers and "needs fixing before first light on this path". This check does three things with that:

1. repeats the count with PR 556's own host check (`xy2.check_list`, the rules the firmware applies at LIST_END), and
   does the same for the T3 program, which that README does not count;
2. hands a few of the refused layers to the firmware's C core (host build) directly, past the host's check, to see
   that the controller itself refuses them, and with which rule;
3. runs PR 556's supervisor on the C core over the layers up to the first refused one, to see when in the build the
   refusal arrives and what the operator is told.

No hardware is involved: this is the C core built for the host and the repo's simulated machine.
"""
import collections
import json
import pathlib
import shutil
import sys
import tempfile

src = pathlib.Path(sys.argv[1]).resolve()
work = pathlib.Path(tempfile.mkdtemp(prefix="refused_")) / "control"
shutil.copytree(src / "ftctl", work / "ftctl", ignore=shutil.ignore_patterns("__pycache__"))
shutil.copytree(src / "xy2-100" / "firmware", work / "xy2-100" / "firmware",
                ignore=shutil.ignore_patterns("build"))
sys.path.insert(0, str(work))
sys.path.insert(0, str(work / "xy2-100" / "firmware" / "test"))

import xy2core  # noqa: E402
from ftctl import backref  # noqa: E402
from ftctl.clock import SimClock  # noqa: E402
from ftctl.config import Config  # noqa: E402
from ftctl.hw import xy2  # noqa: E402
from ftctl.hw.sim import make_sim_machine  # noqa: E402
from ftctl.logger import BuildLog  # noqa: E402
from ftctl.scanprog import load_npz  # noqa: E402
from ftctl.supervisor import Supervisor  # noqa: E402

PROGRAMS = src.parent / "process" / "out"
out = {}


def loaded(name, bed, turn=True):
    """The program as the supervisor hands it to the scan card: its hatch turned toward the lens axis. turn=False gives
    the file as committed, which is what the Supervisor itself takes (it does the turning)."""
    cfg = Config().for_bed(bed)
    prog = load_npz(PROGRAMS / name)
    if turn:
        prog, _ = backref.inward_program(prog, backref.axis_xy(cfg.scan), cfg.backref.min_angle_deg)
    return cfg, prog


def count(name, bed, turn=True):
    cfg, prog = loaded(name, bed, turn)
    dev = xy2core.CoreDevice(ticks_per_status=20000)
    card = xy2.Xy2Scan(cfg, prog.timing(), link=dev, bed=bed, heartbeat_hz=0, reply_timeout_s=0.02)
    card.open()
    rules = collections.Counter()
    refused = []
    for k in range(prog.n_layers):
        blob, _ = card.build_records(prog.layer(k))
        bad = card.check(blob)
        if bad is not None:
            rules[xy2.RULE_NAMES[bad[0]]] += 1
            refused.append(k)
    # the controller itself, past the host's check: upload the first three refused layers' lists as they are
    by_core = {}
    for k in refused[:3]:
        blob, _ = card.build_records(prog.layer(k))
        try:
            card.upload(1, blob)
            by_core[str(k)] = "accepted"
        except xy2.Nak as e:
            by_core[str(k)] = f"NAK {xy2.NAK_NAMES.get(e.code, e.code)}, rule {xy2.RULE_NAMES.get(e.rule, e.rule)}, " \
                              f"record {e.index}"
    return dict(program=name, bed=bed, layers=prog.n_layers, layers_refused=len(refused), by_rule=dict(rules),
                first_refused_layer=refused[0] if refused else None, first_ten_refused=refused[:10],
                the_c_core_on_the_first_three=by_core)


out["coupons on the d40 bed"] = count("build_first_coupons_15mm.npz", "d40")
out["t3 bars on the t3 bed"] = count("build_t3_three_bars_11mm.npz", "t3")
# the files as committed, without the supervisor's turning of the hatch: PR 556's README counts the coupons this way
for key, name, bed in (("coupons on the d40 bed", "build_first_coupons_15mm.npz", "d40"),
                       ("t3 bars on the t3 bed", "build_t3_three_bars_11mm.npz", "t3")):
    c = count(name, bed, turn=False)
    out[key]["as committed, hatch not turned"] = dict(layers_refused=c["layers_refused"], by_rule=c["by_rule"],
                                                      first_refused_layer=c["first_refused_layer"])


def build(name, bed, layers):
    cfg, prog = loaded(name, bed, turn=False)
    clock = SimClock()
    sleep = clock.sleep
    m = make_sim_machine(cfg, clock, prog.timing(), seed=1)
    dev = xy2core.CoreDevice(clock=clock.now)
    dev.set_inputs(permit=False, valve_open=False)
    state = {"scan": None, "t_first_list": None}

    def tick(dt):                                           # the driver's 20 Hz STATUS thread, in simulated time
        while dt > 0:
            step = min(dt, 0.1)
            sleep(step)
            dt -= step
            s = state["scan"]
            if s is not None and s.st is not None and dev.armed:
                s.status()
    clock.sleep = tick
    m.scan = xy2.Xy2Scan(cfg, prog.timing(), link=dev, bed=bed, heartbeat_hz=0, reply_timeout_s=0.02)
    state["scan"] = m.scan
    sup = Supervisor(m, cfg, prog, BuildLog(pathlib.Path(tempfile.mkdtemp(prefix="refused_log_")), clock), clock)
    set_out = sup.set_out

    def tied(n, on):
        set_out(n, on)
        if n == "TRACE_SAMPLE":
            dev.set_inputs(permit=bool(on), valve_open=bool(on))
    sup.set_out = tied
    start = sup.m.scan.start

    def started():
        if state["t_first_list"] is None:
            state["t_first_list"] = clock.now()
        return start()
    sup.m.scan.start = started
    t0 = clock.now()
    s = sup.run(list(layers))
    f = s.get("fault") or {}
    return dict(program=name, bed=bed, layers_asked=list(layers), result=s["result"], fault=f.get("code"),
                message=f.get("message"), layers_done=s.get("layers_done"),
                simulated_h_before_the_first_list=None if state["t_first_list"] is None
                else round((state["t_first_list"] - t0) / 3600.0, 2),
                simulated_h_at_the_stop=round((clock.now() - t0) / 3600.0, 2))


for key, name, bed in (("coupons on the d40 bed", "build_first_coupons_15mm.npz", "d40"),
                       ("t3 bars on the t3 bed", "build_t3_three_bars_11mm.npz", "t3")):
    first = out[key]["first_refused_layer"]
    if first is None:
        continue
    try:
        out[key]["the supervisor, layers 0 to the first refused"] = build(name, bed, range(first + 1))
    except Exception as e:                                   # noqa: BLE001
        out[key]["the supervisor, layers 0 to the first refused"] = "did not run: %r" % (e,)

text = json.dumps(out, indent=1)
print(text)
if len(sys.argv) > 2:
    pathlib.Path(sys.argv[2]).write_text(text + "\n")
