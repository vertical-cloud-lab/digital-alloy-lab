"""F23's filter and the supervisor's own look at the head: one bad status frame at the moment the supervisor reads it.

    python status_filter_supervisor.py <path to PR 556's desktop-lpbf/fast-track/control> [out.json]

checks/status_filter_trial.py tries a filter in the firmware's 1 ms poll, on a temporary copy of the C core. PR 556's
README (section 5.4, "Still open", at 578a8650) adds that the supervisor has a single-frame decision of its own:
while a list runs it reads the head's status every 0.2 s (scanctl.require_head) and stops on a frame that is not a
healthy head's. This runs PR 556's supervisor on its simulated machine with the C core as the controller, and makes
one frame wrong at exactly one of those reads, with every 1 ms tick before and after it seeing a good frame:

- as PR 556 is;
- with the trial's filter in the firmware (a fault only when every poll for 2 ms has found the frame bad).

The firmware copy is patched in a temporary folder by the same lines as status_filter_trial.py; PR 556's files are
not changed. Simulated: nothing here says how often a real frame is wrong.
"""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

from status_filter_trial import PATCH, RULES

VARIANTS = [0, 2]                                   # as PR 556 is; the trial's 2 ms rule


def child(src, k):
    rule = RULES[k][1]
    work = pathlib.Path(tempfile.mkdtemp(prefix="statsup_")) / "control"
    shutil.copytree(src / "ftctl", work / "ftctl")
    shutil.copytree(src / "xy2-100" / "firmware", work / "xy2-100" / "firmware",
                    ignore=shutil.ignore_patterns("build"))
    if rule is not None:
        p = work / "xy2-100" / "firmware" / "core" / "xy2_core.c"
        t = p.read_text()
        for old, new in PATCH:
            if t.count(old) != 1:
                sys.exit(f"the firmware's xy2_poll() is not as this trial expects: {old[:60]!r}")
            t = t.replace(old, new.replace("TRIAL_RULE", rule))
        p.write_text(t)
    sys.path.insert(0, str(work))
    sys.path.insert(0, str(work / "xy2-100" / "firmware" / "test"))
    import xy2core
    from ftctl.clock import SimClock
    from ftctl.config import Config
    from ftctl.hw import xy2
    from ftctl.hw.sim import make_sim_machine
    from ftctl.logger import BuildLog
    from ftctl.scanprog import synthetic
    from ftctl.supervisor import Supervisor

    prog = synthetic(80)

    def name(code):
        return xy2.FAULT_NAMES.get(code, code) or "none"

    def gate_frames(dev):
        fr = dev.list_frames()
        return int((fr["gate"] > 0).sum()), int(len(fr))

    cfg = Config()
    clock = SimClock()
    sleep = clock.sleep
    m = make_sim_machine(cfg, clock, prog.timing(), seed=1)
    dev = xy2core.CoreDevice(clock=clock.now)           # frames follow the clock, with the 1 ms poll between them
    dev.set_inputs(permit=False, valve_open=False)
    state = dict(scan=None, reads=0, done=False)

    def tick(dt):                                       # the driver's STATUS thread, in simulated time
        while dt > 0:
            step = min(dt, 0.05)
            sleep(step)
            dt -= step
            s_ = state["scan"]
            if s_ is not None and s_.st is not None and dev.armed:
                s_.status()
    clock.sleep = tick
    m.scan = xy2.Xy2Scan(cfg, prog.timing(), link=dev, heartbeat_hz=0, reply_timeout_s=0.02)
    state["scan"] = m.scan
    flip = 1 << (getattr(xy2, "STATUS_SHIFT", 1) + 3)
    orig = m.scan.head_status

    def head_status():
        if dev.run_list and not state["done"]:
            state["reads"] += 1
            if state["reads"] == 3:                     # the supervisor's third look at the head in the first list
                state["done"] = True
                m.scan.status()                         # the controller is brought up to now on good frames
                good = dev.head_raw
                state["gate_on_before"], state["frames_before"] = gate_frames(dev)
                dev.head_raw = good ^ flip              # one wrong frame is in hand as this read's packet arrives
                r = orig()
                dev.head_raw = good                     # and the next frame is good again
                state["what_the_supervisor_read"] = r
                state["controller_fault_right_after"] = name(dev.fault)
                return r
        return orig()
    m.scan.head_status = head_status
    log = BuildLog(pathlib.Path(tempfile.mkdtemp(prefix="statsup_log_")), clock)
    sup = Supervisor(m, cfg, prog, log, clock)
    set_out = sup.set_out

    def tied(n, on):
        set_out(n, on)
        if n == "TRACE_SAMPLE":
            dev.set_inputs(permit=bool(on), valve_open=bool(on))
    sup.set_out = tied
    s_ = sup.run([0, 1])
    f = s_.get("fault") or {}
    on_end, n_end = gate_frames(dev)
    st = m.scan.status() if state["scan"] is not None else {}
    print(json.dumps(dict(
        the_bad_frame_was_given=state["done"],
        what_the_supervisor_read=state.get("what_the_supervisor_read"),
        controller_fault_right_after=state.get("controller_fault_right_after"),
        result=s_["result"], fault=f.get("code"), message=(f.get("message") or "")[:200] or None,
        layers_done=s_.get("layers_done", s_.get("layers")),
        gate_on_frames_after_the_bad_frame=None if not state["done"] else on_end - state["gate_on_before"],
        status_frames_failed=st.get("head_bad_frames"))))


def main():
    src = pathlib.Path(sys.argv[1]).resolve()
    if "--variant" in sys.argv:
        return child(src, int(sys.argv[sys.argv.index("--variant") + 1]))
    out = {}
    for k in VARIANTS:
        r = subprocess.run([sys.executable, __file__, str(src), "--variant", str(k)], capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(f"{RULES[k][0]}: failed\n{r.stdout[-2000:]}\n{r.stderr[-4000:]}")
        out[RULES[k][0]] = json.loads(r.stdout.strip().splitlines()[-1])
    text = json.dumps(out, indent=1, ensure_ascii=False, default=str)
    print(text)
    if len(sys.argv) > 2 and not sys.argv[2].startswith("--"):
        pathlib.Path(sys.argv[2]).write_text(text + "\n")


if __name__ == "__main__":
    main()
