"""Ctrl-C on the joined rig (rig.py). No branch has a command that stops a build (README C-04), so Ctrl-C in the
terminal is the only stop a person has. The supervisor turns one Ctrl-C into its safe stop. This script presses it
once at several moments, and then twice: the second press lands inside the safe stop, a set time after the first.

    python operator_stop.py [--control <control folder>] [--tag pr556] [--now-set]

Writes out/operator-stop-<tag>.json. A second press is simulated as Python delivers it: KeyboardInterrupt raised at
the next step of the simulated clock, wherever the supervisor is. The safe stop takes about 6 ms of simulated time
here, because the rig's serial links are fast; on the machine each of its steps is a serial exchange of tens of
milliseconds, so the same points are reached by a second press some tenths of a second after the first.
"""
import argparse
import json
import multiprocessing
import os
import pathlib
import sys
import traceback

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import faults  # noqa: E402
import rig  # noqa: E402

PR556 = "/tmp/wt/pr556/desktop-lpbf/fast-track/control"


def press(r, text):
    faults.mark(r, text)
    r.t_first = r.clock.now()
    raise KeyboardInterrupt()


def one(control, name, when, text, second_after=None):
    rig.use_control(control)
    prog = rig.load_program(faults.PROGRAM)
    r = rig.Rig(prog, f"/tmp/rigout/opstop/{name}")
    r.inj = None
    r.t_first = None
    r.when(when, lambda r: press(r, text))
    if second_after is not None:
        def again(r):
            r.note(f"second Ctrl-C, {second_after * 1000:g} ms after the first")
            raise KeyboardInterrupt()
        r.when(lambda r: r._in_program and r.t_first is not None and r.clock.now() >= r.t_first + second_after, again)
    escaped = None
    try:
        s = r.run(faults.passing_layers(control, 6))
    except KeyboardInterrupt:
        # the second press left the safe stop part-way: the program ends with a traceback
        escaped = traceback.format_exc().strip().splitlines()[-12:]
        s = dict(result="program ended in the safe stop", layers_done=None)
        r._in_program = False
    r._hooks.clear()                                           # a second press that came after the stop had ended
    row = faults.result(r, s, name)
    t = r.inj["t"] if r.inj else None
    row["second_after_ms"] = None if second_after is None else round(second_after * 1000.0, 3)
    row["escaped_at"] = escaped
    row["safe_stop_events"] = [(round((e["t"] - t) * 1000.0, 2), e["kind"], e.get("code"), str(e.get("text", ""))[:110])
                               for e in r.log.events if t is not None and e["t"] >= t - 1e-9][:14]
    r.idle(30.0)
    row["after_30_s"] = dict(outputs_on=sorted(k for k, v in r.m.io.out.items() if v), emission=bool(r.w.emission),
                             heaters_running=sorted(k for k, z in r.w.zones.items() if z.running),
                             heater_set_points={k: z.sv for k, z in r.w.zones.items()},
                             board=dict(latch=r.board.get("latch"), armed=r.board.get("armed")))
    return row


WHEN = dict(heatup=(lambda: faults.in_state("HEAT", 60.0), "Ctrl-C, 60 s into the heat-up"),
            mid=(lambda: faults.in_list(3, 1.0), "Ctrl-C, 1.0 s into the 3rd list"),
            between=(lambda: faults.between(2), "Ctrl-C during the recoat after the 2nd list"),
            cooldown=(lambda: faults.in_state("COOLDOWN", 60.0), "Ctrl-C, 60 s into the cool-down"))


def run(args):
    control, name, where, second_after = args
    when, text = WHEN[where]
    try:
        return one(control, name, when(), text + (", and again" if second_after is not None else ""), second_after)
    except Exception as e:                                     # noqa: BLE001
        return dict(case=name, error=repr(e), trace=traceback.format_exc()[-2500:])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--control", default=PR556)
    ap.add_argument("--tag", default="pr556")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--now-set", action="store_true")
    a = ap.parse_args()
    if a.now_set:
        os.environ["AUDIT_NOW_SET"] = "1"
    jobs = [(a.control, f"ctrl_c_{w}", w, None) for w in WHEN]
    # the second press, 0.5 ms to 7 ms after the first (the whole safe stop is about 6 ms of simulated time)
    jobs += [(a.control, f"ctrl_c_twice_mid_{k:02d}", "mid", 0.0005 * k) for k in range(1, 15)]
    jobs += [(a.control, f"ctrl_c_twice_heatup_{k:02d}", "heatup", 0.0005 * k) for k in (1, 4, 8, 12)]
    with multiprocessing.Pool(a.jobs) as pool:
        rows = pool.map(run, jobs, chunksize=1)
    out = HERE / "out" / f"operator-stop-{a.tag}.json"
    out.write_text(json.dumps(rows, indent=1, default=str) + "\n")
    for r in rows:
        if "error" in r:
            print(r["case"], "RIG ERROR", r["error"], r["trace"][-600:])
            continue
        f = r.get("fault") or {}
        e, a30 = r["end"], r["after_30_s"]
        print(f"{r['case']:26s} 2nd +{r['second_after_ms']} ms | {r['result']:30s} {f.get('code', '')!s:14s} | "
              f"gate last on +{r.get('gate_last_on_after_ms')} ms | emission {e['emission']} | heaters {e['heaters_running']} | "
              f"outputs {e['outputs_on']} | after 30 s: heaters {a30['heaters_running']}, outputs {a30['outputs_on']}, "
              f"emission {a30['emission']}")


if __name__ == "__main__":
    main()
