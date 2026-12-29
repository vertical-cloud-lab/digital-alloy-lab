"""Crash, hold and restart on the joined rig (rig.py): what the program does when it is started again on a machine
that is hot, under argon and has a part-built bed.

    python restart.py [case ...] [--jobs 4]

Two copies of the control software are used: PR 556's alone ("pr556"), and PR 510's joined with PR 556's by PR 556's
own tests/pr510_join.py ("joined": hold, resume and the state file come from PR 510). Writes out/restart.json and
out/restart.md.
"""
import argparse
import dataclasses
import json
import os
import multiprocessing
import pathlib
import sys
import traceback

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import faults  # noqa: E402
import rig  # noqa: E402

PR556 = "/tmp/wt/pr556/desktop-lpbf/fast-track/control"
JOINED = "/tmp/joined510"


def kill_at(r, n, dt, mode):
    def f(r):
        faults.mark(r, f"the control program is killed {dt:g} s into list {n}" if dt is not None else
                    f"the control program is killed during the recoat after list {n}")
        r.outputs_on_death = mode
        r.kill_process()
    r.when(faults.in_list(n, dt) if dt is not None else faults.between(n), f)


def state_file(r):
    """PR 510's state file of the run that just ended, if it wrote one."""
    for p in sorted((r.out_dir / f"run{r.n_runs}").glob("*-state.json")):
        return json.loads(p.read_text())
    return None


def describe_run(r, s, t0, lists0):
    ev = r.log.events
    return dict(result=s.get("result"), fault=s.get("fault"), layers_done=s.get("layers_done"), states=s.get("states"),
                prompts=[p for p in r.prompts if p[0] >= t0], lists=r.list_log[lists0:],
                recoater_moved_with_part_proud=r.proud[-8:],
                warnings=(s.get("warnings") or [])[:8],
                events=[(round(e["t"], 1), e["kind"], e.get("code"), str(e.get("text", ""))[:170]) for e in ev
                        if e["kind"] in ("error", "fault", "warning", "prompt", "hold", "state")][:60])


def case(name, control, hold, inject, then, layers, idle_s=600.0):
    rig.use_control(control)
    from ftctl.config import Config
    cfg = Config()
    if hold:
        cfg = dataclasses.replace(cfg, hold=dataclasses.replace(cfg.hold, enabled=True))
    prog = rig.load_program(faults.PROGRAM)
    r = rig.Rig(prog, f"/tmp/rigout/restart/{name}", cfg=cfg)
    r.inj = None
    inject(r)
    row = dict(case=name, control="PR 556 alone" if control == PR556 else "PR 510 joined with PR 556", hold=hold)
    s = r.run(layers)
    row["injected"] = r.inj["text"] if r.inj else "nothing"
    row["first"] = describe_run(r, s, 0.0, 0)
    row["state_file_after_first"] = {k: v for k, v in (state_file(r) or {}).items()
                                     if k in ("status", "next_layer", "layers", "fault", "taken_up_by")} or None
    r.idle(idle_s)
    row["machine_before_restart"] = r.state()
    row["axes_before_restart"] = {k: round(a.pos, 3) for k, a in r.w.axes.items()}
    # the person's part before starting the program again: the cable in, the lid shut, the E-stop out
    r.usb_scan = r.usb_beat = True
    r.board.set("usb", 1)
    r.w.lid_closed = r.w.estop_ok = True
    t0, lists0 = r.clock.now(), len(r.list_log)
    if then == "rerun":                                        # PR 556 has no other way: the same command again
        s2 = r.run(layers)
    elif then == "resume":                                     # PR 510: from the state file, as `ftctl resume` does
        st = state_file(r)
        if st is None or st.get("next_layer") is None:
            row["second"] = dict(result="no state file to resume from", state=st)
            return row
        k = int(st["next_layer"])
        s2 = r.run([int(x) for x in st["layers"]], resume_layer=k)
        row["resumed_from_layer"] = k
    else:
        return row
    row["second"] = describe_run(r, s2, t0, lists0)
    row["board"] = r.board.measures()
    row["board_end"] = dict(latch=r.board.get("latch"), armed=r.board.get("armed"), fault=r.board.get("fault"))
    return row


def hold_case(name, inject, clear, layers, resume_after=120.0):
    """PR 510's hold (Config.hold.enabled) on the joined copy: the fault holds the build; the simulated operator
    clears the cause and asks for the resume resume_after seconds into the hold."""
    rig.use_control(JOINED)
    from ftctl.config import Config
    cfg = Config()
    cfg = dataclasses.replace(cfg, hold=dataclasses.replace(cfg.hold, enabled=True))
    prog = rig.load_program(faults.PROGRAM)
    r = rig.Rig(prog, f"/tmp/rigout/restart/{name}", cfg=cfg)
    r.inj = None
    inject(r)
    sup_make = r.supervisor

    def make(**kw):
        sup = sup_make(**kw)
        r.w.resume_hooks.clear()
        r.w.resume_hooks.append(lambda: (clear(r), sup.request_resume(), r.note("operator clears the cause and asks for the resume")))
        r.w.auto_resume_s = resume_after
        return sup
    r.supervisor = make
    s = r.run(layers)
    row = dict(case=name, control="PR 510 joined with PR 556", hold=True, injected=r.inj["text"] if r.inj else "nothing")
    row["first"] = describe_run(r, s, 0.0, 0)
    row["board"] = r.board.measures()
    row["board_end"] = dict(latch=r.board.get("latch"), armed=r.board.get("armed"), fault=r.board.get("fault"),
                            latch_clears=r.board.get("latch_clears"))
    row["beat"] = r.beat.stats() if r.beat else None
    return row


def _lid(r):
    def f(r):
        faults.mark(r, "the lid is opened, 1.0 s into the 3rd list")
        r.w.lid_closed = False
    r.when(faults.in_list(3, 1.0), f)


def _relay(r):
    def f(r):
        faults.mark(r, "the analyzer's relay opens for 50 ms, 1.0 s into the 3rd list")
        r.in1_wire_open = True
        r.at(r.clock.now() + 0.05, lambda r: setattr(r, "in1_wire_open", False))
    r.when(faults.in_list(3, 1.0), f)


def _beat(r):
    def f(r):
        faults.mark(r, "the beat Pico's port drops for 3 s and comes back, 1.0 s into the 3rd list")
        r.usb_beat = False
        r.at(r.clock.now() + 3.0, lambda r: setattr(r, "usb_beat", True))
    r.when(faults.in_list(3, 1.0), f)


def _scan_usb(r):
    def f(r):
        faults.mark(r, "the scan board's USB cable is pulled, 1.0 s into the 3rd list (put back before the resume)")
        r.usb_scan = False
        r.board.set("usb", 0)
    r.when(faults.in_list(3, 1.0), f)


def _hang(r):
    sup_make = r.supervisor

    def make(**kw):
        sup = sup_make(**kw)
        busy = r.scan.busy
        state = dict(done=False)

        def busy_or_hang():
            if not state["done"] and faults.in_list(3, 1.0)(r):
                state["done"] = True
                faults.mark(r, "the supervisor's loop hangs for 30 s, 1.0 s into the 3rd list")
                r.hang_loop(30.0)
            return busy()
        r.scan.busy = busy_or_hang
        return sup
    r.supervisor = make


def _core0(r):
    def f(r):
        faults.mark(r, "the scan board's core 0 hangs 1.0 s into the 3rd list: its watchdog restarts the board")
        r.board.set("core0_hang", 1)
        r.at(r.clock.now() + 0.5, lambda r: r.board.set("core0_hang", 0))
    r.when(faults.in_list(3, 1.0), f)


def _back(r):
    r.w.lid_closed = True
    r.usb_scan = r.usb_beat = True
    r.board.set("usb", 1)


CASES = {
    "pr556_kill_mid_rerun": lambda L: case("pr556_kill_mid_rerun", PR556, False, lambda r: kill_at(r, 3, 1.0, "watchdog"), "rerun", L),
    "pr556_lid_mid_rerun": lambda L: case("pr556_lid_mid_rerun", PR556, False, _lid, "rerun", L),
    "joined_kill_mid_resume": lambda L: case("joined_kill_mid_resume", JOINED, False, lambda r: kill_at(r, 3, 1.0, "watchdog"), "resume", L),
    "joined_kill_between_resume": lambda L: case("joined_kill_between_resume", JOINED, False, lambda r: kill_at(r, 2, None, "watchdog"), "resume", L),
    "joined_pi_power_mid_resume": lambda L: case("joined_pi_power_mid_resume", JOINED, False, lambda r: kill_at(r, 3, 1.0, "drop"), "resume", L),
    "joined_lid_mid_ended_resume": lambda L: case("joined_lid_mid_ended_resume", JOINED, False, _lid, "resume", L),
    "joined_hold_lid_mid": lambda L: hold_case("joined_hold_lid_mid", _lid, _back, L),
    "joined_hold_relay_glitch_mid": lambda L: hold_case("joined_hold_relay_glitch_mid", _relay, _back, L),
    "joined_hold_beat_glitch_mid": lambda L: hold_case("joined_hold_beat_glitch_mid", _beat, _back, L),
    "joined_hold_scan_usb_mid": lambda L: hold_case("joined_hold_scan_usb_mid", _scan_usb, _back, L),
    "joined_hold_loop_hang_mid": lambda L: hold_case("joined_hold_loop_hang_mid", _hang, _back, L),
    "joined_hold_board_restart_mid": lambda L: hold_case("joined_hold_board_restart_mid", _core0, _back, L),
    "joined_hold_loop_hang_mid_node_watchdog": lambda L: hold_case(
        "joined_hold_loop_hang_mid_node_watchdog", lambda r: (faults.node_watchdog(r), _hang(r)), _back, L),
    "joined_scan_usb_mid_ended_resume": lambda L: case("joined_scan_usb_mid_ended_resume", JOINED, False, _scan_usb, "resume", L),
    "joined_board_restart_mid_resume": lambda L: case("joined_board_restart_mid_resume", JOINED, False, _core0, "resume", L),
}


def run(args):
    name, layers = args
    try:
        return CASES[name](layers)
    except Exception as e:                                     # noqa: BLE001
        return dict(case=name, error=repr(e), trace=traceback.format_exc()[-3500:])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cases", nargs="*")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--out", default=str(HERE / "out"))
    ap.add_argument("--now-set", action="store_true",
                    help="FT-1 as bought: PR 510's Config.now_set(), on the joined cases only")
    a = ap.parse_args()
    if a.now_set:
        os.environ["AUDIT_NOW_SET"] = "1"
    layers = faults.passing_layers(PR556, 6)
    names = a.cases or [n for n in CASES if not a.now_set or n.startswith("joined_")]
    with multiprocessing.Pool(a.jobs) as pool:
        rows = pool.map(run, [(n, layers) for n in names], chunksize=1)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if not a.cases:
        (out / ("restart-now.json" if a.now_set else "restart.json")).write_text(
            json.dumps(rows, indent=1, default=str) + "\n")
    for r in rows:
        print("=====", r["case"])
        if "error" in r:
            print("  RIG ERROR", r["error"], r["trace"][-1500:])
            continue
        print("  injected:", r.get("injected"))
        for part in ("first", "second"):
            d = r.get(part)
            if not d:
                continue
            f = d.get("fault") or {}
            print(f"  {part}: {d.get('result')} layers_done {d.get('layers_done')} fault {f.get('code')} {str(f.get('message'))[:230]}")
            print("     states:", d.get("states"))
            print("     prompts:", d.get("prompts"))
            print("     lists (t, layer, piston):", d.get("lists"))
            print("     recoater moved with the part proud (t, mm):", d.get("recoater_moved_with_part_proud"))
        print("  state file after first:", r.get("state_file_after_first"), "| resumed from", r.get("resumed_from_layer"))
        print("  axes before restart:", r.get("axes_before_restart"), "| board:", r.get("board_end"))


if __name__ == "__main__":
    main()
