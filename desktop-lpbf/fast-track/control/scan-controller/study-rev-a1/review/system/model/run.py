"""Run the three questions on machine.py and write the answers to out/.

    python run.py            # writes out/startup.md, out/faults.md, out/recovery.md, out/results.json

Every time printed here is a worst case added up from the sources named in machine.py: the board's times are
simulated (sim/spice/README.md), the firmware's and supervisor's are read from PR 556's code, the safety relay's is
the maker's figure quoted in interlock.py. None is measured.
"""
from __future__ import annotations

import json
from collections import deque
from dataclasses import replace
from pathlib import Path

import machine as M
from machine import St, World

OUT = Path(__file__).parent / "out"

WORLDS = {
    "planned": ("As planned today: no source for the host beat (S1), firmware head check off (S2), no step for the "
                "board's RESET (S4)", World()),
    "beat": ("The host beat added (toggled by the supervisor's loop); the rest as planned", World(beat="loop")),
    "fixed": ("With the fixes: host beat, RESET step and fault reset in the supervisor, head mask set, laser mode "
              "confirmed", World(beat="loop", sup_reset_prompt=True, fw_head="mask", sup_mode_check=True,
                                 sup_clears_faults=True)),
}
OPERATOR = [a for a in M.STARTUP_ACTIONS if not a.startswith("(time)")]
STAGES = ["(time) purge done", "(time) heat and home done", "(time) arming steps run", "(time) first scan starts"]


def fmt_t(t: float) -> str:
    if t == M.INF:
        return "no limit"
    if t == 0:
        return "0"
    if t < 1e-3:
        return f"{t * 1e6:.0f} us"
    if t < 1:
        return f"{t * 1e3:.1f} ms".replace(".0 ms", " ms")
    return f"{t:.0f} s"


def marking(s: St, w: World) -> bool:
    return s.sup == "scan" and M.light(s, w) and M.beam(s) == "moving"


def step(s: St, w: World, name: str, actions=M.STARTUP_ACTIONS):
    t = actions[name](s, w)
    if t is None:
        return None
    return M.settle(t, w, off=(M.LIST_END.name,))[0]


def explore(w: World, start: St = St(), actions=M.STARTUP_ACTIONS, allow=None):
    """Breadth-first over the actions. Returns {state: (previous state, action)}."""
    seen = {start: (None, None)}
    q = deque([start])
    while q:
        s = q.popleft()
        for name in actions:
            if allow and not allow(s, name):
                continue
            t = step(s, w, name, actions)
            if t is None or t in seen:
                continue
            seen[t] = (s, name)
            q.append(t)
    return seen


def path(seen, s):
    out = []
    while seen[s][0] is not None:
        s, name = seen[s]
        out.append(name)
    return out[::-1]


# ------------------------------------------------------------------------------------------------ 1. start-up
def startup():
    lines = ["# Start-up in every order", "",
             "Every order of the ordinary actions (nine operator actions, plus time passing in the program), walked "
             "by `run.py` from everything off. \"Marking\" means the supervisor is in a layer, the laser gives light "
             "and the mirrors are moving.", ""]
    res = {}
    for key, (title, w) in WORLDS.items():
        seen = explore(w)
        marks = [s for s in seen if marking(s, w)]
        unasked = [s for s in seen if M.light(s, w) and not M.asked(s)]
        parked = [s for s in seen if M.light(s, w) and M.beam(s) != "moving"]
        armed_blind = [s for s in seen if s.emon and not M.light(s, w) and s.sup in ("stopped", "none")]
        stops = {}
        for s in seen:
            if s.sup == "stopped" and s.sup_fault and s.sup_fault not in stops:
                stops[s.sup_fault] = path(seen, s)
        lines += [f"## {title}", "", f"- States reached: {len(seen)}.",
                  f"- Marking reached: **{'yes' if marks else 'no, in no order'}**."]
        if marks:
            best = min(marks, key=lambda s: len(path(seen, s)))
            lines.append("- Shortest order that marks: " + " → ".join(path(seen, best)) + ".")
        lines += [f"- States with light nobody asked for: {len(unasked)}.",
                  f"- States with light on a beam that is not moving: {len(parked)}.",
                  f"- States where the program has ended and the laser is still enabled (EMON): {len(armed_blind)}.", ""]
        if stops:
            lines += ["Ways the program stops, each with the shortest order that gets there:", "",
                      "| Stop reason | Shortest order |", "|---|---|"]
            for why, p in sorted(stops.items(), key=lambda kv: len(kv[1])):
                lines.append(f"| {why} | {' → '.join(p)} |")
            lines.append("")
        # which action must come before which, within one run of the program (no restart)
        must = []
        if marks:
            for a in OPERATOR:
                for b in OPERATOR + STAGES:
                    if a == b:
                        continue
                    # forbid a until b has happened once, and forbid a second program start
                    start = (St(), False, 0)
                    seen2 = {start}
                    q = deque([start])
                    ok = False
                    while q and not ok:
                        s, done_b, runs = q.popleft()
                        for name in M.STARTUP_ACTIONS:
                            if name == a and not done_b:
                                continue
                            if name == "start the program" and runs >= 1:
                                continue
                            t = step(s, w, name)
                            if t is None:
                                continue
                            node = (t, done_b or name == b, runs + (name == "start the program"))
                            if node in seen2:
                                continue
                            if marking(t, w):
                                ok = True
                                break
                            seen2.add(node)
                            q.append(node)
                    if not ok:
                        must.append((a, b))
            direct = [(a, b) for a, b in must if not any((a, c) in must and (c, b) in must for c in OPERATOR + STAGES)]
            lines += ["Order rules found (the first must come before the second, or that run never marks; rules that "
                      "follow from two others are left out):", ""]
            lines += [f"- {a} before {b}" for a, b in direct] or ["- none"]
            lines.append("")
        res[key] = dict(states=len(seen), marking=bool(marks), light_not_asked=len(unasked), light_beam_not_moving=len(parked),
                        ended_laser_enabled=len(armed_blind), stops={k: v for k, v in stops.items()},
                        order_rules=must)
    (OUT / "startup.md").write_text("\n".join(lines) + "\n")
    return res


# ------------------------------------------------------------------------------------------------ 2. faults
def base_states(w: World):
    order = ["cabinet 24 V on", "host on", "laser mains and key on", "head +/-15 V on", "lid closed, key on",
             "SAFETY RESET", "LASER START", "start the program", "(time) purge done", "board RESET",
             "(time) heat and home done", "(time) arming steps run", "(time) first scan starts"]
    s = St()
    for name in order:
        t = step(s, w, name)
        assert t is not None, (name, s)
        s = t
    assert marking(s, w) or not (w.laser_gates and w.analog_rules), s
    pause = M.settle(M.t_list_end(s, w), w, off=(M.LIST_END.name,))[0]
    return s, pause


reboot = M.restart


FAULTS = [
    ("E-stop pressed, or a lid opened", lambda s: replace(s, devices=False)),
    ("O2 rises past the analyzer's set point", lambda s: replace(s, o2_low=False)),
    ("The sample valve's coil loses power", lambda s: replace(s, valve=False)),
    ("Cabinet 24 V lost; host, laser and head supply stay up", lambda s: replace(s, v24=False)),
    ("Mains dip: 24 V and the head's +/-15 V lost; host and laser stay up", lambda s: replace(s, v24=False, head_15v=False)),
    ("Host loses power", lambda s: M.a_host_off(s, None)),
    ("USB cable pulled", lambda s: replace(s, usb=False, stale=True)),
    ("Supervisor process killed", lambda s: replace(s, sup="none")),
    ("Supervisor loop hangs, process alive", lambda s: replace(s, sup="hung")),
    ("Host-beat source or its wire fails", lambda s: replace(s, beat_dead=True)),
    ("Pico core 0 hangs", lambda s: replace(s, fw="hung0") if s.fw != "off" else s),
    ("Pico core 1 hangs (frames stop)", lambda s: replace(s, fw="hung1", moving=False) if s.fw != "off" else s),
    ("Pico restarts", reboot),
    ("Head's +/-15 V lost", lambda s: replace(s, head_15v=False)),
    ("Head cable (J2) pulled", lambda s: replace(s, j2=False)),
    ("Head reports a fault in its status word", lambda s: replace(s, head_fault=True)),
    ("Frames no longer reach the mirrors, status word still good", lambda s: replace(s, link_fault=True)),
    ("Laser fault", lambda s: replace(s, laser_fault=True)),
    ("Laser cable (J3) pulled", lambda s: replace(s, j3=False)),
    ("Field plug (J4) pulled", lambda s: replace(s, j4=False)),
    ("The list holds the gate on with the mirrors still", lambda s: replace(s, moving=False) if s.fw == "list" else s),
]
FAULT_WORLDS = {
    "shipped": ("PR 556 as it is, plus a host beat and a RESET press (without those nothing marks)", World(beat="loop")),
    "fixed": WORLDS["fixed"],
    "no_mod": ("As shipped, and the laser is not in modulation mode (S3): the gate input is ignored",
               World(beat="loop", laser_gates=False)),
    "no_mod_no_analog": ("As shipped, and the laser follows neither the gate nor the 0-10 V input (S3, worst case)",
                         World(beat="loop", laser_gates=False, analog_rules=False)),
    "free_beat": ("As shipped, but the host beat comes from a free-running thread or PWM rather than the loop",
                  World(beat="free")),
}


def lines_of_defense(s: St, w: World, depth: int = 6):
    """Take away whatever ended the light, and ask again, until nothing is left."""
    off = []
    out = []
    for _ in range(depth):
        end, trace, dur = M.settle(s, w, off=tuple(off), watch=M.light)
        if dur == M.INF:
            out.append((M.INF, "nothing", end))
            break
        ender = next((n for t, n in trace if t == dur), None) if dur > 0 else "(no light after the fault)"
        out.append((dur, ender, end))
        if dur == 0 or ender is None or ender == M.LIST_END.name:
            break
        off.append(ender)
    return out


def faults():
    res = {}
    lines = ["# Each fault: how long light can last, where the beam is, what ends it", "",
             "Each fault is put in while a layer is being marked and again in the armed pause between layers. "
             "\"Light lasts\" is the worst case from the fault to dark. \"Then\" is what ends the light if the first "
             "thing fails, and so on down. \"The list runs out\" is not a protection: it only means the firmware "
             "reached the end of the layer (60 s here).", ""]
    for key, (title, w) in FAULT_WORLDS.items():
        mark, pause = base_states(w)
        lines += [f"## {title}", ""]
        for label, base in (("While marking", mark), ("In the armed pause, then the next layer starts", pause)):
            lines += [f"### {label}", "",
                      "| Fault | Light lasts | Beam meanwhile | Ended by | Then | End: firmware / supervisor / laser |",
                      "|---|---|---|---|---|---|"]
            for name, f in FAULTS:
                s = f(base)
                if s == base:
                    continue                                 # this fault has no meaning here
                if base is pause:
                    s = M.settle(s, w)[0]                    # the fault's own reactions, with no light to end
                    nxt = M.t_layer(s, w)                    # then the supervisor starts the next layer, if it can
                    s = nxt if nxt is not None else s
                lod = lines_of_defense(s, w)
                end = M.settle(s, w)[0]
                dur, ender, _ = lod[0]
                rest = "; ".join(f"{n} ({fmt_t(t)})" if t != M.INF else "nothing: light stays on" for t, n, _ in lod[1:])
                state = (f"{end.fw}{' ' + end.fw_fault if end.fw_fault else ''} / {end.sup}"
                         f"{' ' + end.sup_fault if end.sup_fault else ''} / "
                         f"{'**still enabled**' if end.emon else 'emission off'}")
                bm = M.beam(s) if M.light(s, w) else "-"
                lines.append(f"| {name} | {fmt_t(dur)} | {bm} | {ender if dur else '-'} | {rest or '-'} | {state} |")
                res.setdefault(key, {})[f"{label}: {name}"] = dict(
                    light_s=None if dur == M.INF else dur, beam=bm, ended_by=ender,
                    then=[(None if t == M.INF else t, n) for t, n, _ in lod[1:]],
                    end=dict(fw=end.fw, fw_fault=end.fw_fault, sup=end.sup, sup_fault=end.sup_fault, emon=end.emon,
                             latch=end.latch))
            lines.append("")
    (OUT / "faults.md").write_text("\n".join(lines) + "\n")
    return res


# ------------------------------------------------------------------------------------------------ 3. recovery
REPAIR = {
    "USB cable pulled": dict(usb=True),
    "Supervisor loop hangs, process alive": dict(sup="none"),
    "Host-beat source or its wire fails": dict(beat_dead=False),
    "Head cable (J2) pulled": dict(j2=True),
    "Head reports a fault in its status word": dict(head_fault=False),
    "Frames no longer reach the mirrors, status word still good": dict(link_fault=False),
    "Laser fault": dict(laser_fault=False),
    "Laser cable (J3) pulled": dict(j3=True),
    "Field plug (J4) pulled": dict(j4=True),
}
RECOVERY_WORLDS = {
    "prompt_only": ("Host beat and a RESET prompt added, PR 556's fault handling as it is",
                    World(beat="loop", sup_reset_prompt=True)),
    "fixed": WORLDS["fixed"],
}


def recovery():
    res = {}
    lines = ["# Getting back to marking after each fault", "",
             "The fault is put in while marking, the automatic reactions run, the cause is repaired, and `run.py` "
             "finds the shortest list of actions that marks again. The program has no resume: every fault ends the "
             "run, so each list includes a new program start with its purge and heat. \"Restart the Pico\" means "
             "USB unplugged and the cabinet's 24 V off and on, or the RUN pads inside the box.", ""]
    for key, (title, w) in RECOVERY_WORLDS.items():
        mark, pause = base_states(w)
        lines += [f"## {title}", "",
                  "| Starting from | Fewest operator actions that mark again, in order | Same, but pressing SAFETY RESET, "
                  "LASER START and the board's RESET only when the program asks |", "|---|---|---|"]
        cases = [("An ordinary finished build (cooled and vented)", M.settle(M.t_finish(pause, w), w)[0])]
        for name, f in FAULTS:
            end = M.settle(f(mark), w)[0]
            end = replace(end, **REPAIR.get(name, {}))
            if end.sup in ("scan", "ready"):                      # nothing stopped the run: the build went on
                cases.append((name, None))
                continue
            cases.append((name, end))
        for name, end in cases:
            if end is None:
                lines.append(f"| {name} | (nothing stopped the run: the layers go on) | - |")
                res.setdefault(key, {})[name] = "not stopped"
                continue
            if end.sup == "hung":
                end = replace(end, sup="none")
            seen = explore(w, start=end, actions=M.RECOVERY_ACTIONS)
            marks = [s for s in seen if marking(s, w)]
            if not marks:
                lines.append(f"| {name} | **never** | - |")
                res.setdefault(key, {})[name] = None
                continue
            best = min(marks, key=lambda s: len(path(seen, s)))
            ops = [a for a in path(seen, best) if not a.startswith("(time)")]

            def prompted(s, a, w=w):
                """The natural way: start the program, then press what it asks for when it asks."""
                if a in ("SAFETY RESET", "LASER START"):
                    return s.sup == "arm"
                if a == "board RESET":
                    return s.reset_asked if w.sup_reset_prompt else True
                return a != "restart the Pico"
            seen2 = explore(w, start=end, actions=M.RECOVERY_ACTIONS, allow=prompted)
            marks2 = [s for s in seen2 if marking(s, w)]
            if marks2:
                best2 = min(marks2, key=lambda s: len(path(seen2, s)))
                nat = " → ".join(a for a in path(seen2, best2) if not a.startswith("(time)"))
            else:
                why = sorted({s.sup_fault for s in seen2 if s.sup == "stopped" and s.sup_fault
                              and ("fault" in s.sup_fault or "refused" in s.sup_fault)})
                nat = "**never**: every run ends with " + "; ".join(why) if why else "**never**"
            lines.append(f"| {name} | {' → '.join(ops)} | {nat} |")
            res.setdefault(key, {})[name] = dict(fewest=ops, by_prompts=nat)
        lines.append("")
    (OUT / "recovery.md").write_text("\n".join(lines) + "\n")
    return res


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    out = dict(startup=startup(), faults=faults(), recovery=recovery())
    (OUT / "results.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    for f in ("startup.md", "faults.md", "recovery.md"):
        print((OUT / f).read_text())
